"""Software frame triggering without a connected FPGA."""

from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import MagicMock, call

import pytest

from brighteyes_mcs.acquisition.manager import McsManager
from brighteyes_mcs.acquisition.software_trigger import SoftwareTriggerSession


def registers():
    return {
        "max_frame": 3, "max_repetition": 3, "max_pixel": 2, "max_line": 2,
        "max_time_bins_per_pixel": 2, "max_circular_point": 1, "max_circular_repetition": 1,
        "time_bin_dwell_cycles": 40, "axis_start_offset_volts": [1.0, 2.0, 3.0],
        "axis_calibration_volts_per_step": [0.1, 0.2, 0.5],
        "laser_1_enable": True, "laser_2_enable": False,
        "laser_3_enable": True, "laser_4_enable": False,
        "laser_force_pulsing_enable": True, "laser_off_after_measurement_enable": False,
        "wait_laser_first_time_only_enable": True, "z_snake_scan_enable": False,
        "slave_mode_enable": False,
    }


def manager_stub():
    manager = McsManager.__new__(McsManager)
    manager.registers_configuration = registers()
    manager.is_connected = True
    manager.detector_model = "SPAD Array"
    manager.clock_base = 40
    manager.spad_channels = 25
    manager.fpga_handle = MagicMock()
    manager.fpga_handle.register_read_all.return_value = {}
    from brighteyes_mcs.acquisition.scientific_state import ScientificState
    manager.scientific_state = ScientificState()
    manager.scientific_state.progress.publish(software_trigger_worker_ready=True)
    manager.startup_settings = {}
    manager.activated_fifos_list = ["stream_out_main", "stream_out_aux"]
    manager.raw_stream_mode = False
    manager.raw_recording = None
    manager.quick_reset_fpga = MagicMock()
    manager.check_fpga_alive = MagicMock(return_value=0)
    manager.loc_acquired = {fifo: SimpleNamespace(value=0) for fifo in manager.activated_fifos_list}
    return manager


def make_session(**kwargs):
    manager = manager_stub()
    session = SoftwareTriggerSession(manager, **kwargs)
    manager.software_trigger_session = session
    session.prepare()
    manager.readRegistersDict()
    session.arm()
    return manager, session


def complete_frame(manager, session):
    for fifo in manager.activated_fifos_list:
        manager.scientific_state.progress.publish(**{f"software_trigger_frames_{fifo}": session.issued})
    session.poll()


def test_single_frame_hardware_preserves_full_software_shape_and_counts():
    manager, session = make_session()
    assert manager.registers_configuration["max_frame"] == 1
    assert manager.registers_configuration["max_repetition"] == 2
    assert (manager.dim_z, manager.dim_rep) == (3, 2)
    assert manager.expected_words_data_digital == 96
    assert manager.expected_words_data_analog == 48
    assert session.state == "armed"
    assert call("start_command", True) not in manager.fpga_handle.register_write_checked.call_args_list


def test_unselected_mode_still_uses_hardware_dimensions():
    manager = manager_stub()
    manager.software_trigger_session = None
    manager.readRegistersDict()
    assert (manager.dim_z, manager.dim_rep) == (3, 2)
    assert manager.expected_words_data_digital == 96
    manager.fpga_handle.register_write_checked.assert_not_called()


def test_full_readback_keeps_actual_names_separate_from_requested_configuration():
    manager = manager_stub()
    actual = {"analog_a_channel_1_invert_enable": True, "tag_clock_invert": True,
              "tag_yz_xor_x": False, "max_frame": 7}
    manager.fpga_handle.register_read_all.return_value = actual
    manager.readRegistersDict()
    assert manager.last_register_readback == actual
    assert manager.registers_configuration["analog_channel_1_invert_enable"] is True
    assert manager.registers_configuration["tag_x_clock_invert"] is True
    assert "analog_a_channel_1_invert_enable" not in manager.registers_configuration


def test_one_trigger_waits_for_both_streams_and_fpga_idle():
    manager, session = make_session()
    assert session.trigger()
    assert not session.trigger()
    manager.scientific_state.progress.publish(software_trigger_frames_stream_out_main=1)
    session.poll()
    assert session.state == "draining" and session.completed == 0
    manager.scientific_state.progress.publish(software_trigger_frames_stream_out_aux=1)
    manager.check_fpga_alive.return_value = 2
    session.poll()
    assert session.completed == 0
    manager.check_fpga_alive.return_value = 0
    session.poll()
    assert session.state == "armed" and session.completed == 1
    writes = manager.fpga_handle.register_write_checked.call_args_list
    assert writes.count(call("start_command", True)) == 1


@pytest.mark.parametrize("snake, expected_z", [
    (False, [3, 3.5, 4, 3, 3.5, 4]), (True, [3, 3.5, 4, 4, 3.5, 3]),
])
def test_frame_positions_repetitions_and_automatic_completion(snake, expected_z):
    manager, session = make_session()
    session.requested["z_snake_scan_enable"] = snake
    actual_z = []
    for _ in range(6):
        assert session.trigger()
        actual_z.append(manager.registers_configuration["axis_start_offset_volts"][2])
        complete_frame(manager, session)
    assert actual_z == expected_z
    assert session.state == "complete" and not session.trigger()
    assert session.metadata()["frames_completed"] == 6
    assert session.metadata()["complete"]


def test_preview_does_not_finish_at_configured_frame_count(monkeypatch):
    manager, session = make_session(preview=True)
    for _ in range(8):
        assert session.trigger()
        complete_frame(manager, session)
    assert session.state == "armed"
    assert manager.expected_words_data_digital == (1 << 63) - 1
    monkeypatch.setattr("brighteyes_mcs.acquisition.software_trigger.time.monotonic", lambda: 1e20)
    session.poll()
    assert session.state == "armed"  # Human waits never time out.


def test_lasers_off_while_armed_restore_only_selected_lasers_then_off_at_idle():
    manager, session = make_session(laser_off=True)
    assert not any(manager.registers_configuration[f"laser_{i}_enable"] for i in range(1, 5))
    assert manager.registers_configuration["laser_off_after_measurement_enable"]
    assert not manager.registers_configuration["wait_laser_first_time_only_enable"]
    assert session.trigger()
    assert [manager.registers_configuration[f"laser_{i}_enable"] for i in range(1, 5)] == [True, False, True, False]
    session.poll()  # FPGA idle, data still draining.
    assert not manager.registers_configuration["laser_force_pulsing_enable"]
    assert not any(manager.registers_configuration[f"laser_{i}_enable"] for i in range(1, 5))
    session.restore()
    assert not manager.registers_configuration["laser_off_after_measurement_enable"]
    assert manager.registers_configuration["wait_laser_first_time_only_enable"]
    assert session.requested["laser_1_enable"]


def test_unchecked_laser_option_never_writes_laser_controls():
    manager, session = make_session()
    assert session.trigger()
    complete_frame(manager, session)
    assert not any(c.args[0].startswith("laser_") for c in manager.fpga_handle.register_write_checked.call_args_list)


def test_missing_frame_times_out_only_after_trigger(monkeypatch):
    manager, session = make_session()
    assert session.trigger()
    monkeypatch.setattr("brighteyes_mcs.acquisition.software_trigger.time.monotonic", lambda: session.deadline + 1)
    with pytest.raises(TimeoutError, match="all enabled data streams"):
        session.poll()
    assert session.state == "error"
    assert not session.metadata()["complete"]


def test_raw_progress_requires_complete_frame_on_each_stream():
    manager, session = make_session()
    from brighteyes_mcs.acquisition.raw_recording import RawRecording
    manager.raw_stream_mode = True
    recording = manager.raw_recording = RawRecording(active_fifos=manager.activated_fifos_list,
        paths={name: name+".raw" for name in manager.activated_fifos_list},
        expected_words=dict(stream_out_main=48, stream_out_aux=24),
        frame_words=dict(stream_out_main=16, stream_out_aux=8), z_frames=3)
    try:
        assert session.trigger()
        recording.progress.record_packet("stream_out_main", 16, frame_words=16, z_frames=3)
        recording.progress.record_packet("stream_out_aux", 7, frame_words=8, z_frames=3)
        session.poll()
        assert session.completed == 0
        recording.progress.record_packet("stream_out_aux", 1, frame_words=8, z_frames=3)
        session.poll()
        assert session.completed == 1
    finally:
        recording.close()


def test_early_stop_metadata_and_restoration_preserve_requested_settings():
    manager, session = make_session()
    original = deepcopy(session.requested)
    assert session.trigger()
    complete_frame(manager, session)
    assert session.trigger()  # Stop during second frame.
    metadata = session.metadata()
    assert metadata["frames_requested"] == 6
    assert metadata["frames_triggered"] == 2
    assert metadata["frames_completed"] == 1
    assert not metadata["complete"]
    session.restore()
    assert manager.registers_configuration["max_frame"] == original["max_frame"]
    assert manager.registers_configuration["max_repetition"] == original["max_repetition"]
    assert manager.registers_configuration["axis_start_offset_volts"] == original["axis_start_offset_volts"]


def test_pispad23_waits_for_receiver_before_each_trigger():
    manager = manager_stub()
    manager.detector_model = "PISPAD23"
    session = SoftwareTriggerSession(manager)
    session.arm()
    assert session.state == "preparing" and not session.trigger()
    manager.scientific_state.progress.publish(software_trigger_receiver_ready=1)
    session.poll()
    assert session.trigger()
    complete_frame(manager, session)
    assert session.state == "preparing" and not session.trigger()
    manager.scientific_state.progress.publish(software_trigger_receiver_ready=2)
    session.poll()
    assert session.state == "armed"


def test_arm_waits_until_writer_is_ready():
    manager = manager_stub()
    manager.scientific_state.progress.publish(software_trigger_worker_ready=False)
    session = SoftwareTriggerSession(manager)
    session.arm()
    assert session.state == "preparing" and not session.trigger()
    manager.scientific_state.progress.publish(software_trigger_worker_ready=True)
    session.poll()
    assert session.state == "armed"


def test_preview_range_and_position_apply_to_next_frame_without_resetting_session():
    manager, session = make_session(preview=True, laser_off=True)
    assert session.trigger()
    complete_frame(manager, session)
    assert session.update_preview_geometry({"axis_start_offset_volts": [10.0, 20.0, 30.0],
                                            "axis_calibration_volts_per_step": [0.2, 0.4, 1.0],
                                            "analog_output_2_dc_volts": 1.25})
    assert manager.registers_configuration["axis_start_offset_volts"] == [10, 20, 31]
    assert manager.registers_configuration["max_frame"] == 1
    assert manager.expected_words_data_digital == (1 << 63) - 1
    assert session.completed == 1 and session.issued == 1
    assert not manager.registers_configuration["laser_1_enable"]
    assert session.trigger()
    assert manager.registers_configuration["axis_start_offset_volts"] == [10, 20, 31]
    assert manager.registers_configuration["analog_output_2_dc_volts"] == 1.25
    assert session.requested["axis_start_offset_volts"] == [1, 2, 3]
    session.restore()
    assert manager.registers_configuration["axis_start_offset_volts"] == [10, 20, 30]
    assert manager.registers_configuration["axis_calibration_volts_per_step"] == [0.2, 0.4, 1.0]


@pytest.mark.parametrize("state", ["preparing", "capturing", "draining", "complete", "error"])
def test_position_writes_are_rejected_outside_trigger_wait(state):
    manager, session = make_session(preview=True)
    session.state = state
    manager.fpga_handle.register_write_checked.reset_mock()
    assert not session.update_preview_geometry({"axis_start_offset_volts": [9, 8, 7]})
    assert session.preview_geometry["axis_start_offset_volts"] == [1, 2, 3]
    manager.fpga_handle.register_write_checked.assert_not_called()


def test_position_updates_cannot_change_dimensions_or_lasers():
    manager, session = make_session(preview=True)
    manager.fpga_handle.register_write_checked.reset_mock()
    assert not session.update_preview_geometry({"max_frame": 5, "laser_1_enable": True})
    manager.fpga_handle.register_write_checked.assert_not_called()


@pytest.mark.parametrize("state", ["preparing", "armed", "capturing", "draining", "complete"])
def test_acquisition_range_and_position_remain_locked(state):
    manager, session = make_session()
    session.state = state
    manager.fpga_handle.register_write_checked.reset_mock()
    assert not session.update_preview_geometry({"axis_start_offset_volts": [9, 8, 7],
                                                "axis_calibration_volts_per_step": [1, 2, 3],
                                                "analog_output_2_dc_volts": 1.25})
    assert session.frame_offsets() == [1, 2, 3]
    manager.fpga_handle.register_write_checked.assert_not_called()

"""Recorder lifecycle tests use a fake TCP detector, never microscope hardware."""

from pathlib import Path
import json
import socket
import threading
import time
import xml.etree.ElementTree as ET
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from PySide6.QtWidgets import QApplication, QMainWindow

from brighteyes_mcs.ui.qt.main_window_design import Ui_MainWindowDesign
from brighteyes_mcs.ui.qt.pispad23_timetagging import PISPAD23Timetagging, measurement_ms, output_path
from brighteyes_mcs.ui.qt.main_window import MainWindow
from brighteyes_mcs.acquisition.detectors.models import DETECTOR_PISPAD23_TS_UIMG, normalize_detector_model


@pytest.fixture
def app():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def ui(app, tmp_path_factory, monkeypatch):
    monkeypatch.setenv("BRIGHTEYES_LOG_DIR", str(tmp_path_factory.mktemp("pispad-logs")))
    window = QMainWindow()
    design = Path(__file__).parents[1] / "brighteyes_mcs/ui/qt/main_window_design.ui"
    for connection in ET.parse(design).findall("./connections/connection"):
        if connection.findtext("receiver") == "MainWindowDesign":
            slot = connection.findtext("slot").split("(")[0]
            if not hasattr(window, slot):
                setattr(window, slot, lambda *args: None)
    ui = Ui_MainWindowDesign()
    ui.setupUi(window)
    defaults = (
        Path(__file__).parents[1]
        / "brighteyes_mcs/cfg/plugins_cfg/pispad23_timetagging.cfg"
    )
    settings = json.loads(defaults.read_text(encoding="utf-8"))
    adapter = SimpleNamespace(ui=ui)
    adapter._pispad23_timetagging_bindings = lambda: (
        MainWindow._pispad23_timetagging_bindings(adapter)
    )
    MainWindow._apply_pispad23_timetagging_configuration(adapter, settings)
    yield ui
    window.close()


def wait_for(app, condition, timeout=10):
    deadline = time.monotonic() + timeout
    while not condition():
        app.processEvents()
        assert time.monotonic() < deadline, "Timed out waiting for recorder"
        time.sleep(0.01)




def test_detector_selector_keeps_full_names_without_growing(ui, app):
    combo = ui.comboBox_detector_model
    expected = "TCP/IP - PI SPAD23R (TS mode - uimg)"
    combo.setCurrentText(expected)
    assert combo.currentText() == expected
    assert combo.toolTip() == expected
    width = combo.sizeHint().width()
    combo.addItem("An unusually long detector description " * 10)
    assert combo.sizeHint().width() == width
    combo.resize(160, 30)
    app.processEvents()
    assert combo.fontMetrics().horizontalAdvance(expected) > combo.width()
    assert not combo.grab().isNull()
    assert normalize_detector_model(combo.currentText()) == DETECTOR_PISPAD23_TS_UIMG


@pytest.mark.parametrize("retired", ["TCP/IP - PI SPAD23R (TS mode)", "TCP/IP - PI SPAD23R (TS mode - img)"])
def test_removed_image_mode_is_unavailable_and_loads_disabled(ui, retired):
    assert ui.comboBox_detector_model.findText(retired) == -1
    assert ui.comboBox_detector_model.findText(DETECTOR_PISPAD23_TS_UIMG) >= 0
    window = SimpleNamespace(ui=ui, detectorModelChanged=MagicMock())
    window._current_detector_model = lambda: MainWindow._current_detector_model(window)
    MainWindow._set_detector_model_combo(window, retired)
    assert ui.comboBox_detector_model.currentText() == "Disable"
    window.detectorModelChanged.assert_called_once_with("Disable")


def test_removed_image_stream_argument_is_rejected(ui):
    recorder = PISPAD23Timetagging(ui)
    with pytest.raises(TypeError, match="stream_image"):
        recorder.start("unused.h5", stream_image=True)


def test_timing_includes_circular_frames_waits_and_margin(ui):
    ui.spinBox_timeresolution.setValue(10)
    ui.spinBox_time_bin_per_px.setValue(100)
    ui.spinBox_nx.setValue(10)
    ui.spinBox_ny.setValue(20)
    ui.spinBox_nframe.setValue(3)
    ui.spinBox_nrepetition.setValue(2)
    ui.checkBox_circular.setChecked(True)
    ui.spinBox_circular_points.setValue(4)
    ui.spinBox_circular_repetition.setValue(5)
    ui.spinBox_waitAfterFrame.setValue(1)
    ui.spinBox_waitForLaser.setValue(2)
    ui.checkBox_waitOnlyFirstTime.setChecked(False)
    ui.doubleSpinBox_pispad23ttm_settle.setValue(0.5)
    ui.doubleSpinBox_pispad23ttm_margin.setValue(2)
    assert measurement_ms(ui) == 44500
    assert measurement_ms(ui, preview=True) == 8000
    ui.checkBox_waitOnlyFirstTime.setChecked(True)
    assert measurement_ms(ui) == 34500
    assert measurement_ms(ui, preview=True) == 8000


def test_preview_budget_is_one_frame_even_with_30000_repetitions(ui):
    ui.spinBox_timeresolution.setValue(5)
    ui.spinBox_time_bin_per_px.setValue(2)
    ui.spinBox_nx.setValue(200)
    ui.spinBox_ny.setValue(200)
    ui.spinBox_nframe.setValue(7)
    ui.spinBox_nrepetition.setValue(30000)
    ui.checkBox_circular.setChecked(False)
    ui.spinBox_waitAfterFrame.setValue(3)
    ui.spinBox_waitForLaser.setValue(2)
    ui.doubleSpinBox_pispad23ttm_settle.setValue(0.5)
    ui.doubleSpinBox_pispad23ttm_margin.setValue(10)
    assert measurement_ms(ui, preview=True) == 6400
    ui.doubleSpinBox_pispad23ttm_preview_margin.setValue(1.25)
    assert measurement_ms(ui, preview=True) == 7150
    ui.spinBox_nx.setValue(1)
    ui.spinBox_ny.setValue(1)
    assert measurement_ms(ui, preview=True) == 6751
    ui.spinBox_waitAfterFrame.setValue(0)
    ui.spinBox_waitForLaser.setValue(0)
    ui.doubleSpinBox_pispad23ttm_settle.setValue(0)
    ui.doubleSpinBox_pispad23ttm_preview_margin.setValue(0.001)
    assert measurement_ms(ui, preview=True) == 2


def test_output_names_never_reuse_existing_file(tmp_path):
    first = output_path(tmp_path, "data-test.h5")
    assert first.name == "data-test-tsraw.h5"
    first.touch()
    assert output_path(tmp_path, "data-test.h5").name == "data-test-tsraw-1.h5"
    assert output_path(tmp_path, "data-test.h5", raw=True).name == "data-test-ts.raw"


def test_timetagging_is_inside_config(ui):
    assert ui.tabWidget.indexOf(ui.tab_14) == -1
    assert ui.tabWidget_2.indexOf(ui.tab_14) >= 0
    assert ui.tabWidget_3.indexOf(ui.tab_pi_timetagging) >= 0
    assert ui.groupBox_10.isAncestorOf(ui.checkBox_pispad23ttmActivate)
    assert ui.dockWidget_adv2.isAncestorOf(ui.checkBox_noMcsSaveWithTtm)
    assert ui.pushButton_pispad23ttm_force_calibration.text() == "Force Calibration"


def test_timetagging_defaults_are_loaded_from_plugins_cfg(ui):
    config_path = (
        Path(__file__).parents[1]
        / "brighteyes_mcs/cfg/plugins_cfg/pispad23_timetagging.cfg"
    )
    configuration = json.loads(config_path.read_text(encoding="utf-8"))
    window = SimpleNamespace(ui=ui)
    window._pispad23_timetagging_bindings = lambda: (
        MainWindow._pispad23_timetagging_bindings(window)
    )

    MainWindow._apply_pispad23_timetagging_configuration(window, configuration)

    assert ui.lineEdit_pispad23ttm_address.text() == "127.0.0.1:9997"
    assert ui.doubleSpinBox_pispad23ttm_margin.value() == 2.0
    assert ui.doubleSpinBox_pispad23ttm_settle.value() == 0.5
    assert ui.doubleSpinBox_pispad23ttm_preview_margin.value() == 0.5
    assert ui.doubleSpinBox_pispad23ttm_timeout.value() == 120.0
    assert ui.comboBox_pispad23_verbosity.currentText() == "Normal"
    assert (
        MainWindow._get_pispad23_timetagging_configuration(window)
        == configuration
    )
    ui.comboBox_pispad23_verbosity.setCurrentText("Full")
    saved = MainWindow._get_pispad23_timetagging_configuration(window)
    ui.comboBox_pispad23_verbosity.setCurrentText("Minimal")
    MainWindow._apply_pispad23_timetagging_configuration(window, saved)
    assert ui.comboBox_pispad23_verbosity.currentText() == "Full"


def test_force_calibration_sends_vendor_command_and_logs_response(app, ui):
    server = socket.socket()
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    received = []

    def device():
        connection, _ = server.accept()
        with connection:
            connection.sendall(b"Fake PISPAD23\n")
            received.append(connection.recv(128))
            connection.sendall(b"calibration complete\n")
        server.close()

    thread = threading.Thread(target=device, daemon=True)
    thread.start()
    ui.lineEdit_pispad23ttm_address.setText(f"127.0.0.1:{server.getsockname()[1]}")
    recorder = PISPAD23Timetagging(ui)
    recorder.force_calibration()
    wait_for(app, lambda: not recorder.calibrating)
    thread.join(timeout=1)
    assert received == [b"T,c,1\n"]
    assert "calibration complete" in ui.plainTextEdit_pispad23ttm_log.toPlainText()
    assert ui.pushButton_pispad23ttm_force_calibration.isEnabled()


def test_force_calibration_is_not_available_while_recording(ui):
    recorder = PISPAD23Timetagging(ui)
    recorder.process = MagicMock()
    recorder.force_calibration()
    recorder.process.assert_not_called()
    assert "Cannot force calibration" in ui.plainTextEdit_pispad23ttm_log.toPlainText()


def test_protocol_log_is_mirrored_live_with_partial_lines(ui):
    recorder = PISPAD23Timetagging(ui)
    recorder._protocol_options()
    recorder.process = MagicMock()
    path = recorder.protocol_log_path
    path.write_bytes(b'TX command ascii="D\\n"\nRX setup ')
    recorder._poll_protocol_log()
    assert 'TX command ascii="D\\n"' in ui.plainTextEdit_pispad23ttm_log.toPlainText()
    assert "RX setup" not in ui.plainTextEdit_pispad23ttm_log.toPlainText()
    with path.open("ab") as log:
        log.write(b'reply ascii="ready\\n"\n')
    recorder.process = None
    recorder._poll_protocol_log()
    recorder._poll_protocol_log()
    text = ui.plainTextEdit_pispad23ttm_log.toPlainText()
    assert text.count('TX command ascii="D\\n"') == 1
    assert 'RX setup reply ascii="ready\\n"' in text
    assert not recorder.protocol_timer.isActive()


def test_status_sends_d_and_displays_protocol(app, ui):
    from brighteyes_pispad.simulator import SimulatedDevice

    with SimulatedDevice() as device:
        ui.lineEdit_pispad23ttm_address.setText(device.addr)
        recorder = PISPAD23Timetagging(ui)
        recorder.query_status()
        assert not ui.pushButton_pispad23_status.isEnabled()
        wait_for(app, lambda: not recorder.querying and not recorder.protocol_timer.isActive())
        assert device.commands == ["D"]
    text = ui.plainTextEdit_pispad23ttm_log.toPlainText()
    assert "pSPAD deterministic simulator" in text
    assert 'ascii="D\\n"' in text and "RX setup reply" in text
    assert ui.pushButton_pispad23_status.isEnabled()


def test_status_cannot_open_another_connection_while_recording(ui, monkeypatch):
    import brighteyes_pispad

    query = MagicMock()
    monkeypatch.setattr(brighteyes_pispad, "device_status", query)
    recorder = PISPAD23Timetagging(ui)
    recorder.process = MagicMock()
    recorder.query_status()
    query.assert_not_called()


def test_tag_clock_duty_cycle_tracks_pixel_and_fixed_cycles_do_not(ui):
    window = SimpleNamespace(ui=ui, clock_base=40, setRegistersDict=MagicMock(),
                             set_expected_duration=MagicMock(), checkAlerts=MagicMock())
    window.tagClockDurationCycles = lambda: MainWindow.tagClockDurationCycles(window)
    window.tagClockRegisters = lambda: MainWindow.tagClockRegisters(window)
    ui.spinBox_timeresolution.setValue(2)
    ui.spinBox_time_bin_per_px.setValue(10)
    MainWindow.temporalSettingsChanged(window)
    assert window.setRegistersDict.call_args.args[0]["tag_clock_duration_cycles"] == 400
    ui.doubleSpinBox_tag_clock_duty_cycle.setValue(25)
    MainWindow.temporalSettingsChanged(window)
    assert window.setRegistersDict.call_args.args[0]["tag_clock_duration_cycles"] == 200
    ui.spinBox_timeresolution.setValue(4)
    assert window.tagClockDurationCycles() == 400
    ui.comboBox_tag_clock_mode.setCurrentText("Fixed cycles")
    ui.spinBox_tag_clock_fixed_cycles.setValue(37)
    MainWindow.temporalSettingsChanged(window)
    assert window.setRegistersDict.call_args.args[0]["tag_clock_duration_cycles"] == 37
    ui.spinBox_time_bin_per_px.setValue(50)
    assert window.tagClockDurationCycles() == 37
    assert not ui.doubleSpinBox_tag_clock_duty_cycle.isEnabled()
    assert ui.spinBox_tag_clock_fixed_cycles.isEnabled()


def test_tag_clock_settings_round_trip_in_gui_configuration(ui):
    window = MagicMock()
    for name in ("comboBox_tag_clock_mode", "doubleSpinBox_tag_clock_duty_cycle",
                 "spinBox_tag_clock_fixed_cycles", "spinBox_tag_y_clock_fixed_cycles",
                 "spinBox_tag_z_clock_fixed_cycles", "comboBox_tag_y_clock_mode",
                 "comboBox_tag_z_clock_mode", "doubleSpinBox_tag_y_clock_duty_cycle",
                 "doubleSpinBox_tag_z_clock_duty_cycle", "checkBox_tag_x_clock_invert",
                 "checkBox_tag_y_clock_invert", "checkBox_tag_z_clock_invert",
                 "checkBox_tag_exclude_first_x", "checkBox_tag_exclude_first_y",
                 "checkBox_tag_exclude_first_y_for_x", "checkBox_tag_exclude_last_x",
                 "checkBox_tag_exclude_last_y", "checkBox_tag_exclude_last_y_for_x"):
        setattr(window.ui, name, getattr(ui, name))
    bindings = MainWindow.configuration_helper_init(window)
    window.configuration_helper = {key: value for key, value in bindings.items()
                                   if key.startswith("tag_")}
    ui.comboBox_tag_clock_mode.setCurrentText("Fixed cycles")
    ui.spinBox_tag_clock_fixed_cycles.setValue(123)
    ui.doubleSpinBox_tag_clock_duty_cycle.setValue(33)
    ui.comboBox_tag_y_clock_mode.setCurrentText("Duty cycle")
    ui.comboBox_tag_z_clock_mode.setCurrentText("Fixed cycles")
    ui.doubleSpinBox_tag_y_clock_duty_cycle.setValue(12.5)
    ui.doubleSpinBox_tag_z_clock_duty_cycle.setValue(33)
    ui.spinBox_tag_y_clock_fixed_cycles.setValue(77)
    ui.spinBox_tag_z_clock_fixed_cycles.setValue(0)
    for name in ("tag_x_clock_invert", "tag_y_clock_invert", "tag_z_clock_invert",
                 "tag_exclude_first_x", "tag_exclude_first_y", "tag_exclude_first_y_for_x",
                 "tag_exclude_last_x", "tag_exclude_last_y", "tag_exclude_last_y_for_x"):
        getattr(ui, "checkBox_" + name).setChecked(True)
    settings = MainWindow.getGUI_data(window)
    ui.comboBox_tag_clock_mode.setCurrentText("Duty cycle")
    ui.spinBox_tag_clock_fixed_cycles.setValue(456)
    ui.doubleSpinBox_tag_clock_duty_cycle.setValue(50)
    ui.comboBox_tag_y_clock_mode.setCurrentText("Follow X")
    ui.comboBox_tag_z_clock_mode.setCurrentText("Follow X")
    ui.doubleSpinBox_tag_y_clock_duty_cycle.setValue(50)
    ui.doubleSpinBox_tag_z_clock_duty_cycle.setValue(50)
    ui.spinBox_tag_y_clock_fixed_cycles.setValue(0)
    ui.spinBox_tag_z_clock_fixed_cycles.setValue(88)
    for name in ("tag_x_clock_invert", "tag_y_clock_invert", "tag_z_clock_invert",
                 "tag_exclude_first_x", "tag_exclude_first_y", "tag_exclude_first_y_for_x",
                 "tag_exclude_last_x", "tag_exclude_last_y", "tag_exclude_last_y_for_x"):
        getattr(ui, "checkBox_" + name).setChecked(False)
    window.flare = window.software_trigger = None
    MainWindow.setGUI_data(window, settings)
    assert ui.comboBox_tag_clock_mode.currentText() == "Fixed cycles"
    assert ui.spinBox_tag_clock_fixed_cycles.value() == 123
    assert ui.doubleSpinBox_tag_clock_duty_cycle.value() == 33
    assert ui.comboBox_tag_y_clock_mode.currentText() == "Duty cycle"
    assert ui.comboBox_tag_z_clock_mode.currentText() == "Fixed cycles"
    assert ui.doubleSpinBox_tag_y_clock_duty_cycle.value() == 12.5
    assert ui.doubleSpinBox_tag_z_clock_duty_cycle.value() == 33
    assert ui.spinBox_tag_y_clock_fixed_cycles.value() == 77
    assert ui.spinBox_tag_z_clock_fixed_cycles.value() == 0
    for name in ("tag_x_clock_invert", "tag_y_clock_invert", "tag_z_clock_invert",
                 "tag_exclude_first_x", "tag_exclude_first_y", "tag_exclude_first_y_for_x",
                 "tag_exclude_last_x", "tag_exclude_last_y", "tag_exclude_last_y_for_x"):
        assert getattr(ui, "checkBox_" + name).isChecked()


@pytest.mark.parametrize("startup", [False, True])
def test_tag_outputs_apply_defaults_custom_values_and_reset(ui, startup):
    from brighteyes_mcs.hardware.tag_clock import MCSV2_1_TAG_DEFAULTS

    window = MagicMock(ui=ui, clock_base=40, flare=None, software_trigger=None)
    window.tagClockDurationCycles = lambda: MainWindow.tagClockDurationCycles(window)
    window.tagClockRegisters = lambda: MainWindow.tagClockRegisters(window)
    window._current_detector_model.return_value = "SPAD Array"
    window._update_offset_voltage_labels.return_value = (0, 0, 0)
    window.ttm_remote_is_up.return_value = False
    window.mcs_manager.fpga_handle.get_actual_fifo_depth.return_value = 1000
    ui.spinBox_timeresolution.setValue(2)
    ui.spinBox_time_bin_per_px.setValue(10)

    def apply():
        window.setRegistersDict.reset_mock()
        if startup:
            MainWindow.initializeAcquisition(window, do_not_save=True, do_run=False)
        else:
            MainWindow.temporalSettingsChanged(window)
        return next(call.args[0] for call in window.setRegistersDict.call_args_list
                    if "tag_clock_duration_cycles" in call.args[0])

    defaults = apply()
    assert defaults["tag_clock_duration_cycles"] == 400
    assert {key: defaults[key] for key in MCSV2_1_TAG_DEFAULTS} == MCSV2_1_TAG_DEFAULTS

    ui.comboBox_tag_y_clock_mode.setCurrentText("Fixed cycles")
    ui.comboBox_tag_z_clock_mode.setCurrentText("Fixed cycles")
    ui.spinBox_tag_y_clock_fixed_cycles.setValue(19)
    ui.spinBox_tag_z_clock_fixed_cycles.setValue(23)
    for name in MCSV2_1_TAG_DEFAULTS:
        if not name.endswith("duration_cycles"):
            getattr(ui, "checkBox_" + name).setChecked(True)
    custom = apply()
    assert custom["tag_y_clock_duration_cycles"] == 19
    assert custom["tag_z_clock_duration_cycles"] == 23
    for name in MCSV2_1_TAG_DEFAULTS:
        if not name.endswith("duration_cycles"):
            assert custom[name] is True

    ui.comboBox_tag_y_clock_mode.setCurrentText("Duty cycle")
    ui.comboBox_tag_z_clock_mode.setCurrentText("Duty cycle")
    ui.doubleSpinBox_tag_y_clock_duty_cycle.setValue(25)
    ui.doubleSpinBox_tag_z_clock_duty_cycle.setValue(10)
    ui.spinBox_nx.setValue(5)
    ui.spinBox_ny.setValue(7)
    duty = apply()
    assert duty["tag_y_clock_duration_cycles"] == 1000
    assert duty["tag_z_clock_duration_cycles"] == 2800

    ui.comboBox_tag_y_clock_mode.setCurrentText("Follow X")
    ui.comboBox_tag_z_clock_mode.setCurrentText("Follow X")
    ui.spinBox_timeresolution.setValue(4)
    for name in MCSV2_1_TAG_DEFAULTS:
        if not name.endswith("duration_cycles"):
            getattr(ui, "checkBox_" + name).setChecked(False)
    reset = apply()
    assert reset["tag_clock_duration_cycles"] == 800
    assert {key: reset[key] for key in MCSV2_1_TAG_DEFAULTS} == MCSV2_1_TAG_DEFAULTS


@pytest.mark.parametrize("axis", ["y", "z"])
@pytest.mark.parametrize("cycles", [0, 79])
def test_legacy_tag_width_configuration_selects_corresponding_mode(ui, axis, cycles):
    window = MagicMock(flare=None, software_trigger=None)
    for prefix, suffix in (("comboBox", "mode"), ("spinBox", "fixed_cycles")):
        name = f"{prefix}_tag_{axis}_clock_{suffix}"
        setattr(window.ui, name, getattr(ui, name))
    window.configuration_helper = MainWindow.configuration_helper_init(window)
    MainWindow.setGUI_data(window, {f"tag_{axis}_clock_duration_cycles": cycles})
    expected = "Fixed cycles" if cycles else "Follow X"
    assert getattr(ui, f"comboBox_tag_{axis}_clock_mode").currentText() == expected
    assert getattr(ui, f"spinBox_tag_{axis}_clock_fixed_cycles").value() == cycles


def test_removed_xor_gui_settings_are_ignored(ui):
    window = SimpleNamespace(flare=None, software_trigger=None,
                             plugin_signals=SimpleNamespace(signal=MagicMock()))
    MainWindow.setGUI_data(window, {"tag_yz_xor_x": True, "tag_yz_xor_x_invert": True})
    window.plugin_signals.signal.emit.assert_called_once_with("configurationLoaded")
    assert not hasattr(ui, "checkBox_tag_yz_xor_x")
    assert not hasattr(ui, "checkBox_tag_yz_xor_x_invert")


@pytest.mark.parametrize("old,new,widget", (
    ("tag_clock_invert", "tag_x_clock_invert", "checkBox_tag_x_clock_invert"),
    ("tag_exclude_last_for_x", "tag_exclude_last_y_for_x", "checkBox_tag_exclude_last_y_for_x"),
))
def test_legacy_tag_gui_keys_migrate_and_current_keys_take_precedence(ui, old, new, widget):
    window = MagicMock(flare=None, software_trigger=None)
    setattr(window.ui, widget, getattr(ui, widget))
    bindings = MainWindow.configuration_helper_init(window)
    window.configuration_helper = {key: value for key, value in bindings.items()
                                   if key.startswith("tag_")}
    MainWindow.setGUI_data(window, {old: True})
    assert getattr(ui, widget).isChecked()
    assert old not in MainWindow.getGUI_data(window)
    MainWindow.setGUI_data(window, {old: True, new: False})
    assert not getattr(ui, widget).isChecked()


def test_yz_tag_modes_refresh_controls_effective_widths_and_geometry(ui):
    window = SimpleNamespace(ui=ui, clock_base=40)
    window.tagClockDurationCycles = lambda: MainWindow.tagClockDurationCycles(window)
    ui.spinBox_timeresolution.setValue(2)
    ui.spinBox_time_bin_per_px.setValue(10)
    ui.spinBox_nx.setValue(5)
    ui.spinBox_ny.setValue(7)
    registers = MainWindow.tagClockRegisters(window)
    assert registers["tag_y_clock_duration_cycles"] == 0
    assert ui.label_tag_y_clock_cycles.text() == "400 cycles (X)"
    assert not ui.doubleSpinBox_tag_y_clock_duty_cycle.isEnabled()
    assert not ui.spinBox_tag_y_clock_fixed_cycles.isEnabled()

    ui.comboBox_tag_y_clock_mode.setCurrentText("Duty cycle")
    ui.comboBox_tag_z_clock_mode.setCurrentText("Fixed cycles")
    ui.spinBox_tag_z_clock_fixed_cycles.setValue(79)
    registers = MainWindow.tagClockRegisters(window)
    assert registers["tag_y_clock_duration_cycles"] == 2000
    assert registers["tag_z_clock_duration_cycles"] == 79
    assert ui.label_tag_y_clock_cycles.text() == "2000 cycles"
    assert ui.doubleSpinBox_tag_y_clock_duty_cycle.isEnabled()
    assert not ui.spinBox_tag_y_clock_fixed_cycles.isEnabled()
    assert not ui.doubleSpinBox_tag_z_clock_duty_cycle.isEnabled()
    assert ui.spinBox_tag_z_clock_fixed_cycles.isEnabled()

    ui.comboBox_tag_clock_mode.setCurrentText("Fixed cycles")
    ui.spinBox_tag_clock_fixed_cycles.setValue(37)
    ui.spinBox_nx.setValue(10)
    registers = MainWindow.tagClockRegisters(window)
    assert registers["tag_y_clock_duration_cycles"] == 4000
    assert registers["tag_z_clock_duration_cycles"] == 79
    ui.comboBox_tag_z_clock_mode.setCurrentText("Duty cycle")
    ui.spinBox_ny.setValue(3)
    ui.spinBox_nframe.setValue(9)
    ui.spinBox_nrepetition.setValue(10)
    ui.spinBox_waitAfterFrame.setValue(1)
    registers = MainWindow.tagClockRegisters(window)
    assert registers["tag_z_clock_duration_cycles"] == 12000
    ui.checkBox_circular.setChecked(True)
    ui.spinBox_circular_points.setValue(3)
    ui.spinBox_circular_repetition.setValue(2)
    registers = MainWindow.tagClockRegisters(window)
    assert registers["tag_y_clock_duration_cycles"] == 24000
    assert registers["tag_z_clock_duration_cycles"] == 72000

    ui.doubleSpinBox_tag_z_clock_duty_cycle.setValue(0)
    registers = MainWindow.tagClockRegisters(window)
    assert registers["tag_z_clock_duration_cycles"] == 0
    assert ui.label_tag_z_clock_cycles.text() == "37 cycles (X)"


@pytest.mark.parametrize("continuous, expected", [(False, 7), (True, 30000)])
def test_preview_preserves_configured_repetitions_when_requested(ui, continuous, expected):
    window = MagicMock(ui=ui)
    window.flare = window.software_trigger = window.plugin_manager = None
    window.pispad23_timetagging = SimpleNamespace(active=False, calibrating=False,
                                                 querying=False, stop=MagicMock())
    window._pending_program_state_after_stop = None
    window.ttm_remote_is_up.return_value = False
    ui.spinBox_nrepetition.setValue(7)
    MainWindow.beginAcquisition(window, is_preview=True, continuous_preview=continuous)
    assert ui.spinBox_nrepetition.value() == expected
    window.initializeAcquisition.assert_called_once()
    assert window.initializeAcquisition.call_args.kwargs["do_not_save"] is True
    MainWindow.stop(window)
    assert ui.spinBox_nrepetition.value() == 7






def test_microimage_preview_displays_worker_buffers_and_fingerprint(ui):
    import numpy as np
    import pyqtgraph as pg
    from brighteyes_mcs.acquisition.preview_arrays import PreviewArrays
    from brighteyes_mcs.acquisition.preview import PreviewRepository
    from brighteyes_mcs.acquisition.detectors.pispad23.microimage import MicroimagePreview
    from brighteyes_mcs.acquisition.detectors.pispad23.microimage import MicroimageSnapshot

    arrays = PreviewArrays().allocate_preview(dim_x=3, dim_y=2, dim_z=1,
        detector_dim=5, autocorrelation_maxx=2, trace_bins=2, dfd_bins=2)
    repository = PreviewRepository()
    repository.bind(arrays)
    preview = MicroimagePreview(3, 2, shared_objects=arrays)
    counts = np.zeros(25, dtype=np.uint32)
    counts[0], counts[24] = 5, 2
    preview.consume(MicroimageSnapshot(counts, 3, 2, 1, 7, 3))
    preview.publish()
    trace = np.array([[0, 0.1], [70, 0]])
    manager = SimpleNamespace(preview_repository=repository, dim_x=3, dim_y=2,
        get_detector_status=lambda: dict(frame=3, frame_dwells=1, recent_dwells=1,
                                       last_frame_dwells=0, total_dwells=1),
        getFingerprintSaturation=lambda: repository.get_fingerprint(4),
        getTrace=lambda: (trace.copy(), 1))
    window = SimpleNamespace(ui=ui, _current_detector_model=lambda: DETECTOR_PISPAD23_TS_UIMG,
        mcs_manager=manager, im_widget=MagicMock(), trace_widget=pg.PlotWidget(), autoscale_image=True,
        fingerprint_mask=np.ones((5, 5), dtype=np.uint8), fingerprint_visualization=0,
        draw_fingerprint=MagicMock(), microimage_analysis=MagicMock(),
        currentImage_size=[30, 10, 1], currentImage_pos=[20, 10, 0], currentImage_pixels=[3, 2, 1])
    window.getCurrentPreviewImage = lambda: MainWindow.getCurrentPreviewImage(window, repository.get_preview_image())
    window.isLifetimeColorChannel = lambda ch: False
    ui.checkBox_showPreview.setChecked(True)
    ui.checkBox_trace_on.setChecked(True)
    ui.comboBox_plot_channel.setCurrentText("Sum")
    ui.comboBox_view_projection.setCurrentText("xy")
    MainWindow._plot_pispad23_microimage(window)
    args, kwargs = window.im_widget.setImage.call_args
    assert args[0].shape == (3, 2) and args[0][2, 1] == 7
    assert kwargs["scale"] == (10, 5)
    assert ui.progressBar_frame.maximum() == 100
    assert ui.progressBar_frame.value() == 16
    assert window.draw_fingerprint.call_args.args[0][4, 4] > 0
    [curve] = window.trace_widget.listDataItems()
    trace_x, trace_y = curve.getData()
    np.testing.assert_array_equal(trace_x, [0])
    np.testing.assert_array_equal(trace_y, [70])
    assert curve.opts["symbol"] == "o"
    curve.setData = MagicMock(wraps=curve.setData)
    preview.publish("24")
    ui.comboBox_plot_channel.setCurrentText("24")
    trace[1, 0] = 20
    MainWindow._plot_pispad23_microimage(window)
    assert window.trace_widget.listDataItems() == [curve]
    np.testing.assert_array_equal(curve.getData()[1], [20])
    assert window.im_widget.setImage.call_args.args[0][2, 1] == 2
    assert "1 dwells processed" in ui.label_tot_num_dat_point_val.text()
    MainWindow._plot_pispad23_microimage(window)
    curve.setData.assert_called_once()
    window.trace_widget.clear()
    MainWindow._plot_pispad23_microimage(window)
    [new_curve] = window.trace_widget.listDataItems()
    assert new_curve is not curve
    np.testing.assert_array_equal(new_curve.getData()[1], [20])


@pytest.mark.parametrize("circular", [False, True])
def test_microimage_preview_delay_blinks_above_threshold_and_clears(ui, monkeypatch, circular):
    from brighteyes_mcs.ui.qt import preview_presenter

    ui.spinBox_timeresolution.setValue(100)
    ui.spinBox_time_bin_per_px.setValue(10)
    ui.checkBox_circular.setChecked(circular)
    ui.spinBox_circular_points.setValue(2)
    ui.spinBox_circular_repetition.setValue(5)
    # Check before the first frame too, when data may already be queued.
    status = {"pending_dwells": 2000 if not circular else 200}
    window = SimpleNamespace(ui=ui, _current_detector_model=lambda: DETECTOR_PISPAD23_TS_UIMG,
        mcs_manager=SimpleNamespace(get_detector_status=lambda: status))
    monkeypatch.setattr(preview_presenter, "time", SimpleNamespace(monotonic=lambda: 10.0))
    MainWindow._plot_pispad23_microimage(window)
    assert ui.label_preview_delay.text() == "2.000"
    assert "rgb(255,128,128)" in ui.label_preview_delay.styleSheet()
    monkeypatch.setattr(preview_presenter, "time", SimpleNamespace(monotonic=lambda: 10.5))
    MainWindow._plot_pispad23_microimage(window)
    assert ui.label_preview_delay.text() == "2.000"
    assert "rgb(255,128,128)" not in ui.label_preview_delay.styleSheet()
    monkeypatch.setattr(preview_presenter, "time", SimpleNamespace(monotonic=lambda: 11.0))
    status["pending_dwells"] //= 2
    MainWindow._plot_pispad23_microimage(window)
    assert ui.label_preview_delay.text() == "1.000"
    assert "red" not in ui.label_preview_delay.styleSheet()

    status.clear()
    MainWindow._plot_pispad23_microimage(window)
    assert ui.label_preview_delay.text() == "0.000"
    assert "red" not in ui.label_preview_delay.styleSheet()


def test_gui_publishes_typed_processing_selection(ui):
    from brighteyes_mcs.acquisition.processing_requests import ProcessingState
    state = ProcessingState()
    manager = SimpleNamespace(processing_state=state,
                              configure_processing=state.requested.configure)
    window = SimpleNamespace(ui=ui, flare=None, mcs_manager=manager,
                             getLifetimeSourceChannel=lambda: 1,
                             getLifetimeEstimator=lambda: "3samples")
    ui.comboBox_plot_channel.setCurrentText("0")
    ui.comboBox_view_projection.setCurrentText("xz")
    ui.checkBox_fcs_preview.setChecked(True)
    ui.checkBox_trace_on.setChecked(True)
    ui.checkBox_accumulate_preview_photons.setChecked(True)
    try:
        MainWindow.updatePreviewConfiguration(window)
        assert state.requested.selection() == (0, 1, "3samples")
        options = state.requested.snapshot()
        assert options["projection"] == "xz"
        assert options["autocorrelation"] and options["trace"] and options["accumulate"]
    finally:
        state.close()

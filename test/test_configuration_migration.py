"""Historical configuration inputs retain precedence and unknown payloads."""

from copy import deepcopy

import h5py
import pytest

from brighteyes_mcs.storage.h5 import H5Manager
from brighteyes_mcs.storage.h5_schema import write_acquisition_configuration
from brighteyes_mcs.storage.legacy_config import migrate_gui_configuration


@pytest.mark.parametrize("duration,mode", [(0, "Follow X"), (40, "Fixed cycles")])
def test_tag_migration_preserves_explicit_values_and_input(duration, mode):
    payload = {
        "tag_clock_invert": True,
        "tag_x_clock_invert": False,
        "tag_y_clock_duration_cycles": duration,
        "tag_z_clock_duration_cycles": 20,
        "tag_z_clock_mode": "Follow X",
        "tag_z_clock_fixed_cycles": 60,
        "tag_yz_xor_x": True,
        "sw_trigger_enable": True,
        "slave_mode_enable": True,
        "future_key": {"nested": [1, 2, 3]},
        "plugins": {"custom": {"value": 123}},
    }
    original = deepcopy(payload)
    values, pi = migrate_gui_configuration(payload, detector_model="SPAD Array")
    assert payload == original
    assert not values["tag_x_clock_invert"]
    assert values["tag_y_clock_mode"] == mode
    assert values["tag_y_clock_fixed_cycles"] == duration
    assert values["tag_z_clock_mode"] == "Follow X"
    assert values["tag_z_clock_fixed_cycles"] == 60
    assert not values["slave_mode_enable"]
    assert "tag_yz_xor_x" not in values and "tag_clock_invert" not in values
    assert values["future_key"] == original["future_key"]
    assert values["plugins"] == original["plugins"]
    assert not pi


def test_pi_migration_keeps_explicit_endpoint_and_separates_plugin_settings():
    values, pi = migrate_gui_configuration(
        {
            "pispad23_ip_addr": "old-host",
            "pispad23_port": 1234,
            "pispad23ttm_address": "current-host:4321",
            "pispad23ttm_enabled": True,
            "pispad23ttm_backend": "old",
            "load_firmware_once": True,
            "keep_fpga_connected": True,
        },
        detector_model="PISPAD23",
    )
    assert pi == {"pispad23ttm_address": "current-host:4321", "pispad23ttm_enabled": True}
    assert values == {}


def test_pi_legacy_endpoint_uses_default_port_only_for_pi_pipeline():
    payload = {"pispad23_ip_addr": "old-host", "pispad23_port": 0}
    _, pi = migrate_gui_configuration(payload, detector_model="PISPAD23")
    assert pi["pispad23ttm_address"] == "old-host:9997"
    _, other = migrate_gui_configuration(payload, detector_model="SPAD Array")
    assert not other


def test_common_h5_metadata_retains_distinct_requested_and_applied_values(tmp_path):
    filename = tmp_path / "metadata.h5"
    writer = H5Manager(filename, new_file=True)
    try:
        write_acquisition_configuration(
            writer,
            manager_configuration={"custom_register": 2**60 + 1},
            fpga_configuration={"custom_register": 2**60 + 2},
            gui_configuration={"spad_channels": "49", "comment": "after"},
            gui_before_start={"spad_channels": "25", "comment": "before"},
        )
    finally:
        writer.close()
    with h5py.File(filename) as file:
        assert file["configurationSpadFCSmanager"].attrs["custom_register"] == 2**60 + 1
        assert file["configurationFPGA"].attrs["custom_register"] == 2**60 + 2
        assert file["configurationGUI"].attrs["spad_number_of_channels"] == "49"
        assert file["configurationGUI_beforeStart"].attrs["spad_number_of_channels"] == "25"
        assert file["configurationGUI"].attrs["comment"] == "after"
        assert file["configurationGUI_beforeStart"].attrs["comment"] == "before"

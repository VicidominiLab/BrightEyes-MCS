"""Constants and inspection helpers for the stable HDF5 0.0.1 contract."""

from __future__ import annotations

from typing import Any

from .legacy_names import LEGACY_H5_REGISTER_NAME_MAP


DATA_FORMAT_VERSION = "0.0.1"
H5_METADATA_GROUPS = (
    "configurationSpadFCSmanager", "configurationFPGA",
    "configurationGUI", "configurationGUI_beforeStart",
)
RAW_METADATA_GROUP = "rawStreamAcquisition"


def write_acquisition_configuration(
    writer, *, manager_configuration, fpga_configuration,
    gui_configuration, gui_before_start,
):
    """Write configuration groups shared by normal and triggered recordings."""
    for group, values in (
        ("configurationSpadFCSmanager", manager_configuration),
        ("configurationFPGA", fpga_configuration),
    ):
        writer.metadata_add_dict(group, values, legacy_name_map=LEGACY_H5_REGISTER_NAME_MAP)
    writer.metadata_add_dict("configurationGUI", legacy_gui_metadata(gui_configuration))
    writer.metadata_add_dict("configurationGUI_beforeStart", legacy_gui_metadata(gui_before_start))


def legacy_gui_metadata(configuration, *, spad_array_model="SPAD Array"):
    """Map internal GUI names to the immutable public HDF5 attribute names."""

    payload = dict(configuration or {})
    for internal, public in {
        "spad_channels": "spad_number_of_channels",
        "spad_cmd_length": "spadCmdLength",
        "spad_cmd_data": "spadCmdData",
        "spad_cmd_invert": "spadCmdInvert",
    }.items():
        if internal in payload:
            payload[public] = payload.pop(internal)
    if payload.get("detector_model") == spad_array_model:
        payload.pop("detector_model")
    return payload


def legacy_raw_stream_metadata(
    acquisition,
    *,
    spad_channels,
    clock_base_mhz,
    raw_files,
    include_pispad23=False,
):
    """Build the immutable ``rawStreamAcquisition`` attribute mapping.

    Keeping this mapping at the storage boundary prevents Qt code from owning
    details consumed by offline converters and older analysis software.
    """

    registers = acquisition.registers_configuration
    recording = getattr(acquisition, "raw_recording", None)
    runtime = recording.progress.snapshot() if recording is not None else {}
    expected = recording.config.snapshot() if recording is not None else {}
    payload = {
        "enabled": True,
        "digital_fifo_present": "stream_out_main" in acquisition.activated_fifos_list,
        "analog_fifo_present": "stream_out_aux" in acquisition.activated_fifos_list,
        "digital_channels": spad_channels,
        "digital_words_per_sample": 2 if spad_channels == 25 else 8,
        "analog_words_per_sample": 1,
        "effective_timebins_per_pixel": (
            registers.get("max_time_bins_per_pixel", 1)
            * registers.get("max_circular_repetition", 1)
            * registers.get("max_circular_point", 1)
        ),
        "clock_base_mhz": clock_base_mhz,
        "clk_multiplier": acquisition.clk_multiplier,
        "dfd_shift": acquisition.dfd_shift,
        "snake_walk_xy": acquisition.snake_walk_xy,
        "snake_walk_z": acquisition.snake_walk_z,
        "dfd_activate": acquisition.dfd_enable,
        "digital_raw_file": raw_files.get("stream_out_main", ""),
        "analog_raw_file": raw_files.get("stream_out_aux", ""),
        "digital_raw_bytes": runtime.get("main_bytes_written", 0),
        "analog_raw_bytes": runtime.get("aux_bytes_written", 0),
        "digital_expected_words": expected.get("main_expected_words", 0),
        "analog_expected_words": expected.get("aux_expected_words", 0),
        "digital_expected_bytes": expected.get("main_expected_words", 0) * 8,
        "analog_expected_bytes": expected.get("aux_expected_words", 0) * 8,
        "digital_actual_bytes_on_disk": runtime.get(
            "main_disk_bytes", 0
        ),
        "analog_actual_bytes_on_disk": runtime.get(
            "aux_disk_bytes", 0
        ),
        "raw_writer_stop_reason": runtime.get("stop_reason", ""),
        "raw_writer_error": acquisition.get_raw_error() if recording is not None else "",
    }
    if include_pispad23:
        payload.update(
            {
                "detector_model": acquisition.detector_model,
                "pispad23_raw_stream_format": acquisition.startup_settings.get(
                    "pispad23_raw_stream_format", ""
                ),
            }
        )
    return payload


def describe_h5(h5file) -> dict[str, Any]:
    description: dict[str, Any] = {
        "root_attributes": {key: h5file.attrs[key] for key in sorted(h5file.attrs)},
        "objects": {},
    }
    for name in sorted(h5file.keys()):
        item = h5file[name]
        entry = {
            "attributes": {key: item.attrs[key] for key in sorted(item.attrs)},
            "kind": "dataset" if hasattr(item, "dtype") else "group",
        }
        if hasattr(item, "dtype"):
            entry.update({"shape": tuple(item.shape), "dtype": str(item.dtype)})
        description["objects"][name] = entry
    return description

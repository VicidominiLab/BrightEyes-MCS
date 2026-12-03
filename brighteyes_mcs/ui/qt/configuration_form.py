"""ConfigurationForm: Qt workflow adapter for the main window.

The window owns widgets and signals; this adapter coordinates one capability.
Existing window entry points delegate here to preserve signal and plug-in calls.
"""

from ..controllers.presentation_state import optional
from brighteyes_mcs.logging_setup import logger
from PySide6.QtWidgets import QFileDialog
from PySide6.QtWidgets import QMessageBox, QLabel
from PySide6.QtWidgets import QComboBox, QCheckBox, QDialog, QDialogButtonBox, QVBoxLayout
from PySide6.QtCore import Qt, QDir
from ...storage.legacy_config import (
    LegacyConfigurationCodec,
    NumpyJSONEncoder,
    PISPAD23_TIMETAGGING_CONFIGURATION_KEYS,
    migrate_gui_configuration,
)
from ...application.paths import (
    ensure_user_configuration,
    resource_path,
    resolve_legacy_path,
    writable_config_path,
    write_default_pointer,
)
import json
import os
from pathlib import Path


def read_widget_value(widget, kind):
    """Read a supported configuration control using its native value type."""
    if kind in (int, float):
        return kind(widget.currentText()) if isinstance(widget, QComboBox) else widget.value()
    if kind is bool:
        return widget.isChecked()
    for accessor in ("currentText", "text", "toPlainText"):
        reader = getattr(widget, accessor, None)
        if reader is not None:
            return reader()
    raise TypeError("Configuration widget has no text accessor")


def write_widget_value(widget, kind, value):
    """Apply a value through the widget's normal signals and change handlers."""
    if kind in (int, float):
        if isinstance(widget, QComboBox):
            widget.setCurrentText(str(value))
        else:
            widget.setValue(value)
    elif kind is str:
        setter = getattr(widget, "setCurrentText", None)
        if setter is None:
            setter = widget.setText
        setter(value)
    elif kind is bool:
        widget.setChecked(value)


class ConfigurationForm:
    def __init__(self, *, ui, configuration, services, view, actions, parent=None):
        self.ui = ui
        self.configuration = configuration
        self.services = services
        self.view = view
        self.actions = actions
        self.parent = parent

    def configuration_helper_init(self):
        """
        Return a dictionary with the configuration helper for the GUI elements
        They are used both for configuration saving and loading, and macros.
        """
        configuration_helper = {}
        configuration_helper.update(
            {
                "fcs": ("FCS Preview", bool, self.ui.checkBox_fcs_preview, True),
                "circular_active": ("Circular Motion", bool, self.ui.checkBox_circular, True),
                "circular_radius_nm": (
                    "Circular Radius (nm)",
                    float,
                    self.ui.spinBox_circular_radius_nm,
                    True,
                ),
                "circular_points": ("Circular Points", int, self.ui.spinBox_circular_points, True),
                "circular_repetition": (
                    "Circular Repetition",
                    int,
                    self.ui.spinBox_circular_repetition,
                    True,
                ),
                "lissajous_active": ("Lissajous Curve", bool, self.ui.checkBox_lissajous, True),
                "lissajous_open_curve": (
                    "Open Lissajous Curve",
                    bool,
                    self.ui.checkBox_lissajous_opencurve,
                    True,
                ),
                "lissajous_omega_x": (
                    "Lissajous Omega X",
                    int,
                    self.ui.spinBox_lissajous_omega_x,
                    True,
                ),
                "lissajous_omega_y": (
                    "Lissajous Omega Y",
                    int,
                    self.ui.spinBox_lissajous_omega_y,
                    True,
                ),
                "lissajous_phase_deg": (
                    "Lissajous Rotation Phase (degree)",
                    int,
                    self.ui.spinBox_lissajous_phase_deg,
                    True,
                ),
                "lissajous_first_position": (
                    "Lissajous First Array Position",
                    int,
                    self.ui.spinBox_lissajous_firstposition,
                    True,
                ),
                "slave_mode_enable": (
                    "Slave Mode Enable",
                    bool,
                    self.ui.checkBox_slavemode_enable,
                    False,
                ),
                "slave_mode_type": ("Slave Mode Type", str, self.ui.comboBox_slavemode_type, False),
                "sw_trigger_enable": (
                    "Software frame trigger",
                    bool,
                    self.ui.checkBox_sw_trigger_enable,
                    False,
                ),
                "sw_trigger_laser_off": (
                    "Switch off lasers between frames",
                    bool,
                    self.ui.checkBox_sw_trigger_laser_off,
                    False,
                ),
                "offset_x_um": ("X Offset (um)", float, self.ui.spinBox_off_x_um, True),
                "offset_y_um": ("Y Offset (um)", float, self.ui.spinBox_off_y_um, True),
                "offset_z_um": ("Z Offset (um)", float, self.ui.spinBox_off_z_um, True),
                "offset_x": ("X Position (V)", float, self.ui.label_off_x_V, False),
                "offset_y": ("Y Position (V)", float, self.ui.label_off_y_V, False),
                "offset_z": ("Z Position (V)", float, self.ui.label_off_z_V, False),
                "range_x": ("X Range (um)", float, self.ui.spinBox_range_x, True),
                "range_y": ("Y Range (um)", float, self.ui.spinBox_range_y, True),
                "range_z": ("Z Range (um)", float, self.ui.spinBox_range_z, True),
                "time_resolution": (
                    "Time Resolution (um)",
                    float,
                    self.ui.spinBox_timeresolution,
                    True,
                ),
                "timebin_per_pixel": (
                    "Time Bin per Pixel",
                    int,
                    self.ui.spinBox_time_bin_per_px,
                    True,
                ),
                "tag_clock_mode": (
                    "Tag clock duration mode",
                    str,
                    self.ui.comboBox_tag_clock_mode,
                    True,
                ),
                "tag_clock_duty_cycle": (
                    "Tag clock duty cycle (%)",
                    float,
                    self.ui.doubleSpinBox_tag_clock_duty_cycle,
                    True,
                ),
                "tag_clock_fixed_cycles": (
                    "Tag clock fixed cycles",
                    int,
                    self.ui.spinBox_tag_clock_fixed_cycles,
                    True,
                ),
            }
        )
        for axis, label in (("y", "Line (Y)"), ("z", "Frame (Z)")):
            for suffix, caption, mtype, widget in (
                ("mode", "mode", str, "comboBox"),
                ("duty_cycle", "duty cycle (%)", float, "doubleSpinBox"),
                ("fixed_cycles", "fixed cycles", int, "spinBox"),
            ):
                name = "tag_{0}_clock_{1}".format(axis, suffix)
                configuration_helper[name] = (
                    "{0} tag {1}".format(label, caption),
                    mtype,
                    getattr(self.ui, "{0}_{1}".format(widget, name)),
                    True,
                )
        for name, label in (
            ("tag_x_clock_invert", "Invert pixel (X) tag"),
            ("tag_y_clock_invert", "Invert line (Y) tag"),
            ("tag_z_clock_invert", "Invert frame (Z) tag"),
            ("tag_exclude_first_x", "Skip first X tag of each line"),
            ("tag_exclude_first_y", "Skip first Y tag of each frame"),
            ("tag_exclude_first_y_for_x", "Skip all X tags on first line of each frame"),
            ("tag_exclude_last_x", "Skip last X tag of each line"),
            ("tag_exclude_last_y", "Skip last Y tag of each frame"),
            ("tag_exclude_last_y_for_x", "Skip all X tags on last line of each frame"),
        ):
            configuration_helper[name] = (label, bool, getattr(self.ui, "checkBox_" + name), True)
        configuration_helper.update(
            {
                "nx": ("#x", int, self.ui.spinBox_nx, True),
                "ny": ("#y", int, self.ui.spinBox_ny, True),
                "nframe": ("#frame", int, self.ui.spinBox_nframe, True),
                "nrep": ("#repetition", int, self.ui.spinBox_nrepetition, True),
                "calib_x": ("X Calib. (V/um)", float, self.ui.spinBox_calib_x, False),
                "calib_y": ("Y Calib. (V/um)", float, self.ui.spinBox_calib_y, False),
                "calib_z": ("Z Calib. (V/um)", float, self.ui.spinBox_calib_z, False),
                "preview_autoscale": (
                    "Preview Autoscale",
                    bool,
                    self.ui.checkBox_autoscale_img,
                    False,
                ),
            }
        )
        for key, label, kind, widget in (
            (
                "lifetime_auto_counts",
                "Lifetime Auto V/L",
                bool,
                self.ui.checkBox_lifetime_auto_counts,
            ),
            (
                "lifetime_auto_counts_zero",
                "Lifetime Auto V/L From Zero",
                bool,
                self.ui.checkBox_lifetime_auto_counts_zero,
            ),
            (
                "lifetime_auto_quality",
                "Lifetime Auto S/C",
                bool,
                self.ui.checkBox_lifetime_auto_quality,
            ),
            ("lifetime_hue_wrap", "Lifetime Wrap H", bool, self.ui.checkBox_lifetime_hue_wrap),
            ("lifetime_wrap_mode", "Lifetime Wrap Mode", str, self.ui.comboBox_lifetime_wrap_mode),
            (
                "lifetime_hue_shift",
                "Lifetime Hue Shift (degrees)",
                float,
                self.ui.doubleSpinBox_lifetime_hue_shift,
            ),
            (
                "lifetime_value_gamma",
                "Preview Gamma",
                float,
                self.ui.doubleSpinBox_lifetime_value_gamma,
            ),
            (
                "lifetime_equalize_hue",
                "Lifetime Equalize H",
                bool,
                self.ui.checkBox_lifetime_equalize_hue,
            ),
            (
                "lifetime_equalize_counts",
                "Lifetime Equalize V/L",
                bool,
                self.ui.checkBox_lifetime_equalize_counts,
            ),
            (
                "lifetime_analysis_interval",
                "Lifetime Histogram Update (s)",
                float,
                self.ui.doubleSpinBox_lifetime_analysis_interval,
            ),
            (
                "lifetime_percentile_low",
                "Lifetime Lower Percentile",
                float,
                self.ui.doubleSpinBox_lifetime_percentile_low,
            ),
            (
                "lifetime_percentile_high",
                "Lifetime Upper Percentile",
                float,
                self.ui.doubleSpinBox_lifetime_percentile_high,
            ),
        ):
            configuration_helper[key] = (label, kind, widget, False)
        configuration_helper.update(
            {
                "preview_invert_ctrl": (
                    "Invert Preview Ctrl Behavior",
                    bool,
                    self.ui.checkBox_invertPreviewCtrl,
                    False,
                ),
                "preview_grid_over_image": (
                    "Grid Over Preview Image",
                    bool,
                    self.ui.checkBox_gridOverImage,
                    False,
                ),
                "projection": ("Preview Projection", str, self.ui.comboBox_view_projection, True),
                "preview_channel": ("Preview Ch.", str, self.ui.comboBox_plot_channel, True),
                "fingerprint_visualization": (
                    "FingerPrint Visual.",
                    str,
                    self.ui.comboBox_fingerprint,
                    False,
                ),
                "fingerprint_autoscale": (
                    "FingerPrint Autoscale",
                    bool,
                    self.ui.checkBox_autoscale_fingerprint,
                    False,
                ),
                "ratio_xy_locked": ("Ratio XY locked", bool, self.ui.checkBoxLockRatio, False),
                "waitOnlyFirstTime": (
                    "Wait Only First Time",
                    bool,
                    self.ui.checkBox_waitOnlyFirstTime,
                    True,
                ),
                "waitAfterFrame": (
                    "Delay Between Rep (s)",
                    float,
                    self.ui.spinBox_waitAfterFrame,
                    True,
                ),
                "laserOffAfterMeas": (
                    "Turn OFF laser after meas.",
                    bool,
                    self.ui.checkBox_laserOffAfterMeas,
                    True,
                ),
                "offsetExtra_x": ("Offset ext. X (V)", float, self.ui.spinBox_offExtra_x_V, False),
                "offsetExtra_y": ("Offset ext. Y (V)", float, self.ui.spinBox_offExtra_y_V, False),
                "offsetExtra_z": ("Offset ext. Z (V)", float, self.ui.spinBox_offExtra_z_V, False),
                "min_x_V": ("Min. X (V)", float, self.ui.spinBox_min_x_V, False),
                "min_y_V": ("Min. Y (V)", float, self.ui.spinBox_min_y_V, False),
                "min_z_V": ("Min. Z (V)", float, self.ui.spinBox_min_z_V, False),
                "max_x_V": ("Max. X (V)", float, self.ui.spinBox_max_x_V, False),
                "max_y_V": ("Max. Y (V)", float, self.ui.spinBox_max_y_V, False),
                "max_z_V": ("Max. Z (V)", float, self.ui.spinBox_max_z_V, False),
                "spad_vr0": ("SPAD VR0", bool, self.ui.checkBox_SPAD_VR0, False),
                "spad_vr1": ("SPAD VR1", bool, self.ui.checkBox_SPAD_VR1, False),
                "default_offset_x_um": (
                    "Default Offset X (um)",
                    float,
                    self.ui.spinBox_default_off_x_um,
                    False,
                ),
                "default_offset_y_um": (
                    "Default Offset Y (um)",
                    float,
                    self.ui.spinBox_default_off_y_um,
                    False,
                ),
                "default_offset_z_um": (
                    "Default Offset Z (um)",
                    float,
                    self.ui.spinBox_default_off_z_um,
                    False,
                ),
                "default_range_x": (
                    "Default Range X (um)",
                    float,
                    self.ui.spinBox_default_range_x,
                    False,
                ),
                "default_range_y": (
                    "Default Range Y (um)",
                    float,
                    self.ui.spinBox_default_range_y,
                    False,
                ),
                "default_range_z": (
                    "Default Range Z (um)",
                    float,
                    self.ui.spinBox_default_range_z,
                    False,
                ),
                "laser_1_enable": ("Laser 0 En.", bool, self.ui.checkBox_laser0, True),
                "laser_2_enable": ("Laser 1 En.", bool, self.ui.checkBox_laser1, True),
                "laser_3_enable": ("Laser 2 En.", bool, self.ui.checkBox_laser2, True),
                "laser_4_enable": ("Laser 3 En.", bool, self.ui.checkBox_laser3, True),
                "ch_preview": ("Preview Channel", str, self.ui.comboBox_plot_channel, True),
                "waitForLaser": ("Delay Laser (s)", float, self.ui.spinBox_waitForLaser, True),
                "defaultFolder": ("Default Folder", str, self.ui.lineEdit_destinationfolder, False),
                "filename": ("Filename", str, self.ui.lineEdit_filename, True),
                "spad_channels": ("SPAD channels", str, self.ui.comboBox_spad_channels, False),
                "lifetime_channel": (
                    "DFD Lifetime Source",
                    str,
                    self.ui.comboBox_lifetime_channel,
                    False,
                ),
                "lifetime_estimator": (
                    "DFD Preview Lifetime Estimator",
                    str,
                    self.ui.comboBox_lifetime_estimator,
                    False,
                ),
                "detector_model": ("Detector", str, self.ui.comboBox_detector_model, False),
                "comment": ("Comment", str, self.ui.lineEdit_comment, True),
                "bitFile": ("Bit File", str, self.ui.lineEdit_fpgabitfile, False),
                "niAddr": ("Ni Addr", str, self.ui.lineEdit_ni_addr, False),
                "bitFile2": ("Bit File 2", str, self.ui.lineEdit_fpga2bitfile, False),
                "niAddr2": ("Ni Addr 2", str, self.ui.lineEdit_ni2addr, False),
                "spad_cmd_length": (
                    "SPAD Command Length",
                    str,
                    self.ui.lineEdit_spad_length,
                    False,
                ),
                "spad_cmd_data": ("SPAD Command Data", str, self.ui.lineEdit_spad_data, False),
                "spad_cmd_invert": (
                    "SPAD Command Invert",
                    bool,
                    self.ui.checkBox_spad_invert,
                    False,
                ),
                "DFDnbins": ("DFDnbins", float, self.ui.spinBox_DFD_nbins, False),
                "DFD_laser_debug": (
                    "DFD Laser Debug",
                    bool,
                    self.ui.checkBox_DFD_LaserDebug,
                    False,
                ),
                "dfd_reference_histogram_decimation_factor": (
                    "Flare reference histogram decimation",
                    int,
                    self.ui.spinBox_flare_reference_decimation,
                    False,
                ),
                "clk_base_multiplier": (
                    "Clock Base Multiplier",
                    int,
                    self.ui.spinBox_clk_base_multiplier,
                    False,
                ),
                "analog_input_a": ("Analog Input A", str, self.ui.comboBox_analogSelect_A, False),
                "analog_input_b": ("Analog Input B", str, self.ui.comboBox_analogSelect_B, False),
                "analog_a_differentiate": (
                    "Analog A Differentiate",
                    bool,
                    self.ui.checkBox_analog_in_differentiate_A,
                    False,
                ),
                "analog_b_differentiate": (
                    "Analog B Differentiate",
                    bool,
                    self.ui.checkBox_analog_in_differentiate_B,
                    False,
                ),
                "analog_integrate_ai0": (
                    "Analog Integrate AI0",
                    bool,
                    self.ui.checkBox_analog_in_integrate_AI0,
                    False,
                ),
                "analog_integrate_ai1": (
                    "Analog Integrate AI1",
                    bool,
                    self.ui.checkBox_analog_in_integrate_AI1,
                    False,
                ),
                "analog_integrate_ai2": (
                    "Analog Integrate AI2",
                    bool,
                    self.ui.checkBox_analog_in_integrate_AI2,
                    False,
                ),
                "analog_integrate_ai3": (
                    "Analog Integrate AI3",
                    bool,
                    self.ui.checkBox_analog_in_integrate_AI3,
                    False,
                ),
            }
        )
        for laser_idx in range(1, 13):
            configuration_helper["laser_sequence_%d" % laser_idx] = (
                "Laser Sequence %d" % laser_idx,
                str,
                getattr(self.ui, "comboLaserSeq_%d" % laser_idx),
                False,
            )
        configuration_helper.update(
            {
                "backendDataRecv": ("backendDataRecv", str, self.ui.comboBox_fifobackend, False),
                "bitFile_sign": ("bitFile_sign", str, self.ui.label_bitfile_signature, False),
                "bitFile2_sign": ("bitFile2_sign", str, self.ui.label_bitfile_signature_2, False),
                "plugins": ("Plugins", dict, None, False),
            }
        )
        return configuration_helper

    def configuration_helper_analog_output_init(self):
        """
        Return configuration helper entries for the dynamically built analog output widgets.
        """
        configuration_helper = {}
        for ch in range(0, 8):
            configuration_helper["analog_out_selector_%d" % ch] = (
                "Analog Out Selector %d" % ch,
                str,
                self.ui.comboBox_AnalogOut[ch],
                False,
            )
            configuration_helper["analog_out_value_%d" % ch] = (
                "Analog Out Value %d" % ch,
                float,
                self.ui.spinBox_AnalogOut[ch],
                False,
            )
            configuration_helper["analog_out_enabled_%d" % ch] = (
                "Analog Out Enabled %d" % ch,
                bool,
                self.ui.checkBox_AnalogOut[ch],
                False,
            )
        return configuration_helper

    def getGUI_data(self):
        """Read configured widgets while retaining detector-specific values."""
        configuration = {}
        selector = getattr(self.ui, "scan_selector", None)
        route = getattr(selector, "route", None)
        flare_scanner = route is not None and getattr(route, "scanner", None) == "flare"
        for name, (
            _caption,
            kind,
            widget,
            _visible,
        ) in self.configuration.configuration_helper.items():
            if name.startswith("flare_") and not flare_scanner and (
                not getattr(optional(self.services.flare, None), "selected", False)
            ):
                continue
            try:
                if name == "plugins":
                    configuration[name] = self.actions._get_plugins_configuration_section()
                elif name == "detector_model":
                    configuration[name] = self.actions._current_detector_model()
                elif name in ("offset_x", "offset_y", "offset_z"):
                    axis = {"offset_x": 0, "offset_y": 1, "offset_z": 2}[name]
                    configuration[name] = self.actions._offset_volts()[axis]
                elif kind in (int, float, str, bool):
                    configuration[name] = read_widget_value(widget, kind)
            except Exception:
                logger.debug("Could not read configuration field %s", name, exc_info=True)
        if selector is not None:
            configuration.update(selector.profile())
            if "flare_mode" in configuration:
                # The hidden legacy field is read for migration only. A
                # relinked profile must not migrate back to the old slave route.
                configuration["flare_mode"] = "master"
        return configuration

    def setGUI_data(self, configuration=None):
        """
        Set the GUI data from a dictionary (it can be also a partial configuration)
        """
        flare = optional(self.services.flare, None)
        if (
            flare is not None
            and flare.selected is True
            and (
                flare.run_job is not None and flare.run_job.isRunning() or flare._repeat.isActive()
            )
        ):
            raise RuntimeError("Stop the Flare acquisition before loading configuration")
        trigger = optional(self.services.software_trigger, None)
        if trigger is not None and trigger.active:
            raise RuntimeError("Stop the armed acquisition before changing its configuration.")
        model = configuration.get("detector_model") if configuration else None
        if configuration and configuration.get("pispad23_ip_addr") is not None and (not model):
            model = self.actions._current_detector_model()
        configuration, legacy_pispad23_timetagging = migrate_gui_configuration(
            configuration, detector_model=model
        )
        selector = getattr(self.ui, "scan_selector", None)
        if selector is not None:
            if (not selector.detector.isEnabled()
                    and {"detector_model", "scan_controller", "scan_linked", "flare_mode"} & configuration.keys()):
                raise RuntimeError("Stop the acquisition before changing scan or detector selection")
            selector.load_profile(configuration, model or self.actions._current_detector_model())
            if ("detector_model" not in configuration
                    and {"scan_controller", "scan_linked", "flare_mode"} & configuration.keys()):
                configuration["detector_model"] = self.actions._current_detector_model()
        for name, value in configuration.items():
            try:
                _caption, kind, widget, _visible = self.configuration.configuration_helper[name]
                if name == "plugins":
                    self.actions._apply_plugins_configuration_section(
                        value, self.configuration.loading_configuration_file
                    )
                elif name == "detector_model":
                    self.actions._set_detector_model_combo(value)
                elif name not in ("offset_x", "offset_y", "offset_z"):
                    write_widget_value(widget, kind, value)
            except Exception:
                logger.debug("Could not apply configuration field %s", name, exc_info=True)
        if legacy_pispad23_timetagging:
            self.actions._apply_pispad23_timetagging_configuration(legacy_pispad23_timetagging)
        self.services.plugin_signals.signal.emit("configurationLoaded")

    def _default_plugin_config_path(self, plugin_name):
        return str(writable_config_path("cfg/plugins_cfg/%s.cfg" % plugin_name))

    def _get_plugins_configuration_section(self):
        """
        Return the lightweight plugin section stored in the main .cfg file.
        """
        return {
            "autoload": list(self.configuration.plugin_autoload),
            "configs": dict(self.configuration.plugin_configuration_files),
        }

    def _normalize_plugin_names(self, plugin_names):
        normalized = []
        for item in plugin_names:
            plugin_name = None
            if isinstance(item, str):
                plugin_name = item
            elif isinstance(item, dict):
                if item.get("enabled", True) is False:
                    continue
                plugin_name = item.get("name") or item.get("plugin")
                config_file = item.get("config") or item.get("cfg")
                if plugin_name and config_file:
                    self.configuration.plugin_configuration_files[plugin_name] = config_file
            if plugin_name and plugin_name not in normalized:
                normalized.append(plugin_name)
        return normalized

    def _resolve_plugin_config_path(self, config_file, base_cfg_file="", for_write=False):
        path = Path(str(config_file))
        if path.is_absolute():
            return path
        if for_write:
            if path.parts and path.parts[0].lower() == "cfg":
                return writable_config_path(path)
            if base_cfg_file:
                return Path(base_cfg_file).resolve().parent / path
            return writable_config_path(path)
        return resolve_legacy_path(path, base_file=base_cfg_file or None)

    def _load_plugin_config_file(self, plugin_name, config_file, base_cfg_file=""):
        path = self.actions._resolve_plugin_config_path(config_file, base_cfg_file)
        try:
            with open(path, "r") as file:
                payload = json.loads(file.read().replace(", \n", ","))
        except FileNotFoundError:
            logger.debug("%s %s %s", "Plugin configuration file not found", plugin_name, str(path))
            return
        except Exception as error:
            logger.debug(
                "%s %s %s %s",
                "Unable to load plugin configuration",
                plugin_name,
                str(path),
                repr(error),
            )
            return
        if isinstance(payload, dict) and isinstance(payload.get(plugin_name), dict):
            payload = payload[plugin_name]
        if isinstance(payload, dict):
            self.configuration.plugin_configuration[plugin_name] = payload
            if plugin_name == "pispad23_timetagging":
                self.actions._apply_pispad23_timetagging_configuration(payload)
            logger.debug("%s %s %s", "Loaded plugin configuration", plugin_name, str(path))

    def _pispad23_timetagging_bindings(self):
        return {
            "pispad23ttm_enabled": (bool, self.ui.checkBox_pispad23ttmActivate),
            "pispad23_channels": (int, self.ui.spinBox_pispad23_channels),
            "pispad23_external_frame": (bool, self.ui.checkBox_pispad23_external_frame),
            "pispad23_intensity_dwell_us": (float, self.ui.doubleSpinBox_pispad23_intensity_dwell),
            "pispad23ttm_folder": (str, self.ui.lineEdit_pispad23ttm_folder),
            "pispad23ttm_format": (str, self.ui.comboBox_pispad23ttm_format),
            "pispad23_verbosity": (str, self.ui.comboBox_pispad23_verbosity),
            "pispad23ttm_address": (str, self.ui.lineEdit_pispad23ttm_address),
            "pispad23ttm_uimg_buffer": (int, self.ui.spinBox_pispad23ttm_uimg_buffer),
            "pispad23ttm_uimg_batch": (int, self.ui.spinBox_pispad23ttm_uimg_batch),
            "pispad23ttm_margin": (float, self.ui.doubleSpinBox_pispad23ttm_margin),
            "pispad23ttm_preview_margin": (float, self.ui.doubleSpinBox_pispad23ttm_preview_margin),
            "pispad23ttm_settle": (float, self.ui.doubleSpinBox_pispad23ttm_settle),
            "pispad23ttm_timeout": (float, self.ui.doubleSpinBox_pispad23ttm_timeout),
            "no_mcs_save_with_ttm": (bool, self.ui.checkBox_noMcsSaveWithTtm),
        }

    def _apply_pispad23_timetagging_configuration(self, configuration):
        bindings = self.actions._pispad23_timetagging_bindings()
        for name, value in configuration.items():
            if name not in bindings:
                continue
            kind, widget = bindings[name]
            if kind in (int, float):
                widget.setValue(value)
            elif kind is bool:
                widget.setChecked(value)
            elif hasattr(widget, "setCurrentText"):
                widget.setCurrentText(value)
            else:
                widget.setText(value)

    def _get_pispad23_timetagging_configuration(self):
        configuration = {}
        for name, (kind, widget) in self.actions._pispad23_timetagging_bindings().items():
            if kind in (int, float):
                configuration[name] = widget.value()
            elif kind is bool:
                configuration[name] = widget.isChecked()
            elif hasattr(widget, "currentText"):
                configuration[name] = widget.currentText()
            else:
                configuration[name] = widget.text()
        return configuration

    def _save_plugin_configuration_files(self, plugin_names=None):
        if plugin_names is None:
            plugin_names = list(self.configuration.plugin_configuration_files)
        elif isinstance(plugin_names, str):
            plugin_names = [plugin_names]
        if "pispad23_timetagging" in plugin_names:
            self.configuration.plugin_configuration["pispad23_timetagging"] = (
                self.actions._get_pispad23_timetagging_configuration()
            )
        for plugin_name in plugin_names:
            config_file = self.configuration.plugin_configuration_files.get(
                plugin_name, self.actions._default_plugin_config_path(plugin_name)
            )
            self.configuration.plugin_configuration_files[plugin_name] = config_file
            if plugin_name not in self.configuration.plugin_configuration:
                continue
            path = self.actions._resolve_plugin_config_path(config_file, for_write=True)
            try:
                path.parent.mkdir(parents=True, exist_ok=True)
                text = json.dumps(
                    self.configuration.plugin_configuration[plugin_name], cls=NumpyJSONEncoder
                )
                with open(path, "w") as file:
                    file.write(text.replace(",", ",\n"))
                logger.debug("%s %s %s", "Saved plugin configuration", plugin_name, str(path))
            except Exception as error:
                logger.debug(
                    "%s %s %s %s",
                    "Unable to save plugin configuration",
                    plugin_name,
                    str(path),
                    repr(error),
                )

    def _apply_plugins_configuration_section(self, plugins_section, base_cfg_file=""):
        if not isinstance(plugins_section, dict):
            return
        metadata_keys = {
            "autoload",
            "startup",
            "startup_plugins",
            "open_at_startup",
            "configs",
            "configuration_files",
            "configurations",
        }
        has_metadata = any((key in plugins_section for key in metadata_keys))
        if not has_metadata:
            self.configuration.plugin_configuration.update(plugins_section)
            for plugin_name in plugins_section:
                self.configuration.plugin_configuration_files.setdefault(
                    plugin_name, self.actions._default_plugin_config_path(plugin_name)
                )
            return
        for key in ("configs", "configuration_files", "configurations"):
            configs = plugins_section.get(key, {})
            if not isinstance(configs, dict):
                continue
            for plugin_name, config_file in configs.items():
                if isinstance(config_file, dict):
                    config_file = config_file.get("file") or config_file.get("path")
                if config_file:
                    self.configuration.plugin_configuration_files[plugin_name] = config_file
        for key in ("autoload", "startup", "startup_plugins", "open_at_startup"):
            if key in plugins_section:
                self.configuration.plugin_autoload = self.actions._normalize_plugin_names(
                    plugins_section.get(key, [])
                )
                break
        embedded_config = plugins_section.get("configuration", {})
        if isinstance(embedded_config, dict):
            self.configuration.plugin_configuration.update(embedded_config)
        for plugin_name, config_file in self.configuration.plugin_configuration_files.items():
            self.actions._load_plugin_config_file(plugin_name, config_file, base_cfg_file)

    def _load_startup_plugins(self):
        for plugin_name in self.configuration.plugin_autoload:
            try:
                self.services.plugin_manager.load_once(plugin_name)
            except Exception as error:
                logger.debug("%s %s %s", "Unable to autoload plugin", plugin_name, repr(error))

    def SavePluginConfiguration(self, plugin_names=None):
        if plugin_names is None:
            plugin_names = list(self.configuration.plugin_configuration_files)
        elif isinstance(plugin_names, str):
            plugin_names = [plugin_names]
        if len(plugin_names) == 0:
            QMessageBox.warning(self.parent, "Save Plugin Configuration", "No plugin selected.")
            return
        self.actions._save_plugin_configuration_files(plugin_names)
        self.ui.statusBar.showMessage("Plugin configuration saved.", 5000)

    def SaveConfigurationCmd(self):
        """
        save the configuration clicked event
        """
        save_options = self.actions._show_save_configuration_menu()
        if save_options is None:
            return
        if not save_options["save_gui"]:
            self.actions.SavePluginConfiguration()
            return
        self.actions.SaveConfiguration(
            preserve_default_fov=save_options["preserve_default_fov"],
            save_plugins=save_options["save_plugins"],
            plugin_names=list(self.configuration.plugin_configuration_files),
            make_permanent=save_options["make_permanent"],
        )

    def _show_save_configuration_menu(self):
        dialog = QDialog(self.parent)
        dialog.setWindowTitle("Save Configuration")
        layout = QVBoxLayout(dialog)
        save_gui = QCheckBox("Saving GUI configuration", dialog)
        save_gui.setChecked(True)
        layout.addWidget(save_gui)
        preserve_default_fov = QCheckBox("Preserving default FOV", dialog)
        preserve_default_fov.setChecked(True)
        layout.addWidget(preserve_default_fov)
        save_plugins = QCheckBox("Configuration of plugins", dialog)
        save_plugins.setChecked(True)
        layout.addWidget(save_plugins)
        make_permanent = QCheckBox("Make it permanent default configuration", dialog)
        make_permanent.setChecked(True)
        layout.addWidget(make_permanent)
        only_plugins_label = QLabel("ONLY plugins configuration will be saved", dialog)
        only_plugins_label.setWordWrap(True)
        layout.addWidget(only_plugins_label)
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel, dialog)
        button_box.accepted.connect(dialog.accept)
        button_box.rejected.connect(dialog.reject)
        layout.addWidget(button_box)

        def update_enabled_options():
            gui_enabled = save_gui.isChecked()
            preserve_default_fov.setEnabled(gui_enabled)
            save_plugins.setEnabled(gui_enabled)
            make_permanent.setEnabled(gui_enabled)
            only_plugins_label.setVisible(not gui_enabled)
            if not gui_enabled:
                save_plugins.setChecked(True)

        save_gui.toggled.connect(lambda _checked: update_enabled_options())
        update_enabled_options()
        if dialog.exec() != QDialog.Accepted:
            return None
        return {
            "save_gui": save_gui.isChecked(),
            "preserve_default_fov": preserve_default_fov.isChecked(),
            "save_plugins": save_plugins.isChecked(),
            "make_permanent": make_permanent.isChecked(),
        }

    def _preserved_default_fov_keys(self):
        return [
            "default_offset_x_um",
            "default_offset_y_um",
            "default_offset_z_um",
            "default_range_x",
            "default_range_y",
            "default_range_z",
        ]

    def _load_cfg_payload_if_exists(self, filecfg):
        if not filecfg or not os.path.exists(filecfg):
            return {}
        try:
            return LegacyConfigurationCodec.load(filecfg)
        except Exception as error:
            logger.debug(
                "%s %s %s", "Unable to read existing cfg for preservation", filecfg, repr(error)
            )
            return {}

    def _preserve_default_fov_settings(self, configuration, filecfg):
        previous_configuration = self.actions._load_cfg_payload_if_exists(filecfg)
        if not previous_configuration:
            return configuration
        for key in self.actions._preserved_default_fov_keys():
            if key in previous_configuration:
                configuration[key] = previous_configuration[key]
        return configuration

    def SaveConfiguration(
        self, preserve_default_fov=False, save_plugins=False, plugin_names=None, make_permanent=None
    ):
        """
        save the configuration to a .cfg file
        """
        filecfg = QFileDialog().getSaveFileName(
            caption="Save Configuration",
            filter="Config File (*.cfg)",
            dir=self.ui.lineEdit_configurationfile.text(),
        )[0]
        if filecfg != "":
            if save_plugins:
                self.actions._save_plugin_configuration_files(plugin_names)
            configuration = self.services.configuration_controller.merge_for_save(
                optional(self.configuration.loaded_configuration_payload, {}),
                self.actions.getGUI_data(),
            )
            for name in PISPAD23_TIMETAGGING_CONFIGURATION_KEYS:
                configuration.pop(name, None)
            if preserve_default_fov:
                configuration = self.actions._preserve_default_fov_settings(configuration, filecfg)
            text = LegacyConfigurationCodec.dumps(configuration, encoder=NumpyJSONEncoder)
            logger.debug(text)
            self.services.configuration_controller.save(
                filecfg, configuration, encoder=NumpyJSONEncoder
            )
            self.ui.statusBar.showMessage("%s saved." % filecfg, 5000)
            current_folder = QDir.fromNativeSeparators(os.getcwd()) + "/"
            logger.debug(filecfg)
            logger.debug(current_folder)
            filecfg_nicer = filecfg.replace(current_folder, "")
            self.ui.lineEdit_configurationfile.setText(filecfg_nicer)
            if make_permanent is True:
                self.actions.setNewDefaultCfg(filecfg_nicer)
            elif make_permanent is None:
                self.actions.ask_to_save_cfg_as_permanent(filecfg_nicer)

    def LoadConfigurationCmd(self):
        """
        load the configuration clicked event
        """
        self.actions.LoadConfiguration()

    def LoadConfiguration(self, filecfg=""):
        """
        load the configuration from a .cfg file
        """
        filecfg = filecfg.strip()
        logger.debug("%s %s %s", "Load_Configuration'", filecfg, "'")
        if filecfg == "":
            filecfg = QFileDialog.getOpenFileName(
                self.parent,
                caption="Load Configuration",
                filter="Config File (*.cfg)",
                dir=self.ui.lineEdit_configurationfile.text(),
            )[0]
            current_folder = QDir.fromNativeSeparators(os.getcwd()) + "/"
            logger.debug(filecfg)
            logger.debug(current_folder)
            file_cfg_nicer = filecfg.replace(current_folder, "")
            if file_cfg_nicer.strip() != "":
                self.actions.ask_to_save_cfg_as_permanent(file_cfg_nicer)
        if filecfg != "":
            logger.debug("%s %s", "filecfg", filecfg)
            mydict, _typed_configuration = self.services.configuration_controller.load(filecfg)
            if mydict:
                mydict = dict(mydict)
                mydict.pop("load_firmware_once", None)
                mydict.pop("keep_fpga_connected", None)
                self.configuration.loaded_configuration_payload = dict(mydict)
                logger.debug(mydict)
                l1 = self.configuration.lock_parameters_changed_call
                l2 = self.configuration.lock_range_changing
                self.configuration.lock_parameters_changed_call = True
                self.configuration.lock_range_changing = True
                self.configuration.loading_configuration_file = filecfg
                self.actions.setGUI_data(mydict)
                self.configuration.loading_configuration_file = ""
                self.actions._load_startup_plugins()
                self.configuration.lock_parameters_changed_call = l1
                self.configuration.lock_range_changing = l2
                self.actions.updatePixelValueChanged()
                self.ui.statusBar.showMessage(
                    "%s opened and GUI configuration updated." % filecfg, 5000
                )
                self.ui.label_loadedcfg.setText(filecfg)

    def ask_to_save_cfg_as_permanent(self, file_cfg_nicer):
        """
        Message box to ask if the configuration file should be saved as permanent
        """
        msgBox = QMessageBox()
        msgBox.setText("The file " + file_cfg_nicer + " was selected")
        msgBox.setInformativeText("Do you want to save as PERMANENT default configuration?")
        msgBox.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msgBox.setDefaultButton(QMessageBox.No)
        msgBox.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowTitleHint)
        ret = msgBox.exec_()
        if ret == QMessageBox.Yes:
            self.actions.setNewDefaultCfg(file_cfg_nicer)
            self.ui.lineEdit_configurationfile.setText(file_cfg_nicer)
        if ret == QMessageBox.No:
            logger.debug("No")

    def checkDefaultCfg(self, default_name=None):
        """
        Check if the default configuration file exists
        """
        if default_name is None:
            return str(ensure_user_configuration())
        if os.path.exists(default_name):
            with open(default_name, "r") as f:
                a = f.read().splitlines()
                logger.debug("%s %s", "current_system opened:", a[1])
                return a[1]
        else:
            file = self.actions.setNewDefaultCfg(
                str(resource_path("cfg/default.cfg")), default_name
            )
            logger.debug("'current_system' file not found")
            return file
        raise RuntimeError("Error in checkDefaultCfg")

    def setNewDefaultCfg(self, default_cfg, default_name=None):
        """
        Set a new default configuration file
        """
        if default_name is None:
            write_default_pointer(resolve_legacy_path(default_cfg))
            return default_cfg
        with open(default_name, "w") as f:
            f.write(
                "\n".join(["# the line below provides the default configuration file", default_cfg])
            )
            logger.debug(
                "A new '" + default_name + "' generated in which '" + default_cfg + "' is selected."
            )
        return default_cfg

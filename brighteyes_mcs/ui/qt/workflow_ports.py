"""Explicit widget, callback and policy dependencies for Qt workflows."""

from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class AcquisitionPolicy:
    FPGA_IDLE_TIMEOUT_SECONDS: float = 5.0
    PROGRAM_STATE_ACQUISITION: str = "acquisition"
    PROGRAM_STATE_ACQUISITION_DONE: str = "acquisition_done"
    PROGRAM_STATE_IDLE: str = "idle"
    PROGRAM_STATE_PREVIEW: str = "preview"


@dataclass(frozen=True)
class ConfigurationFormActions:
    LoadConfiguration: Callable[..., Any] | None = None
    SaveConfiguration: Callable[..., Any] | None = None
    SavePluginConfiguration: Callable[..., Any] | None = None
    _apply_pispad23_timetagging_configuration: Callable[..., Any] | None = None
    _apply_plugins_configuration_section: Callable[..., Any] | None = None
    _current_detector_model: Callable[..., Any] | None = None
    _default_plugin_config_path: Callable[..., Any] | None = None
    _get_pispad23_timetagging_configuration: Callable[..., Any] | None = None
    _get_plugins_configuration_section: Callable[..., Any] | None = None
    _load_cfg_payload_if_exists: Callable[..., Any] | None = None
    _load_plugin_config_file: Callable[..., Any] | None = None
    _load_startup_plugins: Callable[..., Any] | None = None
    _normalize_plugin_names: Callable[..., Any] | None = None
    _offset_volts: Callable[..., Any] | None = None
    _pispad23_timetagging_bindings: Callable[..., Any] | None = None
    _preserve_default_fov_settings: Callable[..., Any] | None = None
    _preserved_default_fov_keys: Callable[..., Any] | None = None
    _resolve_plugin_config_path: Callable[..., Any] | None = None
    _save_plugin_configuration_files: Callable[..., Any] | None = None
    _set_detector_model_combo: Callable[..., Any] | None = None
    _show_save_configuration_menu: Callable[..., Any] | None = None
    ask_to_save_cfg_as_permanent: Callable[..., Any] | None = None
    getGUI_data: Callable[..., Any] | None = None
    setGUI_data: Callable[..., Any] | None = None
    setNewDefaultCfg: Callable[..., Any] | None = None
    updatePixelValueChanged: Callable[..., Any] | None = None


@dataclass(frozen=True)
class ConfigurationFormView:
    pass


@dataclass(frozen=True)
class AcquisitionPresenterActions:
    _current_detector_model: Callable[..., Any] | None = None
    _make_status_timestamp: Callable[..., Any] | None = None
    _pispad23_metadata_snapshot: Callable[..., Any] | None = None
    _prepare_fpga_for_acquisition: Callable[..., Any] | None = None
    _publish_filename_to_console: Callable[..., Any] | None = None
    _set_program_state: Callable[..., Any] | None = None
    _show_fpga_initialization_error: Callable[..., Any] | None = None
    _syncAutoLifetimeCorrectionWithPlotSelection: Callable[..., Any] | None = None
    _sync_pispad23_ttm_detector: Callable[..., Any] | None = None
    _update_fpga_connection_button: Callable[..., Any] | None = None
    _update_offset_voltage_labels: Callable[..., Any] | None = None
    activateShowPreview: Callable[..., Any] | None = None
    analogOutChanged: Callable[..., Any] | None = None
    analog_before_stop: Callable[..., Any] | None = None
    circularMotionActivateChanged: Callable[..., Any] | None = None
    compensationDelayForSnakeChanged: Callable[..., Any] | None = None
    configure_analog: Callable[..., Any] | None = None
    configure_stream_enables: Callable[..., Any] | None = None
    connectFPGA: Callable[..., Any] | None = None
    defineFilename: Callable[..., Any] | None = None
    defineMetadataFilename: Callable[..., Any] | None = None
    defineRawOutputFiles: Callable[..., Any] | None = None
    disconnectFPGA: Callable[..., Any] | None = None
    finalizeImage: Callable[..., Any] | None = None
    getGUI_data: Callable[..., Any] | None = None
    initializeAcquisition: Callable[..., Any] | None = None
    plotSettingsChanged: Callable[..., Any] | None = None
    positionSettingsChanged_apply: Callable[..., Any] | None = None
    pushButton_uttm_start_clicked: Callable[..., Any] | None = None
    pushButton_uttm_stop_clicked: Callable[..., Any] | None = None
    repaint: Callable[..., Any] | None = None
    sendCmdRun: Callable[..., Any] | None = None
    setRegistersDict: Callable[..., Any] | None = None
    spadChannelsChanged: Callable[..., Any] | None = None
    stop: Callable[..., Any] | None = None
    stopAcquisition: Callable[..., Any] | None = None
    tagClockRegisters: Callable[..., Any] | None = None
    temporalSettingsChanged: Callable[..., Any] | None = None
    ttm_activate_change_state: Callable[..., Any] | None = None
    ttm_remote_is_up: Callable[..., Any] | None = None
    update: Callable[..., Any] | None = None
    updateMaxMinVoltages: Callable[..., Any] | None = None
    updatePreviewConfiguration: Callable[..., Any] | None = None
    update_fingerprint_mask: Callable[..., Any] | None = None


@dataclass(frozen=True)
class AcquisitionPresenterView:
    im_widget: Any = None
    rect_roi: Any = None
    timerPreviewImg: Any = None


@dataclass(frozen=True)
class PreviewPresenterActions:
    _current_detector_model: Callable[..., Any] | None = None
    _maybeAutoCorrectLifetimeAfterFirstFrameProgress: Callable[..., Any] | None = None
    _plot_pispad23_microimage: Callable[..., Any] | None = None
    _software_trigger_can_finalize: Callable[..., Any] | None = None
    checkAlerts: Callable[..., Any] | None = None
    drawMarkers: Callable[..., Any] | None = None
    draw_fingerprint: Callable[..., Any] | None = None
    estimateDfdDecayLifetimeNs: Callable[..., Any] | None = None
    finalizeAcquisition: Callable[..., Any] | None = None
    getCurrentPreviewImage: Callable[..., Any] | None = None
    getLifetimeColorRenderMode: Callable[..., Any] | None = None
    getLifetimeEstimator: Callable[..., Any] | None = None
    getLifetimeForceQualityFull: Callable[..., Any] | None = None
    getLifetimeHueDisplayRange: Callable[..., Any] | None = None
    getLifetimeScalingOptions: Callable[..., Any] | None = None
    getLifetimeSourceChannel: Callable[..., Any] | None = None
    getPreviewImage: Callable[..., Any] | None = None
    isLifetimeColorChannel: Callable[..., Any] | None = None
    microimage_analysis: Callable[..., Any] | None = None
    plotPreviewImage: Callable[..., Any] | None = None
    renderDfdTrace: Callable[..., Any] | None = None
    stop: Callable[..., Any] | None = None
    updateColorLifetimeShiftControls: Callable[..., Any] | None = None
    update_acquisition_eta: Callable[..., Any] | None = None


@dataclass(frozen=True)
class PreviewPresenterView:
    fcs_widget: Any = None
    im_widget: Any = None
    im_widget_plot_item: Any = None
    timerPreviewImg: Any = None
    timerPreviewImg_tick_mutex: Any = None
    trace_dfd_widget: Any = None
    trace_widget: Any = None


@dataclass(frozen=True)
class RemoteControlsActions:
    checkBox_uttm_watchdog_clicked: Callable[..., Any] | None = None
    pretty_html: Callable[..., Any] | None = None
    progress_bar_html: Callable[..., Any] | None = None
    pushButton_uttm_status_clicked: Callable[..., Any] | None = None
    sizeof_fmt: Callable[..., Any] | None = None
    uttm_watchdog_trigger: Callable[..., Any] | None = None


@dataclass(frozen=True)
class RemoteControlsView:
    pass

"""Capability-owned presentation state shared by GUI, workflows and plug-ins.

These objects contain no Qt imports. Legacy window attributes are mapped to
these fields at the Qt composition boundary; they do not hold duplicate state.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Missing(Enum):
    VALUE = "unset"


UNSET = Missing.VALUE


def optional(value, default):
    return default if value is UNSET else value


class CapabilityState:
    """Record explicit writes for compatibility with partially constructed views."""

    def __post_init__(self):
        self.__dict__["_explicit_fields"] = set()
        self.__dict__["_field_revisions"] = {}

    def __setattr__(self, name, value):
        explicit = self.__dict__.get("_explicit_fields")
        if explicit is not None:
            explicit.add(name)
            revisions = self.__dict__["_field_revisions"]
            revisions[name] = revisions.get(name, 0) + 1
        object.__setattr__(self, name, value)


@dataclass
class AcquisitionPresentationState(CapabilityState):
    scan_parameters: Any = None
    dfd_nbins: int = 81
    auto_lifetime_correction_completed: bool = False
    continuous_preview: bool = True
    keep_fpga_on_requested: Any = UNSET
    saving_suppressed: bool = False
    ni_start_waiting: Any = None
    pending_program_state_after_stop: Any = None
    waiting_for_pispad23: bool = False
    acquisition_run_id: int = 0
    active_file: bool = False
    clock_base_mhz: int = 40
    completed_acquisition_count: int = 0
    configuration_fpga_dict: dict = field(default_factory=dict)
    configuration_gui_dict_before_start: dict = field(default_factory=dict)
    current_image: Any = None
    current_image_pixels: Any = None
    current_image_pos: Any = None
    current_image_size: Any = None
    current_number_px_x: Any = None
    current_number_px_y: Any = None
    current_number_px_z: Any = None
    current_plot_size_x_um: Any = None
    current_plot_size_y_um: Any = None
    current_plot_size_z_um: Any = None
    dfd_cycle_mhz: Any = None
    dfd_enable: bool = False
    do_not_save: bool = False
    last_acquisition_completed_at: Any = None
    last_acquisition_started_at: Any = None
    last_completed_filename: Any = None
    last_preview_started_at: Any = None
    last_requested_filename: Any = None
    last_saved_filename: Any = None
    lockspatial_settings_changed: bool = False
    nrepetition_before_run_preview: Any = None
    preview_run_id: int = 0
    program_state: str = "idle"
    program_state_changed_at: Any = None
    program_state_reason: str = ""
    raw_stream_mode: bool = False
    raw_stream_output_files: dict = field(default_factory=dict)
    snake_walk_xy: bool = False
    snake_walk_z: bool = False
    channels: int = 25
    started_normal: bool = False
    started_preview: bool = False


@dataclass
class ConfigurationState(CapabilityState):
    loaded_configuration_payload: dict = field(default_factory=dict)
    loading_configuration_file: str = ""
    configuration_helper: dict = field(default_factory=dict)
    lock_parameters_changed_call: bool = False
    lock_range_changing: bool = False
    plugin_autoload: list = field(default_factory=list)
    plugin_configuration: dict = field(default_factory=dict)
    plugin_configuration_files: dict = field(default_factory=dict)


@dataclass
class PreviewState(CapabilityState):
    autoscale_image: Any = None
    fingerprint_mask: Any = None
    fingerprint_visualization: int = 0
    latest_dfd_tau_fit_ns: Any = None
    my_tick_counter: int = 0
    selected_channel: Any = None


@dataclass
class RemoteState(CapabilityState):
    http_server_thread: Any = None
    timer_uttm_watch_dog: Any = None
    timer_uttm_watch_dog_mutex: Any = None
    ttm_remote_manager: Any = None
    uttm_laser_widget: Any = None


@dataclass
class WorkflowServices(CapabilityState):
    configuration_controller: Any = None
    flare: Any = None
    manager: Any = None
    pispad23_timetagging: Any = None
    plugin_manager: Any = None
    plugin_signals: Any = None
    preview_controller: Any = None
    software_trigger: Any = None


@dataclass
class PresentationState:
    run: AcquisitionPresentationState = field(default_factory=AcquisitionPresentationState)
    configuration: ConfigurationState = field(default_factory=ConfigurationState)
    display: PreviewState = field(default_factory=PreviewState)
    remote: RemoteState = field(default_factory=RemoteState)
    services: WorkflowServices = field(default_factory=WorkflowServices)

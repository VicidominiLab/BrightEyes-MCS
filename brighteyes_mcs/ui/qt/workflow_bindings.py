"""Compose explicit workflow ports and preserve legacy window attributes.

Only this Qt boundary knows the composition root. Workflow implementations use
owned state, widget references and named callbacks and can run without a window.
The namespace bridge preserves existing unbound entry points used by plug-ins
and lightweight tests; real windows share state directly through StateField.
"""

from contextlib import contextmanager
from dataclasses import fields

from ..controllers.presentation_state import PresentationState, UNSET
from . import workflow_ports as ports


STATE_FIELDS = {
    "DFD_nbins": ("run", "dfd_nbins"),
    "_auto_lifetime_correction_completed": ("run", "auto_lifetime_correction_completed"),
    "_continuous_preview": ("run", "continuous_preview"),
    "_keep_fpga_on_requested": ("run", "keep_fpga_on_requested"),
    "_loaded_configuration_payload": ("configuration", "loaded_configuration_payload"),
    "_loading_configuration_file": ("configuration", "loading_configuration_file"),
    "_mcs_saving_suppressed": ("run", "saving_suppressed"),
    "_ni_start_waiting": ("run", "ni_start_waiting"),
    "_pending_program_state_after_stop": ("run", "pending_program_state_after_stop"),
    "_waiting_for_pispad23": ("run", "waiting_for_pispad23"),
    "acquisition_run_id": ("run", "acquisition_run_id"),
    "activeFile": ("run", "active_file"),
    "autoscale_image": ("display", "autoscale_image"),
    "clock_base": ("run", "clock_base_mhz"),
    "completed_acquisition_count": ("run", "completed_acquisition_count"),
    "configurationFPGA_dict": ("run", "configuration_fpga_dict"),
    "configurationGUI_dict_beforeStart": ("run", "configuration_gui_dict_before_start"),
    "configuration_controller": ("services", "configuration_controller"),
    "configuration_helper": ("configuration", "configuration_helper"),
    "currentImage": ("run", "current_image"),
    "currentImage_pixels": ("run", "current_image_pixels"),
    "currentImage_pos": ("run", "current_image_pos"),
    "currentImage_size": ("run", "current_image_size"),
    "current_number_px_x": ("run", "current_number_px_x"),
    "current_number_px_y": ("run", "current_number_px_y"),
    "current_number_px_z": ("run", "current_number_px_z"),
    "current_plot_size_x_um": ("run", "current_plot_size_x_um"),
    "current_plot_size_y_um": ("run", "current_plot_size_y_um"),
    "current_plot_size_z_um": ("run", "current_plot_size_z_um"),
    "dfd_cycle_mhz": ("run", "dfd_cycle_mhz"),
    "dfd_enable": ("run", "dfd_enable"),
    "do_not_save": ("run", "do_not_save"),
    "fingerprint_mask": ("display", "fingerprint_mask"),
    "fingerprint_visualization": ("display", "fingerprint_visualization"),
    "flare": ("services", "flare"),
    "http_server_thread": ("remote", "http_server_thread"),
    "last_acquisition_completed_at": ("run", "last_acquisition_completed_at"),
    "last_acquisition_started_at": ("run", "last_acquisition_started_at"),
    "last_completed_filename": ("run", "last_completed_filename"),
    "last_preview_started_at": ("run", "last_preview_started_at"),
    "last_requested_filename": ("run", "last_requested_filename"),
    "last_saved_filename": ("run", "last_saved_filename"),
    "latest_dfd_tau_fit_ns": ("display", "latest_dfd_tau_fit_ns"),
    "lock_parameters_changed_call": ("configuration", "lock_parameters_changed_call"),
    "lock_range_changing": ("configuration", "lock_range_changing"),
    "lockspatialSettingsChanged": ("run", "lockspatial_settings_changed"),
    "mcs_manager": ("services", "manager"),
    "my_tick_counter": ("display", "my_tick_counter"),
    "nrepetition_before_run_preview": ("run", "nrepetition_before_run_preview"),
    "pispad23_timetagging": ("services", "pispad23_timetagging"),
    "plugin_autoload": ("configuration", "plugin_autoload"),
    "plugin_configuration": ("configuration", "plugin_configuration"),
    "plugin_configuration_files": ("configuration", "plugin_configuration_files"),
    "plugin_manager": ("services", "plugin_manager"),
    "plugin_signals": ("services", "plugin_signals"),
    "preview_controller": ("services", "preview_controller"),
    "preview_run_id": ("run", "preview_run_id"),
    "program_state": ("run", "program_state"),
    "program_state_changed_at": ("run", "program_state_changed_at"),
    "program_state_reason": ("run", "program_state_reason"),
    "raw_stream_mode": ("run", "raw_stream_mode"),
    "raw_stream_output_files": ("run", "raw_stream_output_files"),
    "selected_channel": ("display", "selected_channel"),
    "snake_walk_Activate_XY": ("run", "snake_walk_xy"),
    "snake_walk_Activate_Z": ("run", "snake_walk_z"),
    "software_trigger": ("services", "software_trigger"),
    "spad_channels": ("run", "channels"),
    "started_normal": ("run", "started_normal"),
    "started_preview": ("run", "started_preview"),
    "timerUttmWatchDog": ("remote", "timer_uttm_watch_dog"),
    "timerUttmWatchDog_mutex": ("remote", "timer_uttm_watch_dog_mutex"),
    "ttm_remote_manager": ("remote", "ttm_remote_manager"),
    "uttm_laser_widget": ("remote", "uttm_laser_widget"),
}


def presentation_state(owner):
    state = vars(owner).get("_presentation_state")
    if not isinstance(state, PresentationState):
        state = PresentationState()
        vars(owner)["_presentation_state"] = state
    return state


class StateField:
    """Keep a legacy attribute as a view of one capability-owned state field."""

    def __init__(self, group, name):
        self.group = group
        self.name = name

    def __get__(self, owner, owner_type=None):
        if owner is None:
            return self
        model = getattr(presentation_state(owner), self.group)
        if self.name not in model._explicit_fields:
            raise AttributeError(self.name)
        value = getattr(model, self.name)
        if value is UNSET:
            raise AttributeError(self.name)
        return value

    def __set__(self, owner, value):
        setattr(getattr(presentation_state(owner), self.group), self.name, value)

    def __delete__(self, owner):
        model = getattr(presentation_state(owner), self.group)
        if self.name not in model._explicit_fields:
            raise AttributeError(self.name)
        object.__setattr__(model, self.name, UNSET)
        model._explicit_fields.remove(self.name)


def _read_namespace(owner, state):
    for old, (group, name) in STATE_FIELDS.items():
        if hasattr(owner, old):
            setattr(getattr(state, group), name, getattr(owner, old))
    state._namespace_revisions = {
        old: getattr(state, group)._field_revisions.get(name, 0)
        for old, (group, name) in STATE_FIELDS.items()
    }


def _write_namespace(owner, state):
    previous = getattr(state, "_namespace_revisions", {})
    for old, (group, name) in STATE_FIELDS.items():
        model = getattr(state, group)
        value = getattr(model, name)
        if (name in model._explicit_fields and value is not UNSET
                and model._field_revisions.get(name, 0) != previous.get(old, 0)):
            setattr(owner, old, value)


def _callbacks(owner, state, actions_type, bridge):
    def bind(name):
        callback = getattr(owner, name, None)
        if callback is None or not bridge:
            return callback

        def invoke(*args, **kwargs):
            _write_namespace(owner, state)
            try:
                return callback(*args, **kwargs)
            finally:
                _read_namespace(owner, state)

        return invoke

    return actions_type(**{item.name: bind(item.name) for item in fields(actions_type)})


@contextmanager
def _binding(owner, controller, actions_type, view_type, groups, *, policy=False, server=False):
    state = presentation_state(owner)
    bridge = not isinstance(getattr(type(owner), "started_normal", None), StateField)
    if bridge:
        _read_namespace(owner, state)
    kwargs = {group: getattr(state, group) for group in groups}
    kwargs.update(
        ui=getattr(owner, "ui", None),
        view=view_type(
            **{item.name: getattr(owner, item.name, None) for item in fields(view_type)}
        ),
        actions=_callbacks(owner, state, actions_type, bridge),
        parent=owner,
    )
    if policy:
        kwargs["policy"] = ports.AcquisitionPolicy(
            **{
                item.name: getattr(owner, item.name, item.default)
                for item in fields(ports.AcquisitionPolicy)
            }
        )
    if server:
        from .remote_controls import FastAPIServerThread

        kwargs["http_server_factory"] = lambda host, port: FastAPIServerThread(owner, host, port)
    try:
        yield controller(**kwargs)
    finally:
        if bridge:
            _write_namespace(owner, state)


def configuration_form(owner):
    from .configuration_form import ConfigurationForm

    return _binding(
        owner,
        ConfigurationForm,
        ports.ConfigurationFormActions,
        ports.ConfigurationFormView,
        ("configuration", "services"),
    )


def acquisition_presenter(owner):
    from .acquisition_presenter import AcquisitionPresenter

    return _binding(
        owner,
        AcquisitionPresenter,
        ports.AcquisitionPresenterActions,
        ports.AcquisitionPresenterView,
        ("remote", "run", "services"),
        policy=True,
    )


def preview_presenter(owner):
    from .preview_presenter import PreviewPresenter

    return _binding(
        owner,
        PreviewPresenter,
        ports.PreviewPresenterActions,
        ports.PreviewPresenterView,
        ("display", "run", "services"),
    )


def remote_controls(owner):
    from .remote_controls import RemoteControls

    return _binding(
        owner,
        RemoteControls,
        ports.RemoteControlsActions,
        ports.RemoteControlsView,
        ("remote",),
        server=True,
    )

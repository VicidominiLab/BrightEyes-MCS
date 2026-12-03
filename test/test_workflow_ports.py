"""Workflow capabilities run with injected ports and shared state, without a window."""

from types import SimpleNamespace
from unittest.mock import Mock
import subprocess
import sys

from brighteyes_mcs.ui.controllers.presentation_state import ConfigurationState, WorkflowServices
from brighteyes_mcs.ui.qt.configuration_form import ConfigurationForm
from brighteyes_mcs.ui.qt.workflow_bindings import (
    StateField,
    acquisition_presenter,
    presentation_state,
)
from brighteyes_mcs.ui.qt.workflow_ports import ConfigurationFormActions, ConfigurationFormView


def test_configuration_form_works_without_a_main_window():
    value = [4]
    control = SimpleNamespace(
        value=lambda: value[0], setValue=lambda number: value.__setitem__(0, number)
    )
    signal = Mock()
    configuration = ConfigurationState(configuration_helper={"nx": ("Pixels", int, control, True)})
    form = ConfigurationForm(
        ui=None,
        configuration=configuration,
        services=WorkflowServices(plugin_signals=SimpleNamespace(signal=signal)),
        view=ConfigurationFormView(),
        actions=ConfigurationFormActions(),
    )
    assert form.getGUI_data() == {"nx": 4}
    form.setGUI_data({"nx": 9, "future_key": "retain in saved payload"})
    assert form.getGUI_data() == {"nx": 9}
    signal.emit.assert_called_once_with("configurationLoaded")


def test_standalone_workflow_import_does_not_load_main_window():
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "import sys; import brighteyes_mcs.ui.qt.configuration_form; "
            "assert 'brighteyes_mcs.ui.qt.main_window' not in sys.modules; "
            "from brighteyes_mcs.ui.qt import MainWindow; assert MainWindow.__name__ == 'MainWindow'",
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_legacy_attributes_and_workflows_share_one_state():
    class LegacyView:
        started_normal = StateField("run", "started_normal")

    view = LegacyView()
    assert not hasattr(view, "started_normal")
    view.started_normal = True
    state = presentation_state(view).run
    assert state.started_normal
    state.started_normal = False
    assert not view.started_normal
    assert "started_normal" not in vars(view)
    del view.started_normal
    assert not hasattr(view, "started_normal")


def test_legacy_namespace_callback_observes_and_updates_the_current_state():
    source = SimpleNamespace(started_normal=False, started_preview=False)
    observed = []

    def configure():
        observed.append(source.started_normal)
        source.started_preview = True

    source.configure_analog = configure
    with acquisition_presenter(source) as workflow:
        workflow.run.started_normal = True
        workflow.actions.configure_analog()
        assert workflow.run.started_preview
    assert observed == [True]
    assert source.started_normal and source.started_preview


def test_namespace_bridge_keeps_direct_service_updates_to_unchanged_fields():
    source = SimpleNamespace(currentImage_size=[1, 1, 1], started_normal=False)
    with acquisition_presenter(source) as workflow:
        # Flare's Qt view adapter still updates its owning view directly.
        source.currentImage_size = [200, 200, 1]
        workflow.run.started_normal = True
    assert source.currentImage_size == [200, 200, 1]
    assert source.started_normal


def test_namespace_bridge_keeps_explicit_same_value_writes():
    source = SimpleNamespace(started_normal=False)
    with acquisition_presenter(source) as workflow:
        source.started_normal = True
        workflow.run.started_normal = False
    assert not source.started_normal

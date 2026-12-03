from unittest.mock import Mock
from types import SimpleNamespace

from brighteyes_mcs.acquisition.flare_scan import run_scan_only
from brighteyes_mcs.ui.qt.scan_selector import ScanSelector
from brighteyes_mcs.ui.qt.acquisition_presenter import AcquisitionPresenter
from brighteyes_mcs.acquisition.scan_routing import ScanRouting
from brighteyes_mcs.acquisition.managed_scan import ManagedScan
import pytest
from PySide6.QtWidgets import QApplication, QComboBox


def test_linked_selection_and_legacy_slave_profile():
    app = QApplication.instance() or QApplication([])
    detector = QComboBox()
    detector.addItems(["FPGA - SPAD", "TCP/IP - FPGA Flare", "Disable"])
    selector = ScanSelector(detector, lambda _: selector.sync())
    detector.currentTextChanged.connect(lambda _: selector.sync())
    detector.setCurrentIndex(1)
    assert selector.route.scanner == "flare"
    assert not selector.scanner.isEnabled()
    app.processEvents()
    selector.link.setChecked(False)
    selector.scanner.setCurrentIndex(selector.scanner.findData("external"))
    assert selector.route.external_flare
    assert selector.profile() == {"scan_linked": False, "scan_controller": "external"}
    selector.link.setChecked(True)
    assert selector.route.scanner == "flare"
    selector.load_profile({"flare_mode": "slave"}, detector.currentText())
    selector.sync()
    assert selector.route.scanner == "ni"
    assert selector.route.unavailable
    detector.setEnabled(False)
    assert not selector.link.isEnabled()
    assert not selector.scanner.isEnabled()


def test_scan_only_completes_without_data_transport():
    client = Mock()
    client.firmware = {"scan_only_supported": True, "clock_hz": 100_000_000}
    client.configure.side_effect = lambda value: dict(value, configuration_id="setup", active_stream_mask=0, streams={})
    started = dict(id="scan", run_id=7, streams={}, acquisition={"configuration_id": "setup"})
    client.command.return_value = started
    client.status.return_value = {"stream": dict(started, complete=True)}
    params = dict(pixels=2, lines=3, frames=1, repetitions=1, bins_per_pixel=1,
                  max_circular_point=1, max_circular_repetition=1, dwell=100)
    result = run_scan_only(client, params, lambda: False)
    assert result["complete"]
    assert result["scan_only"]
    client.command.assert_called_once_with("start")
    client.stream_settings.assert_not_called()
    assert client.configure.call_args.args[0]["dma1_stream_enable"] == 0
    assert client.configure.call_args.args[0]["dma2_stream_enable"] == 0


@pytest.mark.parametrize("readback", [True, False])
def test_ni_external_rejects_bad_slave_readback_before_start(readback):
    route = ScanRouting.resolve("FPGA - SPAD", False, "external")
    ui = SimpleNamespace(scan_selector=SimpleNamespace(route=route), statusBar=Mock())
    handle = SimpleNamespace(configuration={}, register_read=Mock(return_value={
        "slave_mode_enable": readback, "slave_mode_external_source_selector": 2,
    }))
    actions = Mock()
    presenter = AcquisitionPresenter(
        ui=ui, remote=None, run=None, services=SimpleNamespace(
            flare=None, manager=SimpleNamespace(fpga_handle=handle),
        ), view=None, actions=actions, policy=None,
    )
    presenter._validate_external_ni = Mock()
    presenter.sendCmdRun()
    writes = [call.args[0] for call in actions.setRegistersDict.call_args_list]
    assert ({"start_command": True} in writes) is readback
    assert actions.stop.called is (not readback)


@pytest.mark.parametrize("detector_first", [False, True])
def test_managed_scan_starts_once_when_armed_and_completes_after_both_roles(detector_first):
    start, stop, complete = Mock(), Mock(), Mock()
    run = ManagedScan(start, stop, complete)
    start.assert_not_called()
    run.detector_ready()
    run.detector_ready()
    start.assert_called_once()
    scanner_finished = start.call_args.args[0]
    steps = (run.detector_finished, lambda: scanner_finished(None))
    if not detector_first:
        steps = steps[::-1]
    steps[0]()
    complete.assert_not_called()
    steps[1]()
    complete.assert_called_once_with(True, None)


def test_managed_stop_waits_for_scanner_cleanup_and_cannot_restart():
    start, stop, complete = Mock(), Mock(), Mock()
    run = ManagedScan(start, stop, complete)
    run.detector_ready()
    assert run.cancel()
    stop.assert_called_once()
    complete.assert_not_called()
    start.call_args.args[0]("cancelled")
    complete.assert_called_once_with(False, None)
    run.detector_ready()
    start.assert_called_once()


def test_managed_scan_reports_a_detector_drain_timeout_once():
    start, stop, complete, schedule = Mock(), Mock(), Mock(), Mock()
    run = ManagedScan(start, stop, complete, wait_for_drain=schedule)
    run.detector_ready()
    start.call_args.args[0](None)
    assert not complete.called
    schedule.call_args.args[0]()
    run.detector_finished()
    complete.assert_called_once_with(False, "Flare finished but the detector did not finish draining.")

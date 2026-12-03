"""Flare task errors and owned native bindings across a real spawn boundary."""

import time
import uuid

import pytest

from brighteyes_mcs.acquisition.flare_service import FlareService
from brighteyes_mcs.acquisition.flare_worker import FlareTask
from brighteyes_mcs.acquisition.detectors.flare.controls import FlareLiveControls


VALUES = dict(projection="xy", preview_channel="Sum", nx=3, ny=2, nframe=1,
    range_x=0, range_y=0, offset_x_um=0, offset_y_um=0, nrep=1,
    timebin_per_pixel=3, time_resolution=1000, spad_channels="25",
    calib_x=1, calib_y=1, dfd_enable=False)


def simulated_service(commands, results, logs, controls):
    """Install a software device inside the child, leaving real IPC intact."""
    from unittest.mock import patch
    from test.test_flare import FakeClient
    from brighteyes_mcs.acquisition.flare_service import _serve
    from brighteyes_mcs.acquisition.flare import FlareAcquisition
    from brighteyes_mcs.acquisition.detectors.flare.config import FlareSettings, configuration_from_gui

    settings = FlareSettings(host="127.0.0.1", bind_host="127.0.0.1",
                             receiver_host="127.0.0.1", receiver_port=0)
    config = configuration_from_gui(VALUES, 100000000, settings, preview=True)
    device = FakeClient(settings, config)
    device.write_register = lambda name, value: {"name": name, "value": value}

    def acquire(settings, configuration, **kwargs):
        return FlareAcquisition(settings, configuration, client_factory=lambda _: device, **kwargs)

    with patch("brighteyes_mcs.hardware.flare.FlareClient", return_value=device), patch(
            "brighteyes_mcs.acquisition.flare.FlareAcquisition", side_effect=acquire):
        _serve(commands, results, logs, controls)


def test_device_service_acquisition_uses_native_bindings_and_final_snapshot(monkeypatch, tmp_path):
    import numpy as np
    from brighteyes_mcs.acquisition import flare_service
    from brighteyes_mcs.acquisition.detectors.flare.config import FlareSettings
    from brighteyes_mcs.acquisition.ipc_records import SessionControl
    from brighteyes_mcs.acquisition.preview_settings import PreviewSettings
    from brighteyes_mcs.acquisition.stream_snapshots import SnapshotStream

    monkeypatch.setenv("BRIGHTEYES_LOG_DIR", str(tmp_path))
    monkeypatch.setattr(flare_service, "_serve", simulated_service)
    controls = FlareLiveControls()
    controls.request({"laser_1_enable": 1, "axis_start_offset_volts": [0, 0, 0]}, geometry={"range_x": 4})
    cancel = SessionControl.allocate("mcs-test-flare-"+uuid.uuid4().hex, uuid.uuid4().hex)
    display = PreviewSettings.allocate(channels=None, lifetime_estimator="circular",
        trace_bin_seconds=0.001, trace_history_seconds=1.0, trace_reset_generation=0)
    snapshots = SnapshotStream((2, 3))
    service = FlareService(controls)
    try:
        settings = FlareSettings(host="127.0.0.1", bind_host="127.0.0.1",
                                 receiver_host="127.0.0.1", receiver_port=0)
        task = FlareTask("acquire", settings, controls, dict(values=VALUES,
            preview=True, dummy=True, filename=None, raw_only=False, initial_image=None,
            cancel=cancel, display=display, snapshots=snapshots,
            # Larger than one native block: startup arrays use fragment reassembly.
            transport_probe=np.arange(700000, dtype=np.uint64)+(1 << 60)))
        future = service.submit(task)
        deadline = time.monotonic()+20
        while not future.done():
            assert time.monotonic() < deadline
            service.poll()
            time.sleep(0.01)
        assert future.result()["complete"]
        snapshot = snapshots.get_nowait()
        assert snapshot["bins"] == snapshot["total_bins"]
        assert np.all(snapshot["image"] > 0)
        assert snapshot["geometry"] == {"range_x": 4}
        assert not controls.has_pending()
    finally:
        service.shutdown()
        snapshots.close()
        display.dispose()
        name = cancel.name
        cancel.close()
        SessionControl.unlink(name)
        controls.close()


def test_device_service_returns_failure_and_remains_available(tmp_path):
    controls = FlareLiveControls()
    service = FlareService(controls)
    try:
        for _ in range(2):
            future = service.submit(FlareTask("convert", arguments={
                "metadata": str(tmp_path / "missing.json"), "output": str(tmp_path / "output.h5")}))
            deadline = time.monotonic()+15
            while not future.done():
                assert time.monotonic() < deadline
                service.poll()
                time.sleep(0.01)
            with pytest.raises(RuntimeError):
                future.result()
            assert service.process.is_alive()
    finally:
        service.shutdown()
        controls.close()
    assert not service.process.is_alive()

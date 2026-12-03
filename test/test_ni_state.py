"""Spawned NI control ownership, device request/reply and failure handshakes."""

import multiprocessing as mp
import os
import time
from types import SimpleNamespace

import numpy as np
import pytest

from brighteyes_mcs.acquisition.ni_registers import NiRegisterService
from brighteyes_mcs.acquisition.ni_state import NiSessionState


class Register:
    def __init__(self, value):
        self.value = value

    def read(self):
        return np.asarray(self.value) if isinstance(self.value, list) else self.value

    def write(self, value):
        self.value = value


def register_owner(state, service):
    try:
        with pytest.raises(RuntimeError, match="coordinator"):
            state.request.configure(stop=True)
        session = SimpleNamespace(registers={"count": Register(2**42), "enabled": Register(False)})
        service.open_worker()
        state.status.publish(ready=True, connected=True)
        import queue
        while not state.request.stop_requested:
            if state.request.run_requested and not state.status.started:
                state.status.publish(started=True)
            try:
                service.serve_once(session, timeout=0.01)
            except queue.Empty:
                pass
        state.status.publish(stopped=True, connected=False)
    finally:
        service.close()
        state.close()


def test_spawned_ni_register_owner_and_control():
    state = NiSessionState(["stream_out_main"], digital_chunk=182)
    service = NiRegisterService()
    process = mp.get_context("spawn").Process(target=register_owner, args=(state, service))
    process.start()
    try:
        assert state.wait_status("ready", 10, process)
        assert state.status.writer_pid == process.pid != os.getpid()
        with pytest.raises(RuntimeError, match="worker"):
            state.status.publish(connected=False)
        assert service.request("read", ["count"]) == {"count": 2**42}
        service.request("write", ["enabled", True])
        assert service.request("read_all") == {"count": 2**42, "enabled": True}
        service.request("write", ["count", np.array([2**60 + 3, 2**60 + 5], dtype=np.uint64)])
        assert service.request("read", ["count"]) == {"count": [2**60 + 3, 2**60 + 5]}
        service.request("write", ["enabled", np.bool_(False)])
        assert service.request("read", ["enabled"]) == {"enabled": False}
        with pytest.raises(KeyError):
            service.request("read", ["missing"])
        # Ordinary register failures do not desynchronize a healthy connection.
        assert service.request("read", ["enabled"]) == {"enabled": False}
        state.request.configure(run=True)
        assert state.wait_status("started", 2, process)
        state.request.configure(stop=True)
        assert state.wait_status("stopped", 2, process)
        process.join(5)
        assert process.exitcode == 0
        with pytest.raises(ValueError, match="fresh"):
            state.request.configure(run=True)
    finally:
        if process.is_alive():
            process.terminate()
            process.join(5)
        service.close()
        state.close()


def test_ni_failed_or_missing_worker_handshake():
    state = NiSessionState()
    try:
        assert not state.wait_status("ready", 0.01)
        with pytest.raises(RuntimeError, match="exited"):
            state.wait_status("ready", 1, SimpleNamespace(is_alive=lambda: False))
        state.status.publish(error="bad firmware", ready=True)
        state.status.publish(error="later cleanup failure", stopped=True)
        with pytest.raises(RuntimeError, match="bad firmware"):
            state.wait_status("ready", 1)
    finally:
        state.close()


@pytest.mark.parametrize("changes", [dict(digital_chunk=0), dict(analog_chunk=-1),
                                    dict(digital_chunk=2**63), dict(fifos=["invalid"])])
def test_ni_request_rejects_invalid_update_atomically(changes):
    state = NiSessionState()
    try:
        before = state.request.snapshot()
        with pytest.raises(ValueError):
            state.request.configure(run=True, **changes)
        assert state.request.snapshot() == before
    finally:
        state.close()


def test_disconnected_ni_register_connection_requires_reconnect():
    service = NiRegisterService()
    try:
        start = time.monotonic()
        with pytest.raises(RuntimeError, match="not connected"):
            service.request("write", ["count", 1])
        assert time.monotonic() - start < 1
        with pytest.raises(RuntimeError, match="reconnect"):
            service.request("read_all")
    finally:
        service.close()


def simulated_device_owner(configuration, journal):
    """Run the production NI worker against an in-memory device in a spawned process."""
    from brighteyes_mcs.acquisition.workers import fpga

    class Session:
        def __init__(self, bitfile, *args, **kwargs):
            self.name = bitfile
            self.fifos = {}
            self.registers = {name: Register(value) for name, value in dict(
                start_command=False, stop_command=False, debug_scan_fsm_status=0, count=2**42,
                axis_start_offset_volts=[0., 0., 0.]).items()}
            self.fpga_vi_state = fpga.nifpga.FpgaViState.Running

        def reset(self):
            pass

        def abort(self):
            pass

        def run(self):
            pass

        def close(self):
            with open(journal, "a", encoding="utf-8") as output:
                output.write(self.name + "\n")

    fpga.nifpga.Session = Session
    fpga.NiFpgaControlProcess(configuration, use_rust_fifo=False).run()


@pytest.mark.parametrize("invalid_register", [False, True])
def test_production_ni_worker_handshake_and_cleanup(tmp_path, invalid_register):
    from brighteyes_mcs.acquisition.configuration_stream import ConfigurationStream
    from brighteyes_mcs.acquisition.fifo_session import FifoSession
    state = NiSessionState()
    service = NiRegisterService()
    settings = ConfigurationStream()
    source = FifoSession()
    journal = str(tmp_path / "closed-sessions.txt")
    settings.publish({"missing" if invalid_register else "count": np.uint64(2**44),
                      "axis_start_offset_volts": np.array([-0.5, 0.25, 0.0])})
    configuration = dict(ni_state=state, register_service=service, register_configuration=settings,
        fifo_session=source, timeout_fifos=100, bitfile="primary", ni_address="simulated",
        bitfile2="secondary", ni_address2="simulated2", requested_fifo_depth=100,
        detector_model="PISPAD23")
    process = mp.get_context("spawn").Process(target=simulated_device_owner,
                                             args=(configuration, journal))
    process.start()
    try:
        if invalid_register:
            with pytest.raises(RuntimeError, match="initialize FPGA register missing"):
                state.wait_status("ready", 10, process)
        else:
            assert state.wait_status("ready", 10, process)
            assert service.request("read", ["count"]) == {"count": 2**44}
            assert service.request("read", ["axis_start_offset_volts"]) == {
                "axis_start_offset_volts": [-0.5, 0.25, 0.0]}
            state.request.configure(run=True)
            assert state.wait_status("started", 3, process)
            state.request.configure(stop=True)
        process.join(5)
        assert process.exitcode == 0
        assert state.status.stopped
        from pathlib import Path
        assert Path(journal).read_text().splitlines() == ["primary", "secondary"]
    finally:
        if process.is_alive():
            process.terminate()
            process.join(5)
        for resource in (source, settings, service, state):
            resource.close()

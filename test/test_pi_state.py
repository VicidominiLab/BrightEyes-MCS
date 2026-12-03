"""Portable, process-owned PI lifecycle/progress contracts."""

import multiprocessing as mp
import time

import pytest

from brighteyes_mcs.acquisition.detectors.pispad23.state import PiWorkerState


def pi_owner(state):
    try:
        with pytest.raises(RuntimeError, match="coordinator"):
            state.control.pulse()
        with pytest.raises(RuntimeError, match="coordinator"):
            state.control.stop()
        state.progress.publish(dict(state="running", events=2**42, frame=4, armed=True), connected=True)
        deadline = time.monotonic() + 10
        while not state.control.stop_requested:
            assert time.monotonic() < deadline
            time.sleep(0.001)
        assert state.control.heartbeat == 2**40 + 1
        state.progress.publish(dict(state="interrupted", armed=False, finished=True), worker_done=True)
    finally:
        state.close()


def test_pi_spawned_ownership_exact_counters_and_lifecycle():
    state = PiWorkerState()
    state.control.heartbeat = 2**40
    process = mp.get_context("spawn").Process(target=pi_owner, args=(state,))
    process.start()
    try:
        deadline = time.monotonic() + 10
        while not state.progress.connected:
            assert process.is_alive() and time.monotonic() < deadline
            time.sleep(0.01)
        with pytest.raises(RuntimeError, match="worker"):
            state.progress.publish(dict(state="failed"))
        assert state.progress.statistics()["events"] == 2**42
        assert state.progress.statistics()["frame"] == 4
        state.control.pulse()
        state.control.stop()
        process.join(5)
        assert process.exitcode == 0
        assert state.progress.worker_done
        assert state.progress.statistics()["state"] == "interrupted"
    finally:
        if process.is_alive():
            process.terminate()
            process.join(5)
        state.close()


@pytest.mark.parametrize("invalid", [dict(events=-1), dict(bytes=2**63), dict(armed="yes"),
                                     dict(frame=-2)])
def test_pi_invalid_progress_is_atomic(invalid):
    state = PiWorkerState()
    try:
        before = state.progress.snapshot()
        with pytest.raises((ValueError, TypeError)):
            state.progress.publish(dict(state="running", **invalid))
        assert state.progress.snapshot() == before
    finally:
        state.close()


def test_pi_retains_first_error_and_completed_frame_statistics():
    state = PiWorkerState()
    try:
        assert "frame" not in state.progress.statistics()
        state.progress.publish(dict(frame=2, total_dwells=120, error="first failure"))
        state.progress.publish(dict(error="cleanup failure", finished=True), worker_done=True)
        status = state.progress.statistics()
        assert status["error"] == "first failure"
        assert (status["frame"], status["total_dwells"]) == (2, 120)
    finally:
        state.close()

from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
import uuid

import pytest

from brighteyes_mcs.acquisition.ipc_records import SessionControl, WorkerProgress


def publish_progress(name, epoch):
    record = WorkerProgress.attach(name)
    try:
        record.publish(epoch, phase="complete", decoded_records=2**40+123)
    finally:
        record.close()


def test_single_writer_spawn_and_exact_progress():
    name, epoch = "mcs-progress-"+uuid.uuid4().hex, uuid.uuid4().hex
    record = WorkerProgress.allocate(name, epoch)
    try:
        with ProcessPoolExecutor(1, mp_context=mp.get_context("spawn")) as pool:
            pool.submit(publish_progress, name, epoch).result(timeout=15)
        state = record.snapshot()
        assert state["decoded_records"] == 2**40+123
        assert state["phase"] == "complete" and state["revision"] == 1
        with pytest.raises(RuntimeError, match="assigned worker"):
            record.publish(epoch, phase="running")
        assert record.snapshot() == state
    finally:
        record.close()
        WorkerProgress.unlink(name)


def test_invalid_progress_rolls_back_complete_transaction():
    name = "mcs-progress-"+uuid.uuid4().hex
    record = WorkerProgress.allocate(name, "epoch")
    try:
        record.publish("epoch", phase="running", decoded_records=100)
        previous = record.snapshot()
        for epoch, value in (("old-epoch", 200), ("epoch", 99), ("epoch", 2**63)):
            with pytest.raises(ValueError):
                record.publish(epoch, phase="complete", decoded_records=value)
            assert record.snapshot() == previous
        with pytest.raises(ValueError):
            record.publish("epoch", phase="failed", decoded_records=200, error="x"*5000)
        assert record.snapshot() == previous
    finally:
        record.close()
        WorkerProgress.unlink(name)


def test_cancel_requires_pause_and_new_epoch_for_restart():
    name = "mcs-control-"+uuid.uuid4().hex
    record = SessionControl.allocate(name, "epoch")
    try:
        record.request("epoch", capture_enabled=True)
        with pytest.raises(ValueError, match="paused"):
            record.request("epoch", capture_enabled=True, cancel_requested=True)
        record.request("epoch", capture_enabled=False, cancel_requested=True)
        with pytest.raises(ValueError, match="sticky"):
            record.request("epoch", capture_enabled=True)
        assert record.snapshot()["cancel_requested"]
    finally:
        record.close()
        SessionControl.unlink(name)


def test_linux_priority_policy_does_not_import_windows_dependencies(monkeypatch):
    import sys
    from types import SimpleNamespace
    from brighteyes_mcs.acquisition import worker_runtime
    monkeypatch.setattr(worker_runtime, "os", SimpleNamespace(name="posix"))
    monkeypatch.setitem(sys.modules, "psutil", None)
    assert worker_runtime.tune_worker_priority() is False

"""Typed PI library-worker control and status; no multiprocessing state objects."""

import os
import uuid
import weakref
from typing import Annotated

from sharedbox import Capacity, SharedBox


class PiControl(SharedBox):
    owner_pid: int
    heartbeat: int
    stop_requested: bool

    def pulse(self):
        with self.locked() as record:
            if record.owner_pid != os.getpid():
                raise RuntimeError("Only the PI coordinator may renew the GUI lease")
            record.heartbeat += 1

    def stop(self):
        with self.locked() as record:
            if record.owner_pid != os.getpid():
                raise RuntimeError("Only the PI coordinator may request stop")
            record.stop_requested = True


COUNTERS = ("runs_started", "runs_completed", "events", "bytes", "device_overflows",
            "trailing_bytes", "microimages", "queue_full_waits", "queue_batches",
            "sequence", "available", "local_pending", "pending_dwells", "capacity",
            "frame_dwells", "last_frame_dwells", "recent_dwells", "total_dwells", "pid",
            "preview_pending", "preview_epoch", "microimages_delivered", "microimages_discarded",
            "microimage_capacity")
FLAGS = ("armed", "finished", "preview_overflow", "abort_attempted", "abort_sent", "preview_enabled")
TEXT = ("state", "error", "abort_error", "abort_reason", "mode", "worker_kind")
FIELDS = {"events": "event_count", "pid": "native_pid"}


class PiProgress(SharedBox):
    writer_pid: int
    revision: int
    connected: bool
    worker_done: bool
    state: Annotated[str, Capacity(64)]
    error: Annotated[str, Capacity(4096)]
    abort_error: Annotated[str, Capacity(4096)]
    abort_reason: Annotated[str, Capacity(4096)]
    mode: Annotated[str, Capacity(64)]
    worker_kind: Annotated[str, Capacity(64)]
    armed: bool
    finished: bool
    preview_overflow: bool
    abort_attempted: bool
    abort_sent: bool
    preview_enabled: bool
    runs_started: int
    runs_completed: int
    event_count: int
    bytes: int
    device_overflows: int
    trailing_bytes: int
    microimages: int
    queue_full_waits: int
    queue_batches: int
    sequence: int
    available: int
    local_pending: int
    pending_dwells: int
    capacity: int
    frame: int
    frame_dwells: int
    last_frame_dwells: int
    recent_dwells: int
    total_dwells: int
    native_pid: int
    preview_pending: int
    preview_epoch: int
    microimages_delivered: int
    microimages_discarded: int
    microimage_capacity: int

    def publish(self, observations, *, connected=None, worker_done=None):
        updates = {key: observations[key] for key in (*COUNTERS, *FLAGS, *TEXT, "frame")
                   if key in observations}
        if updates.get("frame", 0) is None:
            updates["frame"] = -1
        for key in COUNTERS:
            if key in updates and (type(updates[key]) is not int or not 0 <= updates[key] < 2**63):
                raise ValueError(f"PI {key} must be a nonnegative signed 64-bit integer")
        for key in FLAGS:
            if key in updates and type(updates[key]) is not bool:
                raise TypeError(f"PI {key} must be a boolean")
        if "frame" in updates and (type(updates["frame"]) is not int or not -1 <= updates["frame"] < 2**63):
            raise ValueError("PI frame must be -1 or a nonnegative signed 64-bit integer")
        for key in TEXT:
            if key in updates:
                updates[key] = str(updates[key])[:4096 if key in ("error", "abort_error", "abort_reason") else 64]
        with self.locked() as record:
            if record.writer_pid not in (0, os.getpid()):
                raise RuntimeError("Only the PI worker may publish progress")
            for key, value in updates.items():
                if key == "error" and record.error:
                    continue
                setattr(record, FIELDS.get(key, key), value)
            if connected is not None:
                record.connected = connected
            if worker_done is not None:
                record.worker_done = worker_done
            record.writer_pid = os.getpid()
            record.revision += 1

    def statistics(self):
        status = self.snapshot()
        for name, field in FIELDS.items():
            status[name] = status.pop(field)
        for key in ("writer_pid", "revision", "connected", "worker_done"):
            status.pop(key)
        if status["frame"] == -1:
            status.pop("frame")
        return status


def _release(control, progress, owner):
    for record in (control, progress):
        name = record.name
        record.close()
        if owner == os.getpid():
            type(record).unlink(name)


class PiWorkerState:
    def __init__(self):
        self.owner = os.getpid()
        self.control = PiControl.create("mcs-pi-control-"+uuid.uuid4().hex, self.owner, 0, False)
        try:
            self.progress = PiProgress.create("mcs-pi-progress-"+uuid.uuid4().hex,
                writer_pid=0, revision=0, connected=False, worker_done=False,
                **{FIELDS.get(key, key): 0 for key in COUNTERS}, **{key: False for key in FLAGS},
                state="waiting", error="", abort_error="", abort_reason="", mode="", worker_kind="", frame=-1)
        except BaseException:
            name = self.control.name
            self.control.close()
            PiControl.unlink(name)
            raise
        self._finalize()

    def _finalize(self):
        self._finalizer = weakref.finalize(self, _release, self.control, self.progress, self.owner)

    def __getstate__(self):
        return dict(owner=self.owner, control=self.control, progress=self.progress)

    def __setstate__(self, values):
        self.__dict__.update(values)
        self._finalize()

    def close(self):
        self._finalizer()

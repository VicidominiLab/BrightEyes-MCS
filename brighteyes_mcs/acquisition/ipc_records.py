"""Typed, single-writer state contracts; no Manager/container compatibility API."""

import os
import time
from typing import Annotated

from sharedbox import Capacity, SharedBox


SCHEMA_VERSION = 1
PHASES = frozenset(("starting", "ready", "running", "draining", "complete", "cancelled", "failed"))


class WorkerProgress(SharedBox):
    """One record per worker and epoch; counts use signed 64-bit native fields.

    The coordinator creates/owns the named record. The worker claims publication
    on its first publish. Other processes read native snapshots. Fresh epochs
    require fresh records, including after a writer crashes.
    """

    schema_version: int
    epoch: Annotated[str, Capacity(64)]
    writer_pid: int
    revision: int
    phase: Annotated[str, Capacity(24)]
    received_records: int
    decoded_records: int
    persisted_records: int
    heartbeat_ns: int
    error: Annotated[str, Capacity(4096)]

    @classmethod
    def allocate(cls, name, epoch):
        return cls.create(name, SCHEMA_VERSION, epoch, 0, 0, "starting", 0, 0, 0, 0, "")

    def publish(self, epoch, *, phase, received_records=None, decoded_records=None,
                persisted_records=None, error=""):
        if phase not in PHASES:
            raise ValueError(f"Unknown acquisition worker phase: {phase}")
        updates = dict(received_records=received_records, decoded_records=decoded_records,
                       persisted_records=persisted_records)
        for key, value in updates.items():
            if value is not None and (type(value) is not int or not 0 <= value < 2**63):
                raise ValueError(f"{key} must be a nonnegative signed 64-bit integer")
        with self.locked() as record:
            if record.schema_version != SCHEMA_VERSION or record.epoch != epoch:
                raise ValueError("Progress schema or acquisition epoch mismatch")
            if record.writer_pid not in (0, os.getpid()):
                raise RuntimeError("Only the assigned worker may publish this progress record")
            for key, value in updates.items():
                if value is not None:
                    if value < getattr(record, key):
                        raise ValueError("Progress cannot decrease within one acquisition epoch")
                    setattr(record, key, value)
            record.writer_pid = os.getpid()
            record.revision += 1
            record.phase = phase
            record.error = error
            record.heartbeat_ns = time.monotonic_ns()


class SessionControl(SharedBox):
    """Coordinator-owned requests; workers acknowledge in their progress records."""

    schema_version: int
    epoch: Annotated[str, Capacity(64)]
    owner_pid: int
    revision: int
    capture_enabled: bool
    cancel_requested: bool

    @classmethod
    def allocate(cls, name, epoch):
        return cls.create(name, SCHEMA_VERSION, epoch, os.getpid(), 0, False, False)

    def request(self, epoch, *, capture_enabled, cancel_requested=False):
        if type(capture_enabled) is not bool or type(cancel_requested) is not bool:
            raise TypeError("Control flags must be booleans")
        with self.locked() as record:
            if record.owner_pid != os.getpid():
                raise RuntimeError("Only the coordinator may change session control")
            if record.epoch != epoch or record.schema_version != SCHEMA_VERSION:
                raise ValueError("Control schema or acquisition epoch mismatch")
            if record.cancel_requested and not cancel_requested:
                raise ValueError("Cancellation is sticky; restart requires a fresh epoch")
            if cancel_requested and capture_enabled:
                raise ValueError("Capture must be paused before cancellation")
            record.revision += 1
            record.capture_enabled = capture_enabled
            record.cancel_requested = cancel_requested

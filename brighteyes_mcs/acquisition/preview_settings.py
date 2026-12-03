"""GUI-owned typed preview settings, read atomically by the processing worker."""

import os
from typing import Annotated
import uuid

import numpy as np
from sharedbox import Capacity, DType, MaxShape, SharedBox


class PreviewSettings(SharedBox):
    owner_pid: int
    revision: int
    select_all: bool
    selected: Annotated[np.ndarray, MaxShape((64,)), DType("uint16")]
    lifetime_estimator: Annotated[str, Capacity(32)]
    trace_bin_seconds: float
    trace_history_seconds: float
    trace_reset_generation: int

    @classmethod
    def allocate(cls, **settings):
        record = cls.create("mcs-preview-config-"+uuid.uuid4().hex, os.getpid(), 0, True,
                            np.empty(0, dtype=np.uint16), "circular", 0.001, 1.0, 0)
        try:
            record.publish(**settings)
        except Exception:
            record.dispose()
            raise
        return record

    def publish(self, *, channels, lifetime_estimator, trace_bin_seconds,
                trace_history_seconds, trace_reset_generation):
        if channels is not None and any(type(i) is not int or not 0 <= i < 64 for i in channels):
            raise ValueError("Preview channels must be integer indices in 0..63")
        if not 0 < trace_bin_seconds <= trace_history_seconds:
            raise ValueError("Invalid preview trace interval/history")
        with self.locked() as record:
            if record.owner_pid != os.getpid():
                raise RuntimeError("Only the GUI may publish preview settings")
            record.select_all = channels is None
            record.selected = np.asarray(channels if channels is not None else (), dtype=np.uint16)
            record.lifetime_estimator = lifetime_estimator
            record.trace_bin_seconds = float(trace_bin_seconds)
            record.trace_history_seconds = float(trace_history_seconds)
            record.trace_reset_generation = int(trace_reset_generation)
            record.revision += 1

    def reset_trace(self, generation):
        with self.locked() as record:
            if record.owner_pid != os.getpid():
                raise RuntimeError("Only the GUI may reset the trace")
            record.trace_reset_generation = generation
            record.revision += 1

    def read(self):
        values = self.snapshot()
        return dict(channels=None if values["select_all"] else tuple(map(int, values["selected"])),
                    **{key: values[key] for key in ("lifetime_estimator", "trace_bin_seconds",
                       "trace_history_seconds", "trace_reset_generation")})

    def dispose(self):
        if self.closed:
            return
        name, owner = self.name, self.owner_pid
        self.close()
        if owner == os.getpid():
            type(self).unlink(name)

"""GUI-owned scientific processing requests, shared by NI and PI workers."""

import os
import uuid
import weakref
from typing import Annotated

import numpy as np
from sharedbox import Capacity, SharedBox, Shape, DType

_UNSET = object()


class ProcessingRequest(SharedBox):
    owner_pid: int
    revision: int
    channel_text: Annotated[str, Capacity(64)]
    lifetime_channel: int
    estimator: Annotated[str, Capacity(32)]
    projection: Annotated[str, Capacity(2)]
    show_preview: bool
    autocorrelation: bool
    trace: bool
    accumulate: bool
    peak_index: int
    snake_delay: int
    trace_reset: int
    fcs_reset: int
    fingerprint_mask: Annotated[np.ndarray, Shape((64,)), DType("uint8")]

    def configure(self, *, channel=None, lifetime_channel=_UNSET, lifetime_estimator=None,
                  projection=None, show_preview=None, autocorrelation=None, trace=None,
                  accumulate=None, peak_index=None, snake_delay=None):
        updates = {}
        if channel is not None:
            if type(channel) not in (str, int) or not str(channel):
                raise ValueError("A processing channel must be an index or a named view")
            if type(channel) is int and not 0 <= channel < 64:
                raise ValueError("Processing channel index must be in 0..63")
            updates["channel_text"] = str(channel)
        if lifetime_channel is not _UNSET:
            if lifetime_channel is not None and (type(lifetime_channel) is not int or not -1 <= lifetime_channel < 64):
                raise ValueError("Lifetime channel must be None or an index in 0..63")
            updates["lifetime_channel"] = -1 if lifetime_channel is None else lifetime_channel
        if lifetime_estimator is not None:
            updates["estimator"] = lifetime_estimator
        if projection is not None:
            if projection not in ("xy", "yx", "xz", "zx", "zy", "yz"):
                raise ValueError("Unknown preview projection")
            updates["projection"] = projection
        for name, value in (("show_preview", show_preview), ("autocorrelation", autocorrelation),
                            ("trace", trace), ("accumulate", accumulate)):
            if value is not None:
                if type(value) is not bool:
                    raise TypeError(f"Processing {name} must be boolean")
                updates[name] = value
        for name, value in (("peak_index", peak_index), ("snake_delay", snake_delay)):
            if value is not None:
                if type(value) is not int or not -(2**63) <= value < 2**63:
                    raise ValueError(f"Processing {name} must be a signed 64-bit integer")
                updates[name] = value
        with self.locked() as record:
            if record.owner_pid != os.getpid():
                raise RuntimeError("Only the GUI coordinator may change processing requests")
            for name, value in updates.items():
                setattr(record, name, value)
            record.revision += 1

    def configure_mask(self, mask):
        values = np.asarray(mask, dtype=np.uint8).ravel()
        if not 1 <= len(values) <= 64:
            raise ValueError("Fingerprint mask must contain 1..64 channels")
        with self.locked() as record:
            if record.owner_pid != os.getpid():
                raise RuntimeError("Only the coordinator may change the mask")
            record.fingerprint_mask[:] = 1
            record.fingerprint_mask[:len(values)] = values
            record.revision += 1

    def selection(self):
        values = self.snapshot()
        channel = values["channel_text"]
        return (int(channel) if channel.isnumeric() else channel,
                None if values["lifetime_channel"] == -1 else values["lifetime_channel"],
                values["estimator"])

    def reset(self, *, trace=False, fcs=False):
        if type(trace) is not bool or type(fcs) is not bool:
            raise TypeError("Reset requests must be booleans")
        with self.locked() as record:
            if record.owner_pid != os.getpid():
                raise RuntimeError("Only the GUI coordinator may request processing resets")
            record.trace_reset += int(trace)
            record.fcs_reset += int(fcs)
            record.revision += 1


def _release(record, owner):
    name = record.name
    record.close()
    if owner == os.getpid():
        ProcessingRequest.unlink(name)


class ProcessingState:
    def __init__(self):
        self.owner = os.getpid()
        self.requested = ProcessingRequest.create("mcs-processing-"+uuid.uuid4().hex,
            self.owner, 0, "Sum", -1, "circular", "xy", True, False, False, False, -1, 0, 0, 0, np.ones(64, dtype=np.uint8))
        self._finalize()

    def _finalize(self):
        self._finalizer = weakref.finalize(self, _release, self.requested, self.owner)

    def __getstate__(self):
        return dict(owner=self.owner, requested=self.requested)

    def __setstate__(self, values):
        self.__dict__.update(values)
        self._finalize()

    def close(self):
        self._finalizer()

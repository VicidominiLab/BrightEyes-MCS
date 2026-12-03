"""Epoch-scoped scientific/preprocessing observations and coordinator requests."""

import os
import uuid
import weakref
from numbers import Integral
from typing import Annotated

from sharedbox import SharedBox, Capacity


def _validate(schema, values):
    checked = {}
    for name, value in values.items():
        if name not in schema.__annotations__ or name in ("writer_pid", "revision"):
            raise ValueError(f"Unknown {schema.__name__} field: {name}")
        if name == "error":
            if not isinstance(value, str) or len(value.encode("utf-8")) > 4096:
                raise ValueError("Worker error must fit the 4096-byte contract")
        elif schema.__annotations__[name] is bool:
            if type(value) is not bool:
                raise TypeError(f"{name} must be boolean")
        else:
            if not isinstance(value, Integral) or isinstance(value, bool) or not 0 <= value < 2**63:
                raise ValueError(f"{name} must be a nonnegative signed 64-bit integer")
            value = int(value)
        checked[name] = value
    return checked


class ScientificProgress(SharedBox):
    writer_pid: int
    revision: int
    ready: bool
    draining: bool
    done: bool
    error: Annotated[str, Capacity(4096)]
    main_samples: int
    aux_samples: int
    trace_position: int
    current_z_digital: int
    current_z_analog: int
    current_rep_digital: int
    current_rep_analog: int
    total_photon: int
    last_packet_size: int
    stream_out_main_status: int
    stream_out_aux_status: int
    software_trigger_worker_ready: bool
    software_trigger_receiver_ready: int
    software_trigger_frames_stream_out_main: int
    software_trigger_frames_stream_out_aux: int

    def publish(self, **values):
        values = _validate(type(self), values)
        with self.locked() as record:
            if record.writer_pid not in (0, os.getpid()):
                raise RuntimeError("Scientific progress has one worker owner")
            for name, value in values.items():
                if name not in self.__annotations__ or name in ("writer_pid", "revision"):
                    raise ValueError(f"Unknown scientific progress field: {name}")
                setattr(record, name, value)
            record.writer_pid = os.getpid()
            record.revision += 1


class PreprocessProgress(SharedBox):
    writer_pid: int
    revision: int
    ready: bool
    done: bool
    error: Annotated[str, Capacity(4096)]
    main_words: int
    aux_words: int
    main_last_words: int
    aux_last_words: int

    def publish(self, **values):
        values = _validate(type(self), values)
        with self.locked() as record:
            if record.writer_pid not in (0, os.getpid()):
                raise RuntimeError("Preprocessing progress has one worker owner")
            for name, value in values.items():
                if name not in self.__annotations__ or name in ("writer_pid", "revision"):
                    raise ValueError(f"Unknown preprocessing progress field: {name}")
                setattr(record, name, value)
            record.writer_pid = os.getpid()
            record.revision += 1


class AcquisitionRequest(SharedBox):
    owner_pid: int
    cancel_scientific: bool
    cancel_preprocessing: bool

    def cancel(self, *, scientific=False, preprocessing=False):
        if self.owner_pid != os.getpid():
            raise RuntimeError("Only the coordinator may cancel acquisition")
        with self.locked() as record:
            record.cancel_scientific = record.cancel_scientific or scientific
            record.cancel_preprocessing = record.cancel_preprocessing or preprocessing


def _release(records, owner):
    for record in records:
        name = record.name
        record.close()
        if owner == os.getpid():
            type(record).unlink(name)


class ScientificState:
    def __init__(self):
        self.owner = os.getpid()
        self.progress = ScientificProgress.create("mcs-science-"+uuid.uuid4().hex,
            0, 0, False, False, False, "", *([0]*11), False, 0, 0, 0)
        self.preprocessing = PreprocessProgress.create("mcs-preprocess-"+uuid.uuid4().hex,
            0, 0, False, False, "", 0, 0, 0, 0)
        self.request = AcquisitionRequest.create("mcs-acquisition-"+uuid.uuid4().hex,
            self.owner, False, False)
        self._finalize()

    def _finalize(self):
        self._finalizer = weakref.finalize(self, _release,
            (self.progress, self.preprocessing, self.request), self.owner)

    def __getstate__(self):
        return dict(owner=self.owner, progress=self.progress,
                    preprocessing=self.preprocessing, request=self.request)

    def __setstate__(self, values):
        self.__dict__.update(values)
        self._finalize()

    def close(self):
        self._finalizer()

"""Single-owner worker configuration handoff; one complete document per worker."""

import os
import queue
from typing import Annotated
import weakref

import cbor2
import numpy as np
from sharedbox import DType, MaxShape, SharedStream

from .configuration_values import configuration_value


def _release(stream, owner):
    stream.close()
    if owner == os.getpid():
        stream.unlink()


class ConfigurationStream:
    def __init__(self):
        item = Annotated[np.ndarray, MaxShape((65536,)), DType("uint8")]
        self.stream = SharedStream.create(item, capacity=2, max_readers=1)
        self.owner = os.getpid()
        self.sender = self.reader = None
        self.published = False
        self._finalizer = weakref.finalize(self, _release, self.stream, self.owner)

    def __getstate__(self):
        return dict(stream=self.stream, owner=self.owner, published=self.published)

    def __setstate__(self, values):
        self.__dict__.update(values)
        self.sender = self.reader = None
        self._finalizer = weakref.finalize(self, _release, self.stream, self.owner)

    def publish(self, options):
        if self.owner != os.getpid() or self.published:
            raise RuntimeError("Configuration is published once by the creating coordinator")
        encoded = cbor2.dumps(configuration_value(options))
        if len(encoded) > 65536:
            raise ValueError("Worker configuration exceeds the 64 KiB contract")
        self.sender = self.stream.sender()
        self.sender.send_nowait(np.frombuffer(encoded, dtype=np.uint8))
        self.published = True

    def receive(self, timeout):
        from sharedbox import EndOfStream
        if self.reader is None:
            self.reader = self.stream.reader(mode="lossless", start="oldest")
        try:
            encoded = self.reader.receive(timeout=timeout)
        except (TimeoutError, EndOfStream):
            raise queue.Empty from None
        return cbor2.loads(encoded.tobytes())

    def close(self):
        self._finalizer()

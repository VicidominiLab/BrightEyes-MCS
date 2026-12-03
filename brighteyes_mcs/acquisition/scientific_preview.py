"""Worker-local scientific arrays and coherent owned GUI snapshots."""

import os
import time
import weakref
from typing import Annotated

import numpy as np
from sharedbox import DType, Shape, SharedStream, WouldBlock, EndOfStream


def _release(stream, owner):
    stream.close()
    if owner == os.getpid():
        stream.unlink()


class ScientificPreview:
    def __init__(self, arrays):
        self.specs = {key: (array.shape, array.dtype.str) for key, array in arrays.items()}
        self.keys = [key for key, array in arrays.items() if array.size]
        fields = [int, int, int] + [Annotated[np.ndarray, Shape(self.specs[key][0]),
                                   DType(np.dtype(self.specs[key][1]).name)] for key in self.keys]
        self.stream = SharedStream.create(tuple[tuple(fields)], capacity=2, max_readers=1)
        self.owner = os.getpid()
        self.reader = self.stream.reader(mode="latest", start="oldest")
        self.sender = None
        self.generation = 0
        self.received_generation = 0
        self.trace_position = 0
        self.published_ns = 0
        self._finalizer = weakref.finalize(self, _release, self.stream, self.owner)

    def __getstate__(self):
        return dict(specs=self.specs, keys=self.keys, stream=self.stream, owner=self.owner,
                    generation=0, received_generation=0, trace_position=0, published_ns=0)

    def __setstate__(self, values):
        self.__dict__.update(values)
        self.reader = self.sender = None
        self._finalizer = weakref.finalize(self, _release, self.stream, self.owner)

    def allocate(self):
        return {key: np.zeros(shape, dtype=dtype) for key, (shape, dtype) in self.specs.items()}

    def publish(self, arrays, *, trace_position=0):
        if self.sender is None:
            self.sender = self.stream.sender()
        self.generation += 1
        try:
            self.sender.send_nowait((self.generation, trace_position, time.monotonic_ns(),
                                     *[arrays[key] for key in self.keys]))
        except WouldBlock:
            pass  # Preview only: latest subscribers may skip display generations.

    def receive(self):
        try:
            item = self.reader.receive_nowait()
        except (WouldBlock, EndOfStream):
            return None
        self.received_generation, self.trace_position, self.published_ns = item[:3]
        return dict(zip(self.keys, item[3:], strict=True))

    def finish(self):
        if self.sender is not None:
            self.sender.close()

    def close(self):
        self._finalizer()

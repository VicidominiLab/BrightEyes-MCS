"""Lossless numerical blocks with explicit reader readiness and cancellation."""

import os
import queue
import time
from typing import Annotated
import uuid
import weakref

import numpy as np
from sharedbox import DType, MaxShape, SharedBox, SharedStream


class BlockLifecycle(SharedBox):
    reader_pid: int
    cancelled: bool
    consumer_done: bool


def _release(stream, lifecycle, owner):
    stream.close()
    name = lifecycle.name
    lifecycle.close()
    if owner == os.getpid():
        stream.unlink()
        BlockLifecycle.unlink(name)


class WordStream:
    """One producer and one consumer per acquisition; no message reassembly.

    Blocks split at eight-word boundaries, supporting both two-word and
    eight-word detector samples. A receive returns owned contiguous uint64 data.
    """

    block_words = 128*1024

    def __init__(self):
        self.stream = SharedStream.create(self.item_type(), capacity=16, max_readers=1)
        try:
            self.lifecycle = BlockLifecycle.create("mcs-block-"+uuid.uuid4().hex, 0, False, False)
        except Exception:
            self.stream.close()
            self.stream.unlink()
            raise
        self.owner = os.getpid()
        self._reset()

    @classmethod
    def item_type(cls):
        data = Annotated[np.ndarray, MaxShape((cls.block_words,)), DType("uint64")]
        return tuple[int, data]

    @classmethod
    def attach(cls, stream_name, lifecycle_name):
        channel = cls.__new__(cls)
        channel.stream = SharedStream.attach(cls.item_type(), stream_name)
        channel.lifecycle = BlockLifecycle.attach(lifecycle_name)
        channel.owner = None
        channel._reset()
        return channel

    def _reset(self):
        self.sender = self.reader = None
        self.sent_words = self.received_words = 0
        self._finalizer = weakref.finalize(self, _release, self.stream, self.lifecycle, self.owner)

    def __getstate__(self):
        return dict(stream=self.stream, lifecycle=self.lifecycle, owner=self.owner)

    def __setstate__(self, values):
        self.__dict__.update(values)
        self._reset()

    def _open_reader(self):
        if self.reader is None:
            with self.lifecycle.locked() as lifecycle:
                if lifecycle.reader_pid not in (0, os.getpid()):
                    raise RuntimeError("Only one acquisition process may consume a word stream")
                self.reader = self.stream.reader(mode="lossless", start="oldest")
                lifecycle.reader_pid = os.getpid()

    def pending_blocks(self):
        return max((reader.lag for reader in self.stream.statistics().readers), default=0)

    def has_data(self):
        self._open_reader()
        return self.pending_blocks() > 0

    def send_block(self, words, timeout=30):
        words = np.asarray(words)
        if words.ndim != 1 or words.dtype != np.uint64:
            raise TypeError("Acquisition blocks must be one-dimensional uint64 arrays")
        deadline = time.monotonic()+timeout
        while not self.lifecycle.reader_pid:
            if self.lifecycle.cancelled:
                return False
            if time.monotonic() >= deadline:
                raise TimeoutError("Acquisition reader did not become ready")
            time.sleep(0.001)
        if self.sender is None:
            self.sender = self.stream.sender()
        for start in range(0, max(1, len(words)), self.block_words):
            block = words[start:start+self.block_words]
            while True:
                if self.lifecycle.cancelled:
                    return False
                if time.monotonic() >= deadline:
                    raise TimeoutError("Acquisition consumer cannot drain numerical blocks")
                if not self.stream.statistics().readers:
                    raise RuntimeError("Acquisition word-stream consumer disconnected")
                try:
                    self.sender.send((self.sent_words, block), timeout=0.1)
                    self.sent_words += len(block)
                    break
                except TimeoutError:
                    continue
        return True

    def receive_block(self, timeout=0.1):
        from sharedbox import EndOfStream
        self._open_reader()
        if self.lifecycle.cancelled:
            raise queue.Empty
        try:
            position, words = self.reader.receive(timeout=timeout)
        except (TimeoutError, EndOfStream):
            raise queue.Empty from None
        if position != self.received_words:
            raise RuntimeError("Acquisition word positions are discontinuous")
        self.received_words += len(words)
        return words

    def cancel(self):
        self.lifecycle.cancelled = True

    def finish_consumption(self):
        with self.lifecycle.locked() as record:
            if record.reader_pid != os.getpid():
                raise RuntimeError("Only the stream consumer may acknowledge its completion")
            record.consumer_done = True

    def close(self):
        self._finalizer()

"""Persistent NI owner discovers new, acquisition-scoped numerical streams."""

import os
import queue
import time
import threading
from typing import Annotated
import uuid
import weakref

from sharedbox import Capacity, SharedBox

from .word_stream import WordStream


FIFOS = ("stream_out_main", "stream_out_aux")


class FifoManifest(SharedBox):
    owner_pid: int
    epoch: int
    active_mask: int
    publish_requested: bool
    main_stream: Annotated[str, Capacity(128)]
    main_lifecycle: Annotated[str, Capacity(128)]
    aux_stream: Annotated[str, Capacity(128)]
    aux_lifecycle: Annotated[str, Capacity(128)]


def _release(manifest, owner):
    name = manifest.name
    manifest.close()
    if owner == os.getpid():
        FifoManifest.unlink(name)


class FifoSession:
    def __init__(self):
        self.owner = os.getpid()
        self.manifest = FifoManifest.create("mcs-fifo-session-"+uuid.uuid4().hex,
                                            self.owner, 0, 0, False, "", "", "", "")
        self._reset()

    def _reset(self):
        self._sync_lock = threading.RLock()
        self.channels = {}
        self.epoch = -1
        self.cursor = 0
        self._finalizer = weakref.finalize(self, _release, self.manifest, self.owner)

    def __getstate__(self):
        return dict(owner=self.owner, manifest=self.manifest)

    def __setstate__(self, values):
        self.__dict__.update(values)
        self._reset()

    def begin_epoch(self, active_fifos):
        if self.owner != os.getpid():
            raise RuntimeError("Only the coordinator may replace NI acquisition streams")
        if set(active_fifos).difference(FIFOS):
            raise ValueError("Unknown NI detector FIFO")
        self.pause()
        previous = self.channels
        channels = {name: WordStream() for name in active_fifos}
        with self.manifest.locked() as record:
            record.epoch += 1
            record.active_mask = sum(1 << FIFOS.index(name) for name in channels)
            for index, prefix in enumerate(("main", "aux")):
                channel = channels.get(FIFOS[index])
                setattr(record, prefix+"_stream", channel.stream.name if channel else "")
                setattr(record, prefix+"_lifecycle", channel.lifecycle.name if channel else "")
            record.publish_requested = True
            self.epoch = record.epoch
        self.channels = channels
        for channel in previous.values():
            channel.cancel()
            channel.close()

    def _current(self):
        with self._sync_lock:
            return self._synchronized_channels()

    def _synchronized_channels(self):
        state = self.manifest.snapshot()
        if state["epoch"] != self.epoch:
            # Retired attached handles close when their last in-flight sender
            # releases its local reference, not while another FIFO is sending.
            self.channels = {}
            for index, prefix in enumerate(("main", "aux")):
                if state["active_mask"] & (1 << index):
                    self.channels[FIFOS[index]] = WordStream.attach(
                        state[prefix+"_stream"], state[prefix+"_lifecycle"])
            self.epoch = state["epoch"]
        return self.channels

    def open_readers(self):
        for channel in self._current().values():
            channel.has_data()

    def active_fifos(self):
        mask = self.manifest.active_mask
        return tuple(name for index, name in enumerate(FIFOS) if mask & (1 << index))

    def producer_channels(self):
        """Typed stream handles for this epoch; attaching does not claim a sender."""
        return dict(self._current())

    def finish_consumption(self):
        for channel in self._current().values():
            channel.finish_consumption()

    def consumption_finished(self):
        channels = self._current()
        return bool(channels) and all(channel.lifecycle.consumer_done for channel in channels.values())

    def readers_ready(self):
        channels = self._current()
        return bool(channels) and all(channel.lifecycle.reader_pid and channel.stream.statistics().readers
                                      for channel in channels.values())

    def publication_enabled(self, fifo=None):
        return (self.manifest.publish_requested and (fifo is None or fifo in self._current())
                and self.readers_ready())

    def publish_packet(self, fifo, words):
        channels = self._current()
        if not self.manifest.publish_requested or fifo not in channels:
            return False
        return channels[fifo].send_block(words)

    def receive_packet(self, timeout=0.1):
        self.open_readers()
        deadline = time.monotonic()+timeout
        while True:
            channels = self._current()
            names = tuple(channels)
            for offset in range(len(names)):
                index = (self.cursor+offset) % len(names)
                channel = channels[names[index]]
                if channel.has_data():
                    words = channel.receive_block(timeout=0)
                    self.cursor = (index+1) % len(names)
                    return {names[index]: (words, len(words))}
            if time.monotonic() >= deadline:
                raise queue.Empty
            time.sleep(0.001)

    def pending_blocks(self):
        return sum(channel.pending_blocks() for channel in self._current().values())

    def pause(self):
        self.manifest.publish_requested = False

    def close(self):
        for channel in self.channels.values():
            channel.close()
        self.channels.clear()
        self._finalizer()

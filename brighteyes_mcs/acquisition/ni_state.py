"""NI controller requests and observations, with separate process ownership."""

import os
import time
import uuid
import weakref
from typing import Annotated

from sharedbox import Capacity, SharedBox

from .fifo_session import FIFOS


class NiRequest(SharedBox):
    owner_pid: int
    revision: int
    stop_requested: bool
    run_requested: bool
    active_mask: int
    digital_chunk: int
    analog_chunk: int

    def configure(self, *, stop=None, run=None, fifos=None, digital_chunk=None, analog_chunk=None):
        if self.owner_pid != os.getpid():
            raise RuntimeError("Only the NI coordinator may publish requests")
        updates = {}
        for name, value in (("digital_chunk", digital_chunk), ("analog_chunk", analog_chunk)):
            if value is not None:
                if type(value) is not int or not 1 <= value < 2**63:
                    raise ValueError("NI chunk sizes must be positive signed 64-bit integers")
                updates[name] = value
        for name, value in (("stop_requested", stop), ("run_requested", run)):
            if value is not None:
                if type(value) is not bool:
                    raise TypeError("NI request flags must be booleans")
                updates[name] = value
        if fifos is not None:
            names = set(fifos)
            if names.difference(FIFOS):
                raise ValueError("Unknown NI detector FIFO")
            updates["active_mask"] = sum(1 << FIFOS.index(name) for name in names)
        with self.locked() as record:
            if record.stop_requested and (stop is False or run is True):
                raise ValueError("Stopped NI sessions require a fresh launch")
            for name, value in updates.items():
                setattr(record, name, value)
            record.revision += 1

    def selected_fifos(self):
        mask = self.active_mask
        return [name for index, name in enumerate(FIFOS) if mask & (1 << index)]


class NiStatus(SharedBox):
    writer_pid: int
    revision: int
    ready: bool
    connected: bool
    started: bool
    stopped: bool
    actual_fifo_depth: int
    fifo_epoch: int
    error: Annotated[str, Capacity(4096)]

    def publish(self, *, ready=None, connected=None, started=None, stopped=None,
                actual_fifo_depth=None, fifo_epoch=None, error=None):
        with self.locked() as record:
            if record.writer_pid not in (0, os.getpid()):
                raise RuntimeError("Only the NI worker may publish status")
            for name, value in (("ready", ready), ("connected", connected),
                                ("started", started), ("stopped", stopped),
                                ("actual_fifo_depth", actual_fifo_depth), ("fifo_epoch", fifo_epoch)):
                if value is not None:
                    setattr(record, name, value)
            if error is not None and not record.error:
                record.error = str(error)[:4096]
            record.writer_pid = os.getpid()
            record.revision += 1


def _release(request, status, owner):
    for record in (request, status):
        name = record.name
        record.close()
        if owner == os.getpid():
            type(record).unlink(name)


class NiSessionState:
    """Fresh per NI process launch; creator unlinks, attached workers close."""

    def __init__(self, fifos=(), digital_chunk=1, analog_chunk=1):
        self.owner = os.getpid()
        self.request = NiRequest.create("mcs-ni-request-"+uuid.uuid4().hex,
                                        self.owner, 0, False, False, 0, 1, 1)
        try:
            self.status = NiStatus.create("mcs-ni-status-"+uuid.uuid4().hex,
                                          0, 0, False, False, False, False, 0, -1, "")
            self.request.configure(fifos=fifos, digital_chunk=digital_chunk, analog_chunk=analog_chunk)
        except BaseException:
            name = self.request.name
            self.request.close()
            NiRequest.unlink(name)
            if hasattr(self, "status"):
                name = self.status.name
                self.status.close()
                NiStatus.unlink(name)
            raise
        self._finalize()

    def _finalize(self):
        self._finalizer = weakref.finalize(self, _release, self.request, self.status, self.owner)

    def __getstate__(self):
        return dict(owner=self.owner, request=self.request, status=self.status)

    def __setstate__(self, values):
        self.__dict__.update(values)
        self._finalize()

    def wait_status(self, field, timeout, process=None):
        """Bounded coordinator handshake; surface first failure and process loss."""
        if field not in ("ready", "started", "stopped"):
            raise ValueError("Unknown NI handshake")
        deadline = time.monotonic() + timeout
        while True:
            status = self.status.snapshot()
            if status["error"]:
                raise RuntimeError(status["error"])
            if status[field]:
                return True
            if process is not None and not process.is_alive():
                raise RuntimeError(f"NI controller exited during {field} handshake")
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return False
            time.sleep(min(0.01, remaining))

    def close(self):
        self._finalizer()

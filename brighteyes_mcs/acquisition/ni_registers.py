"""Bounded register request/reply streams for the single NI device owner."""

import os
import queue
import threading
import weakref
from typing import Annotated

import cbor2
import numpy as np
from sharedbox import Capacity, DType, EndOfStream, MaxShape, SharedStream

from ..hardware.register_names import resolve_register_name
from ..hardware.tag_clock import REMOVED_TAG_REGISTERS, compatible_tag_registers
from .configuration_values import configuration_value


def execute_register_request(session, operation, payload):
    """Execute inside the NI process; preserve actual names in full readbacks."""
    if operation == "read":
        return {name: session.registers[resolve_register_name(name, session.registers)].read()
                for name in payload}
    if operation == "read_all":
        return {name: register.read() for name, register in session.registers.items()}
    if operation == "write":
        name, value = payload
        if name in session.registers and name not in REMOVED_TAG_REGISTERS:
            session.registers[name].write(value)
        else:
            for physical, setting in compatible_tag_registers({name: value}, session.registers).items():
                session.registers[physical].write(setting)
        return None
    raise ValueError("Unknown NI register operation")


def _release(requests, replies, owner):
    for stream in (requests, replies):
        stream.close()
        if owner == os.getpid():
            stream.unlink()


class NiRegisterService:
    max_bytes = 1024 * 1024
    operations = frozenset(("read", "read_all", "write"))

    @classmethod
    def item_type(cls):
        payload = Annotated[np.ndarray, MaxShape((cls.max_bytes,)), DType("uint8")]
        return tuple[int, Annotated[str, Capacity(16)], payload]

    def __init__(self):
        self.owner = os.getpid()
        self.requests = SharedStream.create(self.item_type(), capacity=2, max_readers=1)
        try:
            self.replies = SharedStream.create(self.item_type(), capacity=2, max_readers=1)
        except BaseException:
            self.requests.close()
            self.requests.unlink()
            raise
        self._reset()
        self.reply_reader = self.replies.reader(mode="lossless", start="oldest")

    def _reset(self):
        self.request_sender = self.request_reader = self.reply_sender = self.reply_reader = None
        self.sequence = 0
        self.failed = False
        self._lock = threading.Lock()
        self._finalizer = weakref.finalize(self, _release, self.requests, self.replies, self.owner)

    def __getstate__(self):
        return dict(owner=self.owner, requests=self.requests, replies=self.replies)

    def __setstate__(self, values):
        self.__dict__.update(values)
        self._reset()

    def _encode(self, payload):
        encoded = cbor2.dumps(configuration_value(payload))
        if len(encoded) > self.max_bytes:
            raise ValueError("NI register document exceeds 1 MiB")
        return np.frombuffer(encoded, dtype=np.uint8)

    def open_worker(self):
        self.request_reader = self.requests.reader(mode="lossless", start="oldest")
        self.reply_sender = self.replies.sender()

    def request(self, operation, payload=None, timeout=5.0):
        if os.getpid() != self.owner:
            raise RuntimeError("Only the NI coordinator may request registers")
        if operation not in self.operations:
            raise ValueError("Unknown NI register operation")
        encoded = self._encode(payload)
        with self._lock:
            if self.failed:
                raise RuntimeError("NI register connection failed; reconnect before issuing commands")
            if self.request_sender is None:
                self.request_sender = self.requests.sender()
            self.sequence += 1
            try:
                if not self.requests.statistics().readers:
                    raise RuntimeError("NI register owner is not connected")
                self.request_sender.send((self.sequence, operation, encoded), timeout=timeout)
                sequence, outcome, result = self.reply_reader.receive(timeout=timeout)
                if sequence != self.sequence:
                    raise RuntimeError("NI register reply does not match its request")
            except (TimeoutError, EndOfStream, RuntimeError):
                self.failed = True
                raise
            decoded = cbor2.loads(result.tobytes())
            if outcome == "error":
                kind = {"KeyError": KeyError, "ValueError": ValueError, "OSError": OSError}.get(
                    decoded["kind"], RuntimeError)
                raise kind(decoded["message"])
            if outcome != "ok":
                self.failed = True
                raise RuntimeError("Unknown NI register reply")
            return decoded

    def serve_once(self, session, timeout=0.01):
        try:
            sequence, operation, encoded = self.request_reader.receive(timeout=timeout)
        except TimeoutError:
            raise queue.Empty from None
        payload = cbor2.loads(encoded.tobytes())
        try:
            result = self._encode(execute_register_request(session, operation, payload))
            outcome = "ok"
        except Exception as error:
            result = self._encode(dict(kind=type(error).__name__, message=str(error)[:4096]))
            outcome = "error"
        if not self.replies.statistics().readers:
            raise RuntimeError("NI coordinator disconnected before register reply")
        self.reply_sender.send((sequence, outcome, result), timeout=2.0)

    def close(self):
        self._finalizer()

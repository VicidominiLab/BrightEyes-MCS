"""Explicit HDF5 producer channels, typed bulk bytes and directed acknowledgements."""

import os
from pathlib import Path
import queue
import time
from typing import Annotated
import uuid

import cbor2
import numpy as np
from sharedbox import Capacity, DType, MaxShape, SharedBox, SharedStream


ROLES = ("control", "processor", "pi")
BLOCK_BYTES = 4*1024*1024


class StorageState(SharedBox):
    ready: bool
    failed: bool
    stopped: bool
    error: Annotated[str, Capacity(4096)]
    completed_commands: int
    completed_writes: int
    recording_closed: bool


def _metadata(value):
    if isinstance(value, np.dtype):
        return cbor2.CBORTag(48001, _metadata(value.descr if value.fields else value.str))
    if isinstance(value, type) and issubclass(value, np.generic):
        return _metadata(np.dtype(value))
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, np.ndarray):
        if value.dtype.hasobject:
            raise TypeError("Object arrays cannot be sent to the HDF5 service")
        return cbor2.CBORTag(48002, [_metadata(value.dtype), list(value.shape), value.tobytes()])
    if isinstance(value, slice):
        return cbor2.CBORTag(48003, [value.start, value.stop, value.step])
    if isinstance(value, tuple):
        return cbor2.CBORTag(48004, [_metadata(item) for item in value])
    if isinstance(value, dict):
        return {key: _metadata(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_metadata(item) for item in value]
    if isinstance(value, Path):
        return str(value)
    return value


def _tag(tag, immutable):
    if tag.tag == 48001:
        return np.dtype(tag.value)
    if tag.tag == 48002:
        dtype, shape, data = tag.value
        return np.frombuffer(data, dtype=dtype).reshape(shape).copy()
    if tag.tag == 48003:
        return slice(*tag.value)
    if tag.tag == 48004:
        return tuple(tag.value)
    return tag


def encode(value):
    return cbor2.dumps(_metadata(value))


def decode(value):
    return cbor2.loads(value, tag_hook=_tag)


class StorageService:
    """One request/reply pair for each declared producer role, per acquisition."""

    def __init__(self):
        header = Annotated[np.ndarray, MaxShape((128*1024,)), DType("uint8")]
        data = Annotated[np.ndarray, MaxShape((BLOCK_BYTES,)), DType("uint8")]
        self.requests = [SharedStream.create(tuple[header, data, bool], capacity=8, max_readers=1)
                         for _ in ROLES]
        self.responses = [SharedStream.create(header, capacity=4, max_readers=1) for _ in ROLES]
        self.state = StorageState.create("mcs-storage-"+uuid.uuid4().hex, False, False, False, "", 0, 0, False)
        self.owner_pid = os.getpid()
        self.closed = False
        self._reset_endpoints()

    def _reset_endpoints(self):
        self.readers = None
        self.reply_senders = {}
        self.fragments = [[] for _ in ROLES]
        self.cursor = 0

    def __getstate__(self):
        return {key: value for key, value in self.__dict__.items()
                if key not in ("readers", "reply_senders", "fragments", "cursor")}

    def __setstate__(self, values):
        self.__dict__.update(values)
        self._reset_endpoints()

    def open_writer(self):
        self.readers = [stream.reader(mode="lossless", start="oldest") for stream in self.requests]
        self.state.ready = True

    def check_health(self):
        if self.state.failed:
            raise RuntimeError("HDF5 recording failed: "+self.state.error)

    def fail(self, error):
        with self.state.locked() as state:
            if not state.failed:
                state.error = str(error)[:1000]
                state.failed = True

    def pending_fragments(self):
        return sum(max((reader.lag for reader in stream.statistics().readers), default=0)
                   for stream in self.requests)

    def next_command(self):
        from sharedbox import WouldBlock, EndOfStream
        while True:
            self.check_health()
            for offset in range(len(ROLES)):
                role = (self.cursor+offset) % len(ROLES)
                try:
                    header, data, final = self.readers[role].receive_nowait()
                except (WouldBlock, EndOfStream):
                    continue
                self.fragments[role].append(data)
                if not final:
                    continue
                message = decode(header.tobytes())
                parts = self.fragments[role]
                self.fragments[role] = []
                bulk = message.pop("bulk", None)
                if bulk:
                    raw = parts[0] if len(parts) == 1 else np.concatenate(parts)
                    key, dtype, shape = bulk
                    message["kwargs"][key] = raw.view(dtype).reshape(shape)
                self.cursor = (role+1) % len(ROLES)
                return role, message
            time.sleep(0.001)

    def reply(self, role, message):
        if role not in self.reply_senders:
            self.reply_senders[role] = self.responses[role].sender()
        self.reply_senders[role].send(np.frombuffer(encode(message), dtype=np.uint8), timeout=10)

    def close(self):
        if self.closed:
            return
        self.closed = True
        for stream in (*self.requests, *self.responses):
            stream.close()
            if self.owner_pid == os.getpid():
                stream.unlink()
        name = self.state.name
        self.state.close()
        if self.owner_pid == os.getpid():
            StorageState.unlink(name)


class StorageProducer:
    def __init__(self, service, role):
        self.service, self.role = service, ROLES.index(role)
        self.sender = service.requests[self.role].sender()
        self.reader = service.responses[self.role].reader(mode="lossless", start="oldest")

    def submit(self, message, timeout):
        deadline = time.monotonic()+timeout
        self.service.check_health()
        if self.service.state.stopped:
            raise RuntimeError("HDF5 service has stopped; create a fresh acquisition")
        while not self.service.state.ready:
            self.service.check_health()
            if time.monotonic() >= deadline:
                raise TimeoutError("HDF5 service did not become ready")
            time.sleep(0.005)
        self.service.check_health()
        message = dict(message, kwargs=dict(message["kwargs"]))
        data = np.empty(0, dtype=np.uint8)
        for key in ("buffer_for_save", "values"):
            value = message["kwargs"].get(key)
            if isinstance(value, np.ndarray):
                if value.dtype.hasobject:
                    raise TypeError("Object arrays cannot be recorded through this service")
                shape = value.shape
                value = np.ascontiguousarray(value)
                data = value.view(np.uint8).reshape(-1)
                message["bulk"] = (key, value.dtype, shape)
                del message["kwargs"][key]
                break
        header = np.frombuffer(encode(message), dtype=np.uint8)
        if len(header) > 128*1024:
            raise ValueError("HDF5 command metadata exceeds 128 KiB")
        try:
            for start in range(0, max(1, len(data)), BLOCK_BYTES):
                self.service.check_health()
                if not self.service.requests[self.role].statistics().readers:
                    raise RuntimeError("HDF5 writer disconnected from its lossless request channel")
                self.sender.send((header, data[start:start+BLOCK_BYTES], start+BLOCK_BYTES >= len(data)),
                                 timeout=max(0, deadline-time.monotonic()))
        except Exception as error:
            self.service.fail(error)
            raise

    def receive_reply(self, timeout):
        from sharedbox import EndOfStream
        deadline = time.monotonic()+timeout
        while True:
            self.service.check_health()
            remaining = deadline-time.monotonic()
            if remaining <= 0:
                raise queue.Empty
            try:
                return decode(self.reader.receive(timeout=min(remaining, 0.1)).tobytes())
            except TimeoutError:
                continue
            except EndOfStream:
                raise RuntimeError("HDF5 writer exited before acknowledging the request") from None

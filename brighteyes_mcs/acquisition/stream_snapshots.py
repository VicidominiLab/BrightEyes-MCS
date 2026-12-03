"""Coherent latest-frame transport, with one producer per acquisition."""

import os
import queue
from typing import Annotated

import numpy as np


def _pack(value):
    import cbor2
    if isinstance(value, np.ndarray):
        if value.dtype.hasobject:
            raise TypeError("Preview metadata cannot contain object arrays")
        return cbor2.CBORTag(47001, [value.dtype.str, value.shape, value.tobytes()])
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, tuple):
        return cbor2.CBORTag(47002, [_pack(item) for item in value])
    if isinstance(value, dict):
        return {key: _pack(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_pack(item) for item in value]
    return value


def _unpack(tag, immutable):
    if tag.tag == 47001:
        dtype, shape, data = tag.value
        return np.frombuffer(data, dtype=dtype).reshape(shape).copy()
    if tag.tag == 47002:
        return tuple(tag.value)
    return tag


class SnapshotStream:
    """Typed image fields and metadata are committed as one stream item.

    The creating process owns the only reader; spawned acquisition workers open
    the sender locally. A new acquisition always creates a new stream. Native
    receive returns owned arrays, so plotting never retains a ring-slot view.
    """

    def __init__(self, shape, *, dfd=False, attach=None):
        from sharedbox import SharedStream, Shape, MaxShape, DType
        self.shape = tuple(shape)
        image = Annotated[np.ndarray, Shape(tuple(shape)), DType("uint64")]
        auxiliary = (*shape, 3)
        fields = [image]
        self.image_keys = ["image"]
        if dfd:
            fields.extend([Annotated[np.ndarray, Shape(auxiliary), DType("float64")],
                           Annotated[np.ndarray, Shape(auxiliary), DType("uint64")]])
            self.image_keys.extend(["hcl_image", "rgb_image"])
        fields.append(Annotated[np.ndarray, MaxShape((16*1024*1024,)), DType("uint8")])
        self.stream = (SharedStream.attach(tuple[tuple(fields)], attach) if attach else
                       SharedStream.create(tuple[tuple(fields)], capacity=2, max_readers=1))
        self.reader = None if attach else self.stream.reader(mode="latest", start="oldest")
        self.sender = None
        self.owner_pid = -1 if attach else os.getpid()
        self.closed = False

    def __getstate__(self):
        return dict(self.__dict__, reader=None, sender=None)

    def put_nowait(self, snapshot):
        import cbor2
        from sharedbox import WouldBlock
        if self.closed:
            raise RuntimeError("Preview stream is closed")
        if self.sender is None:
            self.sender = self.stream.sender()
        metadata = cbor2.dumps(_pack({key: value for key, value in snapshot.items()
                                     if key not in self.image_keys}))
        item = (*[snapshot[key] for key in self.image_keys], np.frombuffer(metadata, dtype=np.uint8))
        try:
            self.sender.send_nowait(item)
        except WouldBlock:
            raise queue.Full from None

    def get_nowait(self):
        import cbor2
        from sharedbox import WouldBlock, EndOfStream
        if self.reader is None:
            raise RuntimeError("Only the creating process may read preview snapshots")
        try:
            item = self.reader.receive_nowait()
        except (WouldBlock, EndOfStream):
            raise queue.Empty from None
        metadata = cbor2.loads(item[-1].tobytes(), tag_hook=_unpack)
        return dict(metadata, **dict(zip(self.image_keys, item[:-1], strict=True)))

    def discard_oldest(self):
        raise queue.Empty  # Latest readers skip obsolete frames themselves.

    def finish_production(self):
        """End publication while allowing the GUI to drain the final frame."""
        if self.sender is not None:
            self.sender.close()
        if self.owner_pid != os.getpid():
            self.close()

    def close(self):
        if not self.closed:
            self.closed = True
            self.stream.close()
            if self.owner_pid == os.getpid():
                self.stream.unlink()

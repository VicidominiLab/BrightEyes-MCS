"""Optional SharedBox image transport; Manager queues carry small descriptors."""

import queue
from typing import Annotated
import uuid

import numpy as np


def _layout(shape):
    from sharedbox import SharedBox, Shape, DType
    return type("FlarePreview", (SharedBox,), {"__module__": __name__, "__annotations__": {
        "image": Annotated[np.ndarray, Shape(shape), DType("uint64")],
        "hcl_image": Annotated[np.ndarray, Shape((*shape, 3)), DType("float64")],
        "rgb_image": Annotated[np.ndarray, Shape((*shape, 3)), DType("uint64")],
    }})


class SharedDfdSnapshots:
    def __init__(self, manager, shape):
        self.shape = tuple(shape)
        self.ready = manager.Queue(1)
        self.free = manager.Queue(2)
        self.names = ["flare-preview-" + uuid.uuid4().hex for _ in range(2)]
        self.boxes = {}
        self.owner = True
        self.closed = False
        cls = _layout(self.shape)
        try:
            for slot, name in enumerate(self.names):
                self.boxes[slot] = cls.create(name, np.zeros(self.shape, dtype=np.uint64),
                                               np.zeros((*self.shape, 3), dtype=np.float64),
                                               np.zeros((*self.shape, 3), dtype=np.uint64))
                self.free.put_nowait(slot)
        except Exception:
            self.close()
            raise

    def __getstate__(self):
        return dict(self.__dict__, boxes={}, owner=False)

    def _box(self, slot):
        if slot not in self.boxes:
            self.boxes[slot] = _layout(self.shape).attach(self.names[slot])
        return self.boxes[slot]

    def put_nowait(self, value):
        try:
            slot = self.free.get_nowait()
        except queue.Empty:
            raise queue.Full from None
        try:
            arrays = {key: value[key] for key in ("image", "hcl_image", "rgb_image")}
            self._box(slot).update(**arrays)
            self.ready.put_nowait((slot, {key: item for key, item in value.items() if key not in arrays}))
        except Exception:
            self.free.put_nowait(slot)
            raise

    def get_nowait(self):
        slot, metadata = self.ready.get_nowait()
        try:
            return dict(metadata, **self._box(slot).snapshot())
        finally:
            self.free.put_nowait(slot)

    def discard_oldest(self):
        slot, _ = self.ready.get_nowait()
        self.free.put_nowait(slot)

    def close(self):
        if self.closed:
            return
        self.closed = True
        cls = _layout(self.shape)
        for slot, box in self.boxes.items():
            box.close()
            if self.owner:
                cls.unlink(self.names[slot])
        self.boxes.clear()

"""GUI-local cache of owned coherent scientific preview snapshots."""

from __future__ import annotations

import numpy as np


class PreviewRepository:
    def __init__(self):
        self.arrays = {}
        self.channel = None
        self.trace_position = 0

    def bind(self, arrays) -> None:
        self.arrays.update(arrays)
        self.trace_position = 0

    def refresh(self):
        if self.channel is not None:
            values = self.channel.receive()
            if values is not None:
                for key, value in values.items():
                    self.arrays[key][:] = value
                self.trace_position = self.channel.trace_position

    def _copy(self, name):
        self.refresh()
        shared = self.arrays.get(name)
        if shared is None:
            raise RuntimeError("Preview data is unavailable in RAW stream mode")
        return np.copy(shared)

    def get_preview_image(self, projection="xy", rgb=False):
        name = {
            "xy": "shared_image_xy", "yx": "shared_image_xy",
            "xz": "shared_image_xz", "zx": "shared_image_xz",
            "zy": "shared_image_zy", "yz": "shared_image_zy",
        }.get(projection)
        if name is None:
            raise ValueError("Unsupported preview projection: %s" % projection)
        if rgb:
            name = "shared_image_xy_rgb"
        return self._copy(name)

    def get_hcl_image(self):
        return self._copy("shared_image_xy_hcl")

    def get_fingerprint(self, plane=1):
        return self._copy("shared_fingerprint")[plane, :, :]

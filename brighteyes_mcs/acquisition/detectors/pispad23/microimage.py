"""Process completed 25-channel dwells into scan images and fingerprints.

Counts are already decoded by Rust. Keep their uint32 precision instead of
packing them into the limited-width SPAD FIFO format. Scan coordinates come
from dwell headers; detector channels remain independent of scan pixels.
"""

from collections import deque
from dataclasses import dataclass
from itertools import islice

import numpy as np


@dataclass(frozen=True)
class MicroimageSnapshot:
    counts: np.ndarray
    frame: int
    x: int
    y: int
    events: int
    flags: int


def frame_pixels(batch, width, height, snake):
    """Yield valid rows in scan order, grouped by frame."""
    x, y = batch["x"], batch["y"]
    indices = np.flatnonzero(
        ((batch["flags"] & 3) == 3) & (x >= 0) & (x < width) & (y >= 0) & (y < height)
    )
    if not indices.size:
        return
    frames = batch["frame"][indices]
    boundaries = np.flatnonzero(frames[1:] != frames[:-1]) + 1
    for rows in np.split(indices, boundaries):
        cols, lines = x[rows].astype(np.intp), y[rows].astype(np.intp)
        if snake:
            cols = np.where(lines % 2, width - 1 - cols, cols)
        yield int(batch["frame"][rows[0]]), rows, lines, cols


class MicroimagePreview:
    def __init__(self, width, height, *, snake=False, shared_objects=None):
        if width <= 0 or height <= 0 or width * height > 16_777_216:
            raise ValueError("Invalid PISPAD23 microimage scan dimensions")
        self.width, self.height = int(width), int(height)
        self.snake = snake
        self.shared_objects = shared_objects or {}
        self.frame = None
        self.counts = np.zeros((height, width, 25), dtype=np.uint64)
        self.accumulated = np.zeros_like(self.counts)
        self.seen = np.zeros((height, width), dtype=bool)
        self.fingerprints = np.zeros((6, 5, 5), dtype=np.uint64)
        self.recent = deque(maxlen=10000)
        self.frame_dwells = 0
        self.last_frame_dwells = 0
        self.total_dwells = 0

    def consume(self, snapshot):
        """Consume a completed dwell once, including zero-photon dwells."""
        if snapshot.flags & 3 != 3:
            return False
        if not (0 <= snapshot.x < self.width and 0 <= snapshot.y < self.height):
            return False  # PISPAD23/FPGA trailing synchronization dwells.
        self._start_frame(snapshot.frame)
        x = self.width - 1 - snapshot.x if self.snake and snapshot.y % 2 else snapshot.x
        if self.seen[snapshot.y, x]:
            return False
        self._store([snapshot.y], [x], snapshot.counts.astype(np.uint64).reshape(1, 25))
        return True

    def consume_batch(self, batch):
        """Return accepted row indices and the number of frames just completed."""
        accepted = []
        complete = 0
        for frame, rows, y, x in frame_pixels(batch, self.width, self.height, self.snake):
            self._start_frame(frame)
            unseen = ~self.seen[y, x]
            rows, y, x = rows[unseen], y[unseen], x[unseen]
            if not rows.size:
                continue
            # Keep the first occurrence of each coordinate, in arrival order.
            _, first = np.unique(y * self.width + x, return_index=True)
            first.sort()
            rows = rows[first]
            complete += self._store(y[first], x[first], batch["counts"][rows])
            accepted.append(rows)
        return (np.concatenate(accepted) if accepted else np.empty(0, dtype=np.intp)), complete

    def _start_frame(self, frame):
        if self.frame is not None and frame < self.frame:
            raise ValueError("PISPAD23 microimage frame order reversed")
        if frame != self.frame:
            if self.frame is not None:
                self.fingerprints[3] = self.fingerprints[0]
                self.last_frame_dwells = self.frame_dwells
            self.frame = frame
            # Keep the last value at each scan pixel until its next dwell arrives.
            # Only per-frame bookkeeping resets at a frame boundary.
            self.seen.fill(False)
            self.fingerprints[0].fill(0)
            self.frame_dwells = 0

    def _store(self, y, x, counts):
        self.seen[y, x] = True
        self.counts[y, x] = counts
        self.accumulated[y, x] += counts
        images = counts.reshape(-1, 5, 5)
        self.fingerprints[0] += images.sum(axis=0, dtype=np.uint64)
        self.fingerprints[1] = images[-1]
        recent = images[-self.recent.maxlen:]
        evicted = max(0, len(self.recent) + len(recent) - self.recent.maxlen)
        if evicted:
            self.fingerprints[2] -= np.sum(list(islice(self.recent, evicted)), axis=0, dtype=np.uint64)
        self.recent.extend(recent)
        self.fingerprints[2] += recent.sum(axis=0, dtype=np.uint64)
        self.fingerprints[4] += (images == np.iinfo(np.uint32).max).sum(axis=0, dtype=np.uint64)
        self.frame_dwells += len(images)
        self.total_dwells += len(images)
        if self.frame_dwells == self.width * self.height:
            self.fingerprints[3] = self.fingerprints[0]
            self.last_frame_dwells = self.frame_dwells
            return True
        return False

    def image(self, channel="Sum", *, mask=None, accumulate=False):
        counts = self.accumulated if accumulate else self.counts
        if channel == "Sum":
            if mask is not None:
                selected = np.asarray(mask).reshape(25) != 0
                if not selected.all():
                    counts = counts[:, :, selected]
            return counts.sum(axis=2, dtype=np.uint64)
        channel = int(channel)
        if not 0 <= channel < 25:
            raise ValueError("Microimages provide detector IDs 0 through 24")
        return counts[:, :, channel].copy()

    def publish(self, channel="Sum", *, mask=None, accumulate=False):
        """Publish through the same shared preview arrays as SPAD/intensity."""
        image = self.image(channel, mask=mask, accumulate=accumulate)
        for name, data in (("shared_image_xy", image), ("shared_fingerprint", self.fingerprints)):
            shared = self.shared_objects.get(name)
            if shared is not None:
                shared[:] = data
        return image

    def fingerprint_rate(self, mode, dwell_seconds):
        plane, dwells = {
            0: (0, self.frame_dwells),
            1: (2, len(self.recent)),
            2: (3, self.last_frame_dwells),
        }[mode]
        return self.fingerprints[plane] / max(dwells * dwell_seconds, 1e-12)

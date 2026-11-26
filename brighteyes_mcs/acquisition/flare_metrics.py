"""Bounded stage latency measurements for opt-in Flare profiling."""

from collections import defaultdict, deque
from contextlib import contextmanager
import os
import time

import numpy as np


class FlareMetrics:
    def __init__(self, enabled=None):
        self.enabled = os.environ.get("MCS_FLARE_PROFILE") == "1" if enabled is None else enabled
        self.samples = defaultdict(lambda: deque(maxlen=2048))
        self.totals = defaultdict(float)
        self.counts = defaultdict(int)

    def observe(self, stage, seconds):
        if self.enabled:
            self.samples[stage].append(seconds)
            self.totals[stage] += seconds
            self.counts[stage] += 1

    @contextmanager
    def measure(self, stage):
        if not self.enabled:
            yield
            return
        started = time.perf_counter()
        try:
            yield
        finally:
            self.observe(stage, time.perf_counter() - started)

    def snapshot(self):
        return {stage: dict(count=self.counts[stage], total_seconds=self.totals[stage],
                            recent_samples=len(values),
                            **dict(zip(("p50_ms", "p95_ms", "p99_ms", "max_ms"),
                                       np.percentile(values, [50, 95, 99, 100]) * 1000, strict=True)))
                for stage, values in self.samples.items() if values}

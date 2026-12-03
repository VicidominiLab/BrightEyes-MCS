"""Build a photon-rate trace from accepted PI SPAD23R dwells."""

import numpy as np

from ...flare_trace import FlareTrace, records_per_trace_bin


class PiTrace:
    def __init__(self, timing, dwell_seconds):
        self.bin_seconds, self.history_seconds = timing
        self.dwell_seconds = dwell_seconds
        self.dwells_per_bin = records_per_trace_bin(self.bin_seconds, dwell_seconds)
        self.complete_bin_seconds = self.dwells_per_bin * dwell_seconds
        # Retain at least one complete bin even for a slow pixel dwell.
        self.history_seconds = max(self.history_seconds, self.complete_bin_seconds)
        self.trace = FlareTrace()
        self.selection = None

    def update_selection(self, request):
        channel = request["channel_text"]
        mask = tuple(request["fingerprint_mask"][:25] != 0) if channel == "Sum" else ()
        selection = (request["trace"], request["trace_reset"], channel, mask)
        if self.selection != selection:
            self.trace.reset()
            self.trace.elapsed = 0.0
            self.selection = selection
        return request["trace"]

    def append(self, counts):
        if len(counts) == 0:
            return
        values = np.asarray(counts)
        _, _, channel, mask = self.selection
        if channel == "Sum":
            selected = values.sum(axis=1, dtype=np.uint64, where=np.asarray(mask))
        else:
            selected = values[:, int(channel)]
        # The accumulator trims against elapsed time, including the unfinished
        # bin. Retain one extra bin there and trim the display at the last
        # completed boundary so an unfinished bin cannot age out the curve.
        self.trace.update(selected, self.dwell_seconds, self.bin_seconds,
                          self.history_seconds + self.complete_bin_seconds,
                          records_per_bin=self.dwells_per_bin)

    def write(self, target):
        snapshot = self.trace.snapshot()
        times, rates = snapshot["trace_times"], snapshot["trace"]
        if times.size:
            window_start = times[-1] + self.complete_bin_seconds - self.history_seconds
            start = min(np.searchsorted(times, window_start), times.size - 1)
            times, rates = times[start:], rates[start:]
        elif self.trace.pending_seconds:
            # Keep short scans visible even if they never fill a full bin.
            times = np.append(times, self.trace.elapsed - self.trace.pending_seconds)
            rates = np.append(rates, self.trace.pending_counts / self.trace.pending_seconds)
        size = min(len(times), target.shape[1])
        if size:
            target[0, :size] = times[-size:]
            target[1, :size] = rates[-size:]
        return size

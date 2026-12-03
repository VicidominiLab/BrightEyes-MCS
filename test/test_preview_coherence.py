"""A display must use the trace cursor belonging to its retained array snapshot."""

from types import SimpleNamespace

import numpy as np

from brighteyes_mcs.acquisition.manager import McsManager
from brighteyes_mcs.acquisition.preview import PreviewRepository


def test_newer_progress_cannot_expose_an_older_trace_zero_tail():
    trace = np.zeros((2, 6), dtype=np.int64)
    trace[0] = np.arange(6)
    trace[1, :2] = [10, 20]
    repository = PreviewRepository()
    repository.bind({"shared_trace": trace})
    # The progress record has advanced, but only the earlier preview arrived.
    repository.channel = SimpleNamespace(
        trace_position=2, receive=lambda: {"shared_trace": trace.copy()},
    )
    manager = SimpleNamespace(
        preview_repository=repository, shared_trace=trace,
        scientific_state=SimpleNamespace(progress=SimpleNamespace(trace_position=4)),
        time_resolution=1, trace_sample_per_bins=1,
    )
    displayed, position = McsManager.getTrace(manager)
    assert position == 2
    np.testing.assert_array_equal(displayed[1, :position], [10e6, 20e6])

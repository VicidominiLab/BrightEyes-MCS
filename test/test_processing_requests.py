"""Scientific processing requests have one GUI writer and coherent native reads."""

import multiprocessing as mp

import pytest

from brighteyes_mcs.acquisition.processing_requests import ProcessingState


def read_processing_requests(state):
    try:
        request = state.requested
        assert request.selection() == (24, None, "3samples")
        status = request.snapshot()
        assert status["trace"] and status["accumulate"]
        assert (status["trace_reset"], status["fcs_reset"]) == (2, 1)
        with pytest.raises(RuntimeError, match="coordinator"):
            request.configure(channel="Sum")
        with pytest.raises(RuntimeError, match="coordinator"):
            request.reset(trace=True)
    finally:
        state.close()


def test_spawned_processing_selection_flags_and_reset_generations():
    state = ProcessingState()
    try:
        state.requested.configure(channel=24, lifetime_channel=None, lifetime_estimator="3samples",
                                  trace=True, accumulate=True, projection="xz")
        state.requested.reset(trace=True, fcs=True)
        state.requested.reset(trace=True)
        process = mp.get_context("spawn").Process(target=read_processing_requests, args=(state,))
        process.start()
        process.join(10)
        if process.is_alive():
            process.terminate()
            process.join(5)
            pytest.fail("Processing request reader did not exit")
        assert process.exitcode == 0
        state.requested.configure(lifetime_channel=1)
        assert state.requested.selection() == (24, 1, "3samples")
        state.requested.configure(channel="Sum", lifetime_channel=None)
        assert state.requested.selection() == ("Sum", None, "3samples")
    finally:
        state.close()


@pytest.mark.parametrize("invalid", [dict(lifetime_channel=64), dict(lifetime_channel=-2),
    dict(channel=-1), dict(trace="yes"), dict(projection="ab"), dict(lifetime_estimator="x"*33)])
def test_processing_update_rejection_rolls_back(invalid):
    state = ProcessingState()
    try:
        before = state.requested.snapshot()
        with pytest.raises((ValueError, TypeError)):
            state.requested.configure(accumulate=True, **invalid)
        after = state.requested.snapshot()
        import numpy as np
        np.testing.assert_array_equal(after.pop("fingerprint_mask"), before.pop("fingerprint_mask"))
        assert after == before
    finally:
        state.close()

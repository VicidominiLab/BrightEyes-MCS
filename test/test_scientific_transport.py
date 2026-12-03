"""Ownership and coherent previews across an actual spawn boundary."""

import multiprocessing as mp

import numpy as np
import pytest

from brighteyes_mcs.acquisition.scientific_state import ScientificState
from brighteyes_mcs.acquisition.scientific_preview import ScientificPreview


def publish_science(state, preview):
    with pytest.raises(RuntimeError):
        state.request.cancel(scientific=True)
    arrays = preview.allocate()
    for generation in range(20):
        arrays["image"].fill(2**60+generation)
        arrays["trace"].fill(generation)
        preview.publish(arrays, trace_position=generation % 8)
    preview.finish()
    state.progress.publish(main_samples=2**40, done=True)


def test_spawned_final_preview_is_coherent_and_owned_after_close():
    state = ScientificState()
    preview = ScientificPreview(dict(image=np.zeros((3, 4), dtype=np.uint64),
                                     trace=np.zeros((2, 8), dtype=np.int64)))
    worker = mp.get_context("spawn").Process(target=publish_science, args=(state, preview))
    try:
        worker.start()
        worker.join(10)
        assert worker.exitcode == 0
        assert state.progress.writer_pid == worker.pid
        assert state.progress.main_samples == 2**40
        with pytest.raises(RuntimeError):
            state.progress.publish(done=False)
        snapshot = preview.receive()
        assert preview.trace_position == 19 % 8
        np.testing.assert_array_equal(snapshot["image"], 2**60+19)
        np.testing.assert_array_equal(snapshot["trace"], 19)
    finally:
        if worker.is_alive():
            worker.terminate()
            worker.join(2)
        preview.close()
        state.close()
    np.testing.assert_array_equal(snapshot["image"], 2**60+19)


def test_skipped_preview_retains_its_own_trace_cursor_and_real_zero_counts():
    from types import SimpleNamespace
    from sharedbox import WouldBlock
    from brighteyes_mcs.acquisition.preview import PreviewRepository

    trace = np.zeros((2, 6), dtype=np.int64)
    trace[0] = np.arange(6)
    repository = PreviewRepository()
    repository.bind({"shared_trace": trace})
    channel = ScientificPreview({"shared_trace": trace})
    repository.channel = channel
    arrays = channel.allocate()
    arrays["shared_trace"][1, :3] = [11, 0, 13]
    try:
        channel.publish(arrays, trace_position=3)
        repository.refresh()
        assert repository.trace_position == 3
        assert channel.received_generation == 1
        published_ns = channel.published_ns
        assert published_ns > 0
        np.testing.assert_array_equal(trace[1, :3], [11, 0, 13])
        retained_sender = channel.sender

        def blocked(_item):
            raise WouldBlock

        channel.sender = SimpleNamespace(send_nowait=blocked)
        arrays["shared_trace"][1, 3:5] = [14, 15]
        try:
            channel.publish(arrays, trace_position=5)
        finally:
            channel.sender = retained_sender
        repository.refresh()
        assert repository.trace_position == 3
        assert channel.received_generation == 1
        assert channel.published_ns == published_ns
        np.testing.assert_array_equal(trace[1], [11, 0, 13, 0, 0, 0])
        channel.publish(arrays, trace_position=5)
        repository.refresh()
        assert repository.trace_position == 5
        assert channel.received_generation == 3
        assert channel.published_ns >= published_ns
        np.testing.assert_array_equal(trace[1, :5], [11, 0, 13, 14, 15])
        repository.bind({"shared_trace": np.zeros_like(trace)})
        assert repository.trace_position == 0
    finally:
        channel.close()


def test_invalid_progress_is_atomic_and_cancellation_is_sticky():
    state = ScientificState()
    try:
        before = state.progress.snapshot()
        with pytest.raises(ValueError):
            state.progress.publish(main_samples=4, aux_samples=2**63)
        assert state.progress.snapshot() == before
        state.request.cancel(scientific=True)
        state.request.cancel(preprocessing=True)
        state.request.cancel()
        assert state.request.cancel_scientific and state.request.cancel_preprocessing
    finally:
        state.close()

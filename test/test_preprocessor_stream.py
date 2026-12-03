"""Real NI-to-preprocessor-to-consumer streams preserve numerical word blocks."""

from concurrent.futures import ThreadPoolExecutor
import time

import numpy as np
import pytest

from brighteyes_mcs.acquisition.fifo_session import FifoSession
from brighteyes_mcs.acquisition.word_stream import WordStream
from brighteyes_mcs.acquisition.workers.detectors.spad.preprocessor import SpadDataPreProcess


def consume_words(channel, count):
    import queue
    blocks = []
    received = 0
    deadline = time.monotonic() + 15
    while received < count:
        assert time.monotonic() < deadline
        try:
            block = channel.receive_block(timeout=0.1)
        except queue.Empty:
            continue
        blocks.append(block)
        received += len(block)
    return np.concatenate(blocks)


@pytest.mark.parametrize("batch_words", [0, 200_000])
def test_spawned_preprocessor_keeps_large_words_exact(batch_words):
    source = FifoSession()
    source.begin_epoch(["stream_out_main"])
    destination = WordStream()
    worker = SpadDataPreProcess(source, {"stream_out_main": destination},
                               len_buffer=batch_words)
    worker.timeout = 0.05
    worker.start()
    words = np.arange(350_016, dtype=np.uint64) + 2**60
    try:
        with ThreadPoolExecutor(1) as threads:
            received = threads.submit(consume_words, destination, len(words))
            assert source.publish_packet("stream_out_main", words)
            np.testing.assert_array_equal(received.result(timeout=20), words)
        deadline = time.monotonic() + 3
        while worker.state.preprocessing.main_words != len(words):
            assert worker.is_alive() and time.monotonic() < deadline
            time.sleep(0.01)
        assert 0 < worker.state.preprocessing.main_last_words <= len(words)
    finally:
        source.pause()
        destination.cancel()
        worker.stop()
        source.close()
        destination.close()
    assert worker.exitcode == 0

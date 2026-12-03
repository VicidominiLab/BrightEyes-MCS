from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
import queue

import numpy as np

from brighteyes_mcs.acquisition.word_stream import WordStream


def produce(stream, size):
    try:
        values = np.arange(size, dtype=np.uint64)+2**63
        assert stream.send_block(values, timeout=20)
    finally:
        stream.close()


def test_burst_larger_than_ring_is_lossless_and_owned():
    stream, size = WordStream(), 3_000_000
    blocks = []
    try:
        with ProcessPoolExecutor(1, mp_context=mp.get_context("spawn")) as executor:
            future = executor.submit(produce, stream, size)
            received = 0
            while received < size:
                try:
                    block = stream.receive_block(timeout=0.1)
                except queue.Empty:
                    continue
                blocks.append(block)
                received += len(block)
            future.result(timeout=10)
        assert stream.pending_blocks() == 0
    finally:
        stream.close()
    np.testing.assert_array_equal(np.concatenate(blocks), np.arange(size, dtype=np.uint64)+2**63)


def test_cancel_before_reader_does_not_wait_for_readiness():
    stream = WordStream()
    try:
        stream.cancel()
        assert stream.send_block(np.arange(8, dtype=np.uint64)) is False
    finally:
        stream.close()

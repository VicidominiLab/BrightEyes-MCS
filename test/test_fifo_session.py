from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import multiprocessing as mp

import numpy as np

from brighteyes_mcs.acquisition.fifo_session import FifoSession, FIFOS


def initialize_sender(source):
    global persistent_source
    persistent_source = source


def publish_epoch(epoch):
    with ThreadPoolExecutor(2) as threads:
        jobs = [threads.submit(persistent_source.publish_packet, name,
                               np.arange(128, dtype=np.uint64)+epoch*1000+index*100)
                for index, name in enumerate(FIFOS)]
        return [job.result(timeout=10) for job in jobs]


def consume_epoch(source):
    try:
        packets = {}
        for _ in FIFOS:
            packets.update(source.receive_packet(timeout=10))
        return {name: values[0] for name, values in packets.items()}
    finally:
        source.close()


def test_persistent_sender_switches_epoch_and_reader_processes():
    source = FifoSession()
    context = mp.get_context("spawn")
    try:
        with ProcessPoolExecutor(1, mp_context=context, initializer=initialize_sender,
                                 initargs=(source,)) as sender:
            for epoch in range(3):
                source.begin_epoch(FIFOS)
                assert not source.readers_ready()
                with ProcessPoolExecutor(1, mp_context=context) as receiver:
                    result = receiver.submit(consume_epoch, source)
                    sent = sender.submit(publish_epoch, epoch)
                    received = result.result(timeout=15)
                    assert sent.result(timeout=10) == [True, True]
                for index, name in enumerate(FIFOS):
                    np.testing.assert_array_equal(received[name], np.arange(128)+epoch*1000+index*100)
                source.pause()
                assert not source.publication_enabled()
    finally:
        source.close()

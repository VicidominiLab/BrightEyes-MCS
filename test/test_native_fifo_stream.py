"""NI controller epochs using real native senders and application WordStreams."""

import time
from types import SimpleNamespace
from unittest.mock import MagicMock

import numpy as np
import pytest

from brighteyes_mcs.acquisition.fifo_session import FifoSession, FIFOS
from brighteyes_mcs.acquisition.ni_state import NiSessionState
from brighteyes_mcs.acquisition.workers.fpga import NiFpgaControlProcess
from brighteyes_mcs.acquisition import fifo as backend


def test_native_producer_handoff_matches_application_schema_and_restarts(monkeypatch):
    native = getattr(backend.nifpga_fast_fifo_recv, "NifpgaFastFifoRecvStreamBox", None)
    if native is None:
        pytest.skip("Streambox-enabled nifpga-fast-fifo-recv required")
    metadata = SimpleNamespace(signature="synthetic", fifos={
        name: SimpleNamespace(number=number) for name, number in zip(FIFOS, (7, 13), strict=True)})
    monkeypatch.setattr(backend.nifpga, "Bitfile", lambda path: metadata)
    opened = []

    def synthetic_reader(bitfile, **options):
        opened.append(options["fifo"])
        return native.synthetic(options["stream"], total_words=2**30,
            chunk_words=options["fifo_reading_buffer"], min_packet=options["min_packet"],
            stream_timeout_ms=options["stream_timeout_ms"])

    monkeypatch.setattr(backend.nifpga_fast_fifo_recv, "NifpgaFastFifoRecvStreamBox", synthetic_reader)
    source = FifoSession()
    state = NiSessionState(FIFOS, digital_chunk=2, analog_chunk=1)
    controller = NiFpgaControlProcess.__new__(NiFpgaControlProcess)
    controller.fifo_session, controller.state = source, state
    controller.bitfile, controller.ni_address = "synthetic", "synthetic"
    controller.requested_fifo_depth = 64
    controller.native_fifo_reader, controller.native_fifo_epoch = None, -1
    # Any accidental Python get-data/republish route fails this test.
    source.publish_packet = MagicMock(side_effect=AssertionError("Unexpected Python republishing"))
    try:
        for _ in range(2):
            source.begin_epoch(FIFOS)
            controller._update_native_streams()
            assert controller.native_fifo_reader is None  # No consumers yet.
            source.open_readers()
            deadline = time.monotonic()+5
            while state.status.fifo_epoch != source.manifest.epoch:
                controller._update_native_streams()
                assert time.monotonic() < deadline
                time.sleep(0.001)
            counts = dict.fromkeys(FIFOS, 0)
            while min(counts.values()) < 512:
                for name, (words, length) in source.receive_packet(timeout=2).items():
                    start = counts[name]
                    np.testing.assert_array_equal(words, np.arange(start, start+length, dtype=np.uint64)+2**60)
                    counts[name] += length
            source.pause()
            controller._update_native_streams()
            assert controller.native_fifo_reader is None
            assert state.status.fifo_epoch == -1
        assert opened == [7, 13, 7, 13]
        source.publish_packet.assert_not_called()
    finally:
        if controller.native_fifo_reader is not None:
            controller.native_fifo_reader.close()
        source.close()
        state.close()


def test_missing_native_feature_is_explicit(monkeypatch):
    monkeypatch.delattr(backend.nifpga_fast_fifo_recv, "NifpgaFastFifoRecvStreamBox", raising=False)
    with pytest.raises(RuntimeError, match=r"nifpga-fast-fifo-recv\[streambox\]>=0\.103\.0"):
        backend.require_native_stream_support()

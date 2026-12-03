"""RAW streaming durability, failure and ownership through real worker processes."""

import time
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pytest

from brighteyes_mcs.acquisition.fifo_session import FifoSession, FIFOS
from brighteyes_mcs.acquisition.raw_recording import RawRecording
from brighteyes_mcs.acquisition.workers.detectors.spad.raw_writer import SpadRawStreamWriterProcess


class FsyncFailureWriter(SpadRawStreamWriterProcess):
    def run(self):
        with patch("os.fsync", side_effect=OSError("simulated fsync failure")):
            super().run()


def recording_at(folder, words=350_016, fifos=FIFOS):
    return RawRecording(active_fifos=fifos, paths={name: str(folder / (name+".raw")) for name in fifos},
        expected_words={name: words for name in fifos}, frame_words={name: 16 for name in fifos}, z_frames=2)


def wait_ready(worker, recording):
    deadline = time.monotonic() + 10
    while not recording.progress.ready:
        assert worker.is_alive(), recording.progress.snapshot()
        assert not recording.progress.error, recording.progress.error
        assert time.monotonic() < deadline
        time.sleep(0.01)


def cleanup(worker, source, recording):
    source.pause()
    if worker.is_alive():
        recording.stop()
        worker.join(5)
    if worker.is_alive():
        worker.terminate()
        worker.join(2)
    source.close()
    recording.close()


def test_raw_stream_exact_data_and_completed_file_sizes(tmp_path):
    source = FifoSession()
    source.begin_epoch(FIFOS)
    recording = recording_at(tmp_path)
    worker = SpadRawStreamWriterProcess(source, recording)
    worker.start()
    try:
        wait_ready(worker, recording)
        assert not recording.progress.done
        with pytest.raises(RuntimeError, match="writer"):
            recording.progress.start()
        expected = np.arange(350_016, dtype=np.uint64) + 2**60
        for name in FIFOS:
            source.publish_packet(name, expected)
        worker.join(10)
        assert worker.exitcode == 0
        status = recording.progress.snapshot()
        assert status["done"] and status["success"] and status["phase"] == "complete"
        assert status["stop_reason"] == "expected_words_reached"
        for name, label in zip(FIFOS, ("main", "aux"), strict=True):
            np.testing.assert_array_equal(np.fromfile(tmp_path / (name+".raw"), dtype=np.uint64), expected)
            assert status[label+"_disk_bytes"] == status[label+"_bytes_written"] == len(expected)*8
    finally:
        cleanup(worker, source, recording)


@pytest.mark.parametrize("failure", ["existing", "fsync"])
def test_raw_file_failures_never_report_success(tmp_path, failure):
    source = FifoSession()
    source.begin_epoch([FIFOS[0]])
    recording = recording_at(tmp_path, words=32, fifos=[FIFOS[0]])
    path = tmp_path / (FIFOS[0]+".raw")
    if failure == "existing":
        path.write_bytes(b"earlier acquisition")
    worker_type = FsyncFailureWriter if failure == "fsync" else SpadRawStreamWriterProcess
    worker = worker_type(source, recording)
    worker.start()
    try:
        if failure == "fsync":
            wait_ready(worker, recording)
            source.publish_packet(FIFOS[0], np.arange(32, dtype=np.uint64))
        worker.join(10)
        assert worker.exitcode == 0
        status = recording.progress.snapshot()
        assert status["done"] and not status["success"] and status["phase"] == "failed"
        assert status["error"]
        if failure == "existing":
            assert not status["ready"]
            assert path.read_bytes() == b"earlier acquisition"
        else:
            assert "fsync" in status["error"]
    finally:
        cleanup(worker, source, recording)


def test_raw_stop_drains_queued_words_and_reports_incomplete(tmp_path):
    source = FifoSession()
    source.begin_epoch([FIFOS[0]])
    recording = recording_at(tmp_path, words=1000, fifos=[FIFOS[0]])
    worker = SpadRawStreamWriterProcess(source, recording)
    worker.start()
    try:
        wait_ready(worker, recording)
        expected = np.arange(100, dtype=np.uint64)
        source.publish_packet(FIFOS[0], expected)
        source.pause()
        recording.stop()
        worker.join(10)
        assert worker.exitcode == 0
        status = recording.progress.snapshot()
        assert status["done"] and not status["success"] and not status["error"]
        assert status["phase"] == "cancelled" and status["stop_reason"] == "stop_requested"
        assert status["main_disk_bytes"] == 800
        np.testing.assert_array_equal(np.fromfile(tmp_path / (FIFOS[0]+".raw"), dtype=np.uint64), expected)
    finally:
        cleanup(worker, source, recording)


def test_raw_counter_overflow_and_terminal_progress_are_atomic(tmp_path):
    recording = recording_at(tmp_path, words=1, fifos=[FIFOS[0]])
    try:
        recording.progress.record_packet(FIFOS[0], (2**63-1)//8, frame_words=16, z_frames=2)
        before = recording.progress.snapshot()
        with pytest.raises(OverflowError):
            recording.progress.record_packet(FIFOS[0], 1, frame_words=16, z_frames=2)
        assert recording.progress.snapshot() == before
        recording.progress.finish(main_disk_bytes=0, aux_disk_bytes=0, reason="stop_requested")
        with pytest.raises(RuntimeError, match="fresh"):
            recording.progress.mark_ready()
    finally:
        recording.close()


def test_raw_worker_crash_is_detected_without_fabricating_completion(tmp_path):
    from brighteyes_mcs.acquisition.manager import McsManager
    source = FifoSession()
    source.begin_epoch([FIFOS[0]])
    recording = recording_at(tmp_path, words=1000, fifos=[FIFOS[0]])
    worker = SpadRawStreamWriterProcess(source, recording)
    worker.start()
    try:
        wait_ready(worker, recording)
        worker.terminate()
        worker.join(5)
        assert not recording.progress.done
        manager = SimpleNamespace(raw_stream_mode=True, raw_recording=recording,
                                  raw_writer_process=worker, raw_writer_exitcode=None)
        assert "RAW writer failed" in McsManager.get_raw_error(manager)
    finally:
        cleanup(worker, source, recording)


def test_raw_zero_expected_words_wait_for_stop_and_new_epoch_starts_clean(tmp_path):
    source = FifoSession()
    try:
        for epoch in range(2):
            source.begin_epoch([FIFOS[0]])
            recording = recording_at(tmp_path / str(epoch), words=0, fifos=[FIFOS[0]])
            worker = SpadRawStreamWriterProcess(source, recording)
            worker.start()
            try:
                wait_ready(worker, recording)
                time.sleep(0.35)
                assert worker.is_alive() and not recording.progress.done
                assert recording.progress.main_words == 0
                source.pause()
                recording.stop()
                worker.join(5)
                assert worker.exitcode == 0
                assert recording.progress.done and not recording.progress.success
            finally:
                if worker.is_alive():
                    worker.terminate()
                    worker.join(2)
                recording.close()
    finally:
        source.close()


@pytest.mark.parametrize("channels,main_words", [(25, 14), (49, 56)])
def test_gui_progress_uses_words_for_each_fifo(channels, main_words):
    from brighteyes_mcs.acquisition.manager import McsManager
    manager = SimpleNamespace(raw_stream_mode=False, spad_channels=channels,
        scientific_state=SimpleNamespace(progress=SimpleNamespace(main_samples=7, aux_samples=7)))
    assert McsManager.getCurrentPreviewElement(manager, FIFOS[0]) == main_words
    assert McsManager.getCurrentPreviewElement(manager, FIFOS[1]) == 7


def test_raw_exit_failure_is_reported_even_after_file_finalization(tmp_path):
    from brighteyes_mcs.acquisition.manager import McsManager
    recording = recording_at(tmp_path, words=1, fifos=[FIFOS[0]])
    try:
        recording.progress.finish(main_disk_bytes=8, aux_disk_bytes=0,
                                  reason="expected_words_reached", success=True)
        manager = SimpleNamespace(raw_stream_mode=True, raw_recording=recording,
            raw_writer_process=SimpleNamespace(exitcode=17), raw_writer_exitcode=None)
        assert McsManager.get_raw_error(manager) == "RAW writer failed (17)"
    finally:
        recording.close()

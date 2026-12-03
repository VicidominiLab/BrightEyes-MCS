"""Lossless numerical FIFO recording with explicit SharedBox state."""

import multiprocessing as mp
import os
import queue

import numpy as np

from ....fifo_session import FIFOS
from ....raw_recording import prefix
from brighteyes_mcs.logging_setup import logged_worker, logger, set_debug


class RawStreamWriterProcess(mp.Process):
    def __init__(self, receiver, recording, debug=False):
        super().__init__(daemon=True)
        set_debug(debug)
        self.receiver = receiver
        self.recording = recording

    @logged_worker
    def run(self):
        progress = self.recording.progress
        config = self.recording.config.snapshot()
        active = [name for index, name in enumerate(FIFOS) if config["active_mask"] & (1 << index)]
        handles = {}
        reason, error = "stop_requested", ""
        try:
            progress.start()
            if self.recording.control.cancel_requested:
                return
            for fifo in active:
                filename = config[prefix(fifo)+"_path"]
                os.makedirs(os.path.dirname(os.path.abspath(filename)), exist_ok=True)
                # A new recording must never truncate an earlier acquisition.
                handles[fifo] = open(filename, "xb", buffering=8 * 1024 * 1024)
            self.receiver.open_readers()
            progress.mark_ready()
            idle = 0
            while True:
                try:
                    packet = self.receiver.receive_packet(timeout=0.1)
                except queue.Empty:
                    packet = None
                if packet is not None:
                    idle = 0
                    for fifo, (data, words) in packet.items():
                        if fifo not in handles:
                            raise RuntimeError(f"Received inactive RAW FIFO: {fifo}")
                        array = np.asarray(data)
                        if array.ndim != 1 or array.dtype != np.uint64 or words != array.size:
                            raise ValueError("RAW packets require one-dimensional uint64 words and exact lengths")
                        if words == 0:
                            continue
                        payload = array.tobytes(order="C")
                        if handles[fifo].write(payload) != len(payload):
                            raise OSError("Short write while recording RAW data")
                        progress.record_packet(fifo, words,
                            frame_words=config[prefix(fifo)+"_frame_words"], z_frames=config["z_frames"])
                else:
                    status = progress.snapshot()
                    complete = all(config[prefix(fifo)+"_expected_words"] > 0 and
                                   status[prefix(fifo)+"_words"] >= config[prefix(fifo)+"_expected_words"]
                                   for fifo in active)
                    if self.recording.control.cancel_requested or complete:
                        idle += 1
                        reason = "stop_requested" if self.recording.control.cancel_requested else "expected_words_reached"
                backlog = self.receiver.pending_blocks()
                progress.backlog(main=backlog if FIFOS[0] in active else 0,
                                 aux=backlog if FIFOS[1] in active else 0)
                if idle >= 3:
                    break
            for handle in handles.values():
                handle.flush()
                os.fsync(handle.fileno())
        except Exception as exception:
            error = str(exception) or repr(exception)
            reason = "error"
            logger.exception("RAW recording failed")
        finally:
            for handle in handles.values():
                try:
                    handle.close()
                except Exception as exception:
                    error = error or f"RAW close failed: {exception}"
                    reason = "error"
            disk = {name: 0 for name in FIFOS}
            for fifo in handles:
                try:
                    disk[fifo] = os.path.getsize(config[prefix(fifo)+"_path"])
                except OSError as exception:
                    error = error or f"RAW file inspection failed: {exception}"
                    reason = "error"
            status = progress.snapshot()
            exact = all(config[prefix(fifo)+"_expected_words"] > 0 and
                        disk[fifo] == status[prefix(fifo)+"_bytes_written"] and
                        status[prefix(fifo)+"_words"] == config[prefix(fifo)+"_expected_words"]
                        for fifo in active)
            if reason == "expected_words_reached" and not exact and not error:
                error = "RAW recording size differs from the requested word count"
                reason = "error"
            progress.finish(main_disk_bytes=disk[FIFOS[0]], aux_disk_bytes=disk[FIFOS[1]],
                            reason=reason, error=error, success=exact and not error)
            if progress.ready:
                self.receiver.finish_consumption()
            self.receiver.close()
            self.recording.close()

    def stop(self):
        self.recording.stop()


class SpadRawStreamWriterProcess(RawStreamWriterProcess):
    """SPAD-named raw FIFO stream writer."""

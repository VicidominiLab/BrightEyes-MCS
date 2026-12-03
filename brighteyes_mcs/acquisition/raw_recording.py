"""Per-recording RAW configuration, coordinator cancellation and writer progress."""

import os
import uuid
import weakref
from typing import Annotated

from sharedbox import Capacity, SharedBox

from .fifo_session import FIFOS
from .ipc_records import SessionControl


def prefix(fifo):
    return ("main", "aux")[FIFOS.index(fifo)]


class RawConfiguration(SharedBox):
    active_mask: int
    main_path: Annotated[str, Capacity(8192)]
    aux_path: Annotated[str, Capacity(8192)]
    main_expected_words: int
    aux_expected_words: int
    main_frame_words: int
    aux_frame_words: int
    z_frames: int


class RawProgress(SharedBox):
    writer_pid: int
    revision: int
    ready: bool
    done: bool
    success: bool
    phase: Annotated[str, Capacity(24)]
    error: Annotated[str, Capacity(4096)]
    stop_reason: Annotated[str, Capacity(64)]
    main_words: int
    aux_words: int
    main_bytes_written: int
    aux_bytes_written: int
    main_disk_bytes: int
    aux_disk_bytes: int
    main_last_words: int
    aux_last_words: int
    main_backlog: int
    aux_backlog: int
    main_z: int
    aux_z: int
    main_rep: int
    aux_rep: int
    last_packet_words: int

    @staticmethod
    def _claim(record):
        if record.writer_pid not in (0, os.getpid()):
            raise RuntimeError("Only the RAW writer may publish recording progress")
        if record.done:
            raise RuntimeError("A finalized RAW recording requires a fresh session")
        record.writer_pid = os.getpid()
        record.revision += 1

    def start(self):
        with self.locked() as record:
            self._claim(record)
            record.phase = "starting"

    def mark_ready(self):
        with self.locked() as record:
            self._claim(record)
            record.ready = True
            record.phase = "recording"

    def record_packet(self, fifo, words, *, frame_words, z_frames):
        name = prefix(fifo)
        if type(words) is not int or words <= 0:
            raise ValueError("RAW packet word count must be a positive integer")
        with self.locked() as record:
            self._claim(record)
            total = getattr(record, name+"_words") + words
            if total > (2**63-1)//8:
                raise OverflowError("RAW byte count exceeds signed 64-bit file offsets")
            setattr(record, name+"_words", total)
            setattr(record, name+"_bytes_written", total*8)
            setattr(record, name+"_last_words", words)
            frames = total // frame_words if frame_words > 0 else 0
            setattr(record, name+"_z", frames % z_frames)
            setattr(record, name+"_rep", frames // z_frames)
            record.last_packet_words = words

    def backlog(self, *, main, aux):
        with self.locked() as record:
            self._claim(record)
            record.main_backlog = main
            record.aux_backlog = aux

    def finish(self, *, main_disk_bytes, aux_disk_bytes, reason, error="", success=False):
        with self.locked() as record:
            self._claim(record)
            record.main_disk_bytes = main_disk_bytes
            record.aux_disk_bytes = aux_disk_bytes
            record.error = error.encode("utf-8", errors="backslashreplace")[:4096].decode("utf-8", errors="ignore")
            record.stop_reason = reason
            record.success = success and not error
            record.phase = "failed" if error else "complete" if success else "cancelled"
            record.done = True


def _release(config, control, progress, owner):
    for record in (config, control, progress):
        name = record.name
        record.close()
        if owner == os.getpid():
            type(record).unlink(name)


class RawRecording:
    def __init__(self, *, active_fifos, paths, expected_words, frame_words, z_frames):
        active = set(active_fifos)
        if not active or active.difference(FIFOS) or active != set(paths):
            raise ValueError("RAW recording requires one output for each active NI FIFO")
        if type(z_frames) is not int or z_frames < 1:
            raise ValueError("RAW z frame count must be positive")
        resolved = [os.path.normcase(os.path.abspath(os.fspath(paths[name]))) for name in active]
        if len(set(resolved)) != len(resolved):
            raise ValueError("RAW FIFOs require distinct output files")
        for name in active:
            for value in (expected_words[name], frame_words[name]):
                if type(value) is not int or not 0 <= value < 2**63:
                    raise ValueError("RAW expected word counts must be nonnegative signed 64-bit integers")
        self.owner = os.getpid()
        epoch = uuid.uuid4().hex
        created = []
        try:
            self.config = RawConfiguration.create("mcs-raw-config-"+epoch,
                active_mask=sum(1 << FIFOS.index(name) for name in active),
                main_path=os.fspath(paths.get(FIFOS[0], "")), aux_path=os.fspath(paths.get(FIFOS[1], "")),
                main_expected_words=expected_words.get(FIFOS[0], 0), aux_expected_words=expected_words.get(FIFOS[1], 0),
                main_frame_words=frame_words.get(FIFOS[0], 0), aux_frame_words=frame_words.get(FIFOS[1], 0),
                z_frames=z_frames)
            created.append(self.config)
            self.control = SessionControl.allocate("mcs-raw-control-"+epoch, epoch)
            created.append(self.control)
            self.progress = RawProgress.create("mcs-raw-progress-"+epoch,
                writer_pid=0, revision=0, ready=False, done=False, success=False, phase="waiting", error="",
                stop_reason="", main_words=0, aux_words=0, main_bytes_written=0, aux_bytes_written=0,
                main_disk_bytes=0, aux_disk_bytes=0, main_last_words=0, aux_last_words=0,
                main_backlog=0, aux_backlog=0, main_z=0, aux_z=0, main_rep=0, aux_rep=0, last_packet_words=0)
        except BaseException:
            for record in created:
                name = record.name
                record.close()
                type(record).unlink(name)
            raise
        self._finalize()

    def _finalize(self):
        self._finalizer = weakref.finalize(self, _release, self.config, self.control, self.progress, self.owner)

    def __getstate__(self):
        return dict(owner=self.owner, config=self.config, control=self.control, progress=self.progress)

    def __setstate__(self, values):
        self.__dict__.update(values)
        self._finalize()

    def stop(self):
        self.control.request(self.control.epoch, capture_enabled=False, cancel_requested=True)

    def close(self):
        self._finalizer()

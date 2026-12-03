"""Qt timer adapter for spawned process tasks; no Qt worker threads."""

from concurrent.futures import TimeoutError
from concurrent.futures.process import BrokenProcessPool
import queue
import logging
import time

from PySide6.QtCore import QObject, Signal, QTimer
from ...acquisition.flare_metrics import FlareMetrics
from ...acquisition.flare_worker import SnapshotReader


log = logging.getLogger(__name__)


class FlareJob(QObject):
    result = Signal(object, object)
    snapshot = Signal(object)
    finished = Signal()

    def __init__(self, function, parent):
        super().__init__(parent)
        self.function = function
        self.future = None
        self._reader = None
        self._completed = False
        self.metrics = FlareMetrics()
        self._last_poll = None
        self._last_metrics = time.monotonic()
        self._timer = QTimer(self)
        self._timer.setInterval(50)
        self._timer.timeout.connect(self._poll)

    def start(self):
        try:
            self.future = self.parent()._process_pool.submit(self.function)
            mailbox = self.function.arguments.get("snapshots")
            if mailbox is not None:
                self._reader = SnapshotReader(mailbox, self.future)
        except Exception as error:
            if isinstance(error, BrokenProcessPool):
                self.parent()._pool_failed = True
            self._start_error = str(error)
        self._timer.start()

    def isRunning(self):
        return not self._completed

    def _drain_snapshot(self):
        mailbox = self.function.arguments.get("snapshots")
        if mailbox is not None:
            try:
                if self._reader is not None:
                    snapshot, elapsed = self._reader.mailbox.get_nowait()
                    self.metrics.observe("snapshot_ipc_background", elapsed)
                else:
                    with self.metrics.measure("snapshot_ipc"):
                        snapshot = mailbox.get_nowait()
                with self.metrics.measure("render"):
                    if "snapshot_monotonic" in snapshot:
                        self.metrics.observe("snapshot_age", max(0, time.monotonic()-snapshot["snapshot_monotonic"]))
                    self.snapshot.emit(snapshot)
            except queue.Empty:
                pass

    def _poll(self):
        now = time.monotonic()
        if self._last_poll is not None:
            self.metrics.observe("event_loop_lateness", max(0, now - self._last_poll - 0.05))
        self._last_poll = now
        if self.metrics.enabled and now - self._last_metrics >= 1:
            log.info("Flare GUI metrics: %s", self.metrics.snapshot())
            self._last_metrics = now
        self.parent()._process_pool.poll()
        self._drain_snapshot()
        if self.future is not None and not self.future.done():
            return
        if self._reader is not None and not self._reader.finished.is_set():
            return
        value, error = None, getattr(self, "_start_error", None)
        if self.future is not None:
            try:
                value = self.future.result()
            except Exception as exception:
                if isinstance(exception, BrokenProcessPool):
                    self.parent()._pool_failed = True
                error = f"Flare worker failed: {exception}"
        # Completion can race the first mailbox read. Publish the final image
        # before announcing the result or starting the next preview frame.
        self._drain_snapshot()
        mailbox = self.function.arguments.get("snapshots")
        if mailbox is not None and hasattr(mailbox, "close"):
            mailbox.close()
        if error:
            log.warning("Flare worker task failed: %s", error)
        self._timer.stop()
        self._completed = True
        self.result.emit(value, error)
        self.finished.emit()

    def wait(self, milliseconds):
        started = time.monotonic()
        if self.future is not None:
            try:
                deadline = time.monotonic()+milliseconds/1000
                while not self.future.done() and time.monotonic() < deadline:
                    self.parent()._process_pool.poll()
                    time.sleep(0.01)
                self.future.result(timeout=0)
            except TimeoutError:
                if not self.future.done():
                    return False
            except Exception:
                pass
        if self._reader is not None:
            self._reader.thread.join(max(0, milliseconds / 1000 - (time.monotonic() - started)))
            if self._reader.thread.is_alive():
                return False
        mailbox = self.function.arguments.get("snapshots")
        if mailbox is not None and hasattr(mailbox, "close"):
            mailbox.close()
        return True

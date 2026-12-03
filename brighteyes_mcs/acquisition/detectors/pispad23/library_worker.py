"""Pull Rust-process microimages and publish the standard MCS preview arrays."""

import multiprocessing as mp
import os
import queue
import signal
import time
from ...configuration_stream import ConfigurationStream
from ...processing_requests import ProcessingState

from .state import PiWorkerState
from .microimage import MicroimagePreview
from ....logging_setup import logged_worker, logger
from ....storage.pispad23_microimage import MicroimageH5Writer
from ....storage.h5 import H5ManagerProcessClient


class LibraryMicroimageWorker(mp.Process):
    """A Rust subprocess receives/decodes; this worker consumes its FIFO.

    Configuration arrives after MCS prepares its workers, before SB/FPGA start.
    No Qt callbacks or local TCP preview server participate in data delivery.
    The library owns the executable's lifetime and shared-memory ring. Its
    native process launcher works inside this daemonic Python worker.
    """

    def __init__(self, width, height, batch_size, shared_objects=None, configuration=None,
                 *, snake=False, saving=None, mode="timestamp", processing_state=None):
        super().__init__(daemon=True)
        self.width, self.height = width, height
        self.batch_size = batch_size
        self.shared_objects = shared_objects
        self.configuration = dict(configuration or {})
        self.scientific_state = (shared_objects or {}).get("scientific_state")
        self.snake, self.saving = snake, saving
        self.mode = mode
        self.state = PiWorkerState()
        self.processing_state = processing_state if processing_state is not None else ProcessingState()
        self.configuration_stream = ConfigurationStream()
        self.startup_stream = ConfigurationStream()
        self.startup_stream.publish(dict(configuration=self.configuration, saving=saving, snake=snake,
            width=width, height=height, batch_size=batch_size, mode=mode))

    def __getstate__(self):
        # Startup documents travel through native streams, never process bootstrap.
        return dict(self.__dict__, configuration=None, saving=None)

    def __setstate__(self, values):
        self.__dict__.update(values)

    @property
    def is_connected(self):
        return self.state.progress.connected

    @property
    def has_finished(self):
        return self.state.progress.worker_done

    def configure(self, options):
        self.configuration_stream.publish(dict(options))

    def statistics(self):
        return self.state.progress.statistics()

    @property
    def error(self):
        return self.state.progress.error

    def _publish_status(self, status, *, worker_done=None):
        self.state.progress.publish(status, worker_done=worker_done)

    def stop(self):
        self.state.control.stop()

    def keep_alive(self):
        """Called by the GUI timer, never by a background keepalive thread."""
        self.state.control.pulse()

    def _publish_preview(self, preview, status):
        request = self.processing_state.requested.snapshot()
        preview.publish(request["channel_text"], mask=request["fingerprint_mask"][:25],
                        accumulate=request["accumulate"])
        status.update(frame=preview.frame, frame_dwells=preview.frame_dwells,
                      last_frame_dwells=preview.last_frame_dwells,
                      recent_dwells=len(preview.recent), total_dwells=preview.total_dwells)
        if self.shared_objects.get("preview_channel") is not None:
            position = self._trace.write(self.shared_objects["shared_trace"]) if self._trace is not None else 0
            self.shared_objects["preview_channel"].publish(self.shared_objects, trace_position=position)
        self._publish_status(status)

    @logged_worker
    def run(self):
        # The GUI owns Ctrl+C and requests stop through its supervisor. Native
        # writers must not be interrupted by a console signal in this process.
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        session = writer = preview = h5_client = None
        self._trace = None
        error = ""
        status = dict(state="starting", finished=False, armed=False, error="")
        natural = False
        try:
            startup = self.startup_stream.receive(timeout=10)
            self.configuration, self.saving = startup["configuration"], startup["saving"]
            while not self.state.control.stop_requested:
                try:
                    options = self.configuration_stream.receive(timeout=0.05)
                    break
                except queue.Empty:
                    continue
            else:
                return
            from brighteyes_pispad import AcquisitionConfig, AcquisitionSession

            if options.get("mode", "timestamp") != self.mode:
                raise ValueError("PI SPAD23R worker mode and acquisition configuration differ")

            if self.mode == "intensity":
                options["output"] = None
            if self.saving is not None:
                saving = dict(self.saving)
                if self.mode == "intensity" and options.get("intensity_dwell_us", 0) > 0:
                    saving["dwell_seconds"] = options["intensity_dwell_us"] * 1e-6
                queues = self.shared_objects or {}
                if queues.get("storage_service") is None:
                    raise RuntimeError("PI microimage saving requires the standard MCS HDF5 writer process")
                h5_client = H5ManagerProcessClient(queues["storage_service"], role="pi")
                writer = MicroimageH5Writer(width=self.width, height=self.height,
                                           snake=self.snake, manager=h5_client, **saving)
            if self.shared_objects is not None:
                channel = self.shared_objects.get("preview_channel")
                if channel is not None:
                    self.shared_objects.update(channel.allocate())
                preview = MicroimagePreview(self.width, self.height, snake=self.snake,
                                            shared_objects=self.shared_objects)
                timing = self.shared_objects.get("pi_trace_timing")
                if channel is not None and timing is not None:
                    from .trace import PiTrace
                    dwell = self.configuration["time_resolution"] * 1e-6
                    for name in ("timebins_per_pixel", "circ_points", "circ_repetition"):
                        dwell *= self.configuration[name]
                    if self.mode == "intensity" and options.get("intensity_dwell_us", 0) > 0:
                        dwell = options["intensity_dwell_us"] * 1e-6
                    self._trace = PiTrace(timing, dwell)
            session = AcquisitionSession(AcquisitionConfig(**options)).start()
            heartbeat = -1
            if self.configuration.get("software_trigger_enabled", False):
                if self.scientific_state is not None:
                    self.scientific_state.progress.publish(software_trigger_worker_ready=True)
            last_publish = 0
            sequence = 0
            processed_frames = 0
            profile = os.environ.get("MCS_PI_PROFILE") == "1"
            sample_start = time.perf_counter()
            sample_sequence = sample_native = 0
            read_time = storage_time = preview_time = trace_time = publish_time = 0.0
            while not self.state.control.stop_requested:
                current_heartbeat = self.state.control.heartbeat
                if current_heartbeat != heartbeat:
                    session.keep_alive()
                    heartbeat = current_heartbeat
                # Sample completion BEFORE reading: finished=True then guarantees
                # no producer can append another native tail after an empty read.
                started = time.perf_counter()
                native = session.statistics()
                batch = session.read_microimages(self.batch_size, timeout=0.01)
                read_done = time.perf_counter()
                trace_enabled = self._trace is not None and self._trace.update_selection(
                    self.processing_state.requested.snapshot()
                )
                if writer is not None:
                    writer.consume_batch(batch)
                storage_done = time.perf_counter()
                if preview is not None and len(batch):
                    accepted, completed = preview.consume_batch(batch)
                    if completed:
                        processed_frames += completed
                        if self.scientific_state is not None:
                            self.scientific_state.progress.publish(
                                software_trigger_frames_stream_out_main=processed_frames
                            )
                preview_done = time.perf_counter()
                if trace_enabled and len(batch):
                    self._trace.append(batch["counts"][accepted])
                trace_done = time.perf_counter()
                sequence += len(batch)
                if native.get("runs_started", 0):
                    self.state.progress.publish({}, connected=True)
                    if self.configuration.get("software_trigger_enabled", False):
                        if self.scientific_state is not None:
                            self.scientific_state.progress.publish(software_trigger_receiver_ready=native["runs_started"])
                if native.get("device_overflows", 0):
                    raise ValueError("PI SPAD23R device FIFO overflow; timestamp data may be incomplete")
                pending = max(0, native.get("microimages", 0) - sequence) if preview is not None else 0
                status = dict(native, sequence=sequence, available=pending, local_pending=0,
                              pending_dwells=pending, capacity=options["microimage_capacity"])
                # Keep GUI readiness fresh even while the plot publish is throttled.
                self._publish_status(dict(status, finished=False))
                if time.monotonic() - last_publish >= 0.05:
                    if preview is not None:
                        self._publish_preview(preview, status)
                    last_publish = time.monotonic()
                if profile:
                    now = time.perf_counter()
                    read_time += read_done - started
                    storage_time += storage_done - read_done
                    preview_time += preview_done - storage_done
                    trace_time += trace_done - preview_done
                    publish_time += now - trace_done
                    interval = now - sample_start
                    if interval >= 1 or (native["finished"] and not len(batch)):
                        produced = native.get("microimages", 0)
                        logger.info(
                            "PI %s %.2fs: %.0f decoded/s %.0f consumed/s pending=%d "
                            "queue_full_waits=%d | ms read/wait=%.1f storage=%.1f "
                            "preview=%.1f trace=%.1f status/publish=%.1f",
                            self.mode, interval, (produced - sample_native) / interval,
                            (sequence - sample_sequence) / interval, pending,
                            native.get("queue_full_waits", 0), 1000 * read_time,
                            1000 * storage_time, 1000 * preview_time, 1000 * trace_time,
                            1000 * publish_time,
                        )
                        sample_start, sample_sequence, sample_native = now, sequence, produced
                        read_time = storage_time = preview_time = trace_time = publish_time = 0.0
                if native["finished"] and not len(batch):
                    session.wait()
                    natural = native["state"] == "complete"
                    break
        except Exception as exception:
            error = str(exception)
            logger.exception("PI SPAD23R library acquisition failed")
        finally:
            if session is not None:
                session.request_stop()
                try:
                    final = session.wait(timeout=10)
                    status.update(final)
                except Exception as exception:
                    error = error or str(exception)
                # wait() raises for a failed run. Still retain the final native
                # abort outcome/counters rather than the last healthy snapshot.
                try:
                    status.update(session.statistics())
                except Exception as exception:
                    error = error or str(exception)
            if writer is not None:
                try:
                    complete = writer.close(finished=natural and not self.state.control.stop_requested,
                                            error=error)
                    if natural and not complete and not error:
                        error = "PI SPAD23R HDF5 acquisition incomplete; missing pixels are marked invalid"
                except Exception as exception:
                    error = error or f"PI SPAD23R HDF5 close failed: {exception}"
            if h5_client is not None:
                try:
                    h5_client.shutdown()
                except Exception as exception:
                    error = error or f"MCS HDF5 writer shutdown failed: {exception}"
            if preview is not None:
                try:
                    self._publish_preview(preview, status)
                except Exception as exception:
                    error = error or f"PI SPAD23R final preview publication failed: {exception}"
            self.startup_stream.close()
            self.configuration_stream.close()
            status.update(finished=True, armed=False, error=error,
                          state="failed" if error else "complete" if natural else "interrupted")
            if self.shared_objects is not None and self.shared_objects.get("preview_channel") is not None:
                self.shared_objects["preview_channel"].finish()
            self._publish_status(status, worker_done=True)
            if self.scientific_state is not None:
                self.scientific_state.progress.publish(done=natural and not error, draining=True, error=error)

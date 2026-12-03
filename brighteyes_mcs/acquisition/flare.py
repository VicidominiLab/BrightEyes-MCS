"""Finite Flare acquisition with independent reception, control and rendering."""

import logging
from contextlib import ExitStack, nullcontext
import queue
import socket
import threading
import time

import numpy as np

from .detectors.flare.config import check_transport, total_bins, validate_configuration, stream_parameters
from .detectors.flare.decoder import FlareDecoder
from .detectors.flare import v19
from .flare_trace import FlareTrace, records_per_trace_bin
from .flare_metrics import FlareMetrics
from .detectors.flare.dfd import (
    is_dfd, validate_accepted, FlareDfdDecoder, DfdPreview, reference_configuration, REFERENCE_METADATA,
)
from ..hardware.flare import FlareClient, FlareError
from ..storage.flare import FlareRecording


log = logging.getLogger(__name__)
STATUS_POLL_SECONDS = 5.0


def _preview_snapshot_interval(image, dfd):
    """Bound full-resolution preview copying/IPC independently of scan rate."""
    # DFD sends intensity plus three-channel float64 HCL and uint64 RGB.
    # Leave processing/transport headroom instead of sending every large
    # image at the small-image refresh rate (14 MB per frame at 500 x 500).
    snapshot_bytes = image.nbytes * (7 if dfd else 1)
    return max(0.2 if dfd else 0.1, snapshot_bytes / (32 * 1024 * 1024))


def _update_preview_image(image, sums, start_bin, bins_per_pixel):
    """Replace visited pixels, retaining the preceding frame elsewhere."""
    indices = np.arange(start_bin, start_bin + len(sums), dtype=np.uint64)
    pixel = indices // bins_per_pixel
    frame_size = image.size
    frame = pixel // frame_size
    for frame_index in np.unique(frame):
        selected = frame == frame_index
        local = pixel[selected] % frame_size
        # A TCP batch can start midway through a pixel. Clear only when its
        # first timebin arrives, then accumulate all of that pixel's bins.
        fresh = local[indices[selected] % bins_per_pixel == 0]
        image[fresh // image.shape[1], fresh % image.shape[1]] = 0
        np.add.at(image, (local // image.shape[1], local % image.shape[1]), sums[selected])


def receiver_address(settings):
    if settings.receiver_host:
        return settings.receiver_host
    # Route lookup occurs only for an explicitly selected Flare acquisition.
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as route:
        route.connect((settings.host, settings.port))
        return route.getsockname()[0]


class FlareAcquisition:
    def __init__(
        self,
        settings,
        configuration,
        *,
        filename=None,
        raw_only=False,
        on_snapshot=None,
        initial_image=None,
        initial_preview=None,
        live_controls=None,
        client_factory=FlareClient,
        external_timing=False,
    ):
        self.settings = settings.validate()
        if settings.mode != "master":
            raise FlareError(
                "Slave acquisition is unavailable until Flare firmware supports NI external timing"
            )
        self.configuration = validate_configuration(configuration)
        self.dfd = is_dfd(self.configuration)
        self.external_timing = external_timing
        if external_timing and (self.dfd or self.configuration["bins_per_pixel"] != 1
                                or self.configuration.get("circular_scan_enable")):
            raise ValueError("External Flare capture requires intensity raster with one bin per pixel")
        self.filename = filename
        self.raw_only = raw_only
        self.on_snapshot = on_snapshot or (lambda snapshot: None)
        self.client_factory = client_factory
        self.live_controls = live_controls
        self.cancel = threading.Event()
        self.session_control = None
        self.received_bytes = 0
        self._receiver_error = None
        self._eof = threading.Event()
        self._stop_receiver = threading.Event()
        self.display_channels = None
        self.display_state = None
        shape = (self.configuration["lines"], self.configuration["pixels"])
        self._image = (
            np.array(initial_image, dtype=np.uint64, copy=True)
            if initial_image is not None and initial_image.shape == shape
            else np.zeros(shape, dtype=np.uint64)
        )
        self._initial_preview = (
            initial_preview or {}
            if initial_image is not None and initial_image.shape == shape else {}
        )

    def stop(self):
        # The acquisition worker owns commands. UI cancellation never blocks Qt.
        self.cancel.set()

    def _cancel_requested(self):
        return self.cancel.is_set() or (
            self.session_control is not None and self.session_control.cancel_requested
        )

    def run(self):
        metrics = FlareMetrics()
        client = self.client_factory(self.settings)
        log_throughput = None
        recording = None
        decoder = None
        fingerprint_saturation = np.zeros(0)
        count_bits = 32
        listener = connection = thread = None
        poll_thread = None
        stop_poll = threading.Event()
        poll_results = queue.Queue(maxsize=1)
        configuration_guard = ExitStack()
        metadata = {
            "complete": False,
            "result": "partial",
            "configurationGUI": getattr(self, "gui_metadata", {}),
        }
        started = False
        hardware_touched = False
        chunks = queue.Queue(maxsize=64)
        try:
            metadata["discovery"] = client.discover()
            if self.dfd:
                client.check_acquisition_support(dfd=True)
            else:
                client.check_acquisition_support()
            client.require_idle()
            modern = v19.supported(client.firmware)
            if "dma1_stream_enable" in self.configuration and not modern:
                raise FlareError("Firmware no longer advertises multi-DMA ABI 3; reconnect and reconfigure")
            if modern and "dma1_stream_enable" not in self.configuration:
                # Direct API callers must supply the same explicit selection as the GUI.
                self.configuration = v19.configure(self.configuration, {}, client.firmware)
                validate_configuration(self.configuration)
            if modern:
                v19.validate_widths(self.configuration, client.firmware)
            sync_fields = {}
            if self.external_timing:
                from .detectors.flare.sync import SyncSettings
                sync_fields = SyncSettings(scan_enable=0, sync_external_enable=1).configuration(client)
            check_transport(self.configuration, client.firmware["clock_hz"], self.settings)
            if self._cancel_requested():
                raise InterruptedError("Flare acquisition cancelled before configuration")
            # GUI writes wait in their own worker while reset/configuration runs.
            # Restore the latest requests after reset, including laser enables.
            if self.live_controls:
                configuration_guard.enter_context(self.live_controls.io_lock)
            with self.live_controls.io_lock if self.live_controls else nullcontext():
                if self.live_controls:
                    self.live_controls.begin_run()
                initial_registers = client.read_all()
                requested = dict(self.configuration)
                if self.dfd:
                    requested = reference_configuration(requested, client.firmware)
                if self.dfd or modern:
                    if "detector_enable" in initial_registers:
                        requested["physical_mask"] = [
                            int(initial_registers["detector_enable"]) & (0x1ffffff if requested["channels"] == 25 else 0xffffffff),
                            int(initial_registers.get("detector_enable_high", 0)) & (0 if requested["channels"] == 25 else 0x1ffff),
                        ]
                    if "detector_fpga_holdoff_cycles" in initial_registers:
                        requested["detector_fpga_holdoff_cycles"] = int(initial_registers["detector_fpga_holdoff_cycles"])
                if modern and not self.dfd and self.live_controls:
                    desired = self.live_controls.requested()
                    requested.setdefault("laser_enable_mask", sum(
                        1 << i for i in range(4) if desired.get(f"laser_{i + 1}_enable", 0)
                    ))
                if self.external_timing:
                    requested.update(sync_fields, laser_enable_mask=0)
                hardware_touched = True
                response = client.configure(requested)
                accepted = (v19.validate_accepted(requested, response, client.firmware["clock_hz"]) if modern else
                            validate_accepted(requested, response, client.firmware["clock_hz"])
                            if self.dfd else validate_configuration(response))
                if self.dfd:
                    advertised = client.firmware.get("supported_dfd_formats", ["DFD1"])
                    if accepted["stream_format"] not in advertised:
                        raise FlareError("Accepted DFD format was not advertised by the device")
                    if (client.firmware.get("board_capabilities", 0) & 0x400 and
                        accepted["reference_histogram_counting"] != "first_then_every_nth_raw_reference_edge"):
                        raise FlareError("Accepted reference counting disagrees with advertised decimation support")
                if not modern and not self.dfd and accepted != self.configuration:
                    raise FlareError("Flare accepted settings differ from the requested scan")
                detector_settings = {}
                for name in ("detector_enable", "detector_enable_high", "detector_fpga_holdoff_cycles"):
                    if not modern and not self.dfd and name in initial_registers:
                        detector_settings[name] = client.write_register(name, initial_registers[name])["value"]
                if self.live_controls and not self.dfd and not modern:
                    self.live_controls.apply(client, restore=True)
                if modern and self.live_controls:
                    self.live_controls.discard_pending()
                size, dwell, packet = stream_parameters(accepted)
                metadata.update(
                    configuration=accepted,
                    firmware=dict(client.firmware),
                    registers=client.read_all(),
                    mode=self.settings.mode,
                    detector_settings=detector_settings,
                    requested_configuration=requested,
                    bin_bytes=size,
                )
                if self.external_timing:
                    metadata["timing_source"] = "external"
                    metadata["dwell_is_nominal"] = True
            if self.filename:
                recording = FlareRecording(self.filename, accepted, raw_only=self.raw_only)
            listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                listener.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4 * 1024 * 1024)
            except OSError as error:
                log.warning("Could not enlarge Flare TCP receive buffer: %s", error)
            listener.bind((self.settings.bind_host, self.settings.receiver_port))
            listener.listen(1)
            listener.settimeout(0.2)
            host = receiver_address(self.settings)
            destination = {
                "host": host, "port": listener.getsockname()[1],
                "buffer_seconds": self.settings.buffer_seconds,
                "timeout_seconds": self.settings.timeout_seconds,
            }
            metadata["stream_settings"] = (client.stream_settings(
                destination, stream="dfd" if self.dfd else "intensity",
            ) if modern else client.stream_settings(destination))
            clock_hz = client.firmware["clock_hz"]
            inactivity = max(
                10,
                5
                + 1.25
                * min(total_bins(accepted), 32 * packet)
                * dwell
                / clock_hz,
            )

            def receive():
                nonlocal connection
                raw = None
                pending = bytearray()
                last_dispatch = time.monotonic()

                def dispatch():
                    nonlocal last_dispatch
                    if not pending:
                        return
                    payload = bytes(pending)
                    deadline = time.monotonic() + self.settings.timeout_seconds
                    while not self._stop_receiver.is_set():
                        try:
                            # A transient backlog applies TCP backpressure
                            # instead of immediately discarding the capture.
                            chunks.put(payload, timeout=0.05)
                            break
                        except queue.Full:
                            if time.monotonic() >= deadline:
                                raise FlareError(
                                    "Flare processing queue filled; capture is incomplete"
                                ) from None
                    pending.clear()
                    last_dispatch = time.monotonic()

                try:
                    if recording:
                        raw = open(recording.raw_path, "xb")
                    deadline = (
                        time.monotonic()
                        + self.settings.http_timeout_seconds
                        + self.settings.timeout_seconds
                    )
                    while not self._stop_receiver.is_set():
                        try:
                            connection, _ = listener.accept()
                            break
                        except socket.timeout:
                            if time.monotonic() > deadline:
                                raise TimeoutError(
                                    "Flare did not connect to the GUI listener"
                                ) from None
                    if connection is None:
                        return
                    log.info("Flare TCP receive buffer: %d bytes", connection.getsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF))
                    connection.settimeout(0.05)
                    last_data = time.monotonic()
                    while not self._stop_receiver.is_set():
                        try:
                            chunk = connection.recv(262144)
                        except socket.timeout:
                            dispatch()
                            if time.monotonic() - last_data > inactivity:
                                raise TimeoutError("Flare source inactivity timeout") from None
                            continue
                        if not chunk:
                            dispatch()
                            self._eof.set()
                            break
                        last_data = time.monotonic()
                        self.received_bytes += len(chunk)
                        if raw:
                            if raw.write(chunk) != len(chunk):
                                raise OSError("Short write to the Flare raw file")
                        pending.extend(chunk)
                        if len(pending) >= 262144 or time.monotonic() - last_dispatch >= 0.05:
                            dispatch()
                except Exception as error:
                    if not self._stop_receiver.is_set():
                        self._receiver_error = error
                finally:
                    if raw:
                        try:
                            raw.close()
                        except Exception as error:
                            self._receiver_error = error

            thread = threading.Thread(target=receive, name="Flare receiver", daemon=True)
            thread.start()
            if self._cancel_requested():
                raise InterruptedError("Flare acquisition cancelled before start")
            # A lost START response still requires failure cleanup; never retry START.
            with self.live_controls.io_lock if self.live_controls else nullcontext():
                started = True
                stream = client.command("start")
            configuration_guard.close()
            metadata["stream"] = stream
            metadata["stream_id"] = stream["id"]
            metadata["run_id"] = stream["run_id"] if modern else client.read_register("run_id")["value"]
            if modern:
                v19.validate_stream(stream, accepted)
            if self.external_timing:
                self.on_snapshot({"image": self._image.copy(), "waiting_for_external_timing": True})
            if self.dfd and not modern and any(stream.get(key) != accepted[key] for key in (
                "stream_format", "stream_format_version", "record_bytes", "stream_channels", "histogram_bins",
                "total_records", "total_bytes", "reference_channel_index", "detector_channels",
                "extra_channel_index", "extra_channel_count", "extra_channel_physical_io",
                "padded_channels", "padding_channel_indices", "channel_roles", "excitation_alignment_generation",
            ) if key in accepted):
                raise FlareError("Started Flare DFD stream disagrees with its accepted layout")
            if self.dfd and not modern and client.firmware.get("board_capabilities", 0) & 0x400:
                if any(stream.get(key) != accepted[key] for key in REFERENCE_METADATA):
                    raise FlareError("Started Flare reference decimation disagrees with accepted configuration")
            if recording:
                recording.checkpoint(metadata)
            decoder = (FlareDfdDecoder if self.dfd else FlareDecoder)(accepted, metadata["run_id"])
            image = self._image
            displayed_channels = self._initial_preview.get("display_channels", self.display_channels)
            dfd_preview = DfdPreview(
                accepted, image, initial_hcl=self._initial_preview.get("hcl_image"),
                defer_lifetime=True,
                initial_rgb=self._initial_preview.get("rgb_image"), selection=displayed_channels,
                lifetime_estimator=self._initial_preview.get("lifetime_estimator", "circular"),
                initial_trace=self._initial_preview,
            ) if self.dfd else None
            fingerprint = np.zeros(accepted["channels"], dtype=np.uint64)
            fingerprint_saturation = np.zeros_like(fingerprint)
            count_bits = accepted.get("count_bits", 16 if self.dfd and not modern else 32)
            count_limit = (1 << count_bits) - 1
            trace = FlareTrace(self._initial_preview.get("trace_state"))
            display = {}
            last_display_update = float("-inf")
            trace_reset_generation = self._initial_preview.get(
                "trace_reset_generation", dfd_preview.trace_reset_generation if self.dfd else 0,
            )
            expected_bytes = total_bins(accepted) * size
            last_snapshot = 0.0
            snapshot_interval = _preview_snapshot_interval(image, self.dfd)
            required_rate = size * clock_hz / dwell
            processing_seconds = 0.0
            stats_started = time.monotonic()
            last_stats = stats_started
            max_backlog = 0
            log.info("Flare input requires %.1f MB/s; full-resolution preview interval %.3f s",
                     required_rate / 1e6, snapshot_interval)

            def log_throughput():
                decoded_bytes = decoder.index * size
                log.info(
                    "Flare throughput: received %.1f MB, decoded %.1f MB, host backlog %.1f MB "
                    "(maximum %.1f MB), queue %d/%d, processing capacity %.1f MB/s, required %.1f MB/s",
                    self.received_bytes / 1e6, decoded_bytes / 1e6,
                    max(0, self.received_bytes - decoded_bytes) / 1e6,
                    max_backlog / 1e6, chunks.qsize(), chunks.maxsize,
                    decoded_bytes / max(processing_seconds, 1e-9) / 1e6, required_rate / 1e6,
                )
            status = {}

            def poll_status():
                # Use an independent HTTP session: a slow control request must
                # never prevent the decoder from draining received data.
                poll_client = self.client_factory(self.settings)
                try:
                    # Short captures need no heartbeat. TCP reception and its
                    # inactivity timeout detect stalls between these checks.
                    while not stop_poll.wait(STATUS_POLL_SECONDS):
                        try:
                            sample = (poll_client.status(), None)
                        except Exception as error:
                            sample = (None, error)
                        try:
                            poll_results.get_nowait()
                        except queue.Empty:
                            pass
                        poll_results.put_nowait(sample)
                        if sample[1] is not None:
                            break
                finally:
                    poll_client.close()

            poll_thread = threading.Thread(target=poll_status, name="Flare status", daemon=True)
            poll_thread.start()
            while True:
                if self._cancel_requested():
                    raise InterruptedError("Flare acquisition cancelled")
                if self._receiver_error:
                    raise self._receiver_error
                try:
                    chunk = chunks.get(timeout=0.05)
                except queue.Empty:
                    if not thread.is_alive() and chunks.empty():
                        break
                    chunk = b""
                # Under load amortize decode and HDF5/window writes over data
                # already received. Never wait to fill a batch at low rates.
                parts = [chunk]
                batch_bytes = len(chunk)
                while batch_bytes < 4 * 1024 * 1024:
                    try:
                        pending_chunk = chunks.get_nowait()
                    except queue.Empty:
                        break
                    parts.append(pending_chunk)
                    batch_bytes += len(pending_chunk)
                if len(parts) > 1:
                    chunk = b"".join(parts)
                index = decoder.index
                processing_started = time.monotonic()
                with metrics.measure("decode"):
                    counts = decoder.feed(chunk)
                saving_started = time.monotonic()
                if recording:
                    if modern and self.dfd:
                        recording.append(index, counts, windows=decoder.windows)
                    else:
                        recording.append(index, counts)
                metrics.observe("hdf5", time.monotonic() - saving_started)
                preview_started = time.monotonic()
                if len(counts):
                    now = time.monotonic()
                    if self.display_state is not None and now - last_display_update >= 0.1:
                        # Typed IPC settings or an in-process settings source
                        # used by standalone integrations. Never read per packet.
                        display = (self.display_state.read() if hasattr(self.display_state, "read")
                                   else self.display_state.copy())
                        last_display_update = now
                    generation = display.get("trace_reset_generation", 0)
                    if generation != trace_reset_generation:
                        trace.reset()
                        trace.elapsed = 0.0
                        if self.dfd:
                            dfd_preview.hist_sum.fill(0)
                            dfd_preview.hist_records = 0
                            dfd_preview.hist_seconds = 0.0
                            dfd_preview.trace_reset_generation = generation
                        trace_reset_generation = generation
                    selection = display.get("channels", self.display_channels)
                    if selection != displayed_channels:
                        image.fill(0)
                        trace.reset()
                        displayed_channels = selection
                    sums = dfd_preview.update(
                        counts, index, selection,
                        lifetime_estimator=display.get("lifetime_estimator", "circular"), **(
                            {"windows": decoder.windows} if modern else {}
                        ),
                    ) if self.dfd else (
                        counts.sum(axis=1, dtype=np.uint64)
                        if selection is None
                        else counts[:, selection].sum(axis=1, dtype=np.uint64)
                    )
                    if not self.dfd:
                        _update_preview_image(image, sums, index, accepted["bins_per_pixel"])
                    fingerprint += (counts[:, :, :accepted["channels"]].sum(axis=(0, 1), dtype=np.uint64)
                                    if self.dfd else counts.sum(axis=0, dtype=np.uint64))
                    physical_counts = counts[..., :accepted["channels"]]
                    fingerprint_saturation += (physical_counts >= count_limit).sum(
                        axis=(0, 1) if self.dfd else 0, dtype=np.uint64,
                    )
                    durations = (
                        np.asarray([w.last_tick - w.first_tick for w in decoder.windows]) / clock_hz
                        if self.dfd and modern else dwell / clock_hz
                    )
                    trace_bin_seconds = display.get("trace_bin_seconds", 0.01)
                    trace.update(
                        sums, durations, trace_bin_seconds,
                        display.get("trace_history_seconds", 300.0),
                        records_per_bin=(records_per_trace_bin(trace_bin_seconds, dwell / clock_hz)
                                         if self.dfd else None),
                    )
                metrics.observe("preview_processing", time.monotonic() - preview_started)
                now = time.monotonic()
                processing_seconds += now - processing_started
                max_backlog = max(max_backlog, self.received_bytes - decoder.index * size)
                if now - last_stats >= 1.0:
                    log_throughput()
                    if metrics.enabled:
                        log.info("Flare stage metrics: %s", metrics.snapshot())
                    last_stats = now
                try:
                    sample, poll_error = poll_results.get_nowait()
                except queue.Empty:
                    sample = None
                    poll_error = None
                if poll_error is not None:
                    raise poll_error
                if sample is not None:
                    status = sample
                    active = status.get("stream") or {}
                    if v19.count_overflow(status):
                        raise FlareError(f"Flare {count_bits}-bit count overflow; acquisition is incomplete. Reset and reconfigure.")
                    if active.get("id") != stream["id"]:
                        raise FlareError("Flare stream identity changed during acquisition")
                    if any(active.get(key, 0) for key in ("stream_error", "acquisition_error")):
                        raise FlareError(f"Flare delivery failed: {active}")
                if now - last_snapshot >= snapshot_interval:
                    copying_started = time.monotonic()
                    self.on_snapshot(
                        {
                            "snapshot_monotonic": time.monotonic(),
                            "image": image.copy(),
                            "fingerprint": fingerprint.copy(),
                            "fingerprint_saturation": fingerprint_saturation.copy(),
                            "count_bits": count_bits,
                            "saturation_samples": decoder.index * (91 if self.dfd else 1),
                            **trace.snapshot(),
                            "bins": decoder.index,
                            "total_bins": decoder.expected_bins,
                            "receiver_bytes": self.received_bytes,
                            "expected_bytes": expected_bytes,
                            "status": status,
                            "firmware": dict(client.firmware),
                            "bin_seconds": dwell / clock_hz,
                            "dma_packet_bins": packet,
                            "display_channels": displayed_channels,
                            **(dfd_preview.snapshot() if self.dfd else {}),
                        }
                    )
                    metrics.observe("snapshot_copy_publish", time.monotonic() - copying_started)
                    processing_seconds += time.monotonic() - copying_started
                    last_snapshot = now
            if not self._eof.is_set() or self.received_bytes != expected_bytes:
                raise FlareError("Flare EOF/byte count validation failed")
            decoder.finish()
            log_throughput()
            deadline = time.monotonic() + self.settings.http_timeout_seconds
            while True:
                status = client.status()
                final = status.get("stream") or {}
                if (
                    final.get("complete")
                    or time.monotonic() >= deadline
                    or final.get("stream_error")
                    or final.get("acquisition_error")
                ):
                    break
                if self.cancel.wait(0.5) or self._cancel_requested():
                    raise InterruptedError("Flare acquisition cancelled")
            metadata["final_status"] = status
            if v19.count_overflow(status):
                raise FlareError(f"Flare {count_bits}-bit count overflow; acquisition is incomplete. Reset and reconfigure.")
            if modern:
                v19.validate_completion(status, metadata["run_id"], accepted)
            if self.dfd:
                metadata["dfd_fault_flags"] = client.read_register("dfd_fault_flags")["value"]
                if metadata["dfd_fault_flags"]:
                    raise FlareError(f"Flare DFD fault flags: {metadata['dfd_fault_flags']}")
            if (
                final.get("id") != stream["id"]
                or final.get("complete") is not True
                or any(final.get(k, 0) for k in ("stream_error", "acquisition_error"))
                or any(status["dma"].get(k, 0) for k in ("error", "pl_error"))
            ):
                raise FlareError(
                    "Flare final service status does not confirm successful acquisition"
                )
            self.on_snapshot(
                {
                    "snapshot_monotonic": time.monotonic(),
                    "image": image.copy(),
                    "fingerprint": fingerprint.copy(),
                    "fingerprint_saturation": fingerprint_saturation.copy(),
                    "count_bits": count_bits,
                    "saturation_samples": decoder.index * (91 if self.dfd else 1),
                    **trace.snapshot(include_state=True),
                    "trace_reset_generation": trace_reset_generation,
                    "bins": decoder.index,
                    "total_bins": decoder.expected_bins,
                    "receiver_bytes": self.received_bytes,
                    "expected_bytes": expected_bytes,
                    "status": status,
                    "firmware": dict(client.firmware),
                    "bin_seconds": dwell / clock_hz,
                    "dma_packet_bins": packet,
                    "display_channels": displayed_channels,
                    **(dfd_preview.snapshot() if self.dfd else {}),
                }
            )
            if self.dfd and dfd_preview.lifetime_estimator == "exponential":
                log.info(
                    "Flare DFD lifetime scan run=%s channels=%s diagnostics=%s alignment=%s",
                    metadata["run_id"], displayed_channels, dfd_preview.lifetime_diagnostics(),
                    {key: accepted[key] for key in (
                        "excitation_alignment_generation", "excitation_phase_offset_bins",
                        "excitation_phase_integer_correction_applied", "excitation_reference_source",
                    ) if key in accepted},
                )
            metadata.update(complete=True, result="complete", validated_bins=decoder.index)
        except Exception as error:
            if log_throughput is not None:
                log_throughput()
            metadata.update(
                error=str(error),
                result="cancelled" if isinstance(error, InterruptedError) else "partial",
            )
            if started:
                try:
                    # Save observable evidence before stop removes the retained stream object.
                    metadata["final_status"] = client.status()
                    current = metadata["final_status"].get("stream") or {}
                    if (
                        (isinstance(error, InterruptedError) or v19.supported(client.firmware))
                        and metadata.get("stream_id") == current.get("id")
                        and metadata.get("stream_id")
                    ):
                        with self.live_controls.io_lock if self.live_controls else nullcontext():
                            metadata["stop_result"] = client.command("stop")
                        metadata["after_stop_status"] = client.status()
                    elif current.get("id"):
                        metadata["recovery_required"] = True
                except Exception as recovery_error:
                    metadata["recovery_error"] = str(recovery_error)
            log.warning("Flare acquisition failed: %s", error)
        finally:
            if metrics.enabled:
                metadata["performance"] = metrics.snapshot()
            configuration_guard.close()
            stop_poll.set()
            self._stop_receiver.set()
            if connection:
                try:
                    connection.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
                connection.close()
            if listener:
                listener.close()
            if thread:
                thread.join(timeout=2)
                if thread.is_alive():
                    metadata.update(
                        complete=False, result="partial", error="Flare receiver did not close"
                    )
            if poll_thread:
                poll_thread.join(timeout=self.settings.http_timeout_seconds + 1)
                if poll_thread.is_alive():
                    metadata.update(complete=False, result="partial", error="Flare status worker did not close")
            if self._receiver_error:
                metadata.update(complete=False, result="partial")
                metadata.setdefault("error", str(self._receiver_error))
            metadata["receiver_bytes"] = self.received_bytes
            if decoder is not None:
                metadata["count_bits"] = count_bits
                metadata["saturated"] = bool(np.any(fingerprint_saturation)) or v19.count_overflow(
                    metadata.get("final_status", {})
                )
            if hardware_touched and not metadata["complete"] and metadata["result"] != "cancelled":
                self._reset_outputs_after_failure(client, metadata)
            if decoder is not None:
                metadata["validated_bins"] = decoder.index
                if self.dfd:
                    metadata["validated_records"] = decoder.index
                    metadata["partial_records"] = list(decoder.partial_records)
            if self.live_controls:
                with self.live_controls.io_lock:
                    metadata["live_register_updates"] = self.live_controls.events()
            if recording:
                try:
                    metadata["raw_bytes_on_disk"] = (
                        recording.raw_path.stat().st_size if recording.raw_path.exists() else 0
                    )
                    if metadata["raw_bytes_on_disk"] != self.received_bytes:
                        metadata.update(complete=False, result="partial")
                        metadata.setdefault(
                            "error", "Flare raw file size does not match received bytes"
                        )
                    recording.finish(metadata)
                    metadata["saved_filename"] = str(
                        recording.metadata_path if self.raw_only else recording.path
                    )
                except Exception as error:
                    metadata.update(
                        complete=False,
                        result="partial",
                        error=f"Flare file finalization failed: {error}",
                    )
                    if hardware_touched and not (metadata.get("outputs_reset") or metadata.get("reset_error")):
                        self._reset_outputs_after_failure(client, metadata)
            client.close()
        return metadata

    def _reset_outputs_after_failure(self, client, metadata):
        """Keep the original acquisition error even if hardware cleanup fails."""
        try:
            with self.live_controls.io_lock if self.live_controls else nullcontext():
                if self.live_controls:
                    self.live_controls.safe_outputs()
                metadata["reset_result"] = client.command("reset")
            metadata["outputs_reset"] = True
            metadata["recovery_required"] = False
        except Exception as reset_error:
            metadata["reset_error"] = str(reset_error)
            metadata["recovery_required"] = True
            log.error("Flare failure reset could not be confirmed: %s", reset_error)

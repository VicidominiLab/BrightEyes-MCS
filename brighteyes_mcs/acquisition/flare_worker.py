"""Picklable Flare tasks. Device I/O and decoding never run in Qt's process."""

from dataclasses import dataclass, field
import queue
import logging
import threading

from .detectors.flare.config import configuration_from_gui


def initialize_worker():
    from ..logging_setup import configure_logging
    configure_logging()


def publish_latest(mailbox, value):
    """Drop an obsolete display update, never acquisition data."""
    try:
        mailbox.put_nowait(value)
    except queue.Full:
        try:
            if hasattr(mailbox, "discard_oldest"):
                mailbox.discard_oldest()
            else:
                mailbox.get_nowait()
        except queue.Empty:
            pass
        mailbox.put_nowait(value)


class SnapshotPublisher:
    """Keep GUI IPC off the decoder thread; retain only the newest preview."""

    def __init__(self, callback):
        self.callback = callback
        self.mailbox = queue.Queue(maxsize=1)
        self.stopping = threading.Event()
        self.thread = threading.Thread(target=self._run, name="Flare preview publisher", daemon=True)
        self.thread.start()

    def publish(self, value):
        publish_latest(self.mailbox, value)

    def _run(self):
        while not self.stopping.is_set() or not self.mailbox.empty():
            try:
                value = self.mailbox.get(timeout=0.05)
            except queue.Empty:
                continue
            try:
                self.callback(value)
            except Exception:
                logging.getLogger(__name__).exception("Flare preview delivery failed")

    def close(self, timeout):
        self.stopping.set()
        self.thread.join(timeout=timeout)
        if self.thread.is_alive():
            logging.getLogger(__name__).warning("Flare preview publisher did not close within its timeout")


class SnapshotReader:
    """Deserialize remote snapshots outside Qt and retain one local frame."""

    def __init__(self, remote, future):
        self.remote = remote
        self.future = future
        self.mailbox = queue.Queue(maxsize=1)
        self.finished = threading.Event()
        self.thread = threading.Thread(target=self._run, name="Flare snapshot reader", daemon=True)
        self.thread.start()

    def _run(self):
        import time
        try:
            while True:
                # Read once after completion too: the publisher flushes before
                # returning, so this preserves its final snapshot.
                complete = self.future.done()
                started = time.monotonic()
                try:
                    value = self.remote.get_nowait()
                except queue.Empty:
                    pass
                else:
                    publish_latest(self.mailbox, (value, time.monotonic() - started))
                if complete:
                    break
                time.sleep(0.05)
        except (EOFError, BrokenPipeError, OSError):
            logging.getLogger(__name__).exception("Flare snapshot connection closed")
        finally:
            self.finished.set()


@dataclass
class FlareTask:
    action: str
    settings: object = None
    controls: object = None
    arguments: dict = field(default_factory=dict)

    def __call__(self):
        from ..hardware.flare import FlareClient

        args = self.arguments
        if self.action == "control_state":
            import os
            return dict(pid=os.getpid(), requested=self.controls.requested())
        if self.action == "convert":
            from ..storage.raw import convert_raw_acquisition

            return convert_raw_acquisition(args["metadata"], args["output"])
        if self.action == "acquire":
            return self.acquire()
        client = FlareClient(self.settings)
        try:
            if self.action == "live":
                return self.controls.apply(client)
            if self.action == "reference_factor":
                from .detectors.flare.dfd import REFERENCE_FACTOR

                discovery = client.discover()
                if not discovery["firmware"].get("board_capabilities", 0) & 0x400:
                    return {"action": self.action, "discovery": discovery, "result": None}
                # Share the configure/START lock: the toggle cannot insert a
                # raw write between an accepted configuration and START.
                result = self.controls.write(client, REFERENCE_FACTOR, args["value"])
                if result["value"] != args["value"]:
                    raise RuntimeError("Reference decimation readback differs from the requested factor")
                return {"action": "write", "discovery": discovery, "result": result}
            cached = args.get("discovery")
            if cached and self.action in ("read", "write", "read_all", "status"):
                discovery = dict(cached)
                client.catalog = {row["name"]: row for row in discovery["registers"]}
                if self.action == "status":
                    discovery["status"] = client.status()
            else:
                discovery = client.discover()
            result = discovery
            if self.action == "read":
                result = client.read_register(args["name"])
            elif self.action == "write":
                result = self.controls.write(client, args["name"], args["value"])
            elif self.action == "read_all":
                result = client.read_all()
            elif self.action in ("reset", "stop"):
                with self.controls.io_lock:
                    result = {"before_command": client.status(), "command": client.command(self.action)}
            return {"action": self.action, "discovery": discovery, "result": result}
        finally:
            client.close()

    def acquire(self):
        from ..hardware.flare import FlareClient
        from .flare import FlareAcquisition

        args = self.arguments
        values = args["values"]
        client = FlareClient(self.settings)
        try:
            client.discover()
            client.check_acquisition_support(**({"dfd": True} if values["dfd_enable"] else {}))
            # Legacy services have a fixed layout. New GUI profiles start at
            # eight bits, but must still work before a separate Connect action.
            from dataclasses import replace
            settings = replace(self.settings, **{
                name: 32 for name in ("intensity_count_bits", "dfd_count_bits")
                if name not in client.firmware
            })
            configuration = configuration_from_gui(
                values, client.firmware["clock_hz"], settings,
                preview=args["preview"], dummy=args["dummy"],
                firmware=client.firmware,
            )
            if args.get("scan_only"):
                import math
                from .flare_scan import run_scan_only
                from .detectors.flare.v19 import supported
                if not supported(client.firmware):
                    raise ValueError("Flare scan-only operation requires multi-DMA ABI 3")
                pi_dwell = values.get("pi_intensity_dwell_us", 0)
                dwell = configuration["bins_per_pixel"] * configuration["dwell"] * 1e6 / client.firmware["clock_hz"]
                if pi_dwell and not math.isclose(pi_dwell, dwell):
                    raise ValueError(f"PI intensity dwell {pi_dwell:g} us must match the Flare pixel dwell {dwell:g} us.")
                sync = args.get("sync_outputs")
                if sync is not None and sync.sync_output_enable:
                    configuration.update(sync.configuration(client))
                cancel = args["cancel"]
                with self.controls.io_lock:
                    return run_scan_only(client, configuration, lambda: cancel.cancel_requested)
        finally:
            client.close()

        def snapshot(value):
            publish_latest(args["snapshots"], dict(
                value, geometry=self.controls.geometry() or values,
            ))

        publisher = SnapshotPublisher(snapshot)
        try:
            runner = FlareAcquisition(
                settings, configuration, filename=args["filename"], raw_only=args["raw_only"],
                on_snapshot=publisher.publish, initial_image=args["initial_image"], live_controls=self.controls,
                initial_preview=args.get("initial_preview"),
                **({"external_timing": True} if args.get("external_timing") else {}),
            )
            from .ipc_records import SessionControl
            if isinstance(args["cancel"], SessionControl):
                runner.session_control = args["cancel"]
            else:
                runner.cancel = args["cancel"]  # Local-event integration/test source.
            runner.gui_metadata = values
            runner.display_state = args["display"]
            return runner.run()
        finally:
            # Flush the final preview before reporting task completion. A GUI
            # failure cannot hold up DMA reception or invalidate captured data.
            publisher.close(timeout=self.settings.http_timeout_seconds)
            if hasattr(args["snapshots"], "finish_production"):
                args["snapshots"].finish_production()
            elif hasattr(args["snapshots"], "close"):
                args["snapshots"].close()

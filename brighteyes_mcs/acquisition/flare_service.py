"""Spawned Flare device owner with explicit native command/result/log streams.

Python queues below are local to the device process. Only native stream items
cross the process boundary; bootstrap arguments identify native resources.
"""

from concurrent.futures import Future, ThreadPoolExecutor
from concurrent.futures.process import BrokenProcessPool
from dataclasses import asdict
import multiprocessing as mp
import queue
import time
from typing import Annotated

import cbor2
import numpy as np
from sharedbox import DType, MaxShape, SharedStream, WouldBlock, EndOfStream

from .stream_snapshots import _pack, _unpack

BLOCK_BYTES = 4*1024*1024
DOCUMENT = tuple[Annotated[np.ndarray, MaxShape((BLOCK_BYTES,)), DType("uint8")], bool]
LOG_LINE = Annotated[np.ndarray, MaxShape((16384,)), DType("uint8")]


def _encode(value):
    data = cbor2.dumps(_pack(value))
    if len(data) > 256*1024*1024:
        raise ValueError("Flare task/result exceeds the 256 MiB document contract")
    return np.frombuffer(data, dtype=np.uint8)


def _decode(value):
    return cbor2.loads(value.tobytes(), tag_hook=_unpack)


def _send(sender, data):
    for start in range(0, len(data), BLOCK_BYTES):
        end = min(start+BLOCK_BYTES, len(data))
        sender.send((data[start:end], end == len(data)), timeout=10)


def _receive(reader, fragments, *, timeout=None):
    item = reader.receive_nowait() if timeout is None else reader.receive(timeout=timeout)
    block, final = item
    if sum(map(len, fragments))+len(block) > 256*1024*1024:
        raise ValueError("Flare peer exceeded the document contract")
    fragments.append(block)
    if not final:
        return None
    document = _decode(fragments[0] if len(fragments) == 1 else np.concatenate(fragments))
    fragments.clear()
    return document


def _bindings(arguments):
    from .ipc_records import SessionControl
    from .preview_settings import PreviewSettings
    from .stream_snapshots import SnapshotStream
    values = {}
    for key, value in arguments.items():
        if isinstance(value, (SessionControl, PreviewSettings)):
            values[key] = {"record": type(value).__name__, "name": value.name}
        elif isinstance(value, SnapshotStream):
            values[key] = {"snapshot": value.stream.name, "shape": value.shape,
                           "dfd": len(value.image_keys) > 1}
        else:
            values[key] = value
    return values


def _attach(arguments):
    from .ipc_records import SessionControl
    from .preview_settings import PreviewSettings
    from .stream_snapshots import SnapshotStream
    values, attached = {}, []
    for key, value in arguments.items():
        if isinstance(value, dict) and "record" in value:
            cls = {"SessionControl": SessionControl, "PreviewSettings": PreviewSettings}[value["record"]]
            value = cls.attach(value["name"])
            attached.append(value)
        elif isinstance(value, dict) and "snapshot" in value:
            value = SnapshotStream(value["shape"], dfd=value["dfd"], attach=value["snapshot"])
            attached.append(value)
        values[key] = value
    return values, attached


def _serve(commands, results, logs, controls):
    from .flare_worker import FlareTask, initialize_worker
    from .detectors.flare.config import FlareSettings
    initialize_worker()
    import logging

    pending = queue.Queue(maxsize=256)

    class Logs(logging.Handler):
        def emit(self, record):
            try:
                pending.put_nowait(record.getMessage().encode("utf-8")[:16384])
            except queue.Full:
                pass

    handler = Logs()
    logging.getLogger("brighteyes_mcs").addHandler(handler)
    reader = commands.reader(mode="lossless", start="oldest")
    sender, log_sender = results.sender(), logs.sender()

    def execute(document):
        attached = []
        try:
            arguments, attached = _attach(document["arguments"])
            settings = FlareSettings(**document["settings"]) if document["settings"] else None
            value = FlareTask(document["action"], settings, controls, arguments)()
            return dict(id=document["id"], value=value, error=None)
        except Exception as error:
            logging.getLogger(__name__).exception("Flare task failed")
            return dict(id=document["id"], value=None, error=str(error))
        finally:
            for resource in attached:
                resource.close()

    active = {}
    fragments = []
    stopping = False
    with ThreadPoolExecutor(max_workers=3, thread_name_prefix="flare-device") as workers:
        while not stopping or active:
            if not stopping and len(active) < 3:
                try:
                    document = _receive(reader, fragments, timeout=0.01)
                except TimeoutError:
                    document = None
                except EndOfStream:
                    stopping = True
                    document = None
                if document is not None:
                    if document.get("shutdown"):
                        stopping = True
                    else:
                        active[document["id"]] = workers.submit(execute, document)
            for key, future in list(active.items()):
                if future.done():
                    response = future.result()
                    try:
                        encoded = _encode(response)
                    except Exception as error:
                        encoded = _encode(dict(id=key, value=None, error=str(error)))
                    _send(sender, encoded)
                    del active[key]
            for _ in range(32):
                try:
                    line = pending.get_nowait()
                except queue.Empty:
                    break
                try:
                    log_sender.send_nowait(np.frombuffer(line, dtype=np.uint8))
                except WouldBlock:
                    pass
            time.sleep(0.001)
    sender.close()
    log_sender.close()
    logging.getLogger("brighteyes_mcs").removeHandler(handler)


class FlareService:
    def __init__(self, controls):
        self.commands = SharedStream.create(DOCUMENT, capacity=2, max_readers=1)
        self.results = SharedStream.create(DOCUMENT, capacity=2, max_readers=1)
        self.logs = SharedStream.create(LOG_LINE, capacity=256, max_readers=1)
        self.sender = self.commands.sender()
        self.reader = self.results.reader(mode="lossless", start="oldest")
        self.log_reader = self.logs.reader(mode="latest", start="oldest")
        self.process = mp.get_context("spawn").Process(target=_serve,
            args=(self.commands, self.results, self.logs, controls), daemon=True)
        self.pending = {}
        self.transmissions = {}
        self.transmission_failed = False
        self.fragments = []
        self.transmitter = ThreadPoolExecutor(max_workers=1, thread_name_prefix="flare-command")
        self.sequence = 0
        self.closed = False
        self.process.start()

    def poll(self):
        for key, transmission in list(self.transmissions.items()):
            if transmission.done():
                error = transmission.exception()
                if error is not None and key in self.pending:
                    self.pending.pop(key).set_exception(BrokenProcessPool(str(error)))
                del self.transmissions[key]
        if self.transmission_failed and self.process.is_alive():
            self.process.terminate()
            self.process.join(timeout=2)
        while True:
            try:
                document = _receive(self.reader, self.fragments)
            except (WouldBlock, EndOfStream):
                break
            if document is None:
                continue
            future = self.pending.pop(document["id"])
            if document["error"] is None:
                future.set_result(document["value"])
            else:
                future.set_exception(RuntimeError(document["error"]))
        if not self.process.is_alive():
            for future in self.pending.values():
                future.set_exception(BrokenProcessPool("Flare device service exited"))
            self.pending.clear()

    def submit(self, task):
        self.poll()
        self.sequence += 1
        future = Future()
        document = dict(id=self.sequence, action=task.action,
            settings=asdict(task.settings) if task.settings is not None else None,
            arguments=_bindings(task.arguments))
        self.pending[self.sequence] = future
        self.transmissions[self.sequence] = self.transmitter.submit(
            self._transmit, document)
        return future

    def _transmit(self, document):
        if self.transmission_failed:
            raise BrokenProcessPool("Flare command stream requires a fresh device service")
        try:
            _send(self.sender, _encode(document))
        except BaseException:
            # A partial document cannot be resumed as another command.
            self.transmission_failed = True
            raise

    def get_log_nowait(self):
        try:
            return self.log_reader.receive_nowait().tobytes().decode("utf-8", errors="replace")
        except (WouldBlock, EndOfStream):
            raise queue.Empty from None

    def shutdown(self, wait=True, cancel_futures=False):
        if self.closed:
            return
        self.transmitter.shutdown(wait=True, cancel_futures=cancel_futures)
        self.sender.close()
        if wait:
            deadline = time.monotonic()+15
            while self.process.is_alive() and time.monotonic() < deadline:
                self.poll()
                self.process.join(timeout=0.02)
        if self.process.is_alive():
            self.process.terminate()
            self.process.join(timeout=2)
        self.poll()
        for stream in (self.commands, self.results, self.logs):
            stream.close()
            stream.unlink()
        self.closed = True

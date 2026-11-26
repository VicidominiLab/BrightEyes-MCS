"""Compare coherent NumPy snapshot copies across Windows spawned processes."""

import argparse
import json
import multiprocessing as mp
from multiprocessing.shared_memory import SharedMemory
from pathlib import Path
import sys
import time
from typing import Annotated
import uuid

import numpy as np


def box_class(shape):
    from sharedbox import SharedBox, Shape, DType
    return type("PreviewBox", (SharedBox,), {"__module__": __name__,
                "__annotations__": {"payload": Annotated[np.ndarray, Shape(shape), DType("float64")]}})


def reader(kind, handle, connection, shape):
    if kind == "sharedbox":
        box = box_class(shape).attach(handle)
    elif kind == "shared_memory":
        segment = SharedMemory(name=handle)
        source = np.ndarray(shape, dtype=np.float64, buffer=segment.buf)
    out = np.empty(shape, dtype=np.float64)
    connection.send("ready")
    try:
        while (sequence := connection.recv()) is not None:
            if kind == "manager":
                np.copyto(out, handle.get())
            elif kind == "sharedbox":
                box.read_into("payload", out)
            else:
                np.copyto(out, source)
            connection.send(bool(np.all(out == sequence)))
    finally:
        if kind == "sharedbox":
            box.close()
        elif kind == "shared_memory":
            del source
            segment.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sharedbox-path", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, args.sharedbox_path)
    import sharedbox
    context = mp.get_context("spawn")
    results = []
    with context.Manager() as manager:
        for size in (200, 500, 1000):
            shape = (7, size, size)
            data = np.zeros(shape, dtype=np.float64)
            for kind in ("manager", "shared_memory", "sharedbox"):
                segment = None
                box = None
                handle = manager.Queue(1) if kind == "manager" else None
                if kind == "sharedbox":
                    box = box_class(shape).create("flare-bench-" + uuid.uuid4().hex, data)
                    handle = box.name
                if kind == "shared_memory":
                    segment = SharedMemory(create=True, size=data.nbytes)
                    target = np.ndarray(shape, dtype=np.float64, buffer=segment.buf)
                    handle = segment.name
                parent, child = context.Pipe()
                process = context.Process(target=reader, args=(kind, handle, child, shape))
                process.start()
                samples = []
                try:
                    assert parent.poll(30) and parent.recv() == "ready"
                    for sequence in range(10):
                        data.fill(sequence)
                        started = time.perf_counter()
                        if kind == "manager":
                            handle.put(data)
                        elif kind == "sharedbox":
                            box.payload = data
                        else:
                            np.copyto(target, data)
                        parent.send(sequence)
                        assert parent.poll(30) and parent.recv()
                        samples.append((time.perf_counter()-started)*1000)
                    parent.send(None)
                    process.join(10)
                    assert process.exitcode == 0
                finally:
                    if process.is_alive():
                        process.terminate()
                        process.join()
                    parent.close()
                    child.close()
                    if segment:
                        del target
                        segment.close()
                        segment.unlink()
                    if box is not None:
                        box.close()
                        type(box).unlink(handle)
                results.append(dict(kind=kind, size=size, bytes=data.nbytes,
                                    median_ms=float(np.median(samples)), p95_ms=float(np.percentile(samples, 95))))
    args.output.write_text(json.dumps(dict(sharedbox=sharedbox.__version__, results=results), indent=2), encoding="utf-8")
    print(args.output.read_text())


if __name__ == "__main__":
    main()

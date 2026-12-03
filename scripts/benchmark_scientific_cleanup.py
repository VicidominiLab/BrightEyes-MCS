"""Compare deterministic numerical outputs and CPU kernel timing during cleanup.

This exercises coordinate decoding, per-pixel reduction and voxel accumulation.
It does not measure detector throughput, IPC, HDF5 or connected hardware.
"""

import argparse
import hashlib
import json
from pathlib import Path
import statistics
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from brighteyes_mcs.acquisition.workers.scientific_coordinates import (  # noqa: E402
    accumulate_unordered_sum_4d,
    aggregate_samples_by_pixel,
    decode_pointer_list,
)


def run_case(channels, snake):
    samples = 8192
    shape = (32, 16, 2)
    coordinates = decode_pointer_list(
        3, samples, 8, shape, snake_walk_xy=snake, snake_walk_z=snake, delay=1
    )
    bins, x, y, _z, _rep = coordinates
    values = np.arange(samples * channels, dtype=np.uint64).reshape(samples, channels) % 31
    grouped = aggregate_samples_by_pixel(
        3, samples, 8, shape, values, snake_walk_xy=snake, snake_walk_z=snake, delay=1
    )
    image = np.zeros((16, 32, 8, channels), dtype=np.uint64)
    accumulate_unordered_sum_4d(image, y, x, bins, values)
    return (*coordinates, *grouped, image)


def fingerprint(arrays):
    digest = hashlib.sha256()
    for array in arrays:
        digest.update(str((array.shape, array.dtype.str)).encode())
        digest.update(array.tobytes())
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--compare", type=Path)
    parser.add_argument("--repeats", type=int, default=15)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    results = {}
    for channels in (25, 49):
        for snake in (False, True):
            key = f"channels_{channels}_snake_{snake}"
            expected = fingerprint(run_case(channels, snake))
            timings = []
            for _ in range(args.repeats):
                started = time.perf_counter()
                arrays = run_case(channels, snake)
                timings.append(time.perf_counter() - started)
                if fingerprint(arrays) != expected:
                    raise RuntimeError(f"Nondeterministic output: {key}")
            results[key] = dict(sha256=expected, median_seconds=statistics.median(timings))
    report = dict(python=sys.version.split()[0], numpy=np.__version__, cases=results)
    if args.compare:
        previous = json.loads(args.compare.read_text(encoding="utf-8"))["cases"]
        for key, value in results.items():
            if value["sha256"] != previous[key]["sha256"]:
                raise RuntimeError(f"Numerical output changed: {key}")
            value["time_ratio"] = value["median_seconds"] / previous[key]["median_seconds"]
    text = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()

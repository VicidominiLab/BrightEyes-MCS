"""Compare scoped DFD chunk layouts with real decoded counts and windows."""

import argparse
import json
from pathlib import Path
import sys
import time

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from brighteyes_mcs.acquisition.detectors.flare.dfd import FlareDfdDecoder
from brighteyes_mcs.storage.flare import FlareRecording


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    metadata = json.loads(args.metadata.read_text(encoding="utf-8"))
    configuration = metadata["configuration"]
    decoder = FlareDfdDecoder(configuration, metadata["run_id"])
    counts = decoder.feed(args.metadata.with_suffix(".raw").read_bytes())
    windows = decoder.windows
    results = []
    for chunk_records, batch_records in ((1, 26), (1, 256), (1, 1024), (26, 1024)):
        path = args.output / f"chunks-{chunk_records}-batch-{batch_records}.h5"
        recording = FlareRecording(path, configuration)
        attrs = dict(recording.data.attrs)
        shape, dtype = recording.data.shape, recording.data.dtype
        del recording.h5["data"]
        recording.data = recording.h5.create_dataset("data", shape=shape, dtype=dtype,
                                                    chunks=(chunk_records, *shape[1:]))
        recording.data.attrs.update(attrs)
        times = []
        started = time.perf_counter()
        for index in range(0, len(counts), batch_records):
            begin = time.perf_counter()
            recording.append(index, counts[index:index+batch_records], windows=windows[index:index+batch_records])
            times.append((time.perf_counter()-begin)*1000)
        recording.h5.flush()
        elapsed = time.perf_counter()-started
        recording.h5.close()
        with h5py.File(path, "r") as saved:
            np.testing.assert_array_equal(saved["data"][:len(counts)], counts)
            np.testing.assert_array_equal(saved["dfd_windows/ordinal"][:len(counts)],
                                          [window.ordinal for window in windows])
        results.append(dict(chunk_records=chunk_records, batch_records=batch_records, records=len(counts), seconds=elapsed,
                            p95_append_ms=float(np.percentile(times, 95)), bytes=path.stat().st_size))
    (args.output / "result.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()

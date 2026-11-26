"""Isolate decode and preview CPU costs using a preserved DFD raw capture."""

import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from brighteyes_mcs.acquisition.detectors.flare.dfd import FlareDfdDecoder, DfdPreview


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    metadata = json.loads(args.metadata.read_text(encoding="utf-8"))
    configuration = metadata["configuration"]
    raw = args.metadata.with_suffix(".raw").read_bytes()
    results = []
    for mode in ("decode", "eager", "deferred"):
        for repeat in range(3):
            decoder = FlareDfdDecoder(configuration, metadata["run_id"])
            preview = DfdPreview(configuration, np.zeros((configuration["lines"], configuration["pixels"]), dtype=np.uint64),
                                 defer_lifetime=mode == "deferred")
            started = last_snapshot = time.perf_counter()
            for offset in range(0, len(raw), 262144):
                index = decoder.index
                counts = decoder.feed(raw[offset:offset+262144])
                if mode != "decode" and len(counts):
                    preview.update(counts, index, None, windows=decoder.windows)
                    now = time.perf_counter()
                    if now-last_snapshot >= 1.7:
                        preview.snapshot()
                        last_snapshot = now
            if metadata.get("complete"):
                decoder.finish()
            if mode != "decode":
                snapshot = preview.snapshot()
                checksum = hashlib.sha256(preview.image.tobytes() + snapshot["rgb_image"].tobytes()
                                          + snapshot["dfd_hist_sum"].tobytes()).hexdigest()
            else:
                checksum = None
            elapsed = time.perf_counter()-started
            results.append(dict(mode=mode, repeat=repeat, seconds=elapsed,
                                input_mb_per_second=len(raw)/elapsed/1e6,
                                validated_records=decoder.index, counts_checksum=checksum,
                                source_complete=metadata.get("complete", False)))
    checksums = {row["counts_checksum"] for row in results if row["counts_checksum"]}
    assert len(checksums) == 1, "Preview optimization changed accumulated scientific counts"
    args.output.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(args.output.read_text())


if __name__ == "__main__":
    main()

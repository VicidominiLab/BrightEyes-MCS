"""Stream-verify complete Flare DFD RAW against HDF5 counts and all windows."""

import argparse
import json
from pathlib import Path
import sys

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from brighteyes_mcs.acquisition.detectors.flare.dfd import FlareDfdDecoder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    args = parser.parse_args()
    meta = json.loads(args.metadata.read_text(encoding="utf-8"))
    assert meta["complete"], "Cannot accept an incomplete acquisition"
    config = meta["configuration"]
    assert args.metadata.with_suffix(".raw").stat().st_size == config["total_bytes"]
    decoder = FlareDfdDecoder(config, meta["run_id"])
    with h5py.File(args.metadata.with_suffix("").with_suffix(".h5"), "r") as saved:
        assert saved.attrs["complete"]
        with args.metadata.with_suffix(".raw").open("rb") as raw:
            while chunk := raw.read(1024*1024):
                index = decoder.index
                counts = decoder.feed(chunk)
                if not len(counts):
                    continue
                end = index+len(counts)
                np.testing.assert_array_equal(saved["data"][index:end], counts)
                for name, dataset in saved["dfd_windows"].items():
                    expected = [getattr(window, name) for window in decoder.windows]
                    np.testing.assert_array_equal(dataset[index:end], np.asarray(expected, dtype=dataset.dtype))
        decoder.finish()
    result = dict(complete=True, verified_records=decoder.index,
                  raw_bytes=config["total_bytes"], all_window_fields=True)
    output = args.metadata.with_name(args.metadata.stem+"-verification.json")
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()

"""Run bounded, sequential Flare captures and retain raw validation evidence."""

import argparse
import json
import logging
import os
from pathlib import Path
import shutil
import sys
import threading
import time
from collections import deque

import psutil

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from brighteyes_mcs.acquisition.detectors.flare.config import FlareSettings, configuration_from_gui
from brighteyes_mcs.acquisition.flare import FlareAcquisition
from brighteyes_mcs.hardware.flare import FlareClient


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--max-seconds", type=float, default=120)
    parser.add_argument("--cases", nargs="*", default=["N05"])
    parser.add_argument("--hdf5", action="store_true")
    parser.add_argument("--channels", type=int, choices=(25, 49), default=25)
    parser.add_argument("--bits", type=int, choices=(8, 16, 32), default=32)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    os.environ["MCS_FLARE_PROFILE"] = "1"
    logging.basicConfig(filename=args.output / "stages.log", level=logging.INFO)
    settings = FlareSettings(intensity_count_bits=args.bits, dfd_count_bits=args.bits)
    client = FlareClient(settings)
    discovery = client.discover()
    client.require_idle()
    registers = client.read_all()
    client.close()
    (args.output / "discovery.json").write_text(json.dumps(discovery, indent=2), encoding="utf-8")
    cases = {f"N{i+1:02}": (1000, resolution, 1, False)
             for i, resolution in enumerate((0.5, 1, 10, 100))}
    cases.update(N05=(200, 2, 10, False), D04=(200, 2, 10, True), D01=(1000, 2, 1, True),
                 D05=(200, 100, 10, True))
    for bins in (1, 10):
        for resolution in (0.5, 1, 10, 100):
            cases[f"D-{resolution:g}-{bins}"] = (1000, resolution, bins, True)
    for name in args.cases:
        n, resolution, bins, dfd = cases[name]
        started = time.monotonic()
        samples = deque(maxlen=3600)
        stop_monitor = threading.Event()

        def monitor(stop_monitor=stop_monitor, samples=samples, started=started):
            process = psutil.Process()
            process.cpu_percent()
            while not stop_monitor.wait(1):
                samples.append(dict(elapsed=time.monotonic()-started,
                                    cpu_percent=process.cpu_percent(), rss=process.memory_info().rss,
                                    disk_free=shutil.disk_usage(args.output).free))

        monitor_thread = threading.Thread(target=monitor, daemon=True)
        monitor_thread.start()
        try:
            values = dict(nx=n, ny=n, nframe=1, nrep=1, time_resolution=resolution,
                          timebin_per_pixel=bins, spad_channels=args.channels, dfd_enable=dfd)
            values["dfd_reference_histogram_decimation_factor"] = int(
                registers.get("dfd_reference_histogram_decimation_factor", 101))
            configuration = configuration_from_gui(values, discovery["firmware"]["clock_hz"],
                                                    settings, firmware=discovery["firmware"])
            if dfd:
                configuration["laser_enable_mask"] = int(registers.get("laser_enable_mask", 0))
                sequence = int(registers.get("laser_excitation_sequence", 0))
                configuration["laser_excitation_sequence"] = [(sequence >> (4 * (5-i))) & 15 for i in range(6)]
            # Raw-only still includes decoding and preview processing, by design.
            from brighteyes_mcs.acquisition.detectors.flare.config import bin_bytes
            from brighteyes_mcs.acquisition.detectors.flare.dfd import layout_for
            required = n*n*(layout_for(configuration).record_bytes if dfd else bins*bin_bytes(args.channels, args.bits))
            if shutil.disk_usage(args.output).free < required + 2*1024**3:
                raise RuntimeError(f"Insufficient free space for {required} raw bytes plus reserve")
            runner = FlareAcquisition(settings, configuration,
                                      filename=str(args.output / f"{name}.h5"), raw_only=not args.hdf5)
            timer = threading.Timer(args.max_seconds, runner.cancel.set)
            timer.start()
            try:
                result = runner.run()
            finally:
                timer.cancel()
        except Exception as error:
            result = dict(complete=False, result="rejected", error=str(error))
        finally:
            stop_monitor.set()
            monitor_thread.join(2)
        result["host_samples"] = list(samples)
        result["wall_seconds"] = time.monotonic() - started
        result["benchmark"] = dict(case=name, gui=False, raw_only=not args.hdf5,
                                   max_seconds=args.max_seconds, pixels=n, resolution_us=resolution, bins=bins)
        result["benchmark"].update(channels=args.channels, bits=args.bits)
        (args.output / f"{name}-result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(name, result.get("complete"), result.get("receiver_bytes"), str(result.get("error"))[:180], flush=True)
        if result.get("recovery_required") or result.get("recovery_error"):
            break


if __name__ == "__main__":
    main()

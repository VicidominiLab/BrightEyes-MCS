"""Exercise the actual MainWindow with isolated settings and a prepared Flare."""

import argparse
import json
import logging
import os
from pathlib import Path
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sharedbox-path")
    parser.add_argument("--dfd-stop", action="store_true")
    parser.add_argument("--stop-after", type=float, default=5)
    parser.add_argument("--direct-ipc", action="store_true", help="Reproduce the original Qt Manager read")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    os.environ["APPDATA"] = str((args.output / "appdata").resolve())
    os.environ["IPYTHONDIR"] = str((args.output / "ipython").resolve())
    os.environ["MCS_FLARE_PROFILE"] = "1"
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    if args.sharedbox_path:
        sys.path.insert(0, args.sharedbox_path)
        os.environ["MCS_FLARE_SHARED_BOX"] = "1"
    logging.basicConfig(filename=args.output / "application.log", level=logging.INFO)
    from brighteyes_mcs.acquisition.detectors.flare.config import FlareSettings
    from brighteyes_mcs.hardware.flare import FlareClient
    client = FlareClient(FlareSettings())
    # The earlier sequential benchmark owns the board until it finishes.
    deadline = time.monotonic()+1200
    while True:
        try:
            client.require_idle()
            break
        except RuntimeError:
            if time.monotonic() > deadline:
                raise
            time.sleep(2)
    client.close()
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication
    from brighteyes_mcs.ui.qt.main_window import MainWindow
    if args.direct_ipc:
        from brighteyes_mcs.ui.controllers.flare_job import FlareJob

        def direct_start(job):
            job.future = job.parent()._process_pool.submit(job.function)
            job._timer.start()

        FlareJob.start = direct_start

    config = json.loads(Path("brighteyes_mcs/cfg/default.cfg").read_text())
    config.update(detector_model="TCP/IP - FPGA Flare", nx=1000, ny=1000,
                  nframe=1, nrep=1, time_resolution=100 if args.dfd_stop else 10,
                  timebin_per_pixel=10 if args.dfd_stop else 1, DFD=args.dfd_stop,
                  plugins={"autoload": [], "configs": {}}, range_x=0, range_y=0,
                  range_z=0, DFD_laser_debug=False)
    for i in range(1, 13):
        config[f"laser_sequence_{i}"] = "0"
    config_path = args.output / "profile.cfg"
    config_path.write_text(json.dumps(config), encoding="utf-8")
    app = QApplication([])
    window = MainWindow([])
    window.checkDefaultCfg = lambda: str(config_path.resolve())
    window.defineFilename = lambda: str((args.output / "acquisition.h5").resolve())
    window.show()
    delays = []
    active_delays = []
    steady_delays = []
    last = time.monotonic()
    started = None
    requested = False
    configured = False
    stop_requested = None
    stop_call_ms = None

    def heartbeat():
        nonlocal last, started, requested, stop_requested, stop_call_ms, configured
        now = time.monotonic()
        delay = max(0, now-last-0.02)*1000
        delays.append(delay)
        if started is not None and window.started_normal:
            active_delays.append(delay)
            if window.flare.last_snapshot is not None and now-started > 2:
                steady_delays.append(delay)
        last = now
        flare = window.flare
        if not requested and now-initialized > 5:
            if not configured:
                configured = True
                window.ui.checkBox_DFD.setChecked(args.dfd_stop)
                window.ui.spinBox_timeresolution.setValue(100 if args.dfd_stop else 10)
                window.ui.spinBox_time_bin_per_px.setValue(10 if args.dfd_stop else 1)
                if args.dfd_stop:
                    window.ui.comboBox_plot_channel.setCurrentText("LIFETIME")
                return
            if flare.job and flare.job.isRunning():
                return
            if flare.live_job and flare.live_job.isRunning():
                return
            requested = True
            window.beginAcquisition(False)
            started = now
        if started is not None:
            if args.dfd_stop and stop_requested is None and now-started > args.stop_after:
                stop_requested = now
                flare.stop()
                stop_call_ms = (time.monotonic()-now)*1000
            if flare.last_result and not flare._acquisition_active():
                app.quit()
            elif now-started > 40:
                flare.stop()
                if now-started > 60:
                    app.quit()

    initialized = time.monotonic()
    timer = QTimer()
    timer.setInterval(20)
    timer.timeout.connect(heartbeat)
    timer.start()
    try:
        app.exec()
        result = dict(acquisition=window.flare.last_result, stop_call_ms=stop_call_ms,
                      direct_ipc=args.direct_ipc, sharedbox=bool(args.sharedbox_path),
                      stop_to_result_seconds=None if stop_requested is None else time.monotonic()-stop_requested,
                      p95_ms=float(np.percentile(delays, 95)), p99_ms=float(np.percentile(delays, 99)),
                      max_ms=max(delays), offscreen=True)
        for name, values in (("active", active_delays), ("steady", steady_delays)):
            result[name] = dict(samples=len(values), p95_ms=float(np.percentile(values, 95)),
                                p99_ms=float(np.percentile(values, 99)), max_ms=max(values)) if values else None
        (args.output / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps({key: value for key, value in result.items() if key != "acquisition"}))
    finally:
        timer.stop()
        window.shutdown()


if __name__ == "__main__":
    main()

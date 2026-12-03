"""Synthetic Qt event-loop latency under large Manager snapshot transfers."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
import json
import multiprocessing as mp
import os
from pathlib import Path
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@dataclass
class Frames:
    arguments: dict

    def __call__(self):
        from brighteyes_mcs.acquisition.flare_worker import publish_latest
        image = np.zeros((1000, 1000), dtype=np.uint64)
        hcl = np.zeros((1000, 1000, 3), dtype=np.float64)
        rgb = np.zeros((1000, 1000, 3), dtype=np.uint64)
        for sequence in range(8):
            publish_latest(self.arguments["snapshots"], dict(image=image, hcl_image=hcl,
                                                          rgb_image=rgb, sequence=sequence))
            time.sleep(0.5)
        if hasattr(self.arguments["snapshots"], "close"):
            self.arguments["snapshots"].close()
        return dict(complete=True)


def main():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtCore import QObject, QTimer
    from PySide6.QtWidgets import QApplication
    from brighteyes_mcs.ui.controllers.flare_job import FlareJob

    app = QApplication([])
    context = mp.get_context("spawn")
    results = []
    modes = ["direct", "background"]
    if len(sys.argv) > 2:
        sys.path.insert(0, sys.argv[2])
        modes.append("sharedbox_background")
    with context.Manager() as manager, ProcessPoolExecutor(1, mp_context=context) as pool:
        for mode in modes:
            mailbox = manager.Queue(1)
            if mode == "sharedbox_background":
                from brighteyes_mcs.acquisition.stream_snapshots import SnapshotStream
                mailbox = SnapshotStream((1000, 1000), dfd=True)
            task = Frames(dict(snapshots=mailbox))
            parent = QObject()
            pool.poll = lambda: None
            parent._process_pool = pool
            job = FlareJob(task, parent)
            last = time.monotonic()
            delays = []
            seen = []

            def heartbeat(delays=delays):
                nonlocal last
                now = time.monotonic()
                delays.append(max(0, now-last-0.01)*1000)
                last = now

            timer = QTimer()
            timer.setInterval(10)
            timer.timeout.connect(heartbeat)
            job.snapshot.connect(lambda snapshot, seen=seen: seen.append(snapshot["sequence"]))
            job.finished.connect(app.quit)
            if mode == "direct":
                # Reproduce the original FlareJob path before SnapshotReader.
                job.future = pool.submit(task)
                job._timer.start()
            else:
                job.start()
            timer.start()
            app.exec()
            timer.stop()
            assert seen and seen[-1] == 7
            results.append(dict(mode=mode, frames=len(seen), final_sequence=seen[-1],
                                p95_ms=float(np.percentile(delays, 95)),
                                p99_ms=float(np.percentile(delays, 99)), max_ms=max(delays)))
    destination = Path(sys.argv[1])
    destination.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(destination.read_text())


if __name__ == "__main__":
    main()

"""Optional SharedBox transport coherence and Windows spawn lifecycle."""

from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
import os
import queue
import sys

import numpy as np
import pytest

if os.environ.get("MCS_SHARED_BOX_PATH"):
    sys.path.insert(0, os.environ["MCS_SHARED_BOX_PATH"])
pytest.importorskip("sharedbox")

from brighteyes_mcs.acquisition.flare_shared_preview import SharedDfdSnapshots
from brighteyes_mcs.acquisition.flare_worker import publish_latest


def publish_frames(mailbox):
    try:
        for generation in range(20):
            publish_latest(mailbox, dict(image=np.full((2, 3), generation, dtype=np.uint64),
                                         hcl_image=np.full((2, 3, 3), generation, dtype=np.float64),
                                         rgb_image=np.full((2, 3, 3), generation, dtype=np.uint64),
                                         generation=generation))
    finally:
        mailbox.close()


def crash_during_write(mailbox):
    slot = mailbox.free.get_nowait()
    with mailbox._box(slot).writing("image") as image:
        image.fill(99)
        os._exit(9)


def test_spawned_shared_preview_retains_coherent_final_frame_and_owned_arrays():
    context = mp.get_context("spawn")
    with context.Manager() as manager, ProcessPoolExecutor(1, mp_context=context) as pool:
        mailbox = SharedDfdSnapshots(manager, (2, 3))
        try:
            pool.submit(publish_frames, mailbox).result(timeout=30)
            snapshot = mailbox.get_nowait()
            assert snapshot["generation"] == 19
            for name in ("image", "hcl_image", "rgb_image"):
                assert np.all(snapshot[name] == 19)
            with pytest.raises(queue.Empty):
                mailbox.get_nowait()
        finally:
            mailbox.close()
            mailbox.close()
        # Renderers may retain these arrays after the shared slots are closed.
        assert np.all(snapshot["rgb_image"] == 19)


def test_crashed_writer_can_be_closed_and_new_acquisition_uses_fresh_segments():
    context = mp.get_context("spawn")
    with context.Manager() as manager:
        mailbox = SharedDfdSnapshots(manager, (2, 3))
        worker = context.Process(target=crash_during_write, args=(mailbox,))
        worker.start()
        worker.join(10)
        assert worker.exitcode == 9
        with pytest.raises(queue.Empty):
            mailbox.get_nowait()
        mailbox.close()
        replacement = SharedDfdSnapshots(manager, (2, 3))
        try:
            restarted = context.Process(target=publish_frames, args=(replacement,))
            restarted.start()
            restarted.join(10)
            assert restarted.exitcode == 0
            assert replacement.get_nowait()["generation"] == 19
        finally:
            replacement.close()

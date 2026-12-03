"""Fresh transport acceptance: coherent fields and final delivery after spawn."""

from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
import queue

import numpy as np
import pytest

from brighteyes_mcs.acquisition.stream_snapshots import SnapshotStream


def publish(stream, dfd):
    try:
        for generation in range(30):
            frame = dict(image=np.full((3, 4), generation, dtype=np.uint64),
                         generation=generation, channels=(1, 2), trace=np.arange(10))
            if dfd:
                frame.update(hcl_image=np.full((3, 4, 3), generation, dtype=np.float64),
                             rgb_image=np.full((3, 4, 3), generation, dtype=np.uint64))
            stream.put_nowait(frame)
    finally:
        stream.close()


@pytest.mark.parametrize("dfd", [False, True])
def test_latest_complete_frame_survives_producer_exit_and_stream_close(dfd):
    stream = SnapshotStream((3, 4), dfd=dfd)
    try:
        with ProcessPoolExecutor(1, mp_context=mp.get_context("spawn")) as executor:
            executor.submit(publish, stream, dfd).result(timeout=20)
        frame = stream.get_nowait()
        assert frame["generation"] == 29
        assert frame["channels"] == (1, 2)
        np.testing.assert_array_equal(frame["trace"], np.arange(10))
        for key in stream.image_keys:
            assert np.all(frame[key] == 29)
        with pytest.raises(queue.Empty):
            stream.get_nowait()
    finally:
        stream.close()
        stream.close()
    assert np.all(frame["image"] == 29)


def test_finishing_sender_keeps_local_reader_open():
    stream = SnapshotStream((1, 1))
    try:
        stream.put_nowait(dict(image=np.array([[42]], dtype=np.uint64)))
        stream.finish_production()
        assert stream.get_nowait()["image"][0, 0] == 42
        with pytest.raises(queue.Empty):
            stream.get_nowait()
    finally:
        stream.close()

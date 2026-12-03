"""Standard frame writes preserve the existing asynchronous FPGA data path."""
import h5py
import numpy as np
import pytest
import time

from brighteyes_mcs.storage.h5 import H5ManagerProcessClient


def test_fpga_frame_writes_finish_before_the_file_is_closed(tmp_path, h5_writer):
    client = H5ManagerProcessClient(h5_writer.shared_objects["storage_service"])
    path = tmp_path / "fpga.h5"
    client.init(path)
    client.init_dataset("data", (3, 2, 1), 4, 25, np.uint16)
    first = np.arange(2 * 3 * 4 * 25, dtype=np.uint16).reshape(2, 3, 4, 25)
    client.add_to_dataset("data", first, 0, 0)
    client.add_to_dataset("data", first + 1000, 1, 0)
    client.close()
    client.shutdown()
    with h5py.File(path) as saved:
        assert saved["data"].shape == (2, 1, 2, 3, 4, 25)
        assert saved["data"].dtype == np.uint16
        np.testing.assert_array_equal(saved["data"][0, 0], first)
        np.testing.assert_array_equal(saved["data"][1, 0], first + 1000)


def test_bulk_frame_larger_than_stream_ring_preserves_u64(tmp_path, h5_writer):
    service = h5_writer.shared_objects["storage_service"]
    client = H5ManagerProcessClient(service)
    path = tmp_path / "large.h5"
    client.init(path)
    expected = np.arange(5_000_000, dtype=np.uint64)+2**40
    client.create_dataset("data", expected.shape, np.uint64)
    client.write_slice("data", slice(None), expected, wait=True)
    client.shutdown()
    with h5py.File(path) as saved:
        np.testing.assert_array_equal(saved["data"], expected)


def test_async_failure_prevents_successful_close_acknowledgement(tmp_path, h5_writer):
    service = h5_writer.shared_objects["storage_service"]
    client = H5ManagerProcessClient(service)
    client.init(tmp_path / "failed.h5")
    client.write_slice("missing", slice(None), np.arange(5), wait=False)
    deadline = time.monotonic()+10
    while not service.state.failed and time.monotonic() < deadline:
        time.sleep(0.01)
    assert service.state.failed
    with pytest.raises(RuntimeError, match="recording failed"):
        client.close()


def test_different_producer_cannot_close_an_active_recording(tmp_path, h5_writer):
    service = h5_writer.shared_objects["storage_service"]
    owner = H5ManagerProcessClient(service)
    other = H5ManagerProcessClient(service, role="processor")
    owner.init(tmp_path / "owned.h5")
    with pytest.raises(RuntimeError, match="another storage producer"):
        other.close()
    owner.shutdown()

from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp

import numpy as np
import pytest

from brighteyes_mcs.acquisition.preview_settings import PreviewSettings


def read_in_worker(settings):
    try:
        value = settings.read()
        with pytest.raises(RuntimeError, match="Only the GUI"):
            settings.reset_trace(99)
        return value
    finally:
        settings.close()


def options(channels):
    return dict(channels=channels, lifetime_estimator="circular", trace_bin_seconds=0.001,
                trace_history_seconds=1.0, trace_reset_generation=0)


@pytest.mark.parametrize("channels", [None, (), (0, 24, 49)])
def test_spawned_reader_preserves_selection_and_cannot_publish(channels):
    settings = PreviewSettings.allocate(**options(channels))
    try:
        with ProcessPoolExecutor(1, mp_context=mp.get_context("spawn")) as pool:
            assert pool.submit(read_in_worker, settings).result(timeout=15) == options(channels)
        settings.reset_trace(2**40)
        assert settings.read()["trace_reset_generation"] == 2**40
    finally:
        settings.dispose()


def test_failed_publication_preserves_consistent_previous_settings():
    settings = PreviewSettings.allocate(**options((0,)))
    try:
        before = settings.read()
        with pytest.raises(ValueError):
            settings.publish(**dict(options((1,)), lifetime_estimator="x"*200))
        assert settings.read() == before
    finally:
        settings.dispose()


def receive_configuration(channel):
    try:
        return channel.receive(timeout=10)
    finally:
        channel.close()


def test_configuration_is_delivered_to_spawned_worker_once():
    from pathlib import Path
    from brighteyes_mcs.acquisition.configuration_stream import ConfigurationStream
    channel = ConfigurationStream()
    expected = dict(mode="timestamp", width=1000, count=2**40, output="recording.raw")
    try:
        channel.publish(dict(expected, output=Path(expected["output"])))
        with pytest.raises(RuntimeError, match="once"):
            channel.publish(expected)
        with ProcessPoolExecutor(1, mp_context=mp.get_context("spawn")) as pool:
            assert pool.submit(receive_configuration, channel).result(timeout=15) == expected
    finally:
        channel.close()


def test_configuration_overflow_does_not_consume_publication():
    from brighteyes_mcs.acquisition.configuration_stream import ConfigurationStream
    channel = ConfigurationStream()
    try:
        with pytest.raises(ValueError, match="64 KiB"):
            channel.publish(dict(payload="x"*70000))
        channel.publish(dict(valid=True))
        assert channel.receive(timeout=1) == dict(valid=True)
    finally:
        channel.close()


def test_spawned_configuration_accepts_numpy_register_arrays_and_scalars(tmp_path):
    from brighteyes_mcs.acquisition.configuration_stream import ConfigurationStream
    channel = ConfigurationStream()
    try:
        channel.publish(dict(
            axis_start_offset_volts=np.array([-0.5, 0.25, 0.0]),
            axis_calibration_volts_per_step=np.arange(6, dtype=np.float64)[::2],
            count=np.uint64(2**60 + 3), dummy=np.bool_(True),
            extra=dict(output=tmp_path / "scan.raw", flags=[np.int32(7), np.array(False)]),
        ))
        with ProcessPoolExecutor(1, mp_context=mp.get_context("spawn")) as pool:
            received = pool.submit(receive_configuration, channel).result(timeout=15)
        assert received == dict(axis_start_offset_volts=[-0.5, 0.25, 0.0],
            axis_calibration_volts_per_step=[0.0, 2.0, 4.0], count=2**60 + 3, dummy=True,
            extra=dict(output=str(tmp_path / "scan.raw"), flags=[7, False]))
    finally:
        channel.close()


@pytest.mark.parametrize("invalid", [np.array([object()], dtype=object), np.array([1j])])
def test_unsupported_configuration_array_does_not_consume_publication(invalid):
    from brighteyes_mcs.acquisition.configuration_stream import ConfigurationStream
    channel = ConfigurationStream()
    try:
        with pytest.raises(TypeError, match="real numerical or boolean"):
            channel.publish(dict(invalid=invalid))
        channel.publish(dict(dummy=np.bool_(True)))
        assert channel.receive(timeout=1) == dict(dummy=True)
    finally:
        channel.close()

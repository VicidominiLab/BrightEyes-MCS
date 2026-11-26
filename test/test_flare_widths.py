"""Firmware 1.10 count widths: wire integrity, recording and saturation."""

import struct

import h5py
import numpy as np
import pytest

from brighteyes_mcs.acquisition.detectors.flare import v19
from brighteyes_mcs.acquisition.detectors.flare.config import (
    FlareSettings, bin_bytes, configuration_from_gui, stream_parameters,
)
from brighteyes_mcs.acquisition.detectors.flare.decoder import FlareDecoder
from brighteyes_mcs.acquisition.detectors.flare.dfd import FlareDfdDecoder, layout_for
from brighteyes_mcs.acquisition.flare import FlareAcquisition
from brighteyes_mcs.hardware.flare import decode_firmware_timestamp, decode_firmware_version
from brighteyes_mcs.storage.raw import convert_raw_acquisition
from test import test_flare_v19 as baseline
from test.test_flare_v19 import accepted as accepted32


FIRMWARE = dict(baseline.FIRMWARE, intensity_count_bits=[8, 16, 32],
                dfd_count_bits=[8, 16, 32], supported_dfd_formats=["DFD3", "DFD4"])


def request(dfd, channels, intensity_bits, dfd_bits):
    return configuration_from_gui(
        dict(nx=2, ny=1, nframe=1, nrep=1, timebin_per_pixel=2,
             time_resolution=50, spad_channels=str(channels), dfd_enable=dfd),
        100000000, FlareSettings(intensity_count_bits=intensity_bits, dfd_count_bits=dfd_bits),
        firmware=FIRMWARE,
    )


def accepted(c):
    a = accepted32(c)
    dfd = c["acquisition_mode"] == "dfd"
    bits = c["dfd_count_bits" if dfd else "intensity_count_bits"]
    a.update(count_bits=bits, dfd_count_bits=c["dfd_count_bits"])
    if dfd:
        # Use request layout until all accepted metadata has been updated.
        layout = layout_for(c)
        a.update(stream_format=f"DFD{layout.format_version}", stream_format_version=layout.format_version,
                 record_bytes=layout.record_bytes, padded_channels=layout.padded_channels,
                 padding_channel_indices=list(range(layout.stream_channels, layout.padded_channels)))
    else:
        a.update(stream_format="FLR4" if bits == 32 else "FLR5",
                 record_bytes=bin_bytes(c["channels"], bits))
    a["total_bytes"] = a["record_bytes"] * a["total_records"]
    return a


def intensity_fixture(c, run_id):
    bits = c["count_bits"]
    dtype = f"<u{bits // 8}"
    rows, raw = [], bytearray()
    for ordinal in range(c["total_records"]):
        row = np.arange(c["channels"], dtype=np.uint64) + ordinal
        row[0] = (1 << bits) - 1
        row = row.astype(dtype)
        # This fixture has one line, frame and repetition, two time bins.
        header = (c["channels"] | ((ordinal % 2) << 8) | ((ordinal // 2) << 40)
                  | ((run_id & 255) << 48) | ({8: 0xA0, 16: 0xA1, 32: 0xA2}[bits] << 56))
        payload = row.tobytes()
        raw.extend(struct.pack("<Q", header) + payload
                   + bytes(c["record_bytes"] - 16 - len(payload))
                   + struct.pack("<Q", 0x465047415F454E44))
        rows.append(row)
    return bytes(raw), np.stack(rows)


def scope_fixture(c, ordinal=0, run_id=0x12345678):
    layout = layout_for(c)
    ticks = c["dwell"] * c["bins_per_pixel"]
    first = (ordinal, 0, 0, 0, 0, 0, 0)
    last = (*first[:-1], c["bins_per_pixel"] - 1)
    envelope = [0x53435031 << 32 | 16, run_id << 32 | ordinal, 5 << 32,
                1 << 32 | 1, ordinal * ticks, (ordinal + 1) * ticks]
    envelope.extend(a << 32 | b for a, b in zip(first, last, strict=True))
    envelope.extend([layout.magic, layout.count_bits << 32 | 91,
                     layout.payload_words << 32 | c["channels"]])
    inner = [layout.magic << 32 | layout.stream_channels << 16 | 91,
             run_id << 32 | ordinal, 0, 0, layout.payload_words << 32]
    payload = np.zeros((91, layout.padded_channels), dtype=layout.dtype)
    payload[:, :layout.stream_channels] = 1
    payload[0, 0] = (1 << layout.count_bits) - 1
    return (struct.pack("<21Q", *envelope, *inner) + payload.tobytes()
            + struct.pack("<Q", 0x4446445F454E4421), payload[:, :layout.stream_channels])


@pytest.mark.parametrize("dfd", [False, True])
@pytest.mark.parametrize("channels", [25, 49])
@pytest.mark.parametrize("bits", [8, 16, 32])
def test_wire_fragmentation_and_negotiated_lengths(dfd, channels, bits):
    c = request(dfd, channels, bits, bits)
    a = v19.validate_accepted(c, accepted(c))
    if dfd:
        records = [scope_fixture(a, i) for i in range(a["total_records"])]
        raw, expected = b"".join(r[0] for r in records), np.stack([r[1] for r in records])
    else:
        raw, expected = intensity_fixture(a, 0x12345678)
    decoder = (FlareDfdDecoder if dfd else FlareDecoder)(a, 0x12345678)
    chunks = [decoder.feed(raw[i:i + 127]) for i in range(0, len(raw), 127)]
    decoder.finish()
    actual = np.concatenate(chunks)
    assert actual.dtype == np.dtype(f"u{bits // 8}")
    assert stream_parameters(a)[0] == a["record_bytes"]
    assert len(raw) == a["total_bytes"]
    np.testing.assert_array_equal(actual, expected)
    for field in ("count_bits", "record_bytes", "total_bytes", "stream_format"):
        bad = dict(a)
        bad[field] = "wrong"
        with pytest.raises(ValueError):
            v19.validate_accepted(c, bad)


@pytest.mark.parametrize("intensity_bits", [8, 16, 32])
@pytest.mark.parametrize("dfd_bits", [8, 16, 32])
def test_independent_selection_and_settings_round_trip(intensity_bits, dfd_bits):
    for dfd in (False, True):
        c = request(dfd, 25, intensity_bits, dfd_bits)
        assert (c["intensity_count_bits"], c["dfd_count_bits"]) == (intensity_bits, dfd_bits)
        v19.validate_accepted(c, accepted(c))
    settings = FlareSettings(intensity_count_bits=intensity_bits, dfd_count_bits=dfd_bits)
    assert FlareSettings.from_legacy(settings.legacy_values()).validate() == settings
    with pytest.raises(ValueError, match="advertise"):
        v19.validate_widths(dict(intensity_count_bits=8), baseline.FIRMWARE)


@pytest.mark.parametrize("dfd", [False, True])
@pytest.mark.parametrize("channels", [25, 49])
@pytest.mark.parametrize("bits", [8, 16, 32])
def test_capture_saturation_and_lossless_offline_conversion(tmp_path, monkeypatch, dfd, channels, bits):
    monkeypatch.setattr(baseline, "accepted", accepted)
    monkeypatch.setattr(baseline, "record", scope_fixture)
    monkeypatch.setattr(baseline, "raw_fixture", intensity_fixture)
    c = request(dfd, channels, bits, bits)
    service = baseline.Service(c)
    service.firmware = FIRMWARE
    settings = FlareSettings(host="127.0.0.1", receiver_host="127.0.0.1",
                             bind_host="127.0.0.1", receiver_port=0,
                             intensity_count_bits=bits, dfd_count_bits=bits)
    snapshots = []
    path = tmp_path / "capture.h5"
    result = FlareAcquisition(settings, c, filename=path, on_snapshot=snapshots.append,
                              client_factory=lambda _: service).run()
    assert result.get("error") is None, result
    assert result["complete"]
    final = snapshots[-1]
    assert final["count_bits"] == bits
    assert final["fingerprint_saturation"][0] == final["bins"]
    assert not final["fingerprint_saturation"][1:].any()
    assert final["saturation_samples"] == final["bins"] * (91 if dfd else 1)
    converted = tmp_path / "converted.h5"
    convert_raw_acquisition(path.with_suffix(".flare.json"), converted)
    with h5py.File(path) as original, h5py.File(converted) as offline:
        assert original["data"].dtype == np.dtype(f"u{bits // 8}")
        assert original.attrs["count_bits"] == bits
        assert original["data"].attrs["count_bits"] == bits
        np.testing.assert_array_equal(original["data"][:], offline["data"][:])


@pytest.mark.parametrize("dfd", [False, True])
def test_sticky_overflow_prevents_success_even_when_bytes_are_complete(tmp_path, monkeypatch, dfd):
    monkeypatch.setattr(baseline, "accepted", accepted)
    monkeypatch.setattr(baseline, "record", scope_fixture)
    monkeypatch.setattr(baseline, "raw_fixture", intensity_fixture)
    c = request(dfd, 25, 8, 8)
    service = baseline.Service(c)
    service.firmware = FIRMWARE
    status = service.status
    service.status = lambda: dict(status(), count_overflow={"intensity": not dfd, "dfd": dfd})
    settings = FlareSettings(host="127.0.0.1", receiver_host="127.0.0.1", receiver_port=0)
    path = tmp_path / "overflow.h5"
    result = FlareAcquisition(settings, c, filename=path, client_factory=lambda _: service).run()
    assert not result["complete"]
    assert "overflow" in result["error"]
    with h5py.File(path) as output:
        assert not output.attrs["complete"]


def test_firmware_register_calendar_and_semantic_version():
    stamp = 26 << 27 | 11 << 23 | 26 << 17 | 9 << 12 | 28 << 6 | 17
    assert decode_firmware_version(0x10A00) == "1.10.0"
    assert decode_firmware_timestamp(stamp) == "2026-11-26 09:28:17"
    for bad in (None, True, -1, 1 << 32, "bad"):
        assert decode_firmware_version(bad) == "Unknown"
        assert decode_firmware_timestamp(bad) == "Unknown"
    for bad in (0, 31 << 27 | 2 << 23 | 26 << 17, stamp | 63):
        assert decode_firmware_timestamp(bad) == "Unknown"


@pytest.mark.parametrize("dfd", [False, True])
@pytest.mark.parametrize("bits", [8, 16, 32])
@pytest.mark.parametrize("damage", ["marker", "padding", "tail", "truncated", "extra"])
def test_compact_stream_rejects_corrupt_or_incomplete_records(dfd, bits, damage):
    a = accepted(request(dfd, 25, bits, bits))
    decoder = (FlareDfdDecoder if dfd else FlareDecoder)(a, 0x12345678)
    if dfd:
        raw = b"".join(scope_fixture(a, i)[0] for i in range(a["total_records"]))
        layout = layout_for(a)
        padding = 21 * 8 + (90 * layout.padded_channels + layout.stream_channels) * bits // 8
    else:
        raw = intensity_fixture(a, 0x12345678)[0]
        padding = 8 + 25 * bits // 8
    raw = bytearray(raw)
    if damage == "truncated":
        del raw[-1]
    elif damage == "extra":
        raw.extend(raw[:a["record_bytes"]])
    else:
        raw[{"marker": 7, "padding": padding, "tail": a["record_bytes"] - 1}[damage]] ^= 1
    with pytest.raises(ValueError):
        decoder.feed(raw)
        decoder.finish()

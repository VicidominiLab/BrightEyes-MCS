"""Controlled NI native-stream acceptance: dummy data, zero span, lasers off."""

import argparse
import json
from pathlib import Path
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from brighteyes_mcs.hardware.fpga import FpgaHandle


def verify(bitfile, address, pixels, time_us, bins):
    handle = FpgaHandle(bitfile, address, list_fifos=["stream_out_main"], use_rust_fifo=True,
                        requested_fifo_depth=65536, debug=False)
    handle.set_fifo_chuck_size_digital(2*bins)
    handle.set_fifo_chuck_size_analog(bins)
    safe = dict(dummy_data_enable=True, stream_out_main_enable=True, stream_out_aux_enable=False,
        axis_start_offset_volts=np.zeros(3), axis_calibration_volts_per_step=np.zeros(3),
        max_pixel=pixels, max_line=pixels, max_frame=1, max_repetition=2,
        max_time_bins_per_pixel=bins, max_circular_point=1, max_circular_repetition=1,
        circular_scan_enable=False, time_bin_dwell_cycles=int(round(time_us*40)),
        dfd_enable=False, dfd_laser_sync_debug_enable=False,
        laser_force_pulsing_enable=False, laser_time_bin_mode_enable=True, max_laser_time_bin=1,
        start_command=False, stop_command=False,
        wait_laser_startup_cycles=0, wait_post_frame_cycles=0,
        **{f"laser_{i}_enable": False for i in range(1, 5)})
    source = handle.configuration["fifo_session"]
    expected = pixels*pixels*bins*2
    try:
        handle.run(safe)
        handle.runfpga()
        for name, value in safe.items():
            handle.register_write_checked(name, value)
        source.begin_epoch(["stream_out_main"])
        source.open_readers()
        deadline = time.monotonic()+10
        while handle.configuration["ni_state"].status.fifo_epoch != source.manifest.epoch:
            state = handle.configuration["ni_state"].status.snapshot()
            if state["error"]:
                raise RuntimeError(state["error"])
            if time.monotonic() >= deadline:
                raise TimeoutError("Native FIFO producer did not become ready")
            time.sleep(0.01)
        readback = handle.register_read(["dummy_data_enable", "dfd_enable", "axis_calibration_volts_per_step",
                                        "laser_force_pulsing_enable", *[f"laser_{i}_enable" for i in range(1, 5)]])
        assert readback["dummy_data_enable"]
        assert not readback["dfd_enable"]
        assert not any(readback["axis_calibration_volts_per_step"])
        assert not readback["laser_force_pulsing_enable"]
        assert not any(readback[f"laser_{i}_enable"] for i in range(1, 5))
        started = time.monotonic()
        handle.register_write_checked("start_command", True)
        received, blocks = 0, 0
        deadline = started + max(15, pixels*pixels*time_us*bins*1e-6+10)
        import queue
        while received < expected:
            try:
                packet = source.receive_packet(timeout=0.1)
            except queue.Empty:
                if handle.configuration["ni_state"].status.error:
                    raise RuntimeError(handle.configuration["ni_state"].status.error) from None
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"Received {received}/{expected} words") from None
                continue
            words, count = packet["stream_out_main"]
            assert words.dtype == np.uint64 and len(words) == count
            received += count
            blocks += 1
        assert received == expected
        elapsed = time.monotonic()-started
        flags = handle.register_read(["internal_fifo_spad_overflow_flag", "internal_fifo_dfd_overflow_flag"])
        # Only the selected SPAD FIFO participates in this normal-mode probe.
        # Preserve inactive DFD diagnostics in the report without treating them
        # as a loss in the stream under test.
        assert not flags["internal_fifo_spad_overflow_flag"], flags
        return dict(pixels=pixels, time_us=time_us, bins=bins, expected_words=expected,
                    received_words=received, blocks=blocks, seconds=elapsed,
                    bytes_per_second=received*8/elapsed, dummy=True, zero_span=True, lasers=False,
                    overflow_flags=flags)
    finally:
        source.pause()
        try:
            if handle.fpga_handle_process_isAlive():
                handle.register_write_checked("stop_command", True)
                handle.register_write_checked("start_command", False)
        finally:
            try:
                handle.stop()
            finally:
                source.close()
                handle.configuration["ni_state"].close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bitfile", required=True)
    parser.add_argument("--address", default="RIO0")
    parser.add_argument("--pixels", type=int, default=16)
    parser.add_argument("--time-us", type=float, default=2)
    parser.add_argument("--bins", type=int, default=10)
    parser.add_argument("--output")
    args = parser.parse_args()
    if not 1 <= args.pixels <= 1000 or not 0.5 <= args.time_us <= 100 or not 1 <= args.bins <= 100:
        parser.error("Acceptance geometry/timing outside the declared controlled range")
    result = verify(args.bitfile, args.address, args.pixels, args.time_us, args.bins)
    encoded = json.dumps(result, indent=2)
    print(encoded)
    if args.output:
        Path(args.output).write_text(encoded+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()

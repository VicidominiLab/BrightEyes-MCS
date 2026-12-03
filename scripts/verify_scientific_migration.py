"""Controlled NI end-to-end acceptance: dummy data, zero span, lasers disabled."""

import argparse
import json
import os
from pathlib import Path
import sys
import time

import h5py
import numpy as np
import psutil

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from brighteyes_mcs.acquisition.manager import McsManager


class RunMetrics:
    """Sample process RSS (including shared pages), CPU and stream lag."""

    def __init__(self, manager):
        self.manager = manager
        workers = [manager.fpga_handle.fpga_handle_process, manager.dataProcess,
                   manager.previewProcess, manager.raw_writer_process, manager.h5_manager_process]
        self.processes = [psutil.Process(pid) for pid in
                          [os.getpid(), *[worker.pid for worker in workers if worker is not None]]]
        self.initial_cpu = {}
        self.last_cpu = {}
        self.peak_rss = self.peak_backlog = 0
        self.sample()

    def sample(self):
        rss = 0
        for process in self.processes:
            try:
                rss += process.memory_info().rss
                cpu = process.cpu_times()
                seconds = cpu.user+cpu.system
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
            self.initial_cpu.setdefault(process.pid, seconds)
            self.last_cpu[process.pid] = seconds
        self.peak_rss = max(self.peak_rss, rss)
        source = self.manager.fpga_handle.configuration["fifo_session"]
        backlog = source.pending_blocks()+sum(channel.pending_blocks()
                    for channel in self.manager.data_streams.values())
        self.peak_backlog = max(self.peak_backlog, backlog)

    def result(self):
        return dict(peak_process_rss_sum_bytes=self.peak_rss,
            sampled_cpu_seconds=sum(value-self.initial_cpu[pid] for pid, value in self.last_cpu.items()),
            peak_backlog_blocks=self.peak_backlog)


def verify(bitfile, address, output, *, dfd=False, raw=False, pixels=16):
    bins = 91 if dfd else 10
    manager = McsManager(filename=bitfile, address=address)
    manager.set_bit_file(bitfile)
    manager.set_DFD_nbins(91)
    manager.set_dfd_enable(dfd)
    manager.setActivatedFifo(["stream_out_main"])
    manager.set_preview_buffer_capacity_samples(256)
    manager.set_requested_fifo_depth(65536)
    manager.configure_processing(channel="Sum", show_preview=True)
    manager.set_do_not_save(False)
    manager.raw_stream_mode = raw
    safe = dict(dummy_data_enable=True, stream_out_main_enable=True, stream_out_aux_enable=False,
        axis_start_offset_volts=np.zeros(3), axis_calibration_volts_per_step=np.zeros(3),
        max_pixel=pixels, max_line=pixels, max_frame=1, max_repetition=2,
        max_time_bins_per_pixel=bins, max_circular_point=1, max_circular_repetition=1,
        circular_scan_enable=False, time_bin_dwell_cycles=80, dfd_enable=dfd,
        dfd_laser_sync_debug_enable=False, laser_force_pulsing_enable=False,
        laser_time_bin_mode_enable=True, max_laser_time_bin=1,
        start_command=False, stop_command=False, wait_laser_startup_cycles=0,
        wait_post_frame_cycles=0, **{f"laser_{i}_enable": False for i in range(1, 5)})
    reports = []
    try:
        manager.connect(safe, ["stream_out_main"])
        for epoch in range(2):
            manager.quick_reset_fpga()
            manager.setRegistersDict(safe)
            readback = manager.fpga_handle.register_read([
                "dummy_data_enable", "axis_calibration_volts_per_step", "laser_force_pulsing_enable",
                *[f"laser_{i}_enable" for i in range(1, 5)]])
            assert readback["dummy_data_enable"] and not any(readback["axis_calibration_volts_per_step"])
            assert not readback["laser_force_pulsing_enable"]
            assert not any(readback[f"laser_{i}_enable"] for i in range(1, 5))
            mode = ("dfd" if dfd else "normal") + ("-raw" if raw else "-h5")
            path = output / f"{mode}-{pixels}-{epoch}.{'raw' if raw else 'h5'}"
            if path.exists():
                raise FileExistsError(path)
            manager.set_filename_h5(str(path))
            manager.set_raw_output_files({"stream_out_main": str(path)} if raw else {})
            manager.run()
            source = manager.fpga_handle.configuration["fifo_session"]
            deadline = time.monotonic()+max(30, pixels*pixels*bins*2e-6*5+15)
            while manager.fpga_handle.configuration["ni_state"].status.fifo_epoch != source.manifest.epoch:
                error = manager.get_acquisition_error()
                if error:
                    raise RuntimeError(error)
                assert time.monotonic() < deadline, "Pipeline did not become ready"
                time.sleep(0.01)
            metrics = RunMetrics(manager)
            started = time.monotonic()
            manager.setRegistersDict({"start_command": True})
            while not manager.acquisition_is_done():
                metrics.sample()
                error = manager.get_raw_error() if raw else manager.get_acquisition_error()
                if error:
                    raise RuntimeError(error)
                assert time.monotonic() < deadline, "Pipeline did not complete"
                time.sleep(0.01)
            expected = pixels*pixels*bins*2
            metrics.sample()
            assert manager.getCurrentAcquistionElement("stream_out_main") == expected
            assert manager.getCurrentPreviewElement("stream_out_main") == expected
            flags = manager.fpga_handle.register_read([
                "internal_fifo_spad_overflow_flag", "internal_fifo_dfd_overflow_flag"])
            assert not flags["internal_fifo_dfd_overflow_flag" if dfd else "internal_fifo_spad_overflow_flag"]
            if raw:
                assert path.stat().st_size == expected*8
            else:
                assert manager.h5_service.state.recording_closed
                with h5py.File(path) as saved:
                    assert saved["data"].shape == (1, 1, pixels, pixels, bins, 25)
                assert manager.getPreviewImage().shape == (pixels, pixels)
            reports.append(dict(mode=mode, epoch=epoch, words=expected,
                seconds=time.monotonic()-started, pixels=pixels, overflow_flags=flags,
                dummy=True, zero_span=True, lasers=False, **metrics.result()))
            stopping = time.monotonic()
            manager.stopPreview()
            manager.stopAcquisition(keep_fpga_loaded=True)
            reports[-1]["stop_seconds"] = time.monotonic()-stopping
        return reports
    finally:
        try:
            if manager.fpga_handle is not None and manager.is_connected:
                manager.quick_reset_fpga()
            manager.stopPreview()
            manager.stopAcquisition()
        finally:
            if manager.fpga_handle is not None:
                manager.fpga_handle.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bitfile", required=True)
    parser.add_argument("--address", default="RIO0")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pixels", type=int, default=16)
    args = parser.parse_args()
    if not 1 <= args.pixels <= 200:
        parser.error("Controlled acceptance supports 1..200 pixels per side")
    args.output.mkdir(parents=True, exist_ok=True)
    reports = []
    for dfd, raw in ((False, False), (True, False), (False, True), (True, True)):
        reports.extend(verify(args.bitfile, args.address, args.output,
                              dfd=dfd, raw=raw, pixels=args.pixels))
        (args.output / "report.json").write_text(json.dumps(reports, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(reports, indent=2))


if __name__ == "__main__":
    main()

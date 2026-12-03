"""Run deterministic spawned acquisitions for comparison with an original checkout.

Run once with --package-root pointing at the reference checkout and once at the
working checkout. Compare the resulting manifests with --compare. No hardware
connection is opened. Output directories must be new.
"""

import argparse
import hashlib
import json
from pathlib import Path
import sys
import time
from types import SimpleNamespace
from unittest.mock import MagicMock, patch


class ProcessMetrics:
    """Observed process cost and backlog for this software-driven acquisition."""

    def __init__(self):
        import psutil

        self.root = psutil.Process()
        self.cpu_start = sum(self.root.cpu_times()[:2])
        self.child_cpu = {}
        self.peak_rss = 0
        self.peak_backlog = [0, 0]

    def sample(self, manager):
        import psutil

        processes = [self.root, *self.root.children(recursive=True)]
        rss = 0
        for process in processes:
            try:
                rss += process.memory_info().rss
                if process.pid != self.root.pid:
                    self.child_cpu[process.pid] = sum(process.cpu_times()[:2])
            except psutil.NoSuchProcess:
                continue
        self.peak_rss = max(self.peak_rss, rss)
        backlog = manager.get_stream_status()
        self.peak_backlog = [
            max(old, current) for old, current in zip(self.peak_backlog, backlog, strict=True)
        ]

    def result(self):
        return dict(
            observed_cpu_seconds=sum(self.root.cpu_times()[:2])
            - self.cpu_start
            + sum(self.child_cpu.values()),
            peak_summed_rss_bytes=self.peak_rss,
            peak_backlog=self.peak_backlog,
        )


def wait_for(predicate, manager, timeout=20):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        manager.verification_metrics.sample(manager)
        if predicate():
            return
        for role in ("preview", "raw_writer"):
            process = manager.process_supervisor.get(role)
            if process is not None and process.exitcode not in (None, 0):
                raise RuntimeError(f"{role} failed: {process.exitcode}")
        time.sleep(0.005)
    raise TimeoutError("Scientific worker did not acknowledge completion")


def scan_register_manifest(channels, dfd, snake):
    """Exercise the real GUI acquisition entry point with inert controls/services."""
    import numpy as np
    from brighteyes_mcs.ui.qt.main_window import MainWindow

    class Controls:
        def __init__(self):
            self.controls = {}

        def __getattr__(self, name):
            if name not in self.controls:
                control = MagicMock()
                control.value.return_value = 1
                control.isChecked.return_value = False
                control.currentText.return_value = "1"
                control.currentIndex.return_value = 0
                self.controls[name] = control
            return self.controls[name]

    ui = Controls()
    for name, value in {
        "spinBox_nx": 3,
        "spinBox_ny": 2,
        "spinBox_nframe": 2,
        "spinBox_timeresolution": 2.5,
        "spinBox_time_bin_per_px": 6 if dfd else 2,
        "spinBox_range_x": 5.0,
        "spinBox_range_y": 7.0,
        "spinBox_range_z": 9.0,
        "spinBox_calib_x": 2.0,
        "spinBox_calib_y": 3.0,
        "spinBox_calib_z": 4.0,
        "spinBox_offExtra_x_V": 0.1,
        "spinBox_offExtra_y_V": 0.2,
        "spinBox_offExtra_z_V": 0.3,
    }.items():
        getattr(ui, name).value.return_value = value
    ui.comboBox_spad_channels.currentText.return_value = str(channels)
    ui.checkBox_DFD.isChecked.return_value = dfd
    ui.checkBox_circular.isChecked.return_value = dfd
    ui.checkBox_snake.isChecked.return_value = snake
    ui.checkBox_snake_z.isChecked.return_value = snake
    window = SimpleNamespace(
        ui=ui,
        mcs_manager=MagicMock(),
        plugin_signals=MagicMock(),
        spad_channels=channels,
        clock_base=40,
        _mcs_saving_suppressed=False,
    )
    for name in (
        "circularMotionActivateChanged",
        "spadChannelsChanged",
        "compensationDelayForSnakeChanged",
        "updateMaxMinVoltages",
        "analogOutChanged",
        "configure_analog",
        "configure_stream_enables",
        "activateShowPreview",
        "update_fingerprint_mask",
    ):
        setattr(window, name, MagicMock())
    window._current_detector_model = lambda: "SPAD Array"
    window._update_offset_voltage_labels = lambda: (1.25, 2.5, -1.0)
    window.tagClockRegisters = lambda: {"tag_x_clock_invert": True}
    window.ttm_remote_is_up = lambda: False
    window.defineFilename = lambda **_kwargs: "fixture.h5"
    window.rect_roi = MagicMock()
    window.timerPreviewImg = MagicMock()
    registers = []
    window.setRegistersDict = lambda values: registers.append(values)
    MainWindow.initializeAcquisition(window, do_not_save=False, do_run=False)
    return [
        {
            key: value.tolist() if isinstance(value, np.ndarray) else value
            for key, value in values.items()
        }
        for values in registers
    ]


def recording(folder, channels, dfd, snake, raw=False, benchmark=False):
    import numpy as np
    import pyqtgraph as pg
    from brighteyes_mcs.acquisition.fifo_session import FifoSession
    from brighteyes_mcs.acquisition.manager import McsManager
    from brighteyes_mcs.acquisition.software_trigger import SoftwareTriggerSession
    from brighteyes_mcs.ui.qt.main_window import MainWindow

    manager = McsManager()
    incoming = FifoSession()
    manager.fpga_handle = MagicMock()
    manager.fpga_handle.configuration = {"fifo_session": incoming}
    manager.fpga_handle.register_read_all.return_value = {}
    manager.is_connected = True
    width, height = (128, 64) if benchmark else (3, 2)
    registers = dict(
        max_frame=2,
        max_repetition=3,
        max_pixel=width,
        max_line=height,
        max_time_bins_per_pixel=6 if dfd else 2,
        max_circular_point=1,
        max_circular_repetition=1,
        time_bin_dwell_cycles=40,
        axis_start_offset_volts=[1.0, 2.0, 3.0],
        axis_calibration_volts_per_step=[0.1, 0.2, 0.5],
        laser_1_enable=True,
        laser_2_enable=False,
        laser_3_enable=True,
        laser_4_enable=False,
        laser_force_pulsing_enable=True,
        laser_off_after_measurement_enable=False,
        wait_laser_first_time_only_enable=True,
        slave_mode_enable=False,
        z_snake_scan_enable=snake,
        xy_snake_scan_enable=snake,
    )
    manager.registers_configuration = dict(registers)
    manager.quick_reset_fpga = MagicMock()
    manager.check_fpga_alive = MagicMock(return_value=0)
    manager.set_spad_channels(channels)
    manager.set_DFD_nbins(6 if dfd else 81)
    manager.set_dfd_enable(dfd)
    manager.set_activate_snake_walk_xy(snake)
    manager.set_activate_snake_walk_z(snake)
    manager.set_preview_buffer_capacity_samples(128)
    manager.setActivatedFifo(["stream_out_main", "stream_out_aux"])
    manager.activateShowPreview(True)
    manager.configure_processing(channel="Sum", autocorrelation=False, trace=True)
    filename = folder / "recording.h5"
    manager.set_filename_h5(str(filename))
    manager.set_do_not_save(False)
    manager.set_raw_stream_mode(raw)
    if raw:
        manager.set_raw_output_files(
            {name: str(folder / (name + ".raw")) for name in manager.activated_fifos_list}
        )
    session = SoftwareTriggerSession(manager)
    manager.software_trigger_session = session
    session.prepare()
    manager.verification_metrics = ProcessMetrics()
    started = time.monotonic()
    try:
        with patch(
            "brighteyes_mcs.acquisition.detectors.spad.pipeline.SpadDetectorPipeline.make_data_preprocess",
            return_value=None,
        ):
            manager.run()
        wait_for(manager.worker_ready, manager)
        session.arm()
        for frame in range(4):
            if not session.trigger():
                raise RuntimeError("Frame trigger was rejected")
            for fifo in manager.activated_fifos_list:
                size = manager.getExpectedFifoElementsPerFrame(fifo)
                # Valid FIFO word widths with repeatable nonzero detector counts.
                words = np.arange(size, dtype=np.uint64)
                words = words * np.uint64(0x1020304050607) + np.uint64(frame + 1)
                split = (2 if channels == 25 else 8) if fifo == "stream_out_main" else 1
                if raw:
                    incoming.publish_packet(fifo, words)
                else:
                    manager.data_streams[fifo].send_block(words[:-split])
                    manager.data_streams[fifo].send_block(words[-split:])
            wait_for(lambda frame=frame: session.received_frames() == frame + 1, manager)
            session.poll()
        wait_for(manager.acquisition_is_done, manager)
        elapsed = time.monotonic() - started
        metrics = manager.verification_metrics.result()
        stop_started = time.monotonic()
        manager.stopPreview()
        manager.stopAcquisition()
        metrics["completed_stop_seconds"] = time.monotonic() - stop_started

        ui = MagicMock()
        ui.checkBox_uttmActivate.isChecked.return_value = False
        ui.lineEdit_comment.toPlainText.return_value = "HDF5 compatibility fixture"
        gui_before = dict(
            nx=width,
            ny=height,
            nframe=2,
            nrep=2,
            spad_channels=str(channels),
            detector_model="SPAD Array",
            custom={"future": "retained"},
        )
        image_plot = pg.PlotWidget()
        image_item = pg.ImageItem(np.arange(6).reshape(2, 3))
        image_plot.addItem(image_item)
        window = SimpleNamespace(
            ui=ui,
            mcs_manager=manager,
            started_normal=True,
            started_preview=False,
            _mcs_saving_suppressed=False,
            raw_stream_mode=raw,
            completed_acquisition_count=0,
            raw_stream_output_files={name: name + ".raw" for name in manager.activated_fifos_list},
            spad_channels=channels,
            clock_base=40,
            configurationFPGA_dict=registers,
            configurationGUI_dict_beforeStart=gui_before,
            currentImage_size=np.array([3, 2, 2]),
            currentImage_pos=np.array([1, 2, 3]),
            currentImage_pixels=np.array([width, height, 2]),
            im_widget=SimpleNamespace(imageItem=image_item),
            plugin_signals=MagicMock(),
            ttm_remote_is_up=lambda: False,
            _make_status_timestamp=lambda: "2026-12-01T00:00:00+01:00",
            _gui_config_for_h5=MainWindow._gui_config_for_h5,
            getGUI_data=lambda: dict(gui_before, comment="after acquisition"),
            _publish_filename_to_console=lambda _filename: None,
            PROGRAM_STATE_ACQUISITION_DONE="acquisition_done",
        )

        def stop():
            window.started_normal = False
            window.started_preview = False

        window.stop = stop
        MainWindow.finalizeAcquisition(window)
        image_plot.close()
        return (
            filename,
            dict(elapsed_seconds=elapsed, channels=channels, dfd=dfd, snake=snake, raw=raw),
            metrics,
        )
    finally:
        manager.stopPreview()
        manager.stopAcquisition()
        incoming.close()
        manager.scientific_state.close()


def manifest(filename):
    import h5py
    import numpy as np

    def value(item):
        if isinstance(item, np.ndarray):
            return dict(dtype=item.dtype.str, shape=list(item.shape), value=item.tolist())
        if isinstance(item, np.generic):
            return dict(dtype=item.dtype.str, value=item.item())
        if isinstance(item, bytes):
            return dict(bytes=item.hex())
        return item

    result = {}
    with h5py.File(filename) as file:

        def visit(name, item):
            entry = dict(attributes={key: value(item.attrs[key]) for key in sorted(item.attrs)})
            if isinstance(item, h5py.Dataset):
                array = item[()]
                payload = (
                    b"".join(np.asarray(row).tobytes() for row in array)
                    if array.dtype.kind == "O"
                    else array.tobytes()
                )
                entry.update(
                    shape=list(item.shape),
                    dtype=item.dtype.str,
                    maxshape=list(item.maxshape),
                    chunks=list(item.chunks) if item.chunks else None,
                    compression=item.compression,
                    sha256=hashlib.sha256(payload).hexdigest(),
                )
            result[name] = entry

        visit("/", file)
        file.visititems(visit)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--compare", type=Path)
    parser.add_argument(
        "--benchmark",
        action="store_true",
        help="Use 128 by 64 pixels for a larger software pipeline workload",
    )
    args = parser.parse_args()
    sys.path.insert(0, str(args.package_root.resolve()))
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication([])
    args.output.mkdir(parents=True, exist_ok=False)
    results = {}
    for channels, dfd, snake, raw in (
        (25, False, False, False),
        (49, False, True, False),
        (25, True, True, False),
        (25, False, False, True),
    ):
        name = f"channels_{channels}_dfd_{dfd}_snake_{snake}_raw_{raw}"
        folder = args.output / name
        folder.mkdir()
        filename, settings, metrics = recording(folder, channels, dfd, snake, raw, args.benchmark)
        results[name] = dict(
            h5=manifest(filename),
            metrics=dict(settings, **metrics),
            scan_registers=scan_register_manifest(channels, dfd, snake),
        )
    report = args.output / "manifest.json"
    report.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    if args.compare:
        reference = json.loads(args.compare.read_text(encoding="utf-8"))
        reference = reference.get("cases", reference)
        for name, result in results.items():
            if result["h5"] != reference[name]["h5"]:
                raise RuntimeError(f"HDF5 output differs from reference: {name}; inspect {report}")
            if result["scan_registers"] != reference[name]["scan_registers"]:
                raise RuntimeError(f"GUI scan registers differ from reference: {name}")
    print(f"Verified {len(results)} deterministic HDF5 recordings: {report}")
    app.processEvents()


if __name__ == "__main__":
    main()

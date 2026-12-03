"""PreviewPresenter: Qt workflow adapter for the main window.

The window owns widgets and signals; this adapter coordinates one capability.
Existing window entry points delegate here to preserve signal and plug-in calls.
"""

from dataclasses import dataclass, field
import os
from ..controllers.presentation_state import optional
from brighteyes_mcs.logging_setup import logger
from ...acquisition.detectors.models import (
    DETECTOR_DISABLED,
    DETECTOR_PISPAD23_TS_UIMG,
    detector_uses_pispad23_pipeline,
    detector_uses_pispad23,
)
import numpy as np
import time
import pyqtgraph as pg


@dataclass
class PreviewTick:
    fifo_elements: dict = field(default_factory=dict)
    fifo_activated: list = field(default_factory=list)
    fifo_name: str = "stream_out_main"
    expected_fifo_elements: dict = field(default_factory=dict)
    expected_fifo_elements_per_frame: dict = field(default_factory=dict)
    current_preview_element: dict = field(default_factory=dict)
    number_of_threads_h5: int = 0
    time_res: float = 0.0
    time_bin: int = 1


class PreviewPresenter:
    def __init__(self, *, ui, display, run, services, view, actions, parent=None):
        self.ui = ui
        self.display = display
        self.run = run
        self.services = services
        self.view = view
        self.actions = actions
        self.parent = parent
        self._profile_pi = os.environ.get("MCS_PI_PROFILE") == "1"
        self._next_pi_plot_log = 0.0

    def timerPreviewImg_tick(self):
        """
        timer tick event for the preview image
        continuosly update the preview image
        """
        tick = PreviewTick()
        if not self.view.timerPreviewImg_tick_mutex.tryLock():
            logger.debug("self.timerPreviewImg_tick_lock called but busy")
            return
        if self.actions._current_detector_model() == DETECTOR_DISABLED:
            self.ui.label_tot_num_dat_point_val.setText("Detector disabled")
            self.ui.label_ETA.setText("--")
            self.view.timerPreviewImg_tick_mutex.unlock()
            return
        if detector_uses_pispad23(self.actions._current_detector_model()):
            try:
                self.actions._plot_pispad23_microimage()
            finally:
                self.view.timerPreviewImg_tick_mutex.unlock()
            return
        transport_error = self.services.manager.get_acquisition_error()
        if transport_error:
            logger.error("Acquisition transport failed: %s", transport_error)
            self.view.timerPreviewImg_tick_mutex.unlock()
            self.actions.stop()
            self.ui.statusBar.showMessage("Acquisition failed: " + transport_error, 15000)
            return
        tick.time_res = self.ui.spinBox_timeresolution.value()
        tick.time_bin = self.ui.spinBox_time_bin_per_px.value()
        tick.fifo_activated = []
        if self.ui.checkBox_fifo_analog.isChecked():
            tick.fifo_name = "stream_out_aux"
            tick.fifo_activated.append(tick.fifo_name)
        if self.ui.checkBox_fifo_digital.isChecked():
            tick.fifo_name = "stream_out_main"
            tick.fifo_activated.append(tick.fifo_name)
        if not (
            self.ui.checkBox_fifo_analog.isChecked() or self.ui.checkBox_fifo_digital.isChecked()
        ):
            logger.debug("Bug: No FIFO Selected")
        tick.fifo_elements = {
            fifo: self.services.manager.getCurrentAcquistionElement(fifo)
            for fifo in tick.fifo_activated
        }
        tick.expected_fifo_elements = {
            fifo: self.services.manager.getExpectedFifoElements(fifo)
            for fifo in tick.fifo_activated
        }
        tick.expected_fifo_elements_per_frame = {
            fifo: self.services.manager.getExpectedFifoElementsPerFrame(fifo)
            for fifo in tick.fifo_activated
        }
        tick.current_preview_element = {
            fifo: self.services.manager.getCurrentPreviewElement(fifo)
            for fifo in tick.fifo_activated
        }
        tick.number_of_threads_h5 = self.services.manager.get_number_of_threads_h5()
        data_point_str = ""
        for fifo in tick.fifo_activated:
            data_point_str = (
                data_point_str
                + fifo
                + " %d %% (%d / %d)\n"
                % (
                    100 * tick.fifo_elements[fifo] / tick.expected_fifo_elements[fifo],
                    tick.fifo_elements[fifo],
                    tick.expected_fifo_elements[fifo],
                )
            )
        self.ui.label_tot_num_dat_point_val.setText(data_point_str.rstrip())
        self.actions.update_acquisition_eta(tick.fifo_elements, tick.expected_fifo_elements)
        self.ui.progressBar_repetition.setMaximum(100.0)
        if self.run.raw_stream_mode:
            label_frame = ""
            label_repetition = ""
            for fifo in tick.fifo_activated:
                label_frame += "%d " % self.services.manager.get_current_z(fifo)
                label_repetition += "%d " % self.services.manager.get_current_rep(fifo)
            self.ui.label_current_time_val.setText("RAW")
            self.ui.label_current_frame_val.setText(label_frame)
            self.ui.label_current_repetition_val.setText(label_repetition)
            if tick.expected_fifo_elements[tick.fifo_name] != 0:
                self.ui.progressBar_repetition.setValue(
                    100.0
                    * tick.fifo_elements[tick.fifo_name]
                    / tick.expected_fifo_elements[tick.fifo_name]
                )
            else:
                self.ui.progressBar_repetition.setValue(0)
            if tick.fifo_elements[tick.fifo_name] != 0:
                self.ui.progressBar_frame.setMaximum(100.0)
            else:
                self.ui.progressBar_frame.setMaximum(0)
            self.ui.progressBar_frame.setValue(
                100.0
                * (
                    tick.fifo_elements[tick.fifo_name]
                    % tick.expected_fifo_elements_per_frame[tick.fifo_name]
                )
                / tick.expected_fifo_elements_per_frame[tick.fifo_name]
            )
            if self.services.manager.acquisition_is_almost_done():
                self.ui.pushButton_stop.setEnabled(self.services.pispad23_timetagging.active)
                self.ui.pushButton_acquisitionStart.setEnabled(False)
            raw_error = self.services.manager.get_raw_error()
            if raw_error:
                logger.error("RAW recording failed: %s", raw_error)
                self.view.timerPreviewImg_tick_mutex.unlock()
                self.actions.stop()
                self.ui.statusBar.showMessage("RAW recording failed: " + raw_error, 15000)
                return
            if (
                self.services.manager.acquisition_is_done()
                and self.actions._software_trigger_can_finalize()
            ):
                self.display.my_tick_counter += self.view.timerPreviewImg.interval()
                self.services.manager.acquisition_done_reset()
                self.actions.finalizeAcquisition()
            fifo1, fifo2 = self.services.manager.get_stream_status()
            self.ui.progressBar_fifo_digital.setValue(fifo1)
            self.ui.progressBar_fifo_analog.setValue(fifo2)
            self.ui.progressBar_saving.setValue(0)
            self.ui.label_preview_delay.setText("RAW")
            try:
                self.ui.label_fifo_last_pkt_size.setText(
                    "%d" % self.services.manager.get_last_packet_size()
                )
            except (AttributeError, KeyError, TypeError, OSError, EOFError):
                logger.debug("RAW last packet size is unavailable", exc_info=True)
            try:
                self.ui.label_last_preprocessed_size.setText(
                    "%d" % self.services.manager.getLastPreprocessedLen("stream_out_aux")
                )
            except (AttributeError, KeyError, OSError, EOFError):
                logger.debug("RAW auxiliary preprocessor size is unavailable", exc_info=True)
            try:
                self.ui.label_last_preprocessed_size.setText(
                    "%d" % self.services.manager.getLastPreprocessedLen("stream_out_main")
                )
            except (AttributeError, KeyError, OSError, EOFError):
                logger.debug("RAW main preprocessor size is unavailable", exc_info=True)
            self.view.timerPreviewImg_tick_mutex.unlock()
            return
        self._update_frame_progress(tick)
        self._update_trace_products(tick)
        self._update_image_and_fingerprint(tick)
        self._observe_completion(tick)
        self._update_backlog(tick)
        self.view.timerPreviewImg_tick_mutex.unlock()

    def getPreviewImage(self, projection="xy", rgb=False):
        """
        get the preview image
        """
        flare = optional(self.services.flare, None)
        if flare is not None and flare.selected is True:
            return self.run.current_image
        return self.services.preview_controller.image(
            self.services.manager, self.run.current_image, projection, rgb
        )

    def getPreviewFlatData(self):
        """
        get the preview flat data
        """
        return self.services.preview_controller.flat_data(
            self.services.manager, self.run.active_file
        )

    def getCurrentPreviewImage(self, preview_img=None):
        """
        get the current preview image
        """
        proj = self.ui.comboBox_view_projection.currentText()
        ch = self.ui.comboBox_plot_channel.currentText()
        if preview_img is None:
            if self.actions.isLifetimeColorChannel(ch) or ch in ("LIFETIME", "QUALITY"):
                preview_hcl = self.services.manager.getPreviewHclImage()
                if self.actions.isLifetimeColorChannel(ch):
                    preview_img = preview_hcl
                elif ch == "LIFETIME":
                    preview_img = preview_hcl[:, :, 0]
                else:
                    preview_img = preview_hcl[:, :, 1]
                if ch in ("LIFETIME", "QUALITY"):
                    proj = "xy"
            elif ch.startswith("RGB"):
                preview_img = self.actions.getPreviewImage(proj, rgb=True)
            else:
                preview_img = self.actions.getPreviewImage(proj)
        else:
            preview_img = np.asarray(preview_img)
        currentImage_size = self.run.current_image_size
        currentImage_pos = self.run.current_image_pos
        currentImage_pixels = self.run.current_image_pixels
        if currentImage_size[0] == 0.0:
            currentImage_size[0] = 1e-12
        if currentImage_size[1] == 0.0:
            currentImage_size[1] = 1e-12
        if currentImage_size[2] == 0.0:
            currentImage_size[2] = 1e-12
        if ch.startswith("RGB") or self.actions.isLifetimeColorChannel(ch):
            preview_img = np.moveaxis(preview_img, 0, 1)
            autoLevels = self.display.autoscale_image
            autoRange = False
            pos = (
                currentImage_pos[0] - currentImage_size[0] / 2.0,
                currentImage_pos[1] - currentImage_size[1] / 2.0,
            )
            scale = (
                currentImage_size[0] / currentImage_pixels[0],
                currentImage_size[1] / currentImage_pixels[1],
            )
        elif proj == "xy":
            preview_img = preview_img.T
            autoLevels = self.display.autoscale_image
            autoRange = False
            pos = (
                currentImage_pos[0] - currentImage_size[0] / 2.0,
                currentImage_pos[1] - currentImage_size[1] / 2.0,
            )
            scale = (
                currentImage_size[0] / currentImage_pixels[0],
                currentImage_size[1] / currentImage_pixels[1],
            )
        elif proj == "yx":
            autoLevels = self.display.autoscale_image
            autoRange = False
            pos = (
                currentImage_pos[1] - currentImage_size[1] / 2.0,
                currentImage_pos[0] - currentImage_size[0] / 2.0,
            )
            scale = (
                currentImage_size[1] / currentImage_pixels[1],
                currentImage_size[0] / currentImage_pixels[0],
            )
        elif proj == "zy":
            preview_img = preview_img.T
            autoLevels = self.display.autoscale_image
            autoRange = False
            pos = (
                currentImage_pos[2] - currentImage_size[2] / 2.0,
                currentImage_pos[1] - currentImage_size[1] / 2.0,
            )
            scale = (
                currentImage_size[2] / currentImage_pixels[2],
                currentImage_size[1] / currentImage_pixels[1],
            )
        elif proj == "yz":
            autoLevels = self.display.autoscale_image
            autoRange = False
            pos = (
                currentImage_pos[1] - currentImage_size[1] / 2.0,
                currentImage_pos[2] - currentImage_size[2] / 2.0,
            )
            scale = (
                currentImage_size[1] / currentImage_pixels[1],
                currentImage_size[2] / currentImage_pixels[2],
            )
        elif proj == "zx":
            autoLevels = self.display.autoscale_image
            autoRange = False
            pos = (
                currentImage_pos[2] - currentImage_size[2] / 2.0,
                currentImage_pos[0] - currentImage_size[0] / 2.0,
            )
            scale = (
                currentImage_size[2] / currentImage_pixels[2],
                currentImage_size[0] / currentImage_pixels[0],
            )
        elif proj == "xz":
            preview_img = preview_img.T
            autoLevels = self.display.autoscale_image
            autoRange = False
            pos = (
                currentImage_pos[0] - currentImage_size[0] / 2.0,
                currentImage_pos[2] - currentImage_size[2] / 2.0,
            )
            scale = (
                currentImage_size[0] / currentImage_pixels[0],
                currentImage_size[2] / currentImage_pixels[2],
            )
        else:
            logger.debug("NOT IMPLEMENTED BOH!!")
            return
        return (preview_img, ch, autoLevels, autoRange, pos, scale)

    def plotPreviewImage(self, img=None):
        """
        plot the preview image
        """
        flare = optional(self.services.flare, None)
        if flare is not None and flare.selected is True:
            return flare.plot_image(img)
        if self.actions._current_detector_model() == DETECTOR_PISPAD23_TS_UIMG and img is None:
            self.actions._plot_pispad23_microimage()
            return
        preview_img, ch, autoLevels, autoRange, pos, scale = self.actions.getCurrentPreviewImage(
            img
        )
        if self.actions.isLifetimeColorChannel(ch):
            preview_hcl = preview_img
            tcycle_ns = 1000.0 / (
                max(float(self.run.dfd_cycle_mhz), 1e-12)
                * max(int(self.services.manager.clk_multiplier), 1)
            )
            self.actions.updateColorLifetimeShiftControls()
            h_shift = 0.0
            if tcycle_ns > 0.0 and self.actions.getLifetimeEstimator() == "circular":
                h_shift = self.ui.doubleSpinBox_delta_tau_ns.value() % tcycle_ns / tcycle_ns
            self.view.im_widget.setFlimImage(
                preview_hcl,
                valid=preview_hcl[:, :, 2],
                h_display_max=tcycle_ns,
                h_shift=h_shift,
                render_mode=self.actions.getLifetimeColorRenderMode(ch),
                hue_display_range=self.actions.getLifetimeHueDisplayRange(),
                force_quality_full=self.actions.getLifetimeForceQualityFull(),
                **self.actions.getLifetimeScalingOptions(),
                autoLevels=autoLevels,
                autoRange=autoRange,
                pos=pos,
                scale=scale,
            )
        elif ch.startswith("RGB"):
            print(preview_img.shape)
            self.view.im_widget.setImage(
                preview_img,
                levelMode="rgba",
                autoLevels=autoLevels,
                autoRange=autoRange,
                pos=pos,
                scale=scale,
            )
        elif ch.startswith("Analog"):
            self.view.im_widget.setImage(
                preview_img,
                autoLevels=autoLevels,
                levelMode="mono",
                autoRange=autoRange,
                pos=pos,
                scale=scale,
            )
        else:
            self.view.im_widget.setImage(
                preview_img,
                autoLevels=autoLevels,
                levelMode="mono",
                autoRange=autoRange,
                pos=pos,
                scale=scale,
            )

    def plotCurrentImage(self):
        """
        plot the current image
        """
        logger.debug(self.run.current_image.shape)
        logger.debug("Calculating sum")
        img = np.sum(self.run.current_image, axis=(0, 1, 4))
        logger.debug(img.shape)
        if isinstance(self.display.selected_channel, int):
            self.view.im_widget.setImage(
                np.moveaxis(img[:, :, self.display.selected_channel], [0, -1], [-1, 0]),
                autoLevels=self.display.autoscale_image,
                pos=(
                    self.ui.spinBox_off_x_um.value() - self.ui.spinBox_range_x.value() / 2.0,
                    self.ui.spinBox_off_y_um.value() - self.ui.spinBox_range_y.value() / 2.0,
                ),
                scale=(
                    self.ui.spinBox_range_x.value() / self.ui.spinBox_nx.value(),
                    self.ui.spinBox_range_y.value() / self.ui.spinBox_ny.value(),
                ),
            )
            logger.debug(
                "%s %s %s",
                "Total photon [%d]",
                self.display.selected_channel,
                img[:, :, self.display.selected_channel].sum(),
            )
        elif self.display.selected_channel == "Sum":
            self.view.im_widget.setImage(
                np.moveaxis(img[:, :, :].sum(axis=-1), [0, -1], [-1, 0]),
                autoLevels=self.display.autoscale_image,
                pos=(
                    self.ui.spinBox_off_x_um.value() - self.ui.spinBox_range_x.value() / 2.0,
                    self.ui.spinBox_off_y_um.value() - self.ui.spinBox_range_y.value() / 2.0,
                ),
                scale=(
                    self.ui.spinBox_range_x.value() / self.ui.spinBox_nx.value(),
                    self.ui.spinBox_range_y.value() / self.ui.spinBox_ny.value(),
                ),
            )
            logger.debug(
                "%s %s %s", "Total photon [sum]", self.display.selected_channel, img[:].sum()
            )

    def updatePreviewConfiguration(self):
        """
        update the preview configuration - channel selection
        """
        flare = optional(self.services.flare, None)
        if flare is not None and flare.selected is True:
            return flare.update_display()
        logger.debug("updatePreviewConfiguration")
        t = self.ui.comboBox_plot_channel.currentText()
        self.ui.label_plot_channel.setText("Ch. selected: %s" % t.upper())
        if t.isnumeric():
            self.display.selected_channel = int(t)
        else:
            self.display.selected_channel = t
        self.services.manager.configure_processing(
            projection=self.ui.comboBox_view_projection.currentText(),
            channel=self.display.selected_channel,
            lifetime_channel=self.actions.getLifetimeSourceChannel(),
            lifetime_estimator=self.actions.getLifetimeEstimator(),
            autocorrelation=self.ui.checkBox_fcs_preview.isChecked(),
            trace=self.ui.checkBox_trace_on.isChecked(),
            accumulate=self.ui.checkBox_accumulate_preview_photons.isChecked(),
        )
        logger.debug(self.services.manager.processing_state.requested.snapshot())

    def projChanged(self):
        logger.debug("projChanged()")
        self.actions.plotPreviewImage()
        logger.debug("self.im_widget.autoRange()")
        self.view.im_widget.autoRange()
        self.actions.drawMarkers()
        self.actions.checkAlerts()
        proj = self.ui.comboBox_view_projection.currentText()
        if len(proj) == 2:
            self.view.im_widget_plot_item.setLabel("bottom", "%s (um)" % proj[0])
            self.view.im_widget_plot_item.setLabel("left", "%s (um)" % proj[1])

    def renderDfdTrace(self, trace_live, trace_sum, cycle_hz, nbins, peak_callback=None):
        """Render either backend using the same histogram alignment and decay fit."""
        self.view.trace_dfd_widget.setVisible(True)
        peak_idx = int(np.argmax(trace_sum))
        if peak_callback is not None:
            peak_callback(peak_idx)
        trace_dfd_x_bins = np.arange(nbins, dtype=float)
        tcycle_s = 1.0 / float(cycle_hz)
        trace_dfd_x_seconds = trace_dfd_x_bins / max(int(nbins), 1) * tcycle_s
        axis_name = "DFD bin"
        if self.ui.checkBox_trace_dfd_time_axis.isChecked():
            trace_dfd_x = trace_dfd_x_seconds
            axis_name = "Time"
        else:
            trace_dfd_x = trace_dfd_x_bins
        bin_width_ns = tcycle_s * 1000000000.0 / max(int(nbins), 1)
        live_max = np.max(trace_live)
        sum_max = np.max(trace_sum)
        if live_max > 0 and sum_max > 0:
            trace_live = trace_live / live_max * sum_max
        elif live_max > 0 and sum_max <= 0:
            trace_live = trace_live / live_max
        if self.ui.checkBox_trace_dfd_align_peak.isChecked():
            trace_live = np.roll(trace_live, -peak_idx)
            trace_sum = np.roll(trace_sum, -peak_idx)
            trace_dfd_x_plot = (
                np.roll(
                    np.mod(trace_dfd_x_seconds - trace_dfd_x_seconds[peak_idx], tcycle_s), -peak_idx
                )
                if self.ui.checkBox_trace_dfd_time_axis.isChecked()
                else np.roll(
                    np.mod(
                        trace_dfd_x_bins - trace_dfd_x_bins[peak_idx], float(max(int(nbins), 1))
                    ),
                    -peak_idx,
                )
            )
        else:
            trace_dfd_x_plot = trace_dfd_x
        self.view.trace_dfd_widget.plot(
            trace_dfd_x_plot, trace_live, clear=True, pen=pg.mkPen(color=(255, 255, 255), width=1)
        )
        self.view.trace_dfd_widget.plot(
            trace_dfd_x_plot, trace_sum, pen=pg.mkPen(color=(180, 180, 180), width=2)
        )
        tau_ns, fit_curve, peak_idx, trace_sum_peak0, trace_dfd_x_peak0_seconds = (
            self.actions.estimateDfdDecayLifetimeNs(
                trace_sum,
                trace_dfd_x_seconds,
                bin_width_ns,
                max(int(nbins), 1),
                tcycle_s,
                start_level=self.ui.doubleSpinBox_trace_dfd_start_percent.value() / 100.0,
                end_level=self.ui.doubleSpinBox_trace_dfd_end_percent.value() / 100.0,
            )
        )
        self.display.latest_dfd_tau_fit_ns = tau_ns
        if tau_ns is not None:
            self.view.trace_dfd_widget.setLabel(
                "top",
                "tau_fit={0:.3f} ns - {1}".format(tau_ns, axis_name),
                "s" if axis_name == "Time" else None,
            )
        else:
            self.view.trace_dfd_widget.setLabel(
                "top", axis_name, "s" if axis_name == "Time" else None
            )
        if fit_curve is not None:
            if self.ui.checkBox_trace_dfd_time_axis.isChecked():
                fit_x = fit_curve["x_fit_seconds"]
            else:
                fit_x = fit_curve["x_fit_bins"]
            fit_y = fit_curve["y_fit"]
            order = np.argsort(fit_x)
            fit_x = fit_x[order]
            fit_y = fit_y[order]
            self.view.trace_dfd_widget.plot(
                fit_x,
                fit_y,
                pen=None,
                symbol="o",
                symbolSize=3,
                symbolBrush=(255, 200, 0),
                symbolPen=pg.mkPen(color=(255, 200, 0), width=1),
            )

    def estimateDfdDecayLifetimeNs(
        self,
        trace_sum,
        trace_x_seconds,
        bin_width_ns,
        nbins,
        tcycle_s,
        start_level=0.95,
        end_level=0.25,
    ):
        trace_sum = np.asarray(trace_sum, dtype=float)
        trace_x_seconds = np.asarray(trace_x_seconds, dtype=float)
        if (
            trace_sum.size < 4
            or trace_x_seconds.size != trace_sum.size
            or (not np.isfinite(bin_width_ns))
            or (bin_width_ns <= 0)
            or (nbins <= 0)
            or (not np.isfinite(tcycle_s))
            or (tcycle_s <= 0)
            or (not np.isfinite(start_level))
            or (not np.isfinite(end_level))
            or (not 0.0 < end_level < start_level < 1.0)
        ):
            logger.debug("FIT: invalid input parameters")
            return (None, None, None, None, None)
        peak_idx = int(np.argmax(trace_sum))
        trace_sum_peak0 = np.roll(trace_sum, -peak_idx)
        trace_x_peak0_seconds = np.roll(
            np.mod(trace_x_seconds - trace_x_seconds[peak_idx], tcycle_s), -peak_idx
        )
        peak_value = float(trace_sum_peak0[0])
        if not np.isfinite(peak_value) or peak_value <= 0:
            return (None, None, peak_idx, trace_sum_peak0, trace_x_peak0_seconds)
        y_start = start_level * peak_value
        idx_start_candidates = np.flatnonzero(trace_sum_peak0 <= y_start)
        fallback_levels = [end_level, 0.3, 0.4]
        fallback_levels = [level for level in fallback_levels if 0.0 < level < start_level]
        fallback_levels = list(dict.fromkeys(fallback_levels))
        idx_end_candidates = np.asarray([], dtype=int)
        for candidate_end_level in fallback_levels:
            y_end_candidate = candidate_end_level * peak_value
            idx_end_candidate = np.flatnonzero(trace_sum_peak0 <= y_end_candidate)
            if idx_start_candidates.size != 0 and idx_end_candidate.size != 0:
                idx_end_candidates = idx_end_candidate
                break
        if idx_start_candidates.size == 0 or idx_end_candidates.size == 0:
            return (None, None, peak_idx, trace_sum_peak0, trace_x_peak0_seconds)
        start_idx = int(idx_start_candidates[0])
        end_idx = int(idx_end_candidates[0])
        if end_idx <= start_idx:
            return (None, None, peak_idx, trace_sum_peak0, trace_x_peak0_seconds)
        y_section = trace_sum_peak0[start_idx : end_idx + 1]
        x_section_seconds = trace_x_peak0_seconds[start_idx : end_idx + 1]
        positive = y_section > 0
        if np.count_nonzero(positive) < 4:
            return (None, None, peak_idx, trace_sum_peak0, trace_x_peak0_seconds)
        x_fit_bins = np.arange(start_idx, end_idx + 1, dtype=float)[positive]
        x_fit_seconds = x_section_seconds[positive]
        y_fit_input = y_section[positive]
        slope, intercept = np.polyfit(x_fit_bins, np.log(y_fit_input), 1)
        if not np.isfinite(slope) or slope >= 0:
            return (None, None, peak_idx, trace_sum_peak0, trace_x_peak0_seconds)
        tau_ns = -float(bin_width_ns) / slope
        if not np.isfinite(tau_ns) or tau_ns <= 0:
            return (None, None, peak_idx, trace_sum_peak0, trace_x_peak0_seconds)
        y_fit = np.exp(intercept + slope * x_fit_bins)
        x_fit_bins_plot = np.mod(x_fit_bins + int(peak_idx), int(nbins))
        x_fit_seconds_plot = np.mod(x_fit_seconds + int(peak_idx) * bin_width_ns * 1e-09, tcycle_s)
        fit_curve = {
            "fit_len": int(end_idx - start_idx + 1),
            "x_fit_bins": x_fit_bins_plot,
            "x_fit_seconds": x_fit_seconds_plot,
            "y_fit": y_fit,
        }
        return (float(tau_ns), fit_curve, peak_idx, trace_sum_peak0, trace_x_peak0_seconds)

    def _plot_pispad23_microimage(self):
        if not detector_uses_pispad23(self.actions._current_detector_model()):
            return
        started = time.perf_counter() if self._profile_pi else 0.0
        profile = self._profile_pi and started >= self._next_pi_plot_log
        status = self.services.manager.get_detector_status()
        dwell_seconds = (
            self.ui.spinBox_timeresolution.value() * self.ui.spinBox_time_bin_per_px.value() * 1e-06
        )
        if self.ui.checkBox_circular.isChecked():
            dwell_seconds *= (
                self.ui.spinBox_circular_points.value()
                * self.ui.spinBox_circular_repetition.value()
            )
        if detector_uses_pispad23_pipeline(self.actions._current_detector_model()):
            internal_dwell = self.ui.doubleSpinBox_pispad23_intensity_dwell.value()
            if internal_dwell > 0:
                dwell_seconds = internal_dwell * 1e-06
        delay = status.get("pending_dwells", 0) * dwell_seconds
        self.ui.label_preview_delay.setText("{0:.3f}".format(delay))
        self.ui.label_preview_delay.setToolTip(
            "Estimated queued acquisition time: recorder and local dwells awaiting preview processing. Excludes scan waits and data not yet decoded by Rust. Blinks above 1 second."
        )
        warning = delay > 1.0 and int(time.monotonic() * 2) % 2 == 0
        self.ui.label_preview_delay.setStyleSheet(
            "border: 1px solid red; height: 8px; background: rgb(255,128,128);"
            if warning
            else "height: 8px; background: None;"
        )
        if status.get("frame") is None:
            return
        manager = self.services.manager
        pixels = manager.dim_x * manager.dim_y
        self.ui.progressBar_frame.setRange(0, 100)
        self.ui.progressBar_frame.setValue(min(100, 100 * status["frame_dwells"] // pixels) if pixels else 0)
        position = self._plot_pi_trace()
        trace_done = time.perf_counter() if profile else 0.0
        self.ui.label_tot_num_dat_point_val.setText(
            "PI SPAD23R uimg: {0} dwells processed; {1} queued on recorder; {2} queued locally".format(
                status["total_dwells"], status.get("available", 0), status.get("local_pending", 0)
            )
        )
        self.ui.label_current_frame_val.setText(str(status["frame"] + 1))
        plane, dwells = {
            0: (0, status["frame_dwells"]),
            1: (2, status["recent_dwells"]),
            2: (3, status["last_frame_dwells"]),
        }[self.display.fingerprint_visualization]
        fingerprint = self.services.manager.preview_repository.get_fingerprint(plane)
        fingerprint = (
            fingerprint / max(dwells * dwell_seconds, 1e-12) * self.display.fingerprint_mask
        )
        self.actions.draw_fingerprint(fingerprint, self.services.manager.getFingerprintSaturation())
        if self.ui.checkBox_correlationMatrix.isChecked():
            self.actions.microimage_analysis(fingerprint)
        if self.ui.checkBox_showPreview.isChecked():
            image, _, auto_levels, auto_range, pos, scale = self.actions.getCurrentPreviewImage()
            self.view.im_widget.setImage(
                image,
                autoLevels=auto_levels,
                autoRange=auto_range,
                levelMode="mono",
                pos=pos,
                scale=scale,
            )
        if profile:
            now = time.perf_counter()
            self._next_pi_plot_log = now + 1
            channel = self.services.manager.preview_repository.channel
            age = ((time.monotonic_ns() - channel.published_ns) / 1e6
                   if channel is not None and channel.published_ns else None)
            logger.info("PI GUI plot: frame=%s snapshot=%s age_ms=%s trace_points=%d x_range=%s "
                        "status/trace=%.1f ms fingerprint/image=%.1f ms",
                        status["frame"], channel.received_generation if channel is not None else None,
                        round(age, 1) if age is not None else None,
                        position, self.view.trace_widget.getViewBox().viewRange()[0],
                        (trace_done - started) * 1000, (now - trace_done) * 1000)

    def _plot_pi_trace(self):
        widget = self.view.trace_widget
        curve = getattr(widget, "_pi_trace_curve", None)
        if not self.ui.checkBox_trace_on.isChecked():
            if curve is not None:
                curve.hide()
            return 0
        trace, position = self.services.manager.getTrace()
        if curve is None or curve not in widget.listDataItems():
            widget.setLabel("bottom", "Time", "s")
            widget.setLabel("left", "Freq.", "Hz")
            curve = widget.plot(clear=True)
            widget._pi_trace_curve = curve
        curve.show()
        view_box = widget.getViewBox()
        auto_range = self.ui.checkBox_trace_autorange.isChecked()
        if bool(view_box.autoRangeEnabled()[0]) != auto_range:
            view_box.enableAutoRange(x=auto_range)
        x, y = trace[:, :position]
        old_x, old_y = curve.getOriginalDataset()
        if position or old_x is not None:
            if not (np.array_equal(x, old_x) and np.array_equal(y, old_y)):
                curve.setData(x, y, symbol="o" if position == 1 else None)
        return position

    def _update_frame_progress(self, tick):
        current_time = {}
        current_frame = {}
        current_rep = {}
        label_time = ""
        label_frame = ""
        label_repetition = ""
        for fifo in tick.fifo_activated:
            current_time[fifo] = (
                tick.current_preview_element[fifo]
                * (tick.time_res * tick.time_bin * 1e-06)
                / self.run.channels
            )
            current_frame[fifo] = self.services.manager.get_current_z(fifo)
            current_rep[fifo] = self.services.manager.get_current_rep(fifo)
            label_time += "%0.2f " % current_time[fifo]
            label_frame += "%d " % current_frame[fifo]
            label_repetition += "%d " % current_rep[fifo]
        self.ui.label_current_time_val.setText(label_time)
        self.ui.label_current_frame_val.setText(label_frame)
        self.ui.label_current_repetition_val.setText(label_repetition)
        if tick.expected_fifo_elements[tick.fifo_name] != 0:
            self.ui.progressBar_repetition.setValue(
                100.0
                * tick.fifo_elements[tick.fifo_name]
                / tick.expected_fifo_elements[tick.fifo_name]
            )
        else:
            self.ui.progressBar_repetition.setValue(0)
        if tick.fifo_elements[tick.fifo_name] != 0:
            self.ui.progressBar_frame.setMaximum(100.0)
        else:
            self.ui.progressBar_frame.setMaximum(0)
        self.ui.progressBar_frame.setValue(
            100.0
            * (
                tick.fifo_elements[tick.fifo_name]
                % tick.expected_fifo_elements_per_frame[tick.fifo_name]
            )
            / tick.expected_fifo_elements_per_frame[tick.fifo_name]
        )

    def _update_trace_products(self, tick):
        corralation = self.services.manager.getAutocorrelation()
        self.view.fcs_widget.plot(
            corralation[0, :] * tick.time_res * 1e-06, corralation[1, :], clear=True, symbol="o"
        )
        clk_multiplier = self.ui.spinBox_clk_base_multiplier.value()
        trace, trace_pos = self.services.manager.getTrace()
        self.view.trace_widget.setLabel("bottom", "Time", "s")
        trace_x = trace[0, :trace_pos]
        trace_y = trace[1, :trace_pos]
        if clk_multiplier > 1 and (not self.run.dfd_enable):
            size = trace_x.shape[0]
            idx = np.arange(size)
            trace_x_n = trace_x[: size // clk_multiplier]
            trace_y_n = np.zeros(size // clk_multiplier)
            np.add.at(trace_y_n, idx % (size // clk_multiplier), trace_y)
            trace_x = trace_x_n
            trace_y = trace_y_n
        if "Analog" in self.ui.comboBox_plot_channel.currentText() and (not self.run.dfd_enable):
            self.view.trace_widget.setLabel("left", "Mean", "V")
            trace_bin = int(
                self.ui.doubleSpinBox_binsize.value()
                * 1000.0
                / self.ui.spinBox_timeresolution.value()
            )
            coeff = 1.0 / 2**27 / trace_bin
        else:
            self.view.trace_widget.setLabel("left", "Freq.", "Hz")
            coeff = 1
        if self.ui.checkBox_trace_autorange.isChecked():
            self.view.trace_widget.plot(trace_x, trace_y * coeff, clear=True)
        else:
            self.view.trace_widget.plot(trace_x, trace_y, clear=True)
        self.view.trace_dfd_widget.setVisible(self.run.dfd_enable)
        if self.run.dfd_enable:
            dfd_trace = self.services.manager.getDfdTrace()
            self.actions.renderDfdTrace(
                dfd_trace[1],
                dfd_trace[2],
                max(float(self.run.dfd_cycle_mhz), 1e-12) * 1000000.0 * max(clk_multiplier, 1),
                self.run.dfd_nbins,
                peak_callback=lambda peak: self.services.manager.configure_processing(
                    peak_index=int(peak)
                ),
            )
        else:
            self.display.latest_dfd_tau_fit_ns = None
            self.services.manager.configure_processing(peak_index=-1)
            self.view.trace_dfd_widget.clear()
            self.view.trace_dfd_widget.setLabel("top", "DFD bin")

    def _update_image_and_fingerprint(self, tick):
        self.actions.plotPreviewImage()
        if "stream_out_main" in tick.fifo_activated:
            first_frame_progress = min(
                tick.fifo_elements["stream_out_main"],
                tick.current_preview_element["stream_out_main"],
            )
            self.actions._maybeAutoCorrectLifetimeAfterFirstFrameProgress(
                first_frame_progress, tick.expected_fifo_elements_per_frame["stream_out_main"]
            )
        tick.time_res = self.ui.spinBox_timeresolution.value()
        tick.time_bin = self.ui.spinBox_time_bin_per_px.value()
        data_finger_print = None
        if self.display.fingerprint_visualization == 0:
            if (
                tick.fifo_elements[tick.fifo_name]
                % tick.expected_fifo_elements_per_frame[tick.fifo_name]
                != 0
            ):
                data_finger_print = self.services.manager.getFingerprintCumulative() / (
                    tick.fifo_elements[tick.fifo_name]
                    % tick.expected_fifo_elements_per_frame[tick.fifo_name]
                    / 2
                    * tick.time_res
                    * tick.time_bin
                    * 1e-06
                )
        elif self.display.fingerprint_visualization == 1:
            data_finger_print = self.services.manager.getFingerprintCumulativeLast10000() / (
                10000 * tick.time_res * 1e-06
            )
        elif self.display.fingerprint_visualization == 2:
            data_finger_print = self.services.manager.getFingerprintCumulativeLastFrame() / (
                tick.expected_fifo_elements_per_frame[tick.fifo_name] / 2 * tick.time_res * 1e-06
            )
        saturation_data = self.services.manager.getFingerprintSaturation()
        if data_finger_print is not None:
            data_finger_print = data_finger_print * self.display.fingerprint_mask
            if self.ui.checkBox_correlationMatrix.isChecked():
                self.actions.microimage_analysis(data_finger_print)
            self.actions.draw_fingerprint(data_finger_print, saturation_data)

    def _observe_completion(self, tick):
        if self.services.manager.acquisition_is_almost_done():
            logger.debug(
                "%s %s", "self.mcs_manager.acquisition_is_almost_done()", tick.number_of_threads_h5
            )
            self.ui.pushButton_stop.setEnabled(self.services.pispad23_timetagging.active)
            self.ui.pushButton_acquisitionStart.setEnabled(False)
        if (
            self.services.manager.acquisition_is_done()
            and self.actions._software_trigger_can_finalize()
        ):
            logger.debug(
                "%s %s",
                "self.mcs_manager.acquisition_is_done()",
                self.services.manager.acquisition_is_done(),
            )
            self.display.my_tick_counter += self.view.timerPreviewImg.interval()
            for fifo in tick.fifo_activated:
                if (
                    self.display.my_tick_counter > 5000
                    or tick.current_preview_element[fifo] >= tick.expected_fifo_elements[fifo]
                ):
                    logger.debug("get_fifo_elements >= get_expected_fifo_elements and 1s passed")
                    self.services.manager.acquisition_done_reset()
                    self.actions.finalizeAcquisition()

    def _update_backlog(self, tick):
        fifo1, fifo2 = self.services.manager.get_stream_status()
        if fifo1 > 0.9 * self.ui.progressBar_fifo_digital.maximum():
            self.ui.progressBar_fifo_digital.setMaximum(fifo1 * 1.2)
        if fifo2 > 0.9 * self.ui.progressBar_fifo_analog.maximum():
            self.ui.progressBar_fifo_analog.setMaximum(fifo2 * 1.2)
        self.ui.progressBar_fifo_digital.setValue(fifo1)
        self.ui.progressBar_fifo_analog.setValue(fifo2)
        self.ui.label_preview_delay.setText(
            "%0.3f"
            % (
                fifo1
                * self.services.manager.get_last_packet_size()
                * self.ui.spinBox_timeresolution.value()
                / 2000000.0
            )
        )
        if tick.number_of_threads_h5 > 0.9 * self.ui.progressBar_saving.maximum():
            self.ui.progressBar_saving.setMaximum(tick.number_of_threads_h5 * 1.2)
        self.ui.progressBar_saving.setValue(tick.number_of_threads_h5)
        if fifo1 > 300:
            self.ui.progressBar_fifo_digital.setStyleSheet("border: 1px solid red; height: 8px;")
            self.ui.label_preview_delay.setStyleSheet(
                "border: 1px solid red; height: 8px; background: rgb(255,128,128);"
            )
        else:
            self.ui.progressBar_fifo_digital.setStyleSheet("height: 8px;")
            self.ui.label_preview_delay.setStyleSheet("height: 8px; background: None;")
        if fifo2 > 300:
            self.ui.progressBar_fifo_analog.setStyleSheet("border: 1px solid red; height: 8px;")
        else:
            self.ui.progressBar_fifo_analog.setStyleSheet("height: 8px;")
        try:
            self.ui.label_fifo_last_pkt_size.setText(
                "%d" % self.services.manager.get_last_packet_size()
            )
        except (AttributeError, KeyError, TypeError, OSError, EOFError):
            logger.debug("Last packet size is unavailable", exc_info=True)
        try:
            self.ui.label_last_preprocessed_size.setText(
                "%d" % self.services.manager.getLastPreprocessedLen("stream_out_aux")
            )
        except (AttributeError, KeyError, OSError, EOFError):
            logger.debug("Auxiliary preprocessor size is unavailable", exc_info=True)
        try:
            self.ui.label_last_preprocessed_size.setText(
                "%d" % self.services.manager.getLastPreprocessedLen("stream_out_main")
            )
        except (AttributeError, KeyError, OSError, EOFError):
            logger.debug("Main preprocessor size is unavailable", exc_info=True)

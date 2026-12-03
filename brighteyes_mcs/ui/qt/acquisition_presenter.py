"""AcquisitionPresenter: Qt workflow adapter for the main window.

The window owns widgets and signals; this adapter coordinates one capability.
Existing window entry points delegate here to preserve signal and plug-in calls.
"""

from ..controllers.presentation_state import optional
from brighteyes_mcs.logging_setup import logger
from PySide6.QtWidgets import QMessageBox
from PySide6.QtCore import QTimer
from ...acquisition.detectors.models import (
    DETECTOR_DISABLED,
    detector_uses_pispad23_pipeline,
    detector_uses_pispad23,
)
from ...storage.h5_schema import legacy_raw_stream_metadata, write_acquisition_configuration
import numpy as np
import time
from ...storage.h5 import H5Manager
from ...acquisition.settings import ScanParameters
from ...acquisition.scan_routing import NI_PIXEL_SOURCE, ScanRouting


class AcquisitionPresenter:
    def __init__(self, *, ui, remote, run, services, view, actions, policy, parent=None):
        self.ui = ui
        self.remote = remote
        self.run = run
        self.services = services
        self.view = view
        self.actions = actions
        self.policy = policy
        self.parent = parent

    def initializeAcquisition(self, do_not_save=False, do_run=True, raw_stream_mode=False):
        """
        Initialize and configure acquisition parameters (registers, calibration, trace settings, etc.).
        This method does NOT start the acquisition - it only prepares the system.
        """
        self._prepare_detector_and_view(do_not_save, raw_stream_mode)
        self._configure_view_geometry()
        if do_run:
            self.actions.configure_stream_enables()
        self.actions.activateShowPreview(
            self.ui.checkBox_showPreview.isChecked() and (not raw_stream_mode)
        )
        self.services.manager.set_do_not_save(do_not_save or self.run.saving_suppressed)
        self.services.manager.set_raw_stream_mode(raw_stream_mode)
        filename = self._configure_recording(do_not_save, raw_stream_mode)
        self._start_receivers(do_not_save, do_run, filename)
        self.actions.update_fingerprint_mask()

    def configure_analog(self):
        """
        configure the dictionary for the analog input
        """
        logger.debug("Configure Analog")
        self.actions.setRegistersDict(
            {
                "analog_channel_0_integrate_enable": self.ui.checkBox_analog_in_integrate_AI0.isChecked(),
                "analog_channel_0_invert_enable": self.ui.checkBox_analog_in_invert_AI0.isChecked(),
                "analog_channel_1_integrate_enable": self.ui.checkBox_analog_in_integrate_AI1.isChecked(),
                "analog_channel_1_invert_enable": self.ui.checkBox_analog_in_invert_AI1.isChecked(),
                "analog_channel_2_integrate_enable": self.ui.checkBox_analog_in_integrate_AI2.isChecked(),
                "analog_channel_2_invert_enable": self.ui.checkBox_analog_in_invert_AI2.isChecked(),
                "analog_channel_3_integrate_enable": self.ui.checkBox_analog_in_integrate_AI3.isChecked(),
                "analog_channel_3_invert_enable": self.ui.checkBox_analog_in_invert_AI3.isChecked(),
                "analog_a_input_selector": self.ui.comboBox_analogSelect_A.currentIndex(),
                "analog_b_input_selector": self.ui.comboBox_analogSelect_B.currentIndex(),
                "analog_a_differential_mode_enable": self.ui.checkBox_analog_in_differentiate_A.isChecked(),
                "analog_b_differential_mode_enable": self.ui.checkBox_analog_in_differentiate_B.isChecked(),
            }
        )

    def configure_stream_enables(self):
        """
        Configure the firmware output-stream enable registers.
        """
        logger.debug("configure_stream_enables")
        logger.debug("%s %s", "DFD", self.run.dfd_enable)
        fifo = []
        if self.ui.checkBox_fifo_digital.isChecked():
            fifo.append("stream_out_main")
        if self.ui.checkBox_fifo_analog.isChecked():
            fifo.append("stream_out_aux")
        self.services.manager.setActivatedFifo(fifo)
        if self.run.dfd_enable:
            self.actions.setRegistersDict(
                {
                    "dfd_enable": True,
                    "stream_out_aux_enable": self.ui.checkBox_fifo_analog.isChecked(),
                    "stream_out_main_enable": self.ui.checkBox_fifo_digital.isChecked(),
                }
            )
        else:
            self.actions.setRegistersDict(
                {
                    "dfd_enable": False,
                    "stream_out_aux_enable": self.ui.checkBox_fifo_analog.isChecked(),
                    "stream_out_main_enable": self.ui.checkBox_fifo_digital.isChecked(),
                }
            )

    def _prepare_fpga_for_acquisition(self):
        """Connect when necessary and reset the scan FSM before each run."""
        if not self.services.manager.is_connected:
            logger.debug("FPGA not connected, connecting now...")
            self.actions.connectFPGA()
        else:
            logger.debug("FPGA already connected")
        self.services.manager.quick_reset_fpga(timeout=self.policy.FPGA_IDLE_TIMEOUT_SECONDS)
        self.actions.setRegistersDict(
            {
                key: value
                for key, value in self.run.configuration_fpga_dict.items()
                if key not in ("start_command", "stop_command")
            }
        )
        forced = self.ui.checkBox_pulsing_forced.isChecked() and (
            not self.ui.checkBox_DFD.isChecked()
        )
        if forced:
            self.actions.setRegistersDict(
                {"laser_time_bin_mode_enable": True, "max_laser_time_bin": 1}
            )
            self.actions.setRegistersDict({"laser_force_pulsing_enable": True})
        elif "laser_force_pulsing_enable" in self.run.configuration_fpga_dict:
            self.actions.setRegistersDict({"laser_force_pulsing_enable": False})

    def beginAcquisition(self, is_preview=False, *, continuous_preview=True):
        """
        Start the acquisition with unified initialization for both normal and preview modes.

        Args:
            is_preview (bool): If True, run in preview mode (limited repetitions, no saving).
                             If False, run in normal acquisition mode.
        """
        plugin_manager = optional(self.services.plugin_manager, None)
        if plugin_manager is not None and plugin_manager.run_active is True:
            return
        route = getattr(getattr(self.ui, "scan_selector", None), "route", None)
        if isinstance(route, ScanRouting) and route.unavailable:
            self.ui.statusBar.showMessage(route.unavailable, 15000)
            return
        flare_pi = isinstance(route, ScanRouting) and route.flare_pi
        flare_ni = isinstance(route, ScanRouting) and route.flare_ni
        external_pi = isinstance(route, ScanRouting) and (route.external_pi or route.flare_pi)
        external_ni = isinstance(route, ScanRouting) and route.ni_pixel
        if external_ni:
            try:
                self._validate_external_ni()
            except ValueError as error:
                self.ui.statusBar.showMessage(str(error), 15000)
                return
            continuous_preview = False
        if external_pi:
            if self.services.manager.is_connected:
                self.ui.statusBar.showMessage("Disconnect the NI session before external PI capture.", 15000)
                return
            trigger = optional(self.services.software_trigger, None)
            if trigger is not None and trigger.selected():
                self.ui.statusBar.showMessage("Disable NI software triggering for external PI capture.", 15000)
                return
            if any(getattr(self.ui, name).isChecked() for name in (
                "checkBox_circular", "checkBox_snake", "checkBox_snake_z", "checkBox_DFD",
                "checkBox_fifo_analog", "checkBox_ttmActivate", "checkBox_uttmActivate",
                "checkBox_slavemode_enable",
            )):
                self.ui.statusBar.showMessage("External PI capture requires finite raster and PI-only recording.", 15000)
                return
            # A disconnected NI handle can remain available for diagnostics.
            # The PI worker must own the complete data path without that handle.
            self.services.manager.fpga_handle = None
            continuous_preview = False
        flare = optional(self.services.flare, None)
        if flare is not None and flare.selected is True:
            return flare.begin(is_preview)
        logger.debug("beginAcquisition(is_preview=%s)" % is_preview)
        trigger = optional(self.services.software_trigger, None)
        if trigger is not None and (trigger.active or not trigger.validate()):
            return
        if (
            self.services.pispad23_timetagging.active
            or self.services.pispad23_timetagging.calibrating
            or self.services.pispad23_timetagging.querying
        ):
            self.ui.statusBar.showMessage(
                "Wait for the current PI SPAD23R operation to finish.", 5000
            )
            return
        self.services.pispad23_timetagging.metadata_source = None
        self.run.continuous_preview = continuous_preview
        self.run.saving_suppressed = (
            not is_preview
            and self.ui.checkBox_noMcsSaveWithTtm.isChecked()
            and (
                self.ui.checkBox_ttmActivate.isChecked()
                or (
                    self.ui.checkBox_uttmActivate.isChecked()
                    and self.ui.checkBox_uttm_auto.isChecked()
                )
                or (
                    self.ui.checkBox_pispad23ttmActivate.isChecked()
                    and (
                        not detector_uses_pispad23_pipeline(self.actions._current_detector_model())
                    )
                )
            )
        )
        if self.actions._current_detector_model() == DETECTOR_DISABLED:
            self.run.saving_suppressed = True
        if self.ui.checkBox_ttmActivate.isChecked():
            self.actions.ttm_activate_change_state()
        self.ui.pushButton_previewStart.setEnabled(False)
        self.ui.pushButton_previewConfiguredRepetitions.setEnabled(False)
        self.ui.pushButton_acquisitionStart.setEnabled(False)
        self.ui.pushButton_stop.setEnabled(True)
        try:
            if not external_pi:
                self.actions._prepare_fpga_for_acquisition()
        except Exception as error:
            logger.exception("FPGA preparation failed; acquisition not started")
            if self.services.manager.is_connected:
                try:
                    self.actions.disconnectFPGA()
                except Exception:
                    logger.exception("Could not fully close the failed FPGA connection")
            self.ui.pushButton_previewStart.setEnabled(True)
            self.ui.pushButton_previewConfiguredRepetitions.setEnabled(True)
            self.ui.pushButton_acquisitionStart.setEnabled(True)
            self.ui.pushButton_stop.setEnabled(False)
            self.ui.pushButton_fpga_connection_cmd.setEnabled(True)
            self.actions._update_fpga_connection_button()
            self.ui.statusBar.showMessage("FPGA initialization failed.", 5000)
            self.actions._show_fpga_initialization_error(error)
            return
        self.actions.updatePreviewConfiguration()
        self.run.current_image = None
        self.run.active_file = False
        self.services.manager.acquisition_done_reset()
        self.services.manager.acquisition_almost_done_reset()
        self.ui.label_ETA.setText("--")
        self.run.started_normal = not is_preview
        self.run.started_preview = is_preview
        self.actions._sync_pispad23_ttm_detector()
        self.ui.comboBox_detector_model.setEnabled(False)
        self.run.pending_program_state_after_stop = None
        raw_stream_mode = (
            not is_preview
            and (not self.run.saving_suppressed)
            and self.ui.checkBox_rawStreamAcquisition.isChecked()
            and (not detector_uses_pispad23(self.actions._current_detector_model()))
        )
        self.run.raw_stream_mode = raw_stream_mode
        self.run.auto_lifetime_correction_completed = False
        self.actions._syncAutoLifetimeCorrectionWithPlotSelection()
        self.view.rect_roi.hide()
        self.ui.progressBar_repetition.setValue(0)
        if detector_uses_pispad23(self.actions._current_detector_model()):
            self.ui.progressBar_frame.setRange(0, 100)
            self.ui.progressBar_frame.setValue(0)
        else:
            self.ui.progressBar_frame.setMaximum(0)
        self.ui.progressBar_fifo_digital.setMaximum(5)
        self.ui.progressBar_fifo_analog.setMaximum(5)
        self.ui.progressBar_saving.setMaximum(5)
        self.run.configuration_gui_dict_before_start = self.actions.getGUI_data()
        if is_preview:
            self.run.nrepetition_before_run_preview = self.ui.spinBox_nrepetition.value()
            old_lock = self.run.lockspatial_settings_changed
            self.run.lockspatial_settings_changed = True
            if continuous_preview:
                self.ui.spinBox_nrepetition.setValue(30000)
            self.ui.spinBox_nx.setEnabled(0)
            self.ui.spinBox_ny.setEnabled(0)
            self.ui.spinBox_nframe.setEnabled(0)
            self.ui.spinBox_nrepetition.setEnabled(0)
            self.run.lockspatial_settings_changed = old_lock
            self.actions.positionSettingsChanged_apply()
            self.actions.temporalSettingsChanged()
            self.actions.plotSettingsChanged()
            self.ui.checkBox_fifo_digital.setEnabled(False)
            self.ui.checkBox_fifo_analog.setEnabled(False)
            self.ui.checkBox_DFD.setEnabled(False)
            self.ui.checkBox_uttmActivate.setEnabled(False)
            self.ui.checkBox_ttmActivate.setEnabled(False)
            self.ui.pushButton_externalProgram.setEnabled(False)
        try:
            plugin_manager = optional(self.services.plugin_manager, None)
            if plugin_manager is not None:
                plugin_manager.prepare_run(is_preview)
            if flare_pi or flare_ni:
                self.actions._prepare_managed_flare_scan()
            self.actions.initializeAcquisition(
                do_not_save=is_preview, do_run=True, raw_stream_mode=raw_stream_mode
            )
        except Exception as error:
            logger.exception("Acquisition startup failed")
            self.actions.stop()
            self.ui.statusBar.showMessage(str(error), 10000)
            QMessageBox.warning(self.parent, "Acquisition startup failed", str(error))
            return
        if is_preview:
            self.run.preview_run_id += 1
            self.run.last_preview_started_at = self.actions._make_status_timestamp()
            self.actions._set_program_state(self.policy.PROGRAM_STATE_PREVIEW, "preview_started")
        else:
            self.run.acquisition_run_id += 1
            self.run.last_acquisition_started_at = self.actions._make_status_timestamp()
            self.actions._set_program_state(
                self.policy.PROGRAM_STATE_ACQUISITION, "acquisition_started"
            )

    def finalizeAcquisition(self):
        """
        finalize the acquisition: save the data, add metadata, etc.
        """
        logger.debug("finalizeAcquisition")
        if self.run.started_normal:
            if self.ui.checkBox_uttmActivate.isChecked() and self.ui.checkBox_uttm_auto.isChecked():
                self.actions.pushButton_uttm_stop_clicked()
            if self.run.saving_suppressed:
                self.run.completed_acquisition_count += 1
                self.run.last_acquisition_completed_at = self.actions._make_status_timestamp()
                self.run.last_saved_filename = ""
                self.run.last_completed_filename = ""
                self.run.pending_program_state_after_stop = (
                    self.policy.PROGRAM_STATE_ACQUISITION_DONE
                )
                self.actions.stop()
                self.services.plugin_signals.signal.emit("acquisitionDone")
                return
            logger.debug(self.services.manager.startup_settings)
            self.run.last_saved_filename = self.services.manager.filenameh5
            self.run.last_completed_filename = self.run.last_saved_filename
            self.run.completed_acquisition_count += 1
            self.run.last_acquisition_completed_at = self.actions._make_status_timestamp()
            h5mgr = H5Manager(self.run.last_saved_filename, new_file=self.run.raw_stream_mode)
            comment = self.ui.lineEdit_comment.toPlainText()
            self.ui.lineEdit_comment.setText("")
            self.ui.listWidget.addItem(self.run.last_saved_filename + "   " + comment)
            logger.debug("saveHDF()")
            h5mgr.metadata_add_initial(comment)
            write_acquisition_configuration(
                h5mgr,
                manager_configuration=self.services.manager.registers_configuration,
                fpga_configuration=self.run.configuration_fpga_dict,
                gui_configuration=self.actions.getGUI_data(),
                gui_before_start=self.run.configuration_gui_dict_before_start,
            )
            if self.run.raw_stream_mode:
                raw_stream_metadata = legacy_raw_stream_metadata(
                    self.services.manager,
                    spad_channels=self.run.channels,
                    clock_base_mhz=self.run.clock_base_mhz,
                    raw_files=self.run.raw_stream_output_files,
                    include_pispad23=detector_uses_pispad23_pipeline(
                        self.services.manager.detector_model
                    ),
                )
                h5mgr.metadata_add_dict("rawStreamAcquisition", raw_stream_metadata)
            else:
                h5mgr.metadata_add_thumbnail(self.view.im_widget.imageItem)
            h5mgr.print_keys()
            logger.debug("%s %s", "currentImage_size", self.run.current_image_size)
            logger.debug("%s %s", "currentImage_pos", self.run.current_image_pos)
            logger.debug("%s %s", "currentImage_pixels", self.run.current_image_pixels)
            self.run.pending_program_state_after_stop = self.policy.PROGRAM_STATE_ACQUISITION_DONE
            self.actions.stop()
            if self.run.started_normal and (not self.run.raw_stream_mode):
                self.actions.finalizeImage()
            h5mgr.close()
            if optional(self.services.pispad23_timetagging, None) is not None:
                try:
                    self.services.pispad23_timetagging.preserve_final_metadata(
                        self.run.last_saved_filename
                    )
                except Exception:
                    logger.exception("Could not preserve final MCS metadata beside TDC RAW")
            self.actions._publish_filename_to_console(self.run.last_saved_filename)
            if self.actions.ttm_remote_is_up():
                self.remote.ttm_remote_manager.wait_ttm_filename(self.ui.listWidget.addItem)
            self.ui.pushButton_externalProgram.setEnabled(True)
            self.services.plugin_signals.signal.emit(
                "acquisitionDone %s" % self.run.last_saved_filename
            )

    def analog_before_stop(self):
        """
        set the analog output to 0V before stopping the acquisition
        """
        logger.debug("analog_before_stop()")
        mydict = {}
        for ch in range(0, 8):
            if self.ui.checkBox_AnalogOut[ch].isChecked():
                logger.debug("analog_output_%d_dc_volts set to 0V as requested" % ch)
                mydict["analog_output_%d_dc_volts" % ch] = 0
        self.actions.setRegistersDict(mydict)

    def stopAcquisition(self):
        """
        stop the acquisition
        """
        flare = optional(self.services.flare, None)
        if flare is not None and flare.selected is True:
            return flare.stop()
        logger.debug("stopAcquisition")
        trigger = optional(self.services.software_trigger, None)
        if trigger is not None and trigger.active:
            trigger.before_stop()
        keep_fpga_loaded = bool(
            optional(
                self.run.keep_fpga_on_requested, self.ui.pushButton_fpga_connection_cmd.isChecked()
            )
        )
        reset_error = None
        try:
            self.services.manager.quick_reset_fpga(timeout=self.policy.FPGA_IDLE_TIMEOUT_SECONDS)
        except Exception as error:
            reset_error = error
        finally:
            self.services.manager.stopPreview()
            self.view.timerPreviewImg.stop()
            logger.debug("self.timerPreviewImg.stop()")
            if not keep_fpga_loaded:
                self.services.manager.stopFPGA()
            self.services.manager.stopAcquisition(
                keep_fpga_loaded=keep_fpga_loaded and reset_error is None
            )
            self.services.manager.stopPreview()
            self.actions._update_fpga_connection_button()
        if trigger is not None and trigger.active:
            trigger.finish()
        if reset_error is not None:
            if keep_fpga_loaded:
                self.services.manager.stopFPGA()
            raise reset_error

    def stop(self):
        """
        stop the acquisition clicked event
        """
        plugin_manager = optional(self.services.plugin_manager, None)
        if plugin_manager is not None and plugin_manager.cancel_run_preparation():
            return
        flare = optional(self.services.flare, None)
        if flare is not None and flare.selected is True:
            return flare.stop()
        trigger = optional(self.services.software_trigger, None)
        if trigger is not None and trigger.active:
            trigger.before_stop()
        self.run.waiting_for_pispad23 = False
        recorder = optional(self.services.pispad23_timetagging, None)
        if recorder is not None and self.run.pending_program_state_after_stop is None:
            recorder.stop()
        if (
            recorder is not None
            and recorder.active
            and (not (self.run.started_normal or self.run.started_preview))
        ):
            return
        self.actions.analog_before_stop()
        logger.debug("GUI.Stop")
        if self.actions.ttm_remote_is_up() and (not self.run.do_not_save):
            self.remote.ttm_remote_manager.stop_ttm_recv()
        if (
            self.run.started_normal
            and self.run.pending_program_state_after_stop is None
            and self.ui.checkBox_uttmActivate.isChecked()
            and self.ui.checkBox_uttm_auto.isChecked()
        ):
            self.actions.pushButton_uttm_stop_clicked()
        if self.run.started_preview:
            old_lock = self.run.lockspatial_settings_changed
            self.run.lockspatial_settings_changed = True
            self.ui.spinBox_nrepetition.setValue(self.run.nrepetition_before_run_preview)
            self.ui.spinBox_nx.setEnabled(1)
            self.ui.spinBox_ny.setEnabled(1)
            self.ui.spinBox_nframe.setEnabled(1)
            self.ui.spinBox_nrepetition.setEnabled(1)
            self.run.lockspatial_settings_changed = old_lock
        self.ui.pushButton_previewStart.setEnabled(True)
        self.ui.pushButton_previewConfiguredRepetitions.setEnabled(True)
        self.ui.pushButton_acquisitionStart.setEnabled(True)
        self.ui.pushButton_stop.setEnabled(False)
        self.ui.pushButton_fpga_connection_cmd.setEnabled(True)
        self.ui.checkBox_fifo_digital.setEnabled(True)
        self.ui.checkBox_fifo_analog.setEnabled(True)
        self.ui.checkBox_DFD.setEnabled(True)
        self.ui.checkBox_uttmActivate.setEnabled(True)
        self.ui.checkBox_ttmActivate.setEnabled(True)
        try:
            self.actions.stopAcquisition()
        finally:
            plugin_manager = optional(self.services.plugin_manager, None)
            if plugin_manager is not None:
                plugin_manager.finish_run()
        self.actions.update()
        self.actions.repaint()
        self.run.started_normal = False
        self.run.started_preview = False
        self.ui.label_ETA.setText("--")
        self.run.raw_stream_mode = False
        self.ui.comboBox_detector_model.setEnabled(True)
        if recorder is not None:
            self.actions._sync_pispad23_ttm_detector()
        if recorder is not None and recorder.active:
            self.ui.pushButton_previewStart.setEnabled(False)
            self.ui.pushButton_previewConfiguredRepetitions.setEnabled(False)
            self.ui.pushButton_acquisitionStart.setEnabled(False)
            self.ui.pushButton_stop.setEnabled(True)
        next_state = self.run.pending_program_state_after_stop
        self.run.pending_program_state_after_stop = None
        if next_state is None:
            self.actions._set_program_state(self.policy.PROGRAM_STATE_IDLE, "stopped")
        else:
            self.actions._set_program_state(next_state, "acquisition_completed")

    def sendCmdRun(self):
        """
        send the run command to the FPGA
        """
        flare = optional(self.services.flare, None)
        if flare is not None and flare.selected is True:
            raise RuntimeError(
                "Flare starts through its acquisition coordinator; NI start pulses are unavailable"
            )
        from ...acquisition.fifo_session import FifoSession

        selector = getattr(self.ui, "scan_selector", None)
        route = getattr(selector, "route", None)
        if isinstance(route, ScanRouting) and (route.external_pi or route.flare_pi):
            raise RuntimeError("The external scanner starts independently of the PI receiver.")
        manager = optional(self.services.manager, None)
        handle = getattr(manager, "fpga_handle", None)
        source = handle.configuration.get("fifo_session") if handle is not None else None

        def transport_ready():
            if not source.readers_ready():
                return False
            if handle.configuration.get("native_streams") is True:
                return handle.configuration["ni_state"].status.fifo_epoch == source.manifest.epoch
            return True

        if (
            isinstance(source, FifoSession)
            and source.manifest.publish_requested
            and (not transport_ready())
        ):
            epoch = source.manifest.epoch
            current = optional(self.run.ni_start_waiting, None)
            if current is not None and current[:2] == (source.manifest.name, epoch):
                return
            token = (source.manifest.name, epoch, time.monotonic() + 30)
            self.run.ni_start_waiting = token

            def await_readers():
                if self.run.ni_start_waiting is not token:
                    return
                if (
                    not (self.run.started_normal or self.run.started_preview)
                    or not source.manifest.publish_requested
                    or source.manifest.epoch != epoch
                ):
                    self.run.ni_start_waiting = None
                    return
                if transport_ready():
                    self.run.ni_start_waiting = None
                    self.actions.sendCmdRun()
                elif time.monotonic() >= token[2]:
                    self.run.ni_start_waiting = None
                    self.actions.stop()
                    self.ui.statusBar.showMessage(
                        "NI receiver readiness timed out; capture was not enabled.", 15000
                    )
                else:
                    QTimer.singleShot(10, await_readers)

            QTimer.singleShot(10, await_readers)
            return
        self.actions.setRegistersDict({"start_command": False, "stop_command": False})
        if isinstance(route, ScanRouting) and route.ni_pixel:
            try:
                self._validate_external_ni()
                requested = {"slave_mode_enable": True, "slave_mode_external_source_selector": NI_PIXEL_SOURCE}
                if handle.register_read(tuple(requested)) != requested:
                    raise ValueError("NI did not confirm Slave Pixel. Detector capture was not armed.")
            except Exception as error:
                self.actions.stop()
                self.ui.statusBar.showMessage(str(error), 15000)
                return
            self.actions.setRegistersDict({"start_command": True})
            if route.flare_ni:
                self.actions._start_managed_flare_scan()
            else:
                self.ui.statusBar.showMessage("NI SPAD armed. Start the external pixel timing.")
            return
        self.actions.setRegistersDict({"start_command": True})

    def _validate_external_ni(self):
        if not self.ui.scan_selector.ni_isolated.isChecked():
            raise ValueError("Disconnect the NI detector motion outputs and confirm under Config / FPGA.")
        if self.services.manager.is_connected and self.services.manager.bitfile2:
            raise ValueError("Disconnect the existing two-board NI session before arming the detector.")
        if (not self.ui.checkBox_slavemode_enable.isChecked()
                or self.ui.comboBox_slavemode_type.currentIndex() != NI_PIXEL_SOURCE):
            raise ValueError("Set the NI detector to Slave mode with Pixel timing.")
        if not self.ui.checkBox_fifo_digital.isChecked() or any(
            getattr(self.ui, name).isChecked() for name in (
                "checkBox_fifo_analog", "checkBox_circular", "checkBox_snake", "checkBox_snake_z",
                "checkBox_DFD", "checkBox_rawStreamAcquisition", "checkBox_pulsing_forced",
                "checkBox_ttmActivate", "checkBox_uttmActivate", "checkBox_pispad23ttmActivate",
                *(f"checkBox_laser{i}" for i in range(4)),
            )
        ):
            raise ValueError("Use finite NI raster intensity with the digital FIFO only and detector lasers disabled.")
        trigger = optional(self.services.software_trigger, None)
        if trigger is not None and trigger.selected():
            raise ValueError("Disable NI software triggering for external pixel timing.")

    def sendCmdStop(self):
        """
        send the stop command to the FPGA
        """
        flare = optional(self.services.flare, None)
        if flare is not None and flare.selected is True:
            return flare.stop()
        self.actions.setRegistersDict({"start_command": False})
        self.actions.setRegistersDict({"stop_command": True})

    def _software_trigger_can_finalize(self):
        trigger = optional(self.services.software_trigger, None)
        return trigger is None or trigger.can_finalize

    def _prepare_scan_parameters(self):
        """Capture controls once and configure a typed, Qt-independent scan."""
        self.actions.setRegistersDict({"detector_49_channel_mode_enable": self.run.channels == 49})
        offsets = self.actions._update_offset_voltage_labels()
        self.run.snake_walk_xy = self.ui.checkBox_snake.isChecked()
        self.run.snake_walk_z = self.ui.checkBox_snake_z.isChecked()
        self.services.manager.set_activate_snake_walk_xy(self.run.snake_walk_xy)
        self.services.manager.set_activate_snake_walk_z(self.run.snake_walk_z)
        self.actions.compensationDelayForSnakeChanged(self.ui.spinBox_compensation_delay.value())
        circular = self.ui.checkBox_circular.isChecked()
        parameters = ScanParameters(
            time_resolution_us=self.ui.spinBox_timeresolution.value(),
            clock_base_mhz=self.run.clock_base_mhz,
            timebins_per_pixel=self.ui.spinBox_time_bin_per_px.value(),
            shape=(
                self.ui.spinBox_nx.value(),
                self.ui.spinBox_ny.value(),
                self.ui.spinBox_nframe.value(),
            ),
            repetitions=self.ui.spinBox_nrepetition.value(),
            span_um=tuple((getattr(self.ui, "spinBox_range_" + axis).value() for axis in "xyz")),
            calibration_um_per_volt=tuple(
                (getattr(self.ui, "spinBox_calib_" + axis).value() for axis in "xyz")
            ),
            center_volts=tuple(offsets),
            extra_offset_volts=tuple(
                (getattr(self.ui, "spinBox_offExtra_" + axis + "_V").value() for axis in "xyz")
            ),
            circular=circular,
            circular_points=self.ui.spinBox_circular_points.value() if circular else 1,
            circular_repetitions=self.ui.spinBox_circular_repetition.value() if circular else 1,
            dummy_data=self.ui.checkBox_DummyData.isChecked(),
            laser_sequence=tuple(
                (
                    int(getattr(self.ui, "comboLaserSeq_" + str(index)).currentText())
                    for index in range(1, 13)
                )
            ),
            lasers_enabled=tuple(
                (getattr(self.ui, "checkBox_laser" + str(index)).isChecked() for index in range(4))
            ),
            wait_laser_seconds=self.ui.spinBox_waitForLaser.value(),
            wait_frame_seconds=self.ui.spinBox_waitAfterFrame.value(),
            wait_first_only=self.ui.checkBox_waitOnlyFirstTime.isChecked(),
            slave_mode=self.ui.checkBox_slavemode_enable.isChecked(),
            slave_source=self.ui.comboBox_slavemode_type.currentIndex(),
            spad_vr0=self.ui.checkBox_SPAD_VR0.isChecked(),
            spad_vr1=self.ui.checkBox_SPAD_VR0.isChecked(),
            snake_xy=self.run.snake_walk_xy,
            snake_z=self.run.snake_walk_z,
            laser_debug=self.ui.checkBox_DFD_LaserDebug.isChecked(),
            tag_registers=self.actions.tagClockRegisters(),
        )
        self.run.scan_parameters = parameters
        self.actions.setRegistersDict(parameters.registers())

    def _prepare_detector_and_view(self, do_not_save, raw_stream_mode):
        self.run.do_not_save = do_not_save
        self.run.raw_stream_mode = raw_stream_mode
        flare = optional(self.services.flare, None)
        if flare is not None and flare.selected is True:
            raise RuntimeError(
                "Flare uses its own acquisition coordinator; NI initialization is unavailable"
            )
        self.run.dfd_enable = self.ui.checkBox_DFD.isChecked()
        self.run.dfd_nbins = self.ui.spinBox_DFD_nbins.value()
        self.actions.circularMotionActivateChanged()
        if detector_uses_pispad23(self.actions._current_detector_model()):
            self.actions._sync_pispad23_ttm_detector()
        self.actions.spadChannelsChanged()
        self.services.manager.set_spad_channels(int(self.ui.comboBox_spad_channels.currentText()))
        self.services.manager.set_dfd_enable(self.run.dfd_enable)
        self.services.manager.set_DFD_nbins(self.run.dfd_nbins)
        self.ui.progressBar_fifo_digital.setMaximum(5)
        self.ui.progressBar_fifo_analog.setMaximum(5)
        self.ui.progressBar_saving.setMaximum(5)
        self.run.current_image_pos = np.asarray(
            (
                self.ui.spinBox_off_x_um.value(),
                self.ui.spinBox_off_y_um.value(),
                self.ui.spinBox_off_z_um.value(),
            )
        )
        self.run.current_image_size = np.asarray(
            (
                self.ui.spinBox_range_x.value(),
                self.ui.spinBox_range_y.value(),
                self.ui.spinBox_range_z.value(),
            )
        )
        self.run.current_image_pixels = np.asarray(
            (self.ui.spinBox_nx.value(), self.ui.spinBox_ny.value(), self.ui.spinBox_nframe.value())
        )
        self._prepare_scan_parameters()

    def _configure_view_geometry(self):
        self.run.current_plot_size_x_um = self.ui.spinBox_range_x.value()
        self.run.current_plot_size_y_um = self.ui.spinBox_range_y.value()
        self.run.current_plot_size_z_um = self.ui.spinBox_range_z.value()
        self.run.current_number_px_x = self.ui.spinBox_nx.value()
        self.run.current_number_px_y = self.ui.spinBox_ny.value()
        self.run.current_number_px_z = self.ui.spinBox_nframe.value()
        self.view.rect_roi.setSize(self.ui.spinBox_range_x.value(), self.ui.spinBox_range_y.value())
        self.view.rect_roi.setPos(
            self.ui.spinBox_off_x_um.value(), self.ui.spinBox_off_y_um.value()
        )
        self.view.rect_roi.update()
        logger.debug(self.view.rect_roi.state)
        self.view.timerPreviewImg.start()
        logger.debug(self.view.rect_roi.state)
        self.actions.updateMaxMinVoltages()
        self.actions.analogOutChanged()
        self.actions.configure_analog()

    def _configure_recording(self, do_not_save, raw_stream_mode):
        filename_for_ttm = self.actions.defineFilename(with_folder=False)
        if self.actions.ttm_remote_is_up() and (not do_not_save):
            self.remote.ttm_remote_manager.set_folder_name_remote(
                self.ui.lineEdit_ttm_filename.text()
            )
            self.remote.ttm_remote_manager.set_file_name_remote(
                filename_for_ttm.replace(".h5", ".ttr")
            )
        filename = (
            self.actions.defineMetadataFilename(with_folder=True)
            if raw_stream_mode
            else self.actions.defineFilename(with_folder=True)
        )
        self.run.last_requested_filename = filename
        self.services.manager.set_filename_h5(filename)
        if raw_stream_mode:
            self.run.raw_stream_output_files = self.actions.defineRawOutputFiles(filename)
            self.services.manager.set_raw_output_files(self.run.raw_stream_output_files)
        else:
            self.run.raw_stream_output_files = {}
        self.services.manager.set_autocorrelation_maxx(self.ui.spinBox_FCSbins.value())
        if detector_uses_pispad23(self.actions._current_detector_model()):
            self.services.manager.pi_trace_timing = (
                self.ui.doubleSpinBox_binsize.value() * 1e-3,
                self.ui.doubleSpinBox_maxlength.value(),
            )
        trace_bins = int(
            self.ui.doubleSpinBox_binsize.value() * 1000.0 / self.ui.spinBox_timeresolution.value()
        )
        trace_length = (
            self.ui.doubleSpinBox_maxlength.value()
            * 1000000.0
            / self.ui.spinBox_timeresolution.value()
        )
        trace_sample_per_bins = int(trace_length // trace_bins)
        logger.debug("%s %s", "trace_bins", trace_bins)
        logger.debug("%s %s", "trace_length", trace_length)
        logger.debug("%s %s", "trace_sample_per_bins", trace_sample_per_bins)
        self.services.manager.set_trace_bins(trace_bins=trace_bins)
        self.services.manager.set_trace_sample_per_bins(trace_sample_per_bins=trace_sample_per_bins)
        self.ui.label_trace_total_bins.setText("%s" % trace_sample_per_bins)
        handle = self.services.manager.fpga_handle
        self.ui.label_configured_fifo_depth.setText(
            "--" if handle is None else "%d" % handle.get_actual_fifo_depth()
        )
        if self.run.dfd_enable:
            self.services.manager.set_clk_multiplier(self.ui.spinBox_clk_base_multiplier.value())
        else:
            self.services.manager.set_clk_multiplier(1)
        return filename

    def _start_receivers(self, do_not_save, do_run, filename):
        if self.actions.ttm_remote_is_up() and (not do_not_save):
            self.remote.ttm_remote_manager.start_ttm_recv()
        if (
            self.ui.checkBox_uttmActivate.isChecked()
            and self.ui.checkBox_uttm_auto.isChecked()
            and (not do_not_save)
        ):
            self.actions.pushButton_uttm_start_clicked()
        self.services.manager.pispad23_batch_size = self.ui.spinBox_pispad23ttm_uimg_batch.value()
        trigger = optional(self.services.software_trigger, None)
        if do_run and trigger is not None and trigger.selected():
            trigger.prepare(do_not_save)
        self.services.manager.run()
        self.services.plugin_signals.signal.emit("beforeRun")
        if do_run:
            if detector_uses_pispad23(self.actions._current_detector_model()):
                route = getattr(getattr(self.ui, "scan_selector", None), "route", None)
                external = isinstance(route, ScanRouting) and (route.external_pi or route.flare_pi)
                self.run.waiting_for_pispad23 = True
                self.services.pispad23_timetagging.start(
                    filename,
                    stream_microimage=True,
                    preview=do_not_save,
                    continuous_preview=optional(self.run.continuous_preview, True),
                    microimage_worker=self.services.manager.previewProcess,
                    record=not do_not_save
                    and self.ui.checkBox_pispad23ttmActivate.isChecked()
                    and (
                        not detector_uses_pispad23_pipeline(self.actions._current_detector_model())
                    ),
                    mode="intensity"
                    if detector_uses_pispad23_pipeline(self.actions._current_detector_model())
                    else "timestamp",
                    wait_for_trigger=trigger is not None and trigger.active,
                    metadata=self.actions._pispad23_metadata_snapshot(),
                    **({"external_scan": True} if external else {}),
                )
            elif trigger is not None and trigger.active:
                trigger.arm()
            elif (
                not do_not_save
                and self.ui.checkBox_pispad23ttmActivate.isChecked()
                and (self.actions._current_detector_model() != DETECTOR_DISABLED)
            ):
                self.run.waiting_for_pispad23 = True
                self.services.pispad23_timetagging.start(
                    filename, metadata=self.actions._pispad23_metadata_snapshot()
                )
            else:
                self.actions.sendCmdRun()

import os
import sys
# insert root directory into python module search path
sys.path.insert(1, os.getcwd())

import unittest
from unittest.mock import MagicMock, call, patch
from types import SimpleNamespace
from PySide6.QtCore import Qt, QPointF
from pyqtgraph.GraphicsScene.mouseEvents import MouseClickEvent

from brighteyes_mcs.ui.qt.main_window import MainWindow
from brighteyes_mcs.ui.qt.flim_image_view import (
    auxiliary_modifier_selects_navigation,
    control_modifier_selects_navigation,
)

class TestMyClass(unittest.TestCase):

    def test_idle_eta_tracks_clock_and_configuration(self):
        from datetime import datetime

        label = MagicMock()
        instance = SimpleNamespace(
            started_normal=False,
            started_preview=False,
            _expected_duration_seconds=20,
            ui=SimpleNamespace(label_ETA=label),
        )
        with patch("brighteyes_mcs.ui.qt.main_window.datetime") as clock:
            clock.now.return_value = datetime(2026, 9, 24, 23, 59, 50)
            MainWindow.update_idle_eta(instance)
            label.setText.assert_called_with("26/09/25 00:00:10")
            clock.now.return_value = datetime(2026, 9, 24, 23, 59, 51)
            MainWindow.update_idle_eta(instance)
            label.setText.assert_called_with("26/09/25 00:00:11")
            instance._expected_duration_seconds = 60
            MainWindow.update_idle_eta(instance)
            label.setText.assert_called_with("26/09/25 00:00:51")

    def test_idle_eta_does_not_overwrite_preview_or_acquisition(self):
        for acquiring, previewing in ((True, False), (False, True)):
            with self.subTest(acquiring=acquiring, previewing=previewing):
                label = MagicMock()
                instance = SimpleNamespace(
                    started_normal=acquiring,
                    started_preview=previewing,
                    _expected_duration_seconds=20,
                    ui=SimpleNamespace(label_ETA=label),
                )
                MainWindow.update_idle_eta(instance)
                label.setText.assert_not_called()

    def test_configuration_without_arguments_still_emits_loaded(self):
        instance = SimpleNamespace(plugin_signals=SimpleNamespace(signal=MagicMock()))
        MainWindow.setGUI_data(instance)
        MainWindow.setGUI_data(instance)
        self.assertEqual(instance.plugin_signals.signal.emit.call_count, 2)
        instance.plugin_signals.signal.emit.assert_called_with("configurationLoaded")

    def test_configuration_text_accessors_keep_widget_fallbacks(self):
        widget = SimpleNamespace(text=lambda: "scan")
        instance = SimpleNamespace(configuration_helper={
            "name": ("Name", str, widget, True),
        })
        self.assertEqual(MainWindow.getGUI_data(instance), {"name": "scan"})

    def test_failed_laser_preview_does_not_use_an_undefined_response(self):
        import requests

        ui = MagicMock()
        ui.lineEdit_uttm_addr.text.return_value = "localhost:8000"
        instance = SimpleNamespace(ui=ui)
        with patch("brighteyes_mcs.ui.qt.main_window.pg.PlotWidget"), patch(
            "brighteyes_mcs.ui.qt.remote_controls.requests.get",
            side_effect=requests.ConnectionError("offline"),
        ):
            MainWindow.pushButton_uttm_check_laser_clicked(instance)
        ui.label_uttm_laser_freq.setText.assert_not_called()

    def test_failed_fingerprint_analysis_keeps_previous_statistics(self):
        import numpy as np

        instance = SimpleNamespace(
            fingerprint_markers_centroid=MagicMock(),
            ui=SimpleNamespace(label_dummy=MagicMock()),
        )
        with patch(
            "brighteyes_mcs.ui.qt.main_window.np.linalg.eig",
            side_effect=np.linalg.LinAlgError("no convergence"),
        ):
            MainWindow.microimage_analysis(instance, np.ones((5, 5)))
        instance.ui.label_dummy.setText.assert_not_called()

    def test_auxiliary_position_updates_selected_analog_outputs(self):
        class ValueControl:
            def __init__(self, value):
                self._value = value
                self._signals_blocked = False

            def value(self):
                return self._value

            def setValue(self, value):
                self._value = value

            def blockSignals(self, blocked):
                previous = self._signals_blocked
                self._signals_blocked = blocked
                return previous

        def selector(text):
            return SimpleNamespace(currentText=lambda: text)

        ui = SimpleNamespace(
            spinBox_off_x2_um=ValueControl(30.0),
            spinBox_off_y2_um=ValueControl(8.0),
            spinBox_off_z2_um=ValueControl(-12.0),
            spinBox_calib_x_2=ValueControl(2.0),
            spinBox_calib_y_2=ValueControl(4.0),
            spinBox_calib_z_2=ValueControl(2.0),
            spinBox_offExtra_x_V_2=ValueControl(1.0),
            spinBox_offExtra_y_V_2=ValueControl(-0.5),
            spinBox_offExtra_z_V_2=ValueControl(0.0),
            spinBox_min_x_V_2=ValueControl(-10.0),
            spinBox_max_x_V_2=ValueControl(10.0),
            spinBox_min_y_V_2=ValueControl(-10.0),
            spinBox_max_y_V_2=ValueControl(10.0),
            spinBox_min_z_V_2=ValueControl(-5.0),
            spinBox_max_z_V_2=ValueControl(5.0),
            label_off_x_V_2=MagicMock(),
            label_off_y_V_2=MagicMock(),
            label_off_z_V_2=MagicMock(),
            comboBox_AnalogOut={
                channel: selector(text)
                for channel, text in enumerate(
                    ("X2", "Y2", "X2", "Constant", "Z2", "X", "Y", "Z")
                )
            },
            spinBox_AnalogOut={channel: ValueControl(0.0) for channel in range(8)},
        )
        instance = SimpleNamespace(ui=ui, setRegistersDict=MagicMock())
        instance._auxiliary_axis_voltages = lambda: MainWindow._auxiliary_axis_voltages(instance)
        instance._sync_auxiliary_position_outputs = lambda: MainWindow._sync_auxiliary_position_outputs(instance)

        MainWindow.auxiliaryPositionChanged(instance)

        # X2 is 30/2+1 = 16 V and is constrained to +10 V.
        self.assertEqual(ui.spinBox_AnalogOut[0].value(), 10.0)
        self.assertEqual(ui.spinBox_AnalogOut[2].value(), 10.0)
        self.assertEqual(ui.spinBox_AnalogOut[1].value(), 1.5)
        self.assertEqual(ui.spinBox_AnalogOut[4].value(), -5.0)
        instance.setRegistersDict.assert_called_once_with(
            {
                "analog_output_0_dc_volts": 10.0,
                "analog_output_1_dc_volts": 1.5,
                "analog_output_2_dc_volts": 10.0,
                "analog_output_4_dc_volts": -5.0,
            }
        )
        ui.label_off_x_V_2.setText.assert_called_once_with("10.000000")
        ui.label_off_y_V_2.setText.assert_called_once_with("1.500000")
        ui.label_off_z_V_2.setText.assert_called_once_with("-5.000000")

    def test_central_tabs_are_inserted_before_about(self):
        about_widget = object()
        plugin_widget = object()
        tab_widget = MagicMock()
        tab_widget.indexOf.return_value = 7
        tab_widget.insertTab.return_value = 7
        instance = SimpleNamespace(
            ui=SimpleNamespace(tabWidget=tab_widget),
            about_widget=about_widget,
        )

        result = MainWindow.addCentralTab(instance, plugin_widget, "Plugin")

        tab_widget.insertTab.assert_called_once_with(7, plugin_widget, "Plugin")
        tab_widget.addTab.assert_not_called()
        self.assertEqual(result, 7)

    def test_preview_ctrl_modifier_selects_navigation_by_default(self):
        self.assertTrue(
            control_modifier_selects_navigation(
                Qt.KeyboardModifier.ControlModifier
            )
        )
        self.assertFalse(
            control_modifier_selects_navigation(
                Qt.KeyboardModifier.NoModifier
            )
        )

    def test_preview_ctrl_modifier_can_be_inverted(self):
        self.assertFalse(
            control_modifier_selects_navigation(
                Qt.KeyboardModifier.ControlModifier,
                inverted=True,
            )
        )
        self.assertTrue(
            control_modifier_selects_navigation(
                Qt.KeyboardModifier.NoModifier,
                inverted=True,
            )
        )

    def test_preview_grid_can_be_moved_above_or_below_image(self):
        axes = {"left": MagicMock(), "bottom": MagicMock()}
        instance = SimpleNamespace(
            im_widget=SimpleNamespace(
                getView=lambda: SimpleNamespace(getAxis=lambda name: axes[name])
            )
        )

        MainWindow.previewGridOverImageChanged(instance, True)
        axes["left"].setZValue.assert_called_once_with(1.0)
        axes["bottom"].setZValue.assert_called_once_with(1.0)

        axes["left"].reset_mock()
        axes["bottom"].reset_mock()
        MainWindow.previewGridOverImageChanged(instance, False)
        axes["left"].setZValue.assert_called_once_with(-1.0)
        axes["bottom"].setZValue.assert_called_once_with(-1.0)

    def test_ctrl_shift_selects_auxiliary_preview_drag(self):
        self.assertTrue(
            auxiliary_modifier_selects_navigation(
                Qt.KeyboardModifier.ControlModifier
                | Qt.KeyboardModifier.ShiftModifier
            )
        )
        self.assertFalse(
            auxiliary_modifier_selects_navigation(
                Qt.KeyboardModifier.ControlModifier
            )
        )
        self.assertFalse(
            auxiliary_modifier_selects_navigation(
                Qt.KeyboardModifier.ShiftModifier
            )
        )

    def test_auxiliary_preview_drag_uses_projection_axes(self):
        class ValueControl:
            def __init__(self, value):
                self._value = value
                self._signals_blocked = False

            def value(self):
                return self._value

            def setValue(self, value):
                self._value = value

            def blockSignals(self, blocked):
                previous = self._signals_blocked
                self._signals_blocked = blocked
                return previous

        expected = {
            "xy": (5.0, 7.0, 3.0),
            "zy": (1.0, 7.0, 7.0),
            "xz": (5.0, 2.0, 8.0),
            "yx": (6.0, 6.0, 3.0),
            "yz": (1.0, 6.0, 8.0),
            "zx": (6.0, 2.0, 7.0),
        }
        for projection, expected_values in expected.items():
            controls = [ValueControl(1.0), ValueControl(2.0), ValueControl(3.0)]
            instance = SimpleNamespace(
                ui=SimpleNamespace(
                    comboBox_view_projection=SimpleNamespace(
                        currentText=lambda projection=projection: projection
                    ),
                    spinBox_off_x2_um=controls[0],
                    spinBox_off_y2_um=controls[1],
                    spinBox_off_z2_um=controls[2],
                ),
                AUXILIARY_PROJECTION_AXES=MainWindow.AUXILIARY_PROJECTION_AXES,
                _sync_auxiliary_position_outputs=MagicMock(
                    return_value={"analog_output_0_dc_volts": 1.0}
                ),
                _auxiliary_drag_write_timer=MagicMock(
                    isActive=MagicMock(return_value=False)
                ),
                setRegistersDict=MagicMock(),
            )

            MainWindow.auxiliaryPreviewDrag(instance, 4.0, 5.0, False)

            self.assertEqual(tuple(control.value() for control in controls), expected_values)
            instance._sync_auxiliary_position_outputs.assert_called_once_with()
            instance._auxiliary_drag_write_timer.start.assert_called_once_with()
            instance.setRegistersDict.assert_not_called()

    def test_auxiliary_preview_drag_flushes_final_value(self):
        controls = []
        for value in (1.0, 2.0, 3.0):
            control = MagicMock()
            control.value.return_value = value
            controls.append(control)

        registers = {"analog_output_0_dc_volts": 4.0}
        instance = SimpleNamespace(
            ui=SimpleNamespace(
                comboBox_view_projection=SimpleNamespace(currentText=lambda: "xy"),
                spinBox_off_x2_um=controls[0],
                spinBox_off_y2_um=controls[1],
                spinBox_off_z2_um=controls[2],
            ),
            AUXILIARY_PROJECTION_AXES=MainWindow.AUXILIARY_PROJECTION_AXES,
            _sync_auxiliary_position_outputs=MagicMock(return_value=registers),
            _auxiliary_drag_write_timer=MagicMock(),
            setRegistersDict=MagicMock(),
        )

        MainWindow.auxiliaryPreviewDrag(instance, 0.0, 0.0, True)

        instance._auxiliary_drag_write_timer.stop.assert_called_once_with()
        instance.setRegistersDict.assert_called_once_with(registers)

    @staticmethod
    def _preview_click_fixture(modifiers, inverted=False):
        point = SimpleNamespace(x=lambda: 1.25, y=lambda: 2.5)
        event = SimpleNamespace(
            double=lambda: True,
            scenePos=lambda: QPointF(125, 250),
            modifiers=lambda: modifiers,
        )
        spin_x = MagicMock()
        spin_y = MagicMock()
        spin_z = MagicMock()
        spin_z.value.return_value = 3.75
        instance = SimpleNamespace(
            im_widget=SimpleNamespace(
                view=SimpleNamespace(
                    vb=SimpleNamespace(mapSceneToView=MagicMock(return_value=point))
                )
            ),
            preview_view_box=SimpleNamespace(
                navigation_allowed=lambda value:
                    control_modifier_selects_navigation(value, inverted)
            ),
            ui=SimpleNamespace(
                comboBox_view_projection=SimpleNamespace(
                    currentText=lambda: "xy"
                ),
                spinBox_off_x_um=spin_x,
                spinBox_off_y_um=spin_y,
                spinBox_off_z_um=spin_z,
            ),
            getGUI_data=MagicMock(return_value={}),
            markers_list=[],
            drawMarkers=MagicMock(),
            markersViewTable=MagicMock(),
            offset_um_Changed=MagicMock(),
        )
        return instance, event

    def test_unmodified_double_click_adds_preview_marker_by_default(self):
        instance, event = self._preview_click_fixture(
            Qt.KeyboardModifier.NoModifier
        )

        MainWindow.imageClicked(instance, event)

        self.assertEqual(
            instance.markers_list,
            [{
                "offset_x_um": 1.25,
                "offset_y_um": 2.5,
                "offset_z_um": 3.75,
            }],
        )
        instance.offset_um_Changed.assert_not_called()

    def test_ctrl_double_click_moves_preview_by_default(self):
        instance, event = self._preview_click_fixture(
            Qt.KeyboardModifier.ControlModifier
        )

        MainWindow.imageClicked(instance, event)

        self.assertEqual(instance.markers_list, [])
        instance.ui.spinBox_off_x_um.setValue.assert_called_once_with(1.25)
        instance.ui.spinBox_off_y_um.setValue.assert_called_once_with(2.5)
        instance.ui.spinBox_off_z_um.setValue.assert_called_once_with(3.75)
        instance.offset_um_Changed.assert_called_once_with()

    def test_preview_scene_click_without_current_item_uses_scene_coordinates(self):
        instance, _ = self._preview_click_fixture(Qt.KeyboardModifier.NoModifier)
        press = SimpleNamespace(
            scenePos=lambda: QPointF(125, 250),
            screenPos=lambda: QPointF(500, 600),
            button=lambda: Qt.MouseButton.LeftButton,
            buttons=lambda: Qt.MouseButton.LeftButton,
            modifiers=lambda: Qt.KeyboardModifier.NoModifier,
        )
        event = MouseClickEvent(press, double=True)
        self.assertIsNone(event.currentItem)

        MainWindow.imageClicked(instance, event)

        instance.im_widget.view.vb.mapSceneToView.assert_called_once_with(QPointF(125, 250))
        self.assertEqual(instance.markers_list[0]["offset_x_um"], 1.25)
        self.assertEqual(instance.markers_list[0]["offset_y_um"], 2.5)

    def test_preview_single_click_does_not_read_coordinates(self):
        instance, _ = self._preview_click_fixture(Qt.KeyboardModifier.NoModifier)
        MainWindow.imageClicked(instance, SimpleNamespace(double=lambda: False))
        instance.im_widget.view.vb.mapSceneToView.assert_not_called()
        self.assertEqual(instance.markers_list, [])

    def test_laser_force_pulsing_applies_and_restores_registers(self):
        instance = SimpleNamespace(
            configurationFPGA_dict={
                "laser_time_bin_mode_enable": False,
                "max_laser_time_bin": 9,
            },
            mcs_manager=SimpleNamespace(
                registers_configuration={},
                default_configuration={},
            ),
            ui=SimpleNamespace(
                checkBox_DFD=SimpleNamespace(isChecked=lambda: False),
            ),
            _laser_force_pulsing_previous=None,
            setRegistersDict=MagicMock(),
        )
        instance._currentLaserRegisterValue = (
            lambda name: MainWindow._currentLaserRegisterValue(instance, name)
        )

        MainWindow.laserForcePulsingChanged(instance, True)
        instance.setRegistersDict.assert_called_once_with(
            {
                "laser_time_bin_mode_enable": True,
                "max_laser_time_bin": 1,
                "laser_force_pulsing_enable": True,
            }
        )

        instance.setRegistersDict.reset_mock()
        MainWindow.laserForcePulsingChanged(instance, False)
        instance.setRegistersDict.assert_called_once_with(
            {
                "laser_time_bin_mode_enable": False,
                "max_laser_time_bin": 9,
                "laser_force_pulsing_enable": False,
            }
        )
        self.assertIsNone(instance._laser_force_pulsing_previous)

    def test_dfd_disables_and_unchecks_force_pulsing(self):
        force_pulsing = MagicMock()
        force_pulsing.isChecked.return_value = True
        instance = SimpleNamespace(
            ui=SimpleNamespace(
                checkBox_DFD=SimpleNamespace(isChecked=lambda: True),
                checkBox_pulsing_forced=force_pulsing,
            )
        )

        MainWindow.updateLaserForcePulsingAvailability(instance)

        force_pulsing.setChecked.assert_called_once_with(False)
        force_pulsing.setEnabled.assert_called_once_with(False)

    @staticmethod
    def _auto_lifetime_fixture(channel="LIFETIME_HSV"):
        instance = SimpleNamespace(
            started_normal=False,
            started_preview=True,
            raw_stream_mode=False,
            _auto_lifetime_correction_pending=True,
            _auto_lifetime_correction_completed=False,
            ui=SimpleNamespace(
                checkBox_DFD=SimpleNamespace(isChecked=lambda: True),
                comboBox_plot_channel=SimpleNamespace(
                    currentText=lambda: channel
                ),
            ),
            colorLifetimeDeltaTauUseHistogramMean=MagicMock(
                return_value=True
            ),
            getLifetimeEstimator=lambda: "circular",
        )
        instance._syncAutoLifetimeCorrectionWithPlotSelection = (
            lambda: MainWindow._syncAutoLifetimeCorrectionWithPlotSelection(
                instance
            )
        )
        return instance

    def test_auto_lifetime_correction_waits_for_twenty_percent(self):
        instance = self._auto_lifetime_fixture()

        result_before = MainWindow._maybeAutoCorrectLifetimeAfterFirstFrameProgress(
            instance, 19, 100
        )
        result_at_threshold = MainWindow._maybeAutoCorrectLifetimeAfterFirstFrameProgress(
            instance, 20, 100
        )

        self.assertFalse(result_before)
        self.assertTrue(result_at_threshold)
        instance.colorLifetimeDeltaTauUseHistogramMean.assert_called_once_with()

    def test_auto_lifetime_correction_retries_until_data_are_valid(self):
        instance = self._auto_lifetime_fixture()
        instance.colorLifetimeDeltaTauUseHistogramMean.side_effect = [False, True]

        first_attempt = MainWindow._maybeAutoCorrectLifetimeAfterFirstFrameProgress(
            instance, 20, 100
        )
        second_attempt = MainWindow._maybeAutoCorrectLifetimeAfterFirstFrameProgress(
            instance, 25, 100
        )

        self.assertFalse(first_attempt)
        self.assertTrue(second_attempt)
        self.assertEqual(
            instance.colorLifetimeDeltaTauUseHistogramMean.call_count, 2
        )

    def test_auto_lifetime_correction_only_runs_once(self):
        instance = self._auto_lifetime_fixture()

        def complete_correction():
            instance._auto_lifetime_correction_pending = False
            instance._auto_lifetime_correction_completed = True
            return True

        instance.colorLifetimeDeltaTauUseHistogramMean.side_effect = (
            complete_correction
        )

        first_attempt = MainWindow._maybeAutoCorrectLifetimeAfterFirstFrameProgress(
            instance, 20, 100
        )
        second_attempt = MainWindow._maybeAutoCorrectLifetimeAfterFirstFrameProgress(
            instance, 40, 100
        )

        self.assertTrue(first_attempt)
        self.assertFalse(second_attempt)
        instance.colorLifetimeDeltaTauUseHistogramMean.assert_called_once_with()

    def test_auto_lifetime_correction_disarms_outside_hsv(self):
        instance = self._auto_lifetime_fixture(channel="LIFETIME_HSL")

        result = MainWindow._maybeAutoCorrectLifetimeAfterFirstFrameProgress(
            instance, 20, 100
        )

        self.assertFalse(result)
        self.assertFalse(instance._auto_lifetime_correction_pending)
        instance.colorLifetimeDeltaTauUseHistogramMean.assert_not_called()

    def test_exponential_lifetime_does_not_receive_phase_offset_correction(self):
        instance = self._auto_lifetime_fixture()
        instance.getLifetimeEstimator = lambda: "exponential"
        result = MainWindow._maybeAutoCorrectLifetimeAfterFirstFrameProgress(instance, 20, 100)
        self.assertFalse(result)
        self.assertFalse(instance._auto_lifetime_correction_pending)
        instance.colorLifetimeDeltaTauUseHistogramMean.assert_not_called()

    def test_circular_view_button_follows_circular_activation(self):
        button = MagicMock()
        instance = SimpleNamespace(
            ui=SimpleNamespace(pushButton_updateCircularView=button)
        )

        MainWindow.updateCircularViewAvailability(instance, False)
        MainWindow.updateCircularViewAvailability(instance, True)

        self.assertEqual(
            button.setEnabled.call_args_list,
            [call(False), call(True)],
        )

    def temporalSettingsChanged_updates_registers(self):
        instance = MyClass()
        instance.ui.checkBox_circular.isChecked = MagicMock(return_value=True)
        instance.ui.checkBox_DummyData.isChecked = MagicMock(return_value=False)
        instance.setRegistersDict = MagicMock()

        instance.temporalSettingsChanged()

        instance.setRegistersDict.assert_called_with({
            "time_bin_dwell_cycles": int(Cx),
            "max_time_bins_per_pixel": int(time_bin),
            "tag_clock_duration_cycles": int(clock_duration),
            "wait_laser_startup_cycles": int(waitForLaserInCycle),
            "wait_post_frame_cycles": int(waitAfterFrame),
            "wait_laser_first_time_only_enable": waitOnlyFirstTime,
            "circular_scan_enable": True,
            "dummy_data_enable": False,
        })

    def trace_parameters_changed_updates_labels(self):
        instance = MyClass()
        instance.ui.doubleSpinBox_binsize.value = MagicMock(return_value=1.0)
        instance.ui.spinBox_timeresolution.value = MagicMock(return_value=1)
        instance.ui.doubleSpinBox_maxlength.value = MagicMock(return_value=1.0)
        instance.ui.label_trace_total_bins.setText = MagicMock()
        instance.ui.label_trace_total_bins.setStyleSheet = MagicMock()

        instance.trace_parameters_changed()

        instance.ui.label_trace_total_bins.setText.assert_called_with("1000")
        instance.ui.label_trace_total_bins.setStyleSheet.assert_called_with("")

    def configure_analog_sets_registers(self):
        instance = MyClass()
        instance.ui.checkBox_analog_in_integrate_AI0.isChecked = MagicMock(return_value=True)
        instance.ui.checkBox_analog_in_invert_AI0.isChecked = MagicMock(return_value=False)
        instance.ui.comboBox_analogSelect_A.currentIndex = MagicMock(return_value=1)
        instance.ui.comboBox_analogSelect_B.currentIndex = MagicMock(return_value=2)
        instance.setRegistersDict = MagicMock()

        instance.configure_analog()

        instance.setRegistersDict.assert_called_with({
            "analog_channel_0_integrate_enable": True,
            "analog_channel_0_invert_enable": False,
            "analog_a_input_selector": 1,
            "analog_b_input_selector": 2,
        })

    def activateShowPreview_calls_activateShowPreview(self):
        instance = MyClass()
        instance.mcs_manager.activateShowPreview = MagicMock()

        instance.activateShowPreview(True)

        instance.mcs_manager.activateShowPreview.assert_called_with(True)

    def configure_stream_enables_sets_stream_flags(self):
        instance = MyClass()
        instance.ui.checkBox_fifo_digital.isChecked = MagicMock(return_value=True)
        instance.ui.checkBox_fifo_analog.isChecked = MagicMock(return_value=False)
        instance.mcs_manager.setActivatedFifo = MagicMock()
        instance.setRegistersDict = MagicMock()

        instance.configure_stream_enables()

        instance.mcs_manager.setActivatedFifo.assert_called_with(["stream_out_main"])
        instance.setRegistersDict.assert_called_with({
            "dfd_enable": False,
            "stream_out_aux_enable": False,
            "stream_out_main_enable": True,
        })

    def grabPanorama_sets_image(self):
        instance = MyClass()
        instance.im_widget.getImageItem = MagicMock(return_value=MagicMock(
            x=MagicMock(return_value=0),
            y=MagicMock(return_value=0),
            width=MagicMock(return_value=100),
            height=MagicMock(return_value=100),
            image=MagicMock(return_value=[[0]])
        ))
        instance.im_panorama_widget.setImage = MagicMock()

        instance.grabPanorama()

        instance.im_panorama_widget.setImage.assert_called()

    def updatePreviewConfiguration_updates_shared_dict(self):
        instance = MyClass()
        instance.ui.comboBox_plot_channel.currentText = MagicMock(return_value="1")
        instance.ui.comboBox_view_projection.currentText = MagicMock(return_value="xy")
        instance.ui.checkBox_fcs_preview.isChecked = MagicMock(return_value=True)
        instance.ui.checkBox_trace_on.isChecked = MagicMock(return_value=False)
        instance.mcs_manager.configure_processing = MagicMock()

        instance.updatePreviewConfiguration()

        instance.mcs_manager.configure_processing.assert_called_with({
            "proj": "xy",
            "channel": 1,
            "activate_autocorrelation": True,
            "activate_trace": False,
        })

    def defineFilename_returns_correct_filename(self):
        instance = MyClass()
        instance.ui.lineEdit_destinationfolder.text = MagicMock(return_value="folder")
        instance.ui.lineEdit_filename.text = MagicMock(return_value="file")
        instance.defineFilename = MagicMock(return_value="folder/file.h5")

        result = instance.defineFilename()

        self.assertEqual(result, "folder/file.h5")

    def start_calls_startAcquisition(self):
        instance = MyClass()
        instance.ui.checkBox_ttmActivate.isChecked = MagicMock(return_value=True)
        instance.ttm_activate_change_state = MagicMock()
        instance.ui.pushButton_acquisitionStart.setEnabled = MagicMock()
        instance.ui.pushButton_stop.setEnabled = MagicMock()
        instance.mcs_manager.is_connected = False
        instance.connectFPGA = MagicMock()
        instance.updatePreviewConfiguration = MagicMock()
        instance.startAcquisition = MagicMock()

        instance.start()

        instance.startAcquisition.assert_called()

    def ttm_activate_change_state_initializes_manager(self):
        instance = MyClass()
        instance.ui.checkBox_ttmActivate.isChecked = MagicMock(return_value=True)
        instance.ui.radioButton_ttm_remote.isChecked = MagicMock(return_value=True)
        instance.ui.lineEdit_ttmPort.text = MagicMock(return_value="1234")
        instance.ui.label_ttm_IP.text = MagicMock(return_value="127.0.0.1")
        instance.ui.lineEdit_ttm_executable_path.text = MagicMock(return_value="")
        instance.ttm_remote_manager = None

        instance.ttm_activate_change_state()

        self.assertIsNotNone(instance.ttm_remote_manager)

    def ttm_remote_is_up_returns_true_if_ready(self):
        instance = MyClass()
        instance.ttm_remote_manager = MagicMock()
        instance.ttm_remote_manager.is_ready = MagicMock(return_value=True)

        result = instance.ttm_remote_is_up()

        self.assertTrue(result)

    def checkAlerts_highlights_invalid_parameters(self):
        instance = MyClass()
        instance.ui.spinBox_range_x.value = MagicMock(return_value=0.0)
        instance.ui.spinBox_nx.value = MagicMock(return_value=2)
        instance.ui.spinBox_range_x.setStyleSheet = MagicMock()
        instance.ui.spinBox_nx.setStyleSheet = MagicMock()

        instance.checkAlerts()

        instance.ui.spinBox_range_x.setStyleSheet.assert_called_with("border: 1px solid red;")
        instance.ui.spinBox_nx.setStyleSheet.assert_called_with("border: 1px solid red;")

    def previewLoop_starts_acquisition(self):
        instance = MyClass()
        instance.ui.spinBox_nrepetition.value = MagicMock(return_value=30000)
        instance.ui.spinBox_nx.setEnabled = MagicMock()
        instance.ui.spinBox_ny.setEnabled = MagicMock()
        instance.ui.spinBox_nframe.setEnabled = MagicMock()
        instance.ui.spinBox_nrepetition.setEnabled = MagicMock()
        instance.mcs_manager.is_connected = False
        instance.connectFPGA = MagicMock()
        instance.positionSettingsChanged_apply = MagicMock()
        instance.temporalSettingsChanged = MagicMock()
        instance.plotSettingsChanged = MagicMock()
        instance.startAcquisition = MagicMock()

        instance.previewLoop()

        instance.startAcquisition.assert_called_with(do_not_save=True)

    def projChanged_updates_labels(self):
        instance = MyClass()
        instance.ui.comboBox_view_projection.currentText = MagicMock(return_value="xy")
        instance.ui.comboBox_view_projection.setStyleSheet = MagicMock()
        instance.ui.spinBox_nx.setStyleSheet = MagicMock()
        instance.ui.spinBox_ny.setStyleSheet = MagicMock()
        instance.ui.spinBox_nframe.setStyleSheet = MagicMock()
        instance.ui.comboBox_plot_channel.setStyleSheet = MagicMock()
        instance.ui.checkBox_fifo_analog.setStyleSheet = MagicMock()
        instance.ui.checkBox_fifo_digital.setStyleSheet = MagicMock()
        instance.ui.label_plot_channel.setText = MagicMock()
        instance.mcs_manager.processing_state.requested.snapshot = MagicMock()

        instance.projChanged()

        instance.ui.label_plot_channel.setText.assert_called_with("Ch. selected: XY")
        instance.mcs_manager.processing_state.requested.snapshot.assert_called()

    def finalizeAcquisition_saves_metadata(self):
        instance = MyClass()
        instance.mcs_manager.filenameh5 = "file.h5"
        instance.ui.lineEdit_comment.toPlainText = MagicMock(return_value="comment")
        instance.ui.listWidget.addItem = MagicMock()
        instance.getGUI_data = MagicMock(return_value={})
        instance.stop = MagicMock()
        instance.finalizeImage = MagicMock()
        instance.ttm_remote_is_up = MagicMock(return_value=False)
        instance.plugin_signals.signal.emit = MagicMock()

        with patch("H5Manager") as MockH5Manager:
            mock_h5mgr = MockH5Manager.return_value
            instance.finalizeAcquisition()

            mock_h5mgr.metadata_add_initial.assert_called_with("comment")
            mock_h5mgr.metadata_add_dict.assert_any_call("configurationSpadFCSmanager", instance.mcs_manager.registers_configuration)
            mock_h5mgr.metadata_add_dict.assert_any_call("configurationFPGA", instance.configurationFPGA_dict)
            mock_h5mgr.metadata_add_dict.assert_any_call("configurationGUI", instance._gui_config_for_h5(instance.getGUI_data()))
            mock_h5mgr.metadata_add_dict.assert_any_call("configurationGUI_beforeStart", instance._gui_config_for_h5(instance.configurationGUI_dict_beforeStart))
            mock_h5mgr.metadata_add_thumbnail.assert_called()
            mock_h5mgr.close.assert_called()

    def cmd_filename_ttm_opens_dialog(self):
        instance = MyClass()
        instance.ui.lineEdit_destinationfolder.setText = MagicMock()
        instance.ui.lineEdit_ttm_filename.setText = MagicMock()

        with patch("QFileDialog.getExistingDirectory", return_value="folder"):
            instance.cmd_filename_ttm()

            instance.ui.lineEdit_destinationfolder.setText.assert_called_with("folder")
            instance.ui.lineEdit_ttm_filename.setText.assert_called_with("folder")

    def analog_before_stop_sets_analog_out_to_zero(self):
        instance = MyClass()
        instance.ui.checkBox_AnalogOut = [MagicMock(isChecked=MagicMock(return_value=True)) for _ in range(8)]
        instance.setRegistersDict = MagicMock()

        instance.analog_before_stop()

        instance.setRegistersDict.assert_called_with({"analog_output_0_dc_volts": 0, "analog_output_1_dc_volts": 0, "analog_output_2_dc_volts": 0, "analog_output_3_dc_volts": 0, "analog_output_4_dc_volts": 0, "analog_output_5_dc_volts": 0, "analog_output_6_dc_volts": 0, "analog_output_7_dc_volts": 0})

    def stopAcquisition_stops_fpga(self):
        instance = MyClass()
        instance.sendCmdStop = MagicMock()
        instance.mcs_manager.stopPreview = MagicMock()
        instance.timerPreviewImg.stop = MagicMock()
        instance.mcs_manager.stopFPGA = MagicMock()
        instance.mcs_manager.stopAcquisition = MagicMock()

        instance.stopAcquisition()

        instance.sendCmdStop.assert_called()
        instance.mcs_manager.stopPreview.assert_called()
        instance.timerPreviewImg.stop.assert_called()
        instance.mcs_manager.stopFPGA.assert_called()
        instance.mcs_manager.stopAcquisition.assert_called()

    def stop_resets_ui_elements(self):
        instance = MyClass()
        instance.analog_before_stop = MagicMock()
        instance.ttm_remote_is_up = MagicMock(return_value=False)
        instance.stopAcquisition = MagicMock()
        instance.update = MagicMock()
        instance.repaint = MagicMock()

        instance.stop()

        instance.analog_before_stop.assert_called()
        instance.stopAcquisition.assert_called()
        instance.update.assert_called()
        instance.repaint.assert_called()

    def sendCmdRun_sets_run_register(self):
        instance = MyClass()
        instance.setRegistersDict = MagicMock()

        instance.sendCmdRun()

        instance.setRegistersDict.assert_any_call({"stop_command": False, "start_command": False})
        instance.setRegistersDict.assert_any_call({"start_command": True})

    def sendCmdStop_sets_stop_register(self):
        instance = MyClass()
        instance.setRegistersDict = MagicMock()

        instance.sendCmdStop()

        instance.setRegistersDict.assert_any_call({"stop_command": False})
        instance.setRegistersDict.assert_any_call({"stop_command": True})

    def getPreviewImage_returns_preview_image(self):
        instance = MyClass()
        instance.mcs_manager.shared_arrays_ready = True
        instance.mcs_manager.getPreviewImage = MagicMock(return_value="image")

        result = instance.getPreviewImage()

        self.assertEqual(result, "image")

    def getPreviewFlatData_returns_flat_data(self):
        instance = MyClass()
        instance.activeFile = False
        instance.mcs_manager.getPreviewFlatData = MagicMock(return_value="flat_data")

        result = instance.getPreviewFlatData()

        self.assertEqual(result, "flat_data")

    def getCurrentPreviewImage_returns_correct_image(self):
        instance = MyClass()
        instance.ui.comboBox_view_projection.currentText = MagicMock(return_value="xy")
        instance.ui.comboBox_plot_channel.currentText = MagicMock(return_value="RGB")
        instance.getPreviewImage = MagicMock(return_value=[[0]])
        instance.currentImage_pos = [0, 0, 0]
        instance.currentImage_size = [100, 100, 100]
        instance.currentImage_pixels = [100, 100, 100]

        result = instance.getCurrentPreviewImage()

        self.assertIsNotNone(result)

    def plotPreviewImage_sets_image(self):
        instance = MyClass()
        instance.getCurrentPreviewImage = MagicMock(return_value=([[0]], "RGB", True, False, (0, 0), (1, 1)))
        instance.im_widget.setImage = MagicMock()

        instance.plotPreviewImage()

        instance.im_widget.setImage.assert_called()

    def plotCurrentImage_sets_image(self):
        instance = MyClass()
        instance.currentImage = np.zeros((10, 10, 10, 10, 10))
        instance.selected_channel = 1
        instance.ui.spinBox_off_x_um.value = MagicMock(return_value=0)
        instance.ui.spinBox_off_y_um.value = MagicMock(return_value=0)
        instance.ui.spinBox_range_x.value = MagicMock(return_value=100)
        instance.ui.spinBox_range_y.value = MagicMock(return_value=100)
        instance.ui.spinBox_nx.value = MagicMock(return_value=10)
        instance.ui.spinBox_ny.value = MagicMock(return_value=10)
        instance.im_widget.setImage = MagicMock()

        instance.plotCurrentImage()

        instance.im_widget.setImage.assert_called()

    def selectChannelSum_sets_selected_channel(self):
        instance = MyClass()
        instance.setSelectedChannel = MagicMock()

        instance.selectChannelSum()

        instance.setSelectedChannel.assert_called_with(-1)

    def SaveConfigurationCmd_calls_SaveConfiguration(self):
        instance = MyClass()
        instance.SaveConfiguration = MagicMock()

        instance.SaveConfigurationCmd()

        instance.SaveConfiguration.assert_called()

    def SaveConfiguration_saves_configuration(self):
        instance = MyClass()
        instance.getGUI_data = MagicMock(return_value={})
        instance.ui.lineEdit_configurationfile.text = MagicMock(return_value="config.cfg")
        instance.ui.statusBar.showMessage = MagicMock()
        instance.ask_to_save_cfg_as_permanent = MagicMock()

        with patch("QFileDialog.getSaveFileName", return_value=("config.cfg",)):
            with patch("builtins.open", unittest.mock.mock_open()) as mock_file:
                instance.SaveConfiguration()

                mock_file.assert_called_with("config.cfg", "w")
                instance.ui.statusBar.showMessage.assert_called_with("config.cfg saved.", 5000)
                instance.ask_to_save_cfg_as_permanent.assert_called()

    def LoadConfigurationCmd_calls_LoadConfiguration(self):
        instance = MyClass()
        instance.LoadConfiguration = MagicMock()

        instance.LoadConfigurationCmd()

        instance.LoadConfiguration.assert_called()

    def LoadConfiguration_loads_configuration(self):
        instance = MyClass()
        instance.ui.lineEdit_configurationfile.text = MagicMock(return_value="config.cfg")
        instance.ui.statusBar.showMessage = MagicMock()
        instance.ui.label_loadedcfg.setText = MagicMock()
        instance.updatePixelValueChanged = MagicMock()
        instance.ask_to_save_cfg_as_permanent = MagicMock()

        with patch("QFileDialog.getOpenFileName", return_value=("config.cfg",)):
            with patch("builtins.open", unittest.mock.mock_open(read_data='{"key": "value"}')):
                instance.LoadConfiguration()

                instance.ui.statusBar.showMessage.assert_called_with("config.cfg opened and GUI configuration updated.", 5000)
                instance.ui.label_loadedcfg.setText.assert_called_with("config.cfg")
                instance.updatePixelValueChanged.assert_called()

if __name__ == '__main__':
    unittest.main()

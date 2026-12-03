"""main_window.py: BrightEyes-MCS - MainWindow."""
from brighteyes_mcs.logging_setup import default_log_dir, logger, trace_action
from ..controllers.software_trigger import SoftwareTriggerController
from ...acquisition.scan_routing import ScanRouting
from ...acquisition.managed_scan import ManagedScan

__author__ = "Mattia Donato"
__copyright__ = "Copyright (C) 2023, Istituto Italiano di Tecnologia"
__license__ = "GPL"
from brighteyes_mcs import __version__
__email__ = ["mattia.donato@iit.it", "giuseppe.vicidomini@iit.it"]

# pyside6-uic main_design.ui -o main_design.py
#
# This module is the GUI/controller entry point: it wires the Designer UI to the
# acquisition manager, the live preview widgets, and the background processes.

from PySide6.QtWidgets import QMainWindow, QSplashScreen, QFileDialog
from PySide6.QtWidgets import QMessageBox, QTableWidgetItem, QLabel
from PySide6.QtWidgets import (
    QDoubleSpinBox,
    QComboBox,
    QCheckBox,
    QDialog,
    QFrame,
    QWidget,
    QVBoxLayout,
    QTextBrowser,
    QProgressDialog,
    QMenu,
)

from PySide6.QtCore import (
    Slot,
    QTimer,
    Qt,
    QDir,
    QFile,
    QCoreApplication,
    QElapsedTimer,
    QSignalBlocker,
)
from PySide6.QtCore import QEvent, QMutex, QMimeData, QUrl
from PySide6.QtGui import QPixmap, QIcon, QGuiApplication, QDesktopServices

from datetime import datetime
from xml.etree import ElementTree

from .main_window_design import Ui_MainWindowDesign
from .workflow_bindings import StateField, presentation_state, configuration_form
from .workflow_bindings import acquisition_presenter
from .workflow_bindings import preview_presenter
from .workflow_bindings import remote_controls
from .pispad23_timetagging import PISPAD23Timetagging
from ..controllers.tag_clock import tag_duration_cycles, tag_period_cycles

from ..controllers.statistics import (
    acquisition_eta,
    completion_eta,
    format_total_duration,
    scan_duration_seconds,
)

from .flim_image_view import FlimImageView, ModifierGatedViewBox
from .lifetime_controls import LifetimeControls
from .workspace_layout import configure_workspace_layout, scroll_tool_contents, size_default_docks
from .qt_locale import install_scientific_locale
from .support import PluginSignals, RectROIWithoutHandles

from .console_widget import ConsoleWidget
from .graphics_shutdown import disable_viewbox_item_change_callbacks
from .system_profile_dialog import SystemProfileDialog
from ...acquisition.manager import McsManager
from ...acquisition.flare_trace import records_per_trace_bin
from ..table_manager import TableManager

from .register_browser import PATH_ROLE, VALUE_ROLE, RegisterBrowser
from .register_workspace import RegisterWorkspace
from ..controllers.registers import RegisterEditor
from ...application.plugin_service import PluginManager
from ...storage.raw import convert_raw_acquisition, metadata_filename, raw_output_files
from ...acquisition.detectors.models import (
    DETECTOR_DISABLED,
    DETECTOR_FLARE_UI,
    detector_uses_flare,
    DETECTOR_PISPAD23_UI,
    DETECTOR_SPAD_ARRAY,
    DETECTOR_SPAD_UI,
    detector_uses_pispad23_pipeline,
    detector_uses_pispad23_timestamp,
    detector_uses_pispad23,
    detector_uses_nifpga_fifo,
    normalize_detector_model,
)
from ...storage.h5_schema import (
    legacy_gui_metadata,
)
from ...hardware.register_names import normalize_register_names
from ..controllers import ConfigurationController, LifecycleController, PreviewController
from ...application.paths import (
    ensure_user_configuration,
    profile_directory,
    resource_path,
    resolve_legacy_path,
)

import numpy as np
import time

import psutil

import h5py
import traceback

import os, sys

import socket
from pathlib import Path

import pyqtgraph as pg

try:
    import imageio as iio
except ImportError:
    logger.warning("Image export is unavailable: imageio could not be imported", exc_info=True)



# ================== end of imports ====================================



pg.setConfigOption("background", "k")
pg.setConfigOption("foreground", "w")


class MainWindow(QMainWindow):
    """
    Main window class for the BrightEyes-MCS application.

    Attributes:
        http_server_thread (FastAPIServerThread): Thread for the HTTP server.
        guiReadyFlag (bool): Flag indicating if the GUI is ready.
        init_ready (bool): Flag indicating if the initialization is ready.
        splash (QSplashScreen): Splash screen for the application.
    """

    PROGRAM_STATE_IDLE = "idle"
    PROGRAM_STATE_ACQUISITION = "acquisition"
    PROGRAM_STATE_PREVIEW = "preview"
    PROGRAM_STATE_ACQUISITION_DONE = "acquisition_done"
    PROGRAM_STATES = (
        PROGRAM_STATE_IDLE,
        PROGRAM_STATE_ACQUISITION,
        PROGRAM_STATE_PREVIEW,
        PROGRAM_STATE_ACQUISITION_DONE,
    )
    AUXILIARY_DRAG_WRITE_INTERVAL_MS = 30
    AUXILIARY_PROJECTION_AXES = {
        "xy": ("x", "y"),
        "zy": ("z", "y"),
        "xz": ("x", "z"),
        "yx": ("y", "x"),
        "yz": ("y", "z"),
        "zx": ("z", "x"),
    }
    FPGA_IDLE_TIMEOUT_SECONDS = 5.0
    FPGA_WATCHDOG_INTERVAL_MS = 500

    # Compatibility attributes share the workflow state; no copies are stored here.
    DFD_nbins = StateField('run', 'dfd_nbins')
    _auto_lifetime_correction_completed = StateField('run', 'auto_lifetime_correction_completed')
    _continuous_preview = StateField('run', 'continuous_preview')
    _keep_fpga_on_requested = StateField('run', 'keep_fpga_on_requested')
    _loaded_configuration_payload = StateField('configuration', 'loaded_configuration_payload')
    _loading_configuration_file = StateField('configuration', 'loading_configuration_file')
    _mcs_saving_suppressed = StateField('run', 'saving_suppressed')
    _ni_start_waiting = StateField('run', 'ni_start_waiting')
    _pending_program_state_after_stop = StateField('run', 'pending_program_state_after_stop')
    _waiting_for_pispad23 = StateField('run', 'waiting_for_pispad23')
    acquisition_run_id = StateField('run', 'acquisition_run_id')
    activeFile = StateField('run', 'active_file')
    autoscale_image = StateField('display', 'autoscale_image')
    clock_base = StateField('run', 'clock_base_mhz')
    completed_acquisition_count = StateField('run', 'completed_acquisition_count')
    configurationFPGA_dict = StateField('run', 'configuration_fpga_dict')
    configurationGUI_dict_beforeStart = StateField('run', 'configuration_gui_dict_before_start')
    configuration_controller = StateField('services', 'configuration_controller')
    configuration_helper = StateField('configuration', 'configuration_helper')
    currentImage = StateField('run', 'current_image')
    currentImage_pixels = StateField('run', 'current_image_pixels')
    currentImage_pos = StateField('run', 'current_image_pos')
    currentImage_size = StateField('run', 'current_image_size')
    current_number_px_x = StateField('run', 'current_number_px_x')
    current_number_px_y = StateField('run', 'current_number_px_y')
    current_number_px_z = StateField('run', 'current_number_px_z')
    current_plot_size_x_um = StateField('run', 'current_plot_size_x_um')
    current_plot_size_y_um = StateField('run', 'current_plot_size_y_um')
    current_plot_size_z_um = StateField('run', 'current_plot_size_z_um')
    dfd_cycle_mhz = StateField('run', 'dfd_cycle_mhz')
    dfd_enable = StateField('run', 'dfd_enable')
    do_not_save = StateField('run', 'do_not_save')
    fingerprint_mask = StateField('display', 'fingerprint_mask')
    fingerprint_visualization = StateField('display', 'fingerprint_visualization')
    flare = StateField('services', 'flare')
    http_server_thread = StateField('remote', 'http_server_thread')
    last_acquisition_completed_at = StateField('run', 'last_acquisition_completed_at')
    last_acquisition_started_at = StateField('run', 'last_acquisition_started_at')
    last_completed_filename = StateField('run', 'last_completed_filename')
    last_preview_started_at = StateField('run', 'last_preview_started_at')
    last_requested_filename = StateField('run', 'last_requested_filename')
    last_saved_filename = StateField('run', 'last_saved_filename')
    latest_dfd_tau_fit_ns = StateField('display', 'latest_dfd_tau_fit_ns')
    lock_parameters_changed_call = StateField('configuration', 'lock_parameters_changed_call')
    lock_range_changing = StateField('configuration', 'lock_range_changing')
    lockspatialSettingsChanged = StateField('run', 'lockspatial_settings_changed')
    mcs_manager = StateField('services', 'manager')
    my_tick_counter = StateField('display', 'my_tick_counter')
    nrepetition_before_run_preview = StateField('run', 'nrepetition_before_run_preview')
    pispad23_timetagging = StateField('services', 'pispad23_timetagging')
    plugin_autoload = StateField('configuration', 'plugin_autoload')
    plugin_configuration = StateField('configuration', 'plugin_configuration')
    plugin_configuration_files = StateField('configuration', 'plugin_configuration_files')
    plugin_manager = StateField('services', 'plugin_manager')
    plugin_signals = StateField('services', 'plugin_signals')
    preview_controller = StateField('services', 'preview_controller')
    preview_run_id = StateField('run', 'preview_run_id')
    program_state = StateField('run', 'program_state')
    program_state_changed_at = StateField('run', 'program_state_changed_at')
    program_state_reason = StateField('run', 'program_state_reason')
    raw_stream_mode = StateField('run', 'raw_stream_mode')
    raw_stream_output_files = StateField('run', 'raw_stream_output_files')
    selected_channel = StateField('display', 'selected_channel')
    snake_walk_Activate_XY = StateField('run', 'snake_walk_xy')
    snake_walk_Activate_Z = StateField('run', 'snake_walk_z')
    software_trigger = StateField('services', 'software_trigger')
    spad_channels = StateField('run', 'channels')
    started_normal = StateField('run', 'started_normal')
    started_preview = StateField('run', 'started_preview')
    timerUttmWatchDog = StateField('remote', 'timer_uttm_watch_dog')
    timerUttmWatchDog_mutex = StateField('remote', 'timer_uttm_watch_dog_mutex')
    ttm_remote_manager = StateField('remote', 'ttm_remote_manager')
    uttm_laser_widget = StateField('remote', 'uttm_laser_widget')

    def __init__(self, args=None):
        install_scientific_locale()
        self.http_server_thread = None
        self.configuration_controller = ConfigurationController()
        self._loaded_configuration_payload = {}
        self.lifecycle_controller = LifecycleController()
        self.guiReadyFlag = False
        self.init_ready = False
        primary_screen = QGuiApplication.primaryScreen()
        splash_image = QPixmap(str(resource_path("images/splash.png"))).scaled(
            primary_screen.size().width() // 2,
            primary_screen.size().height() // 2,
            aspectMode=Qt.AspectRatioMode.KeepAspectRatio,
            mode=Qt.TransformationMode.SmoothTransformation
        )

        self.splash = QSplashScreen(splash_image)
        self.splash.setWindowFlags(Qt.WindowType.SplashScreen | Qt.WindowType.WindowStaysOnTopHint)

        LICENSE = (
                """BrightEyes-MCS (Version: %s)                  
        Author: Mattia Donato 
        License: General Public License version 3 (GPL v3)        
        Copyright © 2023 Istituto Italiano di Tecnologia
                        
        This program comes with ABSOLUTELY NO WARRANTY. 
        """
                % __version__
        )

        if "debug" in sys.argv:
            self.splash.showMessage(
                LICENSE + "\n" + "UNTESTED                                   \n" * 15,
                Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight,
                "white",
            )
        else:
            self.splash.showMessage(
                LICENSE,
                Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight,
                "white",
            )

        self.splash.show()

        super(MainWindow, self).__init__()

        qp = QPixmap(str(resource_path("images/icon.png")))
        appIcon = QIcon(qp)
        self.setWindowIcon(appIcon)

        self.preset_dict = {}

        self.spad_channels = 25
        self.spad_channels_x = 5
        self.spad_channels_y = 5
        self.started_preview = False
        self.started_normal = False
        self.program_state = self.PROGRAM_STATE_IDLE
        self.program_state_changed_at = self._make_status_timestamp()
        self.program_state_reason = "startup"
        self.last_requested_filename = None
        self.last_saved_filename = None
        self.last_completed_filename = None
        self.last_acquisition_started_at = None
        self.last_preview_started_at = None
        self.last_acquisition_completed_at = None
        self.acquisition_run_id = 0
        self.preview_run_id = 0
        self.completed_acquisition_count = 0
        self._pending_program_state_after_stop = None
        self._shutdown_started = False
        self._shutdown_complete = False
        self.raw_stream_mode = False
        self.raw_stream_output_files = {}
        self._auto_lifetime_correction_pending = False
        self._auto_lifetime_correction_completed = False
        self.console_widget = None
        self.selected_channel = None
        self.webcam_capture = None
        self.ui = Ui_MainWindowDesign()
        self.ui.setupUi(self)
        configure_workspace_layout(self.ui)
        self.pispad23_timetagging = PISPAD23Timetagging(self.ui, self)
        self.pispad23_timetagging.ready.connect(self._start_after_pispad23_ready)
        self.pispad23_timetagging.failed.connect(self._pispad23_recording_failed)
        self.pispad23_timetagging.finished.connect(self._pispad23_recording_finished)
        self.pispad23_timetagging.microimage_updated.connect(self._plot_pispad23_microimage)
        self.ui.pushButton_pispad23ttm_force_calibration.clicked.connect(
            self.pispad23_timetagging.force_calibration
        )
        self.ui.pushButton_pispad23_status.clicked.connect(self.pispad23_timetagging.query_status)
        self.ui.pushButton_pispad23_convert_tdc.clicked.connect(self.cmd_convertTdcRaw)
        self._mcs_saving_suppressed = False
        self._waiting_for_pispad23 = False
        self.ui.checkBox_pispad23ttmActivate.toggled.connect(self._sync_pispad23_ttm_detector)
        for button, field, directory in (
            (self.ui.toolButton_pispad23ttm_folder, self.ui.lineEdit_pispad23ttm_folder, True),
        ):
            button.clicked.connect(
                lambda checked=False, field=field, directory=directory:
                self._browse_pispad23_path(field, directory)
            )
        self._latest_status_registers = {}
        self._monitored_registers = {}
        self._monitor_started_at = time.monotonic()
        self.monitor_plot_widget = pg.PlotWidget(self)
        self.monitor_plot_widget.setLabel("bottom", "Time", units="s")
        self.monitor_plot_widget.setLabel("left", "Register value")
        self.monitor_plot_widget.showGrid(x=True, y=True, alpha=0.25)
        self.monitor_plot_widget.addLegend()
        self.ui.gridLayout_monitorPlot.addWidget(self.monitor_plot_widget, 0, 0)
        self.ui.pushButton_resetMonitor.clicked.connect(self.resetMonitor)

        self.circular_preview_plot_item = pg.PlotItem()
        self.circular_preview_plot_item.setLabel("bottom", "x", units="um")
        self.circular_preview_plot_item.setLabel("left", "y", units="um")
        self.circular_preview_widget = FlimImageView(
            self, view=self.circular_preview_plot_item
        )
        self.circular_scan_points = pg.PlotDataItem(
            pen=pg.mkPen("#fff176", width=1.5),
            symbol="o",
            symbolSize=4,
            symbolPen=pg.mkPen("#fffde7", width=1),
            symbolBrush=pg.mkBrush("#ff7043"),
        )
        self.circular_preview_widget.addItem(self.circular_scan_points)
        self.circular_scan_first_points = pg.ScatterPlotItem(
            pen=pg.mkPen("#ffffff", width=1.5),
            brush=pg.mkBrush("#00e676"),
            size=9,
            symbol="o",
        )
        self.circular_preview_widget.addItem(
            self.circular_scan_first_points
        )
        self.ui.gridLayout_circularPreview.addWidget(
            self.circular_preview_widget, 0, 0
        )
        self.ui.pushButton_updateCircularView.clicked.connect(
            self.updateCircularPreview
        )
        self.ui.checkBox_circular.toggled.connect(
            self.updateCircularViewAvailability
        )
        self.updateCircularViewAvailability(
            self.ui.checkBox_circular.isChecked()
        )
        self.lissajous_mini_plot = pg.PlotWidget(self)
        self.lissajous_mini_plot.setFixedHeight(105)
        self.lissajous_mini_plot.hideAxis("bottom")
        self.lissajous_mini_plot.hideAxis("left")
        self.lissajous_mini_plot.setMouseEnabled(x=False, y=False)
        self.lissajous_mini_plot.setMenuEnabled(False)
        self.lissajous_mini_plot.setAspectLocked(True)
        self.lissajous_mini_curve = self.lissajous_mini_plot.plot(
            pen=pg.mkPen("#00d8ff", width=2)
        )
        self.lissajous_mini_points = pg.ScatterPlotItem(
            pen=pg.mkPen("#fff176", width=1),
            brush=pg.mkBrush("#ff7043"),
            size=7,
            symbol="o",
        )
        self.lissajous_mini_plot.addItem(self.lissajous_mini_points)
        self.lissajous_mini_first_point = pg.ScatterPlotItem(
            pen=pg.mkPen("#ffffff", width=1),
            brush=pg.mkBrush("#00e676"),
            size=10,
            symbol="o",
        )
        self.lissajous_mini_plot.addItem(
            self.lissajous_mini_first_point
        )
        self.ui.gridLayout_lissajousMiniPlot.setContentsMargins(0, 0, 0, 0)
        self.ui.gridLayout_lissajousMiniPlot.addWidget(
            self.lissajous_mini_plot, 0, 0
        )
        self.ui.checkBox_lissajous.toggled.connect(
            self.lissajousModeChanged
        )
        self.ui.checkBox_lissajous_opencurve.toggled.connect(
            self.lissajousFrequencyChanged
        )
        self.ui.spinBox_lissajous_omega_x.valueChanged.connect(
            self.lissajousFrequencyChanged
        )
        self.ui.spinBox_lissajous_omega_y.valueChanged.connect(
            self.lissajousFrequencyChanged
        )
        self.ui.spinBox_lissajous_phase_deg.valueChanged.connect(
            self.lissajousFrequencyChanged
        )
        self.ui.spinBox_lissajous_firstposition.valueChanged.connect(
            self.lissajousFrequencyChanged
        )
        self.lissajousModeChanged(
            self.ui.checkBox_lissajous.isChecked()
        )
        for status_tree in (
            self.ui.treeView,
            self.ui.treeView_2,
            self.ui.treeView_3,
        ):
            status_tree.setContextMenuPolicy(
                Qt.ContextMenuPolicy.CustomContextMenu
            )
            status_tree.customContextMenuRequested.connect(
                lambda position, tree=status_tree:
                    self.statusRegisterContextMenu(tree, position)
            )
        self.register_editor = RegisterEditor(self)
        self._register_browsers = {}
        register_sources = []
        for tree in (self.ui.treeView, self.ui.treeView_2, self.ui.treeView_3):
            page = tree.parentWidget()
            page.layout().removeWidget(tree)
            browser = RegisterBrowser(
                tree,
                lambda path, value, tree=tree: self.register_editor.access(tree, path, value),
                lambda path, value, tree=tree: self._write_status_value(tree, path, value),
                self.updateTables,
                page,
            )
            page.layout().addWidget(browser, 0, 0)
            self._register_browsers[tree] = browser
            register_sources.append((self.ui.tabWidget_circular.tabText(self.ui.tabWidget_circular.indexOf(page)), page, browser))
        self.register_workspace = RegisterWorkspace(self.ui.tabWidget_circular, register_sources)
        for special_channel in (
            "RGBDFD",
            "LIFETIME_HCL",
            "LIFETIME_HSV",
            "LIFETIME_HSL",
            "LIFETIME",
            "QUALITY",
        ):
            if self.ui.comboBox_plot_channel.findText(special_channel) < 0:
                self.ui.comboBox_plot_channel.addItem(special_channel)
        self.ui.widget_lifetime_controls = LifetimeControls(self)
        self.ui.gridLayout_4.addWidget(self.ui.widget_lifetime_controls, 3, 0, 1, 6)
        spacer = self.ui.gridLayout_4.itemAtPosition(0, 4)
        if spacer is not None:
            self.ui.gridLayout_4.removeItem(spacer)
        self.ui.gridLayout_4.addWidget(self.ui.widget_preview_gamma, 0, 4)
        self.updateColorLifetimeShiftControls()
        self.updateImageInteractionHints()
        self.latest_dfd_tau_fit_ns = None
        self.ui.checkBox_accumulate_preview_photons.toggled.connect(
            self.updatePreviewConfiguration
        )
        self.ui.checkBox_trace_dfd_time_axis.toggled.connect(self.plotSettingsChanged)
        self.ui.checkBox_DFD.toggled.connect(self.checkAlerts)
        self.ui.checkBox_DFD.toggled.connect(self.trace_parameters_changed)
        self.ui.spinBox_DFD_nbins.valueChanged.connect(self.trace_parameters_changed)
        self.ui.spinBox_timeresolution.valueChanged.connect(self.trace_parameters_changed)
        self.ui.spinBox_time_bin_per_px.valueChanged.connect(self.trace_parameters_changed)
        self.ui.checkBox_trace_dfd_align_peak.toggled.connect(self.plotSettingsChanged)
        self.ui.doubleSpinBox_trace_dfd_start_percent.valueChanged.connect(self.plotSettingsChanged)
        self.ui.doubleSpinBox_trace_dfd_end_percent.valueChanged.connect(self.plotSettingsChanged)

        from ..controllers.flare import FlareController
        self.flare = FlareController(self)
        self.configuration_helper = self.configuration_helper_init()
        self.configuration_helper.update(self.flare.configuration_fields())
        self.software_trigger = SoftwareTriggerController(self)

        self.ui.pushButton_loadCfg.clicked.connect(self.LoadConfigurationCmd)
        self.ui.pushButton_saveCfg.clicked.connect(self.SaveConfigurationCmd)
        self.ui.pushButton_systemProfile.clicked.connect(self.editSystemProfile)
        self.ui.pushButton_openLogFolder.clicked.connect(self.openLogFolder)
        self.ui.pushButton_convertRawAcquisition.clicked.connect(
            self.cmd_convertRawAcquisition
        )
        self.ui.pushButton_fpga_connection_cmd.clicked.connect(
            self.fpgaConnectionButtonClicked
        )

        # self.ui.listWidget.clicked.connect(self.listwidget_click)

        # The preview timer is the main GUI-side refresh loop for plots and images.
        self.timerPreviewImg = QTimer(None)
        self.timerPreviewImg_tick_mutex = QMutex()
        self.timerPreviewImg.timeout.connect(self.timerPreviewImg_tick)
        self.timerPreviewImg.setInterval(250)

        self.timerConfigurationViewer = QTimer(None)
        self.timerConfigurationViewer_tick_mutex = QMutex()
        self.timerConfigurationViewer.timeout.connect(
            self.timerConfigurationViewer_tick
        )
        self.timerConfigurationViewer.setInterval(500)
        self.timerConfigurationViewer.start()

        self.timerIdleEta = QTimer(self)
        self.timerIdleEta.setInterval(1000)
        self.timerIdleEta.timeout.connect(self.update_idle_eta)
        self.timerIdleEta.start()

        self._auxiliary_drag_write_timer = QTimer(self)
        self._auxiliary_drag_write_timer.setSingleShot(True)
        self._auxiliary_drag_write_timer.setInterval(
            self.AUXILIARY_DRAG_WRITE_INTERVAL_MS
        )
        self._auxiliary_drag_write_timer.timeout.connect(
            self.auxiliaryPositionChanged
        )

        self.preview_view_box = ModifierGatedViewBox()
        self.preview_view_box.sigAuxiliaryDrag.connect(self.auxiliaryPreviewDrag)
        self.im_widget_plot_item = pg.PlotItem(viewBox=self.preview_view_box)
        self.im_widget_plot_item.setLabel("left", "y (um)")
        self.im_widget_plot_item.setLabel("bottom", "x (um)")

        self.im_plugin_plot_item = pg.PlotItem()
        self.im_plugin_plot_item.setLabel("left", "y (nm)")
        self.im_plugin_plot_item.setLabel("bottom", "x (nm)")

        self.im_plugin = pg.ImageView(self, view=self.im_plugin_plot_item)
        self.ui.gridLayout_pluginImage.addWidget(self.im_plugin)

        # Main live preview view used by the xy/xz/zy projection widgets.
        self.im_widget = FlimImageView(self, view=self.im_widget_plot_item)

        self.ui.gridLayout_im.addWidget(self.im_widget, 0, 0, 1, 3)

        self.im_widget.show()
        self.im_widget.getView().showGrid(True, True)
        self.ui.checkBox_invertPreviewCtrl.toggled.connect(
            self.previewControlModeChanged
        )
        self.previewControlModeChanged(
            self.ui.checkBox_invertPreviewCtrl.isChecked()
        )

        self.previewGridOverImageChanged(
            self.ui.checkBox_gridOverImage.isChecked()
        )

        self.im_panorama_widget_plot_item = pg.PlotItem()

        self.im_panorama_widget = pg.ImageView(
            self, view=self.im_panorama_widget_plot_item
        )
        self.ui.gridLayout_22.addWidget(self.im_panorama_widget)

        self.im_panorama_widget.show()

        # The trace/FCS widgets are updated from shared-memory data produced by the
        # acquisition loop process.
        self.trace_widget = pg.PlotWidget(self)
        self.trace_widget.setToolTip("Double-click for reset the trace")
        self.trace_widget.setLabel("left", "Freq.", "Hz")
        self.trace_widget.setLabel("bottom", "Time", "s")
        self.trace_widget.hideAxis("top")
        self.trace_widget.showAxis("bottom")
        self.ui.gridLayout_trace.setVerticalSpacing(0)
        self.ui.gridLayout_trace.setContentsMargins(0, 0, 0, 0)
        self.trace_separator = QFrame(self)
        self.trace_separator.setFrameShape(QFrame.Shape.HLine)
        self.trace_separator.setFrameShadow(QFrame.Shadow.Plain)
        self.trace_separator.setLineWidth(2)
        self.trace_separator.setMidLineWidth(0)
        self.trace_separator.setStyleSheet("color: rgb(90, 90, 90);")
        self.ui.gridLayout_trace.addWidget(self.trace_widget, 2, 0)
        self.ui.gridLayout_trace.addWidget(self.trace_separator, 1, 0)
        self.trace_widget.show()
        self.trace_widget.setDownsampling(1, True, "mean")
        self.trace_widget.setMinimumSize(100, 100)
        self.trace_dfd_widget = pg.PlotWidget(self)
        self.trace_dfd_widget.setToolTip("Double-click for reset the DFD trace")
        self.trace_dfd_widget.setLabel("left", "Freq.", "Hz")
        self.trace_dfd_widget.setLabel("top", "DFD bin")
        self.trace_dfd_widget.showAxis("top")
        self.trace_dfd_widget.hideAxis("bottom")
        self.ui.gridLayout_trace.addWidget(self.trace_dfd_widget, 0, 0)
        self.trace_dfd_widget.setDownsampling(1, True, "mean")
        self.trace_dfd_widget.setMinimumSize(100, 100)
        self.trace_dfd_widget.hide()
        self.fcs_widget = pg.PlotWidget(self)
        self.fcs_widget.setLabel("left", "Autocorr. (Norm.)")
        self.fcs_widget.setLabel("bottom", "Delay", "s")
        self.ui.gridLayout_FCS.addWidget(self.fcs_widget, 0, 0)
        self.fcs_widget.setLogMode(True, False)
        self.fcs_widget.show()

        self.webcam_widget = pg.ImageView(self)
        self.ui.tabWidget.addTab(self.webcam_widget, "Cam")
        self._createAboutTab()
        self.ui.tabWidget.show()
        self.webcam_widget.setImage(np.zeros((15, 15)))

        self.ui.tabWidget.repaint()

        self.ui.tabWidget.setCurrentIndex(0)

        self.fingerprint_widget = pg.ImageView(self)
        self.fingerprint_widget.setToolTip("Double-click for select the channel\nCtrl+click for exclude a channel")
        self.ui.gridLayout_microimage.addWidget(self.fingerprint_widget)
        self.fingerprint_widget.show()
        self.fingerprint_mask = np.ones((5, 5), dtype=np.uint8)

        self.im_widget.setPredefinedGradient("thermal")
        self.fingerprint_widget.setPredefinedGradient("thermal")

        self.lock_parameters_changed_call = False
        logger.debug("self.lock_parameters_changed_call UNSET False")

        self.configurationFPGA_dict = {}
        self.configurationGUI_dict = {}

        self.mcs_manager = McsManager()
        self.preview_controller = PreviewController()
        logger.debug("McsManager()")
        self._laser_force_pulsing_previous = None
        self.ui.checkBox_pulsing_forced.toggled.connect(
            self.laserForcePulsingChanged
        )
        self.ui.checkBox_DFD.toggled.connect(
            self.updateLaserForcePulsingAvailability
        )
        self.updateLaserForcePulsingAvailability()
        self._fpga_watchdog_blink_on = False
        # This is a user preference, not a mirror of the live connection
        # state.  Acquisitions connect the FPGA automatically, but that must
        # not opt in to keeping the session alive after the run.
        self._keep_fpga_on_requested = False
        self.timerFPGAWatchdog = QTimer(self)
        self.timerFPGAWatchdog.setInterval(self.FPGA_WATCHDOG_INTERVAL_MS)
        self.timerFPGAWatchdog.timeout.connect(self._fpgaWatchdogTick)
        self.timerFPGAWatchdog.start()
        self._update_fpga_connection_button()
        if hasattr(self.ui, "comboBox_detector_model"):
            from .scan_selector import ScanSelector
            from .flare_sync_outputs import FlareSyncOutputs
            self.ui.scan_selector = ScanSelector(self.ui.comboBox_detector_model, self.detectorModelChanged)
            self.ui.verticalLayout_fpga_backends.insertWidget(0, self.ui.scan_selector)
            self.ui.comboBox_detector_model.setToolTip("Change the scan controller under Config / FPGA.")
            self.ui.label_flare_2.hide()
            self.ui.comboBox_flare_mode.hide()
            self.ui.flare_sync_outputs = FlareSyncOutputs(self.ui.tab_fpga_flare)
            self.ui.gridLayout_flare_settings.addWidget(self.ui.flare_sync_outputs, 15, 0, 1, 2)
            self.ui.comboBox_detector_model.currentTextChanged.connect(
                self.detectorModelChanged
            )
            self.detectorModelChanged(self._current_detector_model())
        self.ui.spinBox_compensation_delay.valueChanged.connect(
            self.compensationDelayForSnakeChanged
        )
        self.compensationDelayForSnakeChanged(
            self.ui.spinBox_compensation_delay.value()
        )
        self.apply_dfd_metadata_from_bitfile_name(self.ui.lineEdit_fpgabitfile.text())
        # self.qthread = QThread()
        # self.mcs_manager.moveToThread(self.qthread)
        # debug("mcs_manager.moveToThread()")

        self.ui.checkBoxLockRatio.setText("\U0001f512")

        self.ui.progressBar_frame.setValue(0)
        self.ui.progressBar_repetition.setValue(0)

        self.my_tick_counter = 0

        self.setAcceptDrops(True)
        self.activeFile = False

        self.fingerprint_widget.scene.sigMouseClicked.connect(self.fingerprintClicked)
        self.statusBar_cpu = QLabel("CPU .%%")
        self.statusBar_mem = QLabel("RAM .%%")
        self.statusBar_mousePosition = QLabel("Mouse Position")
        self.statusBar_currentPosition = QLabel("Current X,Y,Z")
        self.statusBar_processes = QLabel("P,D,F")
        self.statusBar_status = QLabel("Move mouse")

        self.ui.statusBar.addPermanentWidget(self.statusBar_cpu)
        self.ui.statusBar.addPermanentWidget(self.statusBar_mem)
        self.ui.statusBar.addPermanentWidget(self.statusBar_mousePosition)
        self.ui.statusBar.addPermanentWidget(self.statusBar_currentPosition)
        self.ui.statusBar.addPermanentWidget(self.statusBar_status)
        self.ui.statusBar.addPermanentWidget(self.statusBar_processes)

        self._update_program_state_label()
        self.ui.statusBar.showMessage("Ready", 5000)

        self.currentImage = np.zeros((512, 512))
        self.currentImage_pos = np.asarray((0, 0, 0))
        self.currentImage_size = np.asarray((2, 2, 2))
        self.currentImage_pixels = np.asarray((2, 2, 2))

        self.autoscale_image = self.ui.checkBox_autoscale_img.isChecked()
        self.autoscale_fingerprint = self.ui.checkBox_autoscale_fingerprint.isChecked()

        self.fingerprint_visualization = self.ui.comboBox_fingerprint.currentIndex()

        self.setSelectedChannel(10)

        self.rect_roi = pg.RectROI(0, 512, 0, 512)
        self.rect_roi_modified_lock = False

        self.im_widget.getView().addItem(self.rect_roi)
        self.im_widget.getView()

        self.rect_roi.hide()



        self.rect_roi_panorama_limit = RectROIWithoutHandles(
            0,
            512,
            0,
            512,
            movable=False,
            rotatable=False,
            resizable=False,
            removable=False,
        )

        self.rect_roi_panorama_limit.setPen(pg.mkPen(color=(50, 50, 50), width=2))

        self.rect_roi_panorama = RectROIWithoutHandles(
            0,
            512,
            0,
            512,
            movable=False,
            rotatable=False,
            resizable=False,
            removable=False,
        )

        self.rect_roi_panorama_modified_lock = False
        self.im_panorama_widget.getView().addItem(self.rect_roi_panorama)
        self.im_panorama_widget.getView().addItem(self.rect_roi_panorama_limit)

        self.im_widget.scene.sigMouseClicked.connect(self.imageClicked)
        self.im_widget.scene.sigMouseMoved.connect(self.imageMoved)

        self.trace_widget.scene().sigMouseClicked.connect(self.traceClicked)
        self.trace_dfd_widget.scene().sigMouseClicked.connect(self.traceClicked)

        self.rect_roi.sigRegionChanged.connect(self.roiModified)
        # self.rect_roi_panorama.sigRegionChanged.connect(self.roi_panoramaModified)

        self.ui.checkBoxLockRatio.setChecked(1)
        self.checkBoxLockRatioChanged()

        self.current_plot_size_x_um = 10
        self.current_plot_size_y_um = 10
        self.current_plot_size_z_um = 0

        self.current_number_px_x = 0
        self.current_number_px_y = 10
        self.current_number_px_z = 0


        self.configurationGUI_dict_beforeStart = {}

        self.im_widget_plot_item.sigRangeChanged.connect(self.axesRangeChanged)
        self.preview_view_box.sigRangeChangedManually.connect(self.flare.preserve_preview_view)

        self.lockspatialSettingsChanged = False
        self.lock_range_changing = False
        self.configurationGUI_dict.update(self.getGUI_data())

        self.markers_list = []
        self.marker_plot = pg.ScatterPlotItem()

        self.marker_plot_circular_scan = pg.ScatterPlotItem()

        self.im_widget.addItem(self.marker_plot)
        self.im_widget.addItem(self.marker_plot_circular_scan)

        # self.fingerprint_ellipsoid = pg.QtGui.QGraphicsEllipseItem(0, 0, 10, 20)

        self.fingerprint_markers_centroid = pg.ScatterPlotItem()
        self.fingerprint_markers_mask = pg.ScatterPlotItem()
        self.fingerprint_saturation_mask = pg.ScatterPlotItem()

        self.fingerprint_widget.addItem(self.fingerprint_markers_centroid)
        self.fingerprint_widget.addItem(self.fingerprint_markers_mask)
        self.fingerprint_widget.addItem(self.fingerprint_saturation_mask)

        # self.tabifyDockWidget(self.ui.dockWidget_pos, self.ui.dockWidget_markers)
        self.tabifyDockWidget(self.ui.dockWidget_pos, self.ui.dockWidget_scan_preset)
        self.tabifyDockWidget(self.ui.dockWidget_pos, self.ui.dockWidget_filename)
        self.tabifyDockWidget(self.ui.dockWidget_pos, self.ui.dockWidget_pos_aux)        
        self.tabifyDockWidget(self.ui.dockWidget_pos, self.ui.dockWidget_listfile)

        self.tabifyDockWidget(
            self.ui.dockWidget_preview, self.ui.dockWidget_activatefifo
        )
        # self.tabifyDockWidget(self.ui.dockWidget_preview, self.ui.dockWidget_PMT_adv)
        self.tabifyDockWidget(self.ui.dockWidget_preview, self.ui.dockWidget_laser)
        self.tabifyDockWidget(self.ui.dockWidget_preview, self.ui.dockWidget_adv2)

        # self.tabifyDockWidget(self.ui.dockWidget_preview, self.ui.dockWidget_TTM)

        self.tabifyDockWidget(
            self.ui.dockWidget_statistics, self.ui.dockWidget_AnalogCfg
        )
        self.tabifyDockWidget(
            self.ui.dockWidget_statistics, self.ui.dockWidget_analogOut
        )
        self.tabifyDockWidget(self.ui.dockWidget_statistics, self.ui.dockWidget_debug)
        self.tabifyDockWidget(self.ui.dockWidget_statistics, self.ui.dockWidget_plugins)

        self.tabifyDockWidget(self.ui.dockWidget_trace, self.ui.dockWidget_traceConf)

        self.tabifyDockWidget(
            self.ui.dockWidget_panorama, self.ui.dockWidget_pluginImage
        )

        self.ui.dockWidget_statistics.raise_()
        self.ui.dockWidget_preview.raise_()
        self.ui.dockWidget_pos.raise_()
        self.ui.dockWidget_trace.raise_()
        self.ui.dockWidget_panorama.raise_()

        # Size the shared left column after its tab groups are assembled.
        # Qt can still expand it for larger fonts and user resizing.
        size_default_docks(self, self.ui)

        self.ui.tabWidget.tabBarDoubleClicked.connect(self.tabDoubleClick)

        self.ui.tabWidget.setAcceptDrops(True)

        # PySide6 do not work anymore this
        # self.ui.tabWidget.connect(Signal("dragEnterEvent()"), self.prova)
        # FIXED WITH A VERY BAD HACK - WHICH NEEDS TO BE FIXED!!
        def drag_enter_event(event):
            self.ui.tabWidget.__class__.dragEnterEvent(self.ui.tabWidget, event)
            self.prova()

        self.ui.tabWidget.dragEnterEvent = drag_enter_event

        self.ui.tableWidget.keyPressEvent = self.table_keyPressEvent
        self.ui.tableWidget_markers.keyPressEvent = self.table_markers_keyPressEvent

        self.table_manager = TableManager(
            self.ui.tableWidget, self.configuration_helper
        )
        self.table_lock = True

        self.ttm_remote_manager = None

        self.selectedAutoscaleImg()
        self.selectedAutoscaleFingerprint()

        self.openConsoleWidget()
        if "debug" in sys.argv:
            self.setWindowTitle(
                QCoreApplication.translate(
                    "BrightEyes MCS - UNSTABLE",
                    "BrightEyes MCS - UNSTABLE",
                    None,
                )
            )
        else:
            self.setWindowTitle(
                QCoreApplication.translate("BrightEyes MCS", "BrightEyes MCS", None)
            )

        self.ui.progressBar_batch.setStyleSheet("height: 8px;")
        self.ui.progressBar_frame.setStyleSheet("height: 8px;")
        self.ui.progressBar_repetition.setStyleSheet("height: 8px;")

        self.ui.label_ttm_IP.setText(socket.gethostbyname(socket.gethostname()))

        self.plugin_signals = PluginSignals()
        self.plugin_manager = PluginManager(self)
        self.plugin_configuration = {}
        self.plugin_autoload = ["script_launcher", "channel_delay_skew"]
        self.plugin_configuration_files = {
            "DAC_ino": "cfg/plugins_cfg/DAC_ino.cfg",
            "channel_delay_skew": "cfg/plugins_cfg/channel_delay_skew.cfg",
            "dfd": "cfg/plugins_cfg/dfd.cfg",
            "pispad23_timetagging": "cfg/plugins_cfg/pispad23_timetagging.cfg",
        }
        self._loading_configuration_file = ""

        self.cmd_update_plugin_list()

        self.last_saved_filename = None

        self.clock_base = 40 #MHz
        self.dfd_cycle_mhz = 40

        self.dfd_enable = False
        self.DFD_nbins = 81
        self.snake_walk_Activate_XY = False
        self.snake_walk_Activate_Z = False

        self.setupAnalogOutputGUI()

        self.setStyleSheet(self.styleSheet() +
                           """
        QToolTip { 
        background-color: black; 
        color: white; 
        border: black solid 1px
        }\n"""
                           )
        if self.guiReadyFlag == True:
            QTimer.singleShot(10, self.guiReadyEvent)
            logger.debug("call guiReadyEvent from __init__")

        self.init_ready = True
        self._refresh_status_register_browsers()

    def _make_status_timestamp(self):
        """
        Return an ISO 8601 timestamp for status transitions and HTTP payloads.
        """
        return self.lifecycle_controller.timestamp()

    def _update_program_state_label(self):
        """
        Reflect the current runtime state in the GUI status bar when available.
        """
        if hasattr(self, "statusBar_status") and self.statusBar_status is not None:
            self.statusBar_status.setText("State: %s" % self.program_state)

    def _set_program_state(self, state, reason=""):
        """
        Update the main runtime state and keep the GUI label in sync.
        """
        self.lifecycle_controller.transition(presentation_state(self).run, state, reason)
        self._update_program_state_label()

    def get_state_payload(self):
        """
        Return only the current program state.
        """
        return self.lifecycle_controller.state_payload(presentation_state(self).run)

    def get_full_status_payload(self):
        """
        Return the extended status payload consumed by the HTTP server.
        """
        return self.lifecycle_controller.full_status_payload(
            presentation_state(self).run, allowed_states=self.PROGRAM_STATES,
            http_server_running=self.http_server_thread is not None,
        )

    # @staticmethod
    @Slot()
    @trace_action
    def httpServerCheckBoxChanged(self):
        """
        Slot for the HTTP server checkbox changed event
        """
        if self.ui.checkBox_httpServer.isChecked():
            self.httpApiServer_start()
        else:
            self.httpApiServer_stop()
    def httpApiServer_start(self):
        with remote_controls(self) as workflow:
            return workflow.httpApiServer_start()

    def httpApiServer_stop(self):
        with remote_controls(self) as workflow:
            return workflow.httpApiServer_stop()

    def configuration_helper_init(self):
        with configuration_form(self) as workflow:
            return workflow.configuration_helper_init()

    def configuration_helper_analog_output_init(self):
        with configuration_form(self) as workflow:
            return workflow.configuration_helper_analog_output_init()

    @Slot(str)
    @trace_action
    def detectorModelChanged(self, detector_model):
        detector_model = detector_model or DETECTOR_SPAD_ARRAY
        selector = getattr(self.ui, "scan_selector", None)
        if selector is not None:
            selector.sync()
            route = selector.route
            self.ui.flare_sync_outputs.setVisible(route.scan_only_flare or route.flare_pi or route.flare_ni)
        flare_selected = detector_uses_flare(detector_model) or (
            selector is not None and selector.route.scan_only_flare
        )
        flare = getattr(self, "flare", None)
        if flare is not None:
            if flare_selected and not flare.selected and self.mcs_manager.is_connected:
                self.disconnectFPGA()
            flare.selection_changed(DETECTOR_FLARE_UI if flare_selected else detector_model)
        self.mcs_manager.set_detector_model(detector_model)
        if hasattr(self.ui, "comboBox_fifobackend"):
            self.ui.comboBox_fifobackend.setEnabled(
                detector_uses_nifpga_fifo(detector_model)
            )
        self._sync_pispad23_ttm_detector()
        if flare is not None and flare.selected is True:
            self.ui.checkBox_pispad23ttmActivate.setEnabled(False)

    @trace_action
    def _sync_pispad23_ttm_detector(self, _checked=None):
        """Share acquisition controls between Rust intensity and timestamp modes."""
        combo = self.ui.comboBox_detector_model
        ttm = self.ui.checkBox_pispad23ttmActivate
        busy = self.pispad23_timetagging.active or self.started_normal or self.started_preview
        microimage = detector_uses_pispad23(combo.currentText())
        intensity = detector_uses_pispad23_pipeline(combo.currentText())
        self.ui.checkBox_rawStreamAcquisition.setEnabled(not busy and not microimage)
        ttm.setEnabled(not busy and not intensity)
        for name in ("comboBox_pispad23ttm_format", "lineEdit_pispad23ttm_folder",
                     "toolButton_pispad23ttm_folder"):
            getattr(self.ui, name).setEnabled(not busy and not intensity)
        self.ui.comboBox_pispad23_verbosity.setEnabled(not busy)
        self.ui.label_pispad23_mode.setText("Intensity" if intensity else "Timestamp")
        for name in ("spinBox_pispad23_channels", "checkBox_pispad23_external_frame",
                     "doubleSpinBox_pispad23_intensity_dwell"):
            getattr(self.ui, name).setEnabled(not busy and intensity)
        for name in ("doubleSpinBox_pispad23ttm_margin", "doubleSpinBox_pispad23ttm_preview_margin",
                     "pushButton_pispad23ttm_force_calibration"):
            getattr(self.ui, name).setEnabled(not busy and not intensity)
        if microimage:
            self.ui.comboBox_spad_channels.setCurrentText("25")
        self.ui.comboBox_spad_channels.setEnabled(not microimage and not busy)
        for selector, default, allowed in (
            (self.ui.comboBox_plot_channel, "Sum", lambda text: text == "Sum" or (text.isdigit() and int(text) < 25)),
            (self.ui.comboBox_view_projection, "xy", lambda text: text in ("xy", "yx")),
        ):
            for index in range(selector.count()):
                selector.model().item(index).setEnabled(not microimage or allowed(selector.itemText(index)))
            if microimage and not allowed(selector.currentText()):
                selector.setCurrentText(default)
        self.ui.checkBox_accumulate_preview_photons.setEnabled(True)
        for index in range(combo.count()):
            if detector_uses_pispad23_pipeline(combo.itemText(index)):
                combo.model().item(index).setEnabled(not busy)

    def _current_detector_model(self):
        if getattr(self.ui, "comboBox_detector_model", None) is not None:
            return normalize_detector_model(self.ui.comboBox_detector_model.currentText())
        return DETECTOR_SPAD_ARRAY

    def _set_detector_model_combo(self, detector_model):
        detector_model = normalize_detector_model(detector_model)
        combo_text = (
            DETECTOR_PISPAD23_UI
            if detector_uses_pispad23_pipeline(detector_model)
            else DETECTOR_SPAD_UI
        )
        if detector_model == DETECTOR_DISABLED:
            combo_text = DETECTOR_DISABLED
        elif detector_uses_flare(detector_model):
            combo_text = DETECTOR_FLARE_UI
        elif detector_uses_pispad23_timestamp(detector_model):
            combo_text = detector_model
        self.ui.comboBox_detector_model.blockSignals(True)
        self.ui.comboBox_detector_model.setCurrentText(combo_text)
        self.ui.comboBox_detector_model.blockSignals(False)
        self.detectorModelChanged(self._current_detector_model())

    def setupAnalogOutputGUI(self):
        """
        Build the Analog Output GUI menu
        """
        self.ui.spinBox_AnalogOut.deleteLater()
        self.ui.comboBox_AnalogOut.deleteLater()
        self.ui.label_AnalogOut.deleteLater()
        self.ui.checkBox_AnalogOut.deleteLater()
        self.ui.spinBox_AnalogOut = {}
        self.ui.comboBox_AnalogOut = {}
        self.ui.label_AnalogOut = {}
        self.ui.checkBox_AnalogOut = {}
        for ch in range(0, 8):
            self.ui.checkBox_AnalogOut[ch] = QCheckBox(self.ui.dockWidgetContents_18)
            self.ui.gridLayout_AO.addWidget(
                self.ui.checkBox_AnalogOut[ch], 1 + ch, 3, 1, 1
            )

            if ch > 2:
                self.ui.checkBox_AnalogOut[ch].setChecked(True)

            self.ui.spinBox_AnalogOut[ch] = QDoubleSpinBox(
                self.ui.dockWidgetContents_18
            )
            self.ui.spinBox_AnalogOut[ch].setDecimals(4)
            self.ui.spinBox_AnalogOut[ch].setMinimum(-10.00)
            self.ui.spinBox_AnalogOut[ch].setMaximum(10.00)

            self.ui.gridLayout_AO.addWidget(
                self.ui.spinBox_AnalogOut[ch], 1 + ch, 2, 1, 1
            )

            self.ui.comboBox_AnalogOut[ch] = QComboBox(self.ui.dockWidgetContents_18)
            self.ui.comboBox_AnalogOut[ch].addItem("X")         # 0
            self.ui.comboBox_AnalogOut[ch].addItem("Y")         # 1
            self.ui.comboBox_AnalogOut[ch].addItem("Z")         # 2
            self.ui.comboBox_AnalogOut[ch].addItem("Constant")  # 3
            self.ui.comboBox_AnalogOut[ch].addItem("Laser 1")   # 4
            self.ui.comboBox_AnalogOut[ch].addItem("Laser 2")   # 5
            self.ui.comboBox_AnalogOut[ch].addItem("Laser 3")   # 6
            self.ui.comboBox_AnalogOut[ch].addItem("Laser 4")   # 7
            self.ui.comboBox_AnalogOut[ch].addItem("X2")        # 8
            self.ui.comboBox_AnalogOut[ch].addItem("Y2")        # 9
            self.ui.comboBox_AnalogOut[ch].addItem("Z2")        # 10


            if ch == 0:
                self.ui.comboBox_AnalogOut[ch].setCurrentIndex(0)
            elif ch == 1:
                self.ui.comboBox_AnalogOut[ch].setCurrentIndex(1)
            elif ch == 2:
                self.ui.comboBox_AnalogOut[ch].setCurrentIndex(2)
            else:
                self.ui.comboBox_AnalogOut[ch].setCurrentIndex(3)

            self.ui.gridLayout_AO.addWidget(
                self.ui.comboBox_AnalogOut[ch], 1 + ch, 1, 1, 1
            )

            self.ui.label_AnalogOut[ch] = QLabel(self.ui.dockWidgetContents_18)
            self.ui.label_AnalogOut[ch].setText("AO_%d" % ch)
            self.ui.gridLayout_AO.addWidget(
                self.ui.label_AnalogOut[ch], 1 + ch, 0, 1, 1
            )

            self.ui.comboBox_AnalogOut[ch].currentIndexChanged.connect(
                self.analogOutChanged
            )
            self.ui.spinBox_AnalogOut[ch].valueChanged.connect(self.analogOutChanged)

    @Slot()
    @trace_action
    def analogOutChanged(self):
        """
        Slot for the Analog Output changed event
        """
        logger.debug("analogOutChanged()")

        # Selecting X2/Y2/Z2 makes that output use the calibrated auxiliary
        # position as its DC value. Keep the displayed DC controls in sync
        # before sending the complete analog-output configuration.
        self._sync_auxiliary_position_outputs()

        mydict = {}
        for ch in range(0, 8):
            sel = self.ui.comboBox_AnalogOut[ch].currentIndex()
            if self.ui.comboBox_AnalogOut[ch].currentText() == "Constant":
                sel = 15

            mydict["analog_output_%d_source_selector" % ch] = sel
            mydict["analog_output_%d_dc_volts" % ch] = self.ui.spinBox_AnalogOut[ch].value()

        self.setRegistersDict(mydict)

    def _auxiliary_axis_voltages(self):
        """Calculate constrained auxiliary X2/Y2/Z2 output voltages."""
        axis_widgets = {
            "X2": (
                self.ui.spinBox_off_x2_um,
                self.ui.spinBox_calib_x_2,
                self.ui.spinBox_offExtra_x_V_2,
                self.ui.spinBox_min_x_V_2,
                self.ui.spinBox_max_x_V_2,
                self.ui.label_off_x_V_2,
            ),
            "Y2": (
                self.ui.spinBox_off_y2_um,
                self.ui.spinBox_calib_y_2,
                self.ui.spinBox_offExtra_y_V_2,
                self.ui.spinBox_min_y_V_2,
                self.ui.spinBox_max_y_V_2,
                self.ui.label_off_y_V_2,
            ),
            "Z2": (
                self.ui.spinBox_off_z2_um,
                self.ui.spinBox_calib_z_2,
                self.ui.spinBox_offExtra_z_V_2,
                self.ui.spinBox_min_z_V_2,
                self.ui.spinBox_max_z_V_2,
                self.ui.label_off_z_V_2,
            ),
        }

        voltages = {}
        for axis, widgets in axis_widgets.items():
            position, calibration, offset, minimum, maximum, label = widgets
            calibration_value = calibration.value()
            if calibration_value == 0:
                label.setText("invalid")
                logger.warning("Cannot update %s: calibration factor is zero", axis)
                continue

            voltage = position.value() / calibration_value + offset.value()
            lower, upper = sorted((minimum.value(), maximum.value()))
            voltage = min(max(voltage, lower), upper)
            label.setText(f"{voltage:.6f}")
            voltages[axis] = voltage

        return voltages

    def _sync_auxiliary_position_outputs(self):
        """Copy X2/Y2/Z2 voltages to every analog output selecting that axis."""
        voltages = self._auxiliary_axis_voltages()
        selectors = getattr(self.ui, "comboBox_AnalogOut", None)
        dc_controls = getattr(self.ui, "spinBox_AnalogOut", None)
        if not isinstance(selectors, dict) or not isinstance(dc_controls, dict):
            return {}

        register_values = {}
        for channel in range(8):
            axis = selectors[channel].currentText()
            if axis not in voltages:
                continue

            control = dc_controls[channel]
            signals_were_blocked = control.blockSignals(True)
            control.setValue(voltages[axis])
            control.blockSignals(signals_were_blocked)
            register_values[f"analog_output_{channel}_dc_volts"] = control.value()

        return register_values

    @Slot()
    @trace_action
    def auxiliaryPositionChanged(self):
        """Apply a changed auxiliary position to its selected analog outputs."""
        register_values = self._sync_auxiliary_position_outputs()
        if register_values:
            self.setRegistersDict(register_values)

    @Slot(float, float, bool)
    @trace_action
    def auxiliaryPreviewDrag(self, horizontal_delta, vertical_delta, finished):
        """Move auxiliary axes without panning the main preview image."""
        projection = self.ui.comboBox_view_projection.currentText()
        axes = self.AUXILIARY_PROJECTION_AXES.get(projection)
        if axes is None:
            logger.warning("Cannot apply auxiliary drag for projection %r", projection)
            return

        controls = {
            "x": self.ui.spinBox_off_x2_um,
            "y": self.ui.spinBox_off_y2_um,
            "z": self.ui.spinBox_off_z2_um,
        }

        for axis, delta in zip(axes, (horizontal_delta, vertical_delta)):
            control = controls[axis]
            signals_were_blocked = control.blockSignals(True)
            control.setValue(control.value() + delta)
            control.blockSignals(signals_were_blocked)

        register_values = self._sync_auxiliary_position_outputs()
        if not register_values:
            return

        if finished:
            self._auxiliary_drag_write_timer.stop()
            self.setRegistersDict(register_values)
        elif not self._auxiliary_drag_write_timer.isActive():
            self._auxiliary_drag_write_timer.start()

    @Slot()
    @trace_action
    def laserChanged(self):
        """
        Slot for the Laser changed event
        """
        logger.debug("laserChanged")
        self.setRegistersDict(
            {
                "laser_1_enable": self.ui.checkBox_laser0.isChecked(),
                "laser_2_enable": self.ui.checkBox_laser1.isChecked(),
                "laser_3_enable": self.ui.checkBox_laser2.isChecked(),
                "laser_4_enable": self.ui.checkBox_laser3.isChecked(),
            }
        )

    @Slot()
    def table_keyPressEvent(self, event):
        """
        Slot for the table key pressed
        """
        widget = self.ui.tableWidget
        logger.debug("%s %s %s %s", "Remove from", widget.selectedRanges()[0].leftColumn(), "to", widget.selectedRanges()[0].rightColumn())
        if event.key() == Qt.Key_Delete:
            a = widget.selectedRanges()[0].leftColumn()
            b = widget.selectedRanges()[0].rightColumn() + 1
            for column in range(a, b):
                widget.removeColumn(column)

    @Slot()
    @trace_action
    def traceReset(self):
        """
        Slot for the trace reset event
        It resets the time trace
        """
        logger.debug("traceReset")
        flare = getattr(self, "flare", None)
        if flare is not None and flare.selected is True:
            flare.reset_trace()
            return
        self.mcs_manager.trace_reset()

    @Slot()
    @trace_action
    def FCSReset(self):
        """
        Slot for the FCS reset event.
        """

        logger.debug("FCSReset")
        self.mcs_manager.FCS_reset()

    @Slot()
    def table_markers_keyPressEvent(self, event):
        """
        Slot for the table of the markers when a key pressed
        It handles the delete key
        """
        widget = self.ui.tableWidget_markers
        logger.debug("%s %s %s %s", "Remove from", widget.selectedRanges()[0].topRow(), "to", widget.selectedRanges()[0].bottomRow())
        if event.key() == Qt.Key_Delete:
            a = widget.selectedRanges()[0].topRow()
            b = widget.selectedRanges()[0].bottomRow() + 1
            logger.debug(len(self.markers_list))
            for n, row in enumerate(range(a, b)):
                logger.debug(row)
                self.markers_list.pop(row - n)
            self.markersViewTable()
            self.drawMarkers()

    @Slot()
    @trace_action
    def traceClicked(self, event):
        """
        Slot for the time trace clicked event
        """
        mouse_event = event
        mouse_point = mouse_event.pos()
        projection = self.ui.comboBox_view_projection.currentText()

        if mouse_event.double():
            self.traceReset()

    @Slot()
    @trace_action
    def cmd_path_ttm(self):
        """
        Slot for the TTM path command
        """
        logger.debug("cmd_path_ttm")

        dialog = QFileDialog(self)
        dialog.setWindowTitle("Select executable...")
        dialog.setViewMode(QFileDialog.Detail)
        dialog.setNameFilters([self.tr("Executable File (*.exe)")])
        dialog.setDefaultSuffix(".exe")

        if dialog.exec_():
            filepath = dialog.selectedFiles()[0]
            self.ui.lineEdit_ttm_executable_path.setText(filepath)

    @Slot()
    @trace_action
    def cmd_path_destinationfolder(self):
        """
        Slot for the data destination folder command
        """
        logger.debug("cmd_path_destinationfolder")

        dialog = QFileDialog(self)
        dialog.setFileMode(QFileDialog.Directory)
        if dialog.exec_():
            self.ui.lineEdit_destinationfolder.setText(dialog.selectedFiles()[0])

    @Slot()
    @trace_action
    def spadChannelsChanged(self):
        """
        Slot for the SPAD channel-count changed event.
        """
        ch = int(self.ui.comboBox_spad_channels.currentText())
        logger.debug("%s %s", "spadChannelsChanged to", self.ui.comboBox_spad_channels.currentText())
        self.spad_channels = ch
        self.spad_channels_x = int(np.sqrt(ch))
        self.spad_channels_y = self.spad_channels_x
        self.fingerprint_mask = np.ones((self.spad_channels_x, self.spad_channels_y), dtype=np.uint8)
        self.mcs_manager.set_spad_channels(int(self.ui.comboBox_spad_channels.currentText()))

    @Slot()
    @trace_action
    def cmd_filename(self):
        """
        Slot for selecting the filename
        """
        logger.debug("cmd_filename")

        dialog = QFileDialog(self)
        dialog.setWindowTitle("Save as...")
        dialog.setViewMode(QFileDialog.Detail)
        dialog.setNameFilters([self.tr("HDF5 File (*.h5)")])
        dialog.setDefaultSuffix(".h5")

        if dialog.exec_():
            filepath = dialog.selectedFiles()[0]
            self.ui.lineEdit_filename.setText(filepath.split("/")[-1])
            self.ui.lineEdit_destinationfolder.setText(
                "/".join(filepath.split("/")[:-1])
            )

    @Slot()
    @trace_action
    def cmd_convertTdcRaw(self):
        from .tdc_conversion import TdcConversionDialog
        from ...storage.tdc_metadata import ScanGeometry
        dwell = self.ui.spinBox_timeresolution.value() * self.ui.spinBox_time_bin_per_px.value() * 1e-6
        if self.ui.checkBox_circular.isChecked():
            dwell *= self.ui.spinBox_circular_points.value() * self.ui.spinBox_circular_repetition.value()
        dialog = TdcConversionDialog(self, initial_folder=self.ui.lineEdit_destinationfolder.text(),
            geometry=ScanGeometry(self.ui.spinBox_nx.value(), self.ui.spinBox_ny.value(),
                self.ui.spinBox_nframe.value(), self.ui.spinBox_nrepetition.value(), dwell,
                self.ui.checkBox_snake.isChecked(), self.ui.checkBox_snake_z.isChecked()))
        dialog.exec()

    @Slot()
    @trace_action
    def cmd_convertRawAcquisition(self):
        """
        Convert a metadata-only RAW acquisition into a standard BrightEyes H5 file.
        """
        suggested_input = self.ui.lineEdit_destinationfolder.text()
        if self.last_saved_filename:
            last_saved_path = Path(self.last_saved_filename)
            if last_saved_path.exists():
                suggested_input = str(last_saved_path)

        metadata_filename, _ = QFileDialog.getOpenFileName(
            self,
            "Select RAW acquisition metadata",
            suggested_input,
            "RAW metadata (*.h5 *.flare.json);;HDF5 File (*.h5);;Flare metadata (*.flare.json)",
        )
        if metadata_filename == "":
            return

        metadata_path = os.path.abspath(metadata_filename)
        metadata_stem = Path(metadata_path).stem
        if metadata_stem.endswith("_only_metadata"):
            default_output = str(Path(metadata_path).with_name(metadata_stem[: -len("_only_metadata")] + ".h5"))
        else:
            default_output = os.path.splitext(metadata_path)[0] + "_converted.h5"
        output_filename, _ = QFileDialog.getSaveFileName(
            self,
            "Save converted acquisition as",
            default_output,
            "HDF5 File (*.h5)",
        )
        if output_filename == "":
            return

        if metadata_path.endswith(".flare.json"):
            return self.flare.convert(metadata_path, output_filename)

        progress_dialog = QProgressDialog("Preparing RAW conversion...", None, 0, 100, self)
        progress_dialog.setWindowTitle("Converting RAW acquisition")
        progress_dialog.setMinimumDuration(0)
        progress_dialog.setAutoClose(True)
        progress_dialog.setAutoReset(True)
        progress_dialog.setValue(0)

        def progress_callback(value, message):
            progress_dialog.setLabelText(message)
            progress_dialog.setValue(value)
            QCoreApplication.processEvents()

        try:
            converted_path = convert_raw_acquisition(
                metadata_path,
                output_filename,
                progress_callback=progress_callback,
            )
        except Exception as ex:
            traceback.print_exc()
            progress_dialog.close()
            QMessageBox.critical(self, "RAW conversion failed", str(ex))
            return

        progress_dialog.setValue(100)
        self.last_saved_filename = str(converted_path)
        self._publish_filename_to_console(self.last_saved_filename)
        self.ui.pushButton_externalProgram.setEnabled(True)
        self.plugin_signals.signal.emit(
            "acquisitionDone %s" % self.last_saved_filename
        )
        self.ui.statusBar.showMessage(f"Converted RAW acquisition to {converted_path}", 10000)
        QMessageBox.information(
            self,
            "RAW conversion completed",
            f"Converted acquisition saved in:\n{converted_path}",
        )

    @Slot()
    @trace_action
    def cmd_moveToSelectedRowMarker(self):
        """
        Slot for moving to the selected row marker
        """
        logger.debug("cmd_moveToSelectedRowMarker")
        if len(self.markers_list) > 0:
            self.setGUI_data(
                self.markers_list[
                    self.ui.tableWidget_markers.selectedIndexes()[0].row()
                ]
            )

    def moveToSelectedColumnFCS(self, k):
        """
        Set the GUI configuration to the selected column in the Macro/FCS table
        """
        logger.debug("moveToSelectedColumnFCS")
        widget = self.ui.tableWidget

        invrow = {
            caption: (name, mtype, ref_obj, visible)
            for name, (
                caption,
                mtype,
                ref_obj,
                visible,
            ) in self.configuration_helper.items()
        }
        configuration = {}
        for n in range(widget.rowCount()):
            logger.debug("%s %s", n, k)
            a = widget.verticalHeaderItem(n).text()
            if a in invrow:
                name, mtype, ref_obj, visible = invrow[a]
                if mtype is int:
                    value = int(widget.item(n, k).text())
                elif mtype is float:
                    value = float(widget.item(n, k).text())
                elif mtype is str:
                    value = str(widget.item(n, k).text())
                elif mtype is bool:
                    value = widget.item(n, k).checkState() == Qt.Checked

                configuration[name] = value
            self.setGUI_data(configuration)

    @Slot()
    @trace_action
    def cmd_moveToSelectedColumnFCS(self, k=None):
        """
        Set the GUI configuration to the current column in the Macro/FCS table
        """
        logger.debug("cmd_moveToSelectedColumnFCS")
        widget = self.ui.tableWidget
        k = widget.currentColumn()
        if not k:
            return
        self.moveToSelectedColumnFCS(k)

    @Slot(name="copyPositionMarkers")
    def copyPositionMarkers_legacy(self):
        """
        Backward-compatible alias for the legacy Designer slot typo.
        """
        self.copyPositionsMarkers()

    @Slot()
    def prova(self, ev):
        """
        dummy button
        """
        logger.debug("%s %s", "prova", ev)

    @Slot()
    def getTabWinMinimization(self, widget, event):
        """
        Slot for the tab window minimization event
        """
        logger.debug("%s %s %s", widget, event, event.type())
        if event.type() is QEvent.Type.WindowStateChange:
            logger.debug("WindowStateChange")
            if widget.isMinimized():
                logger.debug("minimize")
                widget.setWindowFlags(Qt.Widget)
                self.addCentralTab(widget, widget.windowTitle())

    def addCentralTab(self, widget, caption):
        """Add a central tab immediately before the permanent About tab."""

        if isinstance(widget, QWidget):
            scroll_tool_contents(widget)
        about_widget = getattr(self, "about_widget", None)
        if about_widget is not None:
            about_index = self.ui.tabWidget.indexOf(about_widget)
            if about_index >= 0:
                return self.ui.tabWidget.insertTab(about_index, widget, caption)
        return self.ui.tabWidget.addTab(widget, caption)

    @Slot()
    @trace_action
    def tabDoubleClick(self, number):
        """
        Slot for the tab double click event: it moves the tab to a new window
        """
        logger.debug("%s %s", "tabDoubleClick", number)
        w = self.ui.tabWidget.widget(number)
        if w is getattr(self, "about_widget", None):
            return
        pos = w.mapToGlobal(w.pos())
        size = w.frameSize()
        title = self.ui.tabWidget.tabText(number)
        self.ui.tabWidget.removeTab(number)
        w.setWindowTitle(title)
        # w.setWindowFlags(PySide6.QtCore.Qt.Window & ~PySide6.QtCore.Qt.WindowCloseButtonHint)
        w.setWindowFlags(
            Qt.Window
            | Qt.CustomizeWindowHint
            | Qt.WindowTitleHint
            | Qt.WindowMinMaxButtonsHint
        )
        w.showNormal()
        w.move(pos)
        w.resize(size)
        w.show()
        # This is an horrible choice but it works. We should use the signal and connect()
        w.changeEvent = lambda event: self.getTabWinMinimization(w, event)

    def guiReadyEvent(self):
        """
        Slot for the GUI ready event, normally called when the GUI is ready to be used
        """
        logger.debug("guiReadyEvent()")
        self.im_widget.show()
        default_cfg = self.checkDefaultCfg()
        self.ui.lineEdit_configurationfile.setText(default_cfg)        
        logger.debug("%s %s", "loading cfg", default_cfg)
        self.LoadConfiguration(default_cfg)
        self.panoramaButton()
        self._refresh_status_register_browsers()
        # self.splash.close()
        QTimer.singleShot(100, self.splash.close)

        current_conf = self.getGUI_data()
        self.ui.comboBox_preset.clear()
        for i in range(0, 26):
            self.preset_dict[chr(ord("A") + i)] = current_conf
            self.ui.comboBox_preset.addItem(chr(ord("A") + i))

        logger.debug("Launch the QTimer.singleShot")
        QTimer.singleShot(100, self.raise_)
        QTimer.singleShot(250, self.showMaximized)
        QTimer.singleShot(300, lambda: size_default_docks(self, self.ui))

    @Slot()
    def showEvent(self, event):
        """
        Overridden showEvent method for generating the GUI ready event
        """
        logger.debug("%s %s", "showEvent", event.spontaneous())
        super(MainWindow, self).showEvent(event)

        if not event.spontaneous():  # case when is the first paint
            self.guiReadyFlag = True
            if self.init_ready == True:
                logger.debug("call guiReadyEvent from showEvent")
                QTimer.singleShot(10, self.guiReadyEvent)

    def ask_to_save_cfg_as_permanent(self, file_cfg_nicer):
        with configuration_form(self) as workflow:
            return workflow.ask_to_save_cfg_as_permanent(file_cfg_nicer)
    @Slot()
    @trace_action
    def bitfile_changed(self):
        '''
        Slot for update and check the FPGA bitfiles
        '''
        import nifpga

        bitfile=self.ui.lineEdit_fpgabitfile.text()
        bitfile2=self.ui.lineEdit_fpga2bitfile.text()
        self.apply_dfd_metadata_from_bitfile_name(bitfile)
        resolved_bitfile = resolve_legacy_path(bitfile)
        if resolved_bitfile.is_file():
            try:
                bitfile_reader = nifpga.Bitfile(str(resolved_bitfile))
                bitfile_signature = bitfile_reader.signature
            except (OSError, ValueError, AttributeError, TypeError, KeyError, ElementTree.ParseError):
                logger.debug('Could not read the primary bitfile signature', exc_info=True)
                bitfile_signature = ""
            self.ui.label_bitfile_signature.setText(bitfile_signature)
        resolved_bitfile2 = resolve_legacy_path(bitfile2) if bitfile2 else None
        if resolved_bitfile2 is not None and resolved_bitfile2.is_file():
            try:
                bitfile_reader = nifpga.Bitfile(str(resolved_bitfile2))
                bitfile_signature = bitfile_reader.signature
            except (OSError, ValueError, AttributeError, TypeError, KeyError, ElementTree.ParseError):
                logger.debug('Could not read the secondary bitfile signature', exc_info=True)
                bitfile_signature = ""
            self.ui.label_bitfile_signature_2.setText(bitfile_signature)

    def apply_dfd_metadata_from_bitfile_name(self, bitfile):
        """
        Update inferred DFD metadata from the primary FPGA bitfile name.
        """
        if getattr(getattr(self, "flare", None), "selected", False) is True:
            return
        dfd_cycle_mhz, inferred_dfd_nbins = (
            self.mcs_manager.parse_dfd_metadata_from_bitfile_name(
                bitfile,
                default_cycle_mhz=40,
            )
        )
        self.dfd_cycle_mhz = dfd_cycle_mhz
        self.mcs_manager.dfd_cycle_mhz = dfd_cycle_mhz
        self.ui.label_120.setText(f"Clock Base {dfd_cycle_mhz}M x")
        if inferred_dfd_nbins is not None:
            self.ui.spinBox_DFD_nbins.setValue(inferred_dfd_nbins)



    @Slot()
    @trace_action
    def bit_file_clicked(self):
        """
        Slot for the selecting the bitfile of the 1st FPGA
        """
        logger.debug("bit_file_clicked()")

        file_bit = QFileDialog.getOpenFileName(
            self,
            caption="FPGA Bit File",
            filter="FPGA Bit File (*.lvbitx)",
            dir=str(profile_directory("bitfiles")),
        )[0]
        current_folder = QDir.fromNativeSeparators(os.getcwd()) + "/"
        if file_bit != "":
            logger.debug(file_bit)
            logger.debug(current_folder)
            file_bit_nicer = file_bit.replace(current_folder, "")
            self.ui.lineEdit_fpgabitfile.setText(file_bit_nicer)

    @Slot()
    @trace_action
    def bit_file_clicked2(self):
        """
        Slot for the selecting the bitfile of the 2nd FPGA
        """
        logger.debug("bit_file_clicked2()")

        file_bit = QFileDialog.getOpenFileName(
            self,
            caption="FPGA Bit File",
            filter="FPGA Bit File (*.lvbitx)",
            dir=str(profile_directory("bitfiles")),
        )[0]
        current_folder = QDir.fromNativeSeparators(os.getcwd()) + "/"
        if file_bit != "":
            logger.debug(file_bit)
            logger.debug(current_folder)
            file_bit_nicer = file_bit.replace(current_folder, "")
            self.ui.lineEdit_fpga2bitfile.setText(file_bit_nicer)

    def checkDefaultCfg(self, default_name=None):
        with configuration_form(self) as workflow:
            return workflow.checkDefaultCfg(default_name)

    def setNewDefaultCfg(self, default_cfg, default_name=None):
        with configuration_form(self) as workflow:
            return workflow.setNewDefaultCfg(default_cfg, default_name)

    @Slot()
    @trace_action
    def editSystemProfile(self):
        """Edit ``current_system`` and load the newly selected default config."""

        dialog = SystemProfileDialog(self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        default_cfg = str(ensure_user_configuration())
        self.ui.lineEdit_configurationfile.setText(default_cfg)
        self.LoadConfiguration(default_cfg)
        self.cmd_update_plugin_list()
        self.ui.statusBar.showMessage(
            "System profile updated. Plug-in and script folders refreshed; "
            "already loaded plug-ins may require an application restart.",
            8000,
        )

    def getGUI_data(self):
        with configuration_form(self) as workflow:
            return workflow.getGUI_data()

    def _default_plugin_config_path(self, plugin_name):
        with configuration_form(self) as workflow:
            return workflow._default_plugin_config_path(plugin_name)

    def _get_plugins_configuration_section(self):
        with configuration_form(self) as workflow:
            return workflow._get_plugins_configuration_section()

    def _normalize_plugin_names(self, plugin_names):
        with configuration_form(self) as workflow:
            return workflow._normalize_plugin_names(plugin_names)

    def _resolve_plugin_config_path(self, config_file, base_cfg_file="", for_write=False):
        with configuration_form(self) as workflow:
            return workflow._resolve_plugin_config_path(config_file, base_cfg_file, for_write)

    def _load_plugin_config_file(self, plugin_name, config_file, base_cfg_file=""):
        with configuration_form(self) as workflow:
            return workflow._load_plugin_config_file(plugin_name, config_file, base_cfg_file)

    def _pispad23_timetagging_bindings(self):
        with configuration_form(self) as workflow:
            return workflow._pispad23_timetagging_bindings()

    def _apply_pispad23_timetagging_configuration(self, configuration):
        with configuration_form(self) as workflow:
            return workflow._apply_pispad23_timetagging_configuration(configuration)

    def _get_pispad23_timetagging_configuration(self):
        with configuration_form(self) as workflow:
            return workflow._get_pispad23_timetagging_configuration()

    def _save_plugin_configuration_files(self, plugin_names=None):
        with configuration_form(self) as workflow:
            return workflow._save_plugin_configuration_files(plugin_names)

    def _apply_plugins_configuration_section(self, plugins_section, base_cfg_file=""):
        with configuration_form(self) as workflow:
            return workflow._apply_plugins_configuration_section(plugins_section, base_cfg_file)

    def _load_startup_plugins(self):
        with configuration_form(self) as workflow:
            return workflow._load_startup_plugins()

    def SavePluginConfiguration(self, plugin_names=None):
        with configuration_form(self) as workflow:
            return workflow.SavePluginConfiguration(plugin_names)

    def setGUI_data(self, configuration=None):
        with configuration_form(self) as workflow:
            return workflow.setGUI_data(configuration)
        #
        # self.positionSettingsChanged()
        # self.axesRangeChanged()

    @Slot()
    @trace_action
    def delete_list_file(self):
        """
        delete the selected files in the list
        """
        logger.debug("delete_list_file()")
        sel = []
        while len(self.ui.listWidget.selectedItems()) > 0:
            for i in range(self.ui.listWidget.count()):
                if self.ui.listWidget.item(i).isSelected():
                    self.ui.listWidget.takeItem(i)
                    break

    @Slot()
    @trace_action
    def copy_list_file(self):
        '''
        Actually is "cut" the files ready to be "paste" in some folder
        '''
        logger.debug("copy_list_file()")
        list_urls = []
        for i in self.ui.listWidget.selectedItems():
            f = i.text()
            f = f.replace("TTM: ", "")
            list_urls.append(QUrl.fromLocalFile(f))
        print(list_urls)
        mime = QMimeData()
        mime.setUrls(list_urls)
        mime.setData("Preferred DropEffect", b"\x02\x00\x00\x00")
        QGuiApplication.clipboard().setMimeData(mime)

    @Slot()
    @trace_action
    def cmd_load_plugin(self):
        """
        Load the selected plugin
        """
        item = self.ui.listWidget_plugins.currentItem()
        if item is not None:
            plugin_to_be_loaded = item.text()
            logger.debug(plugin_to_be_loaded)
            self.plugin_manager.load(plugin_to_be_loaded)

    @Slot()
    @trace_action
    def cmd_close_plugin(self):
        """
        Close the selected plugin
        """
        pass

    @Slot()
    @trace_action
    def cmd_update_plugin_list(self):
        """
        Update the plugin list
        """
        self.ui.listWidget_plugins.clear()
        l = self.plugin_manager.available_plugins()
        logger.debug("%s %s", "cmd_update_plugin_list()", l)
        for i in l:
            self.ui.listWidget_plugins.addItem(i)

    @Slot()
    @trace_action
    def axesRangeChanged(self, ev=None):
        """
        Slot for the axes range changed event, when the range of the axes of the Image Preview is changed
        """
        flare = getattr(self, "flare", None)
        if flare is not None and flare.selected is True:
            if self.preview_view_box.navigation_event_active:
                flare.navigate_preview()
            return
        logger.debug("axesRangeChanged(...)")
        if self.preview_view_box.navigation_event_active:
            proj = self.ui.comboBox_view_projection.currentText()
            old_lock_parameters_changed_call = self.lock_parameters_changed_call
            if not self.lock_range_changing:
                self.im_widget_plot_item.getAxis("bottom")
                bottom_range = self.im_widget_plot_item.getAxis("bottom").range
                left_range = self.im_widget_plot_item.getAxis("left").range

                bottom_offset = 0.5 * (bottom_range[0] + bottom_range[1])
                left_offset = 0.5 * (left_range[0] + left_range[1])

                bottom_gap = abs(bottom_range[1] - bottom_range[0])
                left_gap = abs(left_range[1] - left_range[0])

                logger.debug("%s %s", "bottom_range:", bottom_range)
                logger.debug("%s %s", "left_range:", left_range)
                logger.debug("%s %s %s %s %s %s", "R ", bottom_gap, left_gap, "    ", min(bottom_gap, left_gap), min(bottom_gap, left_gap))

                self.lock_parameters_changed_call = True
                logger.debug("axesRangeChanged self.lock_parameters_changed_call SET True")
                self.lock_range_changing = True

                self.currentImage_pixels = np.asarray(
                    (
                        self.ui.spinBox_nx.value(),
                        self.ui.spinBox_ny.value(),
                        self.ui.spinBox_nframe.value(),
                    )
                )

                if proj == "xy":
                    self.ui.spinBox_range_x.setValue(min(bottom_gap, left_gap))
                    self.ui.spinBox_range_y.setValue(min(bottom_gap, left_gap))

                    self.ui.spinBox_off_x_um.setValue(
                        bottom_offset
                    )  # + max(xr - yr, 0) / 2)
                    self.ui.spinBox_off_y_um.setValue(
                        left_offset
                    )  # + max(yr - xr, 0) / 2)

                    self.currentImage_pos = np.asarray(
                        (
                            bottom_offset,
                            left_offset,
                            self.ui.spinBox_off_z_um.value(),
                        )
                    )

                    self.currentImage_size = np.asarray(
                        (
                            min(bottom_gap, left_gap),
                            min(bottom_gap, left_gap),
                            self.ui.spinBox_range_z.value(),
                        )
                    )

                elif proj == "zy":
                    self.ui.spinBox_range_z.setValue(min(bottom_gap, left_gap))
                    self.ui.spinBox_range_y.setValue(min(bottom_gap, left_gap))

                    self.ui.spinBox_off_z_um.setValue(
                        bottom_offset
                    )  # + max(xr - yr, 0) / 2)
                    self.ui.spinBox_off_y_um.setValue(
                        left_offset
                    )  # + max(yr - xr, 0) / 2)

                    self.currentImage_pos = np.asarray(
                        (
                            self.ui.spinBox_off_x_um.value(),
                            left_offset,
                            bottom_offset,
                        )
                    )

                    self.currentImage_size = np.asarray(
                        (
                            self.ui.spinBox_range_x.value(),
                            min(bottom_gap, left_gap),
                            min(bottom_gap, left_gap),
                        )
                    )

                elif proj == "xz":
                    self.ui.spinBox_range_x.setValue(min(bottom_gap, left_gap))
                    self.ui.spinBox_range_z.setValue(min(bottom_gap, left_gap))

                    self.ui.spinBox_off_x_um.setValue(
                        bottom_offset
                    )  # + max(xr - yr, 0) / 2)
                    self.ui.spinBox_off_z_um.setValue(
                        left_offset
                    )  # + max(yr - xr, 0) / 2)

                    self.currentImage_pos = np.asarray(
                        (bottom_offset, self.ui.spinBox_off_y_um.value(), left_offset)
                    )

                    self.currentImage_size = np.asarray(
                        (
                            min(bottom_gap, left_gap),
                            self.ui.spinBox_range_y.value(),
                            min(bottom_gap, left_gap),
                        )
                    )
                elif proj == "yx":
                    self.ui.spinBox_range_y.setValue(min(bottom_gap, left_gap))
                    self.ui.spinBox_range_x.setValue(min(bottom_gap, left_gap))

                    self.ui.spinBox_off_y_um.setValue(
                        bottom_offset
                    )  # + max(xr - yr, 0) / 2)
                    self.ui.spinBox_off_x_um.setValue(
                        left_offset
                    )  # + max(yr - xr, 0) / 2)

                    self.currentImage_pos = np.asarray(
                        (
                            left_offset,
                            bottom_offset,
                            self.ui.spinBox_off_z_um.value(),
                        )
                    )

                    self.currentImage_size = np.asarray(
                        (
                            min(bottom_gap, left_gap),
                            min(bottom_gap, left_gap),
                            self.ui.spinBox_range_z.value(),
                        )
                    )

                elif proj == "yz":
                    self.ui.spinBox_range_y.setValue(min(bottom_gap, left_gap))
                    self.ui.spinBox_range_z.setValue(min(bottom_gap, left_gap))

                    self.ui.spinBox_off_y_um.setValue(
                        bottom_offset
                    )  # + max(xr - yr, 0) / 2)
                    self.ui.spinBox_off_z_um.setValue(
                        left_offset
                    )  # + max(yr - xr, 0) / 2)

                    self.currentImage_pos = np.asarray(
                        (self.ui.spinBox_off_x_um.value(), bottom_offset, left_offset)
                    )

                    self.currentImage_size = np.asarray(
                        (
                            self.ui.spinBox_range_x.value(),
                            min(bottom_gap, left_gap),
                            min(bottom_gap, left_gap),
                        )
                    )

                elif proj == "zx":
                    self.ui.spinBox_range_z.setValue(min(bottom_gap, left_gap))
                    self.ui.spinBox_range_x.setValue(min(bottom_gap, left_gap))

                    self.ui.spinBox_off_z_um.setValue(
                        bottom_offset
                    )  # + max(xr - yr, 0) / 2)
                    self.ui.spinBox_off_x_um.setValue(
                        left_offset
                    )  # + max(yr - xr, 0) / 2)

                    self.currentImage_pos = np.asarray(
                        (left_offset, self.ui.spinBox_off_y_um.value(), bottom_offset)
                    )

                    self.currentImage_size = np.asarray(
                        (
                            min(bottom_gap, left_gap),
                            self.ui.spinBox_range_y.value(),
                            min(bottom_gap, left_gap),
                        )
                    )

                self.lock_parameters_changed_call = old_lock_parameters_changed_call
                logger.debug("axesRangeChanged self.lock_parameters_changed_call UNSET False")

                self.updateLabelPixelSize()

                self.lock_range_changing = False

                if self.started_preview:
                    self.plotPreviewImage()
                if self.started_preview or self.started_normal:
                    self.positionSettingsChanged()

    @Slot()
    def shutdown(self):
        """Best-effort shutdown that always closes the NI FPGA sessions."""
        if self._shutdown_complete or self._shutdown_started:
            return
        flare = getattr(self, "flare", None)
        if flare is not None:
            flare.close()
        self._shutdown_started = True
        trigger = getattr(self, "software_trigger", None)
        if trigger is not None and trigger.active:
            trigger.before_stop()
        self._waiting_for_pispad23 = False
        if getattr(self, "pispad23_timetagging", None) is not None:
            self.pispad23_timetagging.close()

        logger.debug("=======================")
        logger.debug("   CLOSE EVERYTHING")
        logger.debug("=======================")

        if self.mcs_manager.is_connected:
            logger.debug("Quick-resetting FPGA before shutdown")
            try:
                self.mcs_manager.quick_reset_fpga(
                    timeout=self.FPGA_IDLE_TIMEOUT_SECONDS
                )
            except Exception:
                logger.exception(
                    "FPGA quick reset failed during shutdown; "
                    "continuing with forced session shutdown"
                )

        try:
            self.mcs_manager.stopPreview()
        except Exception:
            logger.exception("Could not stop acquisition/preview workers")

        try:
            self.timerPreviewImg.stop()
        except Exception:
            logger.exception("Could not stop the preview timer")

        try:
            if self.console_widget is not None:
                self.console_widget.shutdown_kernel()
        except Exception:
            logger.exception("Could not stop the embedded console kernel")

        try:
            self.timerIdleEta.stop()
        except (AttributeError, RuntimeError):
            logger.debug("Idle ETA timer was not active during shutdown")

        try:
            self.timerFPGAWatchdog.stop()
        except (AttributeError, RuntimeError):
            logger.debug("FPGA watchdog timer was not active during shutdown")

        try:
            self.mcs_manager.stopAcquisition()
        except Exception:
            logger.exception("Could not stop acquisition processes")

        plugin_manager = getattr(self, "plugin_manager", None)
        if plugin_manager is not None:
            plugin_manager.finish_run()

        if trigger is not None and trigger.active:
            try:
                trigger.finish()
            except Exception:
                logger.exception("Could not finalize software-trigger metadata during shutdown")

        try:
            if self.ttm_remote_manager is not None:
                self.ttm_remote_manager.close()
                self.ttm_remote_manager = None
        except Exception:
            logger.exception("Could not close the TTM manager")

        try:
            self.mcs_manager.stopFPGA()
        except Exception:
            logger.exception("FPGA session shutdown reported errors")
        finally:
            disabled_view_boxes = disable_viewbox_item_change_callbacks()
            logger.debug(
                "Disabled teardown callbacks for %d PyQtGraph ViewBoxes",
                disabled_view_boxes,
            )
            self.mcs_manager.is_connected = False
            self._shutdown_complete = True
            self._shutdown_started = False

        logger.debug("Now every process should be closed.")

    @Slot()
    @trace_action
    def closeEvent(self, event):
        """Shut down hardware and workers before accepting the close event."""
        plugin_manager = getattr(self, "plugin_manager", None)
        if plugin_manager is not None and plugin_manager.cancel_run_preparation():
            event.ignore()
            self.ui.statusBar.showMessage("Cancelling plug-in setup; close again after cleanup.", 5000)
            return
        from ..controllers.flare import FlareShutdownError
        try:
            self.shutdown()
        except FlareShutdownError as error:
            event.ignore()
            self.ui.statusBar.showMessage(str(error), 15000)
            return
        event.accept()

        logger.debug("Now every process should be closed,Really! \n=============\n=== CIAO! ===\n=============")

    def bitfile_check(self, path):
        """
        Check if the bitfile exists
        """
        resolved_path = resolve_legacy_path(path)
        if not resolved_path.is_file():
            msgBox = QMessageBox()
            msgBox.setText("The firmware file %s does not exist!\n"
                           "Please check if the path in the menu Config/Board Configuration/FPGA Bitfiles is correct.\n"
                           "IMPORTANT: the firmwares are not included in BrightEyes-MCS tree\n"
                           "you need to download them a part. Please find in the documentation the link.\n" % path
                           )
            msgBox.exec_()
            raise (ValueError("Firmware file not found!"))
        return str(resolved_path)

    def connectFPGA(self):
        """
        Connect to the FPGA(s)
        """
        flare = getattr(self, "flare", None)
        if flare is not None and flare.selected is True:
            return flare.diagnostic("connect")
        selector = getattr(self.ui, "scan_selector", None)
        route = getattr(selector, "route", None)
        external_ni = isinstance(route, ScanRouting) and route.ni_pixel
        if external_ni and not selector.ni_isolated.isChecked():
            raise ValueError("Disconnect the NI detector motion outputs and confirm under Config / FPGA.")
        if external_ni and self.mcs_manager.is_connected and self.mcs_manager.bitfile2:
            raise ValueError("Disconnect the existing two-board NI session before connecting the detector.")
        logger.debug("ConnectFPGA")

        primary_bitfile = self.bitfile_check(self.ui.lineEdit_fpgabitfile.text())

        self.mcs_manager.set_bit_file(primary_bitfile)
        self.mcs_manager.set_ni_addr(self.ui.lineEdit_ni_addr.text())

        self.mcs_manager.set_bit_file_second_fpga("" if external_ni else self.ui.lineEdit_fpga2bitfile.text())
        self.mcs_manager.set_ni_addr_second_fpga("" if external_ni else self.ui.lineEdit_ni2addr.text())

        self.mcs_manager.set_timeout_fifos(
            self.ui.spinBox_fifo_timeout.value() * 1000
        )

        if self.mcs_manager.is_connected:
            logger.debug("Already connected")
        else:
            logger.debug("FPGA NOT CONNECTED NOW CONNECTING")
            mydict = {}
            mydict.update(self.mcs_manager.default_configuration)
            mydict.update(self.configurationFPGA_dict)
            # Opening the FPGA session must never start the scan FSM.  A stale
            # start value may remain in configurationFPGA_dict after a run.
            mydict["stop_command"] = False
            mydict["start_command"] = False

            invert_sdata = (self.ui.checkBox_spad_invert.isChecked(),)

            rust_fifo_active = self.ui.comboBox_fifobackend.currentText().startswith(
                "Rust"
            )
            logger.debug("%s %s", "rust_fifo_active", rust_fifo_active)
            self.mcs_manager.set_use_rust_fifo(rust_fifo_active)
            self.mcs_manager.set_detector_model(self._current_detector_model())

            msg_out = self.ui.lineEdit_spad_data.text()
            if msg_out.isdigit():
                msg_out = int(msg_out)
            else:
                msg_out = 0

            msg_len = self.ui.lineEdit_spad_length.text()
            if msg_len.isdigit():
                msg_len = int(msg_len)
            else:
                msg_len = 0

            mydict.update(
                {
                    "spad_sdata_invert_enable": self.ui.checkBox_spad_invert.isChecked(),
                    "spad_configuration_message": msg_out,
                    "spad_configuration_message_length": msg_len,
                }
            )

            if self.spad_channels == 49:
                mydict.update(
                    {
                        "detector_49_channel_mode_enable": True
                    }
                )
            else:
                mydict.update(
                    {
                        "detector_49_channel_mode_enable": False
                    }
                )

            # self.mcs_manager.set(self.ui.spinBox_requested_fifo_depth.value())
            self.mcs_manager.set_preview_buffer_capacity_samples(
                self.ui.spinBox_preview_buffer_samples.value()
            )
            self.ui.label_preview_buffer_capacity_samples.setText(
                "%d"
                % (
                        self.ui.spinBox_preview_buffer_samples.value()
                        * self.ui.spinBox_time_bin_per_px.value()
                )
            )

            fifo = []
            if self.ui.checkBox_fifo_analog.isChecked():
                fifo.append("stream_out_aux")
            if self.ui.checkBox_fifo_digital.isChecked():
                fifo.append("stream_out_main")

            self.mcs_manager.set_fifo_prebuffer_length(
                self.ui.spinBox_fifo_prebuffer_length.value()
            )
            self.mcs_manager.set_requested_fifo_depth(
                self.ui.spinBox_requested_fifo_depth.value()
            )

            try:
                self.mcs_manager.connect(mydict, list_fifos=fifo)
            except Exception as e:
                raise RuntimeError(str(e) or "FPGA initialization failed.") from e

            # self.mcs_manager.start()

        self._update_fpga_connection_button()

    def setRegistersDict(self, myconf):
        """
        Set the registers dictionary which is mapped to the FPGA
        """
        myconf = normalize_register_names(myconf)
        flare = getattr(self, "flare", None)
        if flare is not None and flare.selected is True:
            # NI widget callbacks do not write into Flare's different register ABI.
            return
        trigger = getattr(self, "software_trigger", None)
        if trigger is not None and trigger.active and not trigger.stopping:
            # Only preview range/position may change between triggered frames.
            # Acquisition geometry, sample counts and timing remain frozen.
            geometry = trigger.update_preview_geometry(myconf)
            self.configurationFPGA_dict.update(geometry)
            return
        self.configurationFPGA_dict.update(myconf)
        # debug("setRegistersDict", self.configurationFPGA_dict)
        self.mcs_manager.setRegistersDict(myconf)
        # debug("Waiting setRegistersDict")

    @Slot()
    @trace_action
    def panoramaButton(self):
        """
        Slot for the panorama button event
        It copy the current image to the panorama image place
        """
        xr = self.ui.spinBox_default_range_x.value()
        yr = self.ui.spinBox_default_range_y.value()
        xoff = self.ui.spinBox_default_off_x_um.value()
        yoff = self.ui.spinBox_default_off_y_um.value()

        self.ui.spinBox_range_x.setValue(xr)
        self.ui.spinBox_range_y.setValue(yr)
        self.ui.spinBox_range_z.setValue(self.ui.spinBox_default_range_z.value())

        self.ui.spinBox_off_x_um.setValue(xoff)
        self.ui.spinBox_off_y_um.setValue(yoff)
        self.ui.spinBox_off_z_um.setValue(self.ui.spinBox_default_off_z_um.value())

        self.currentImage_pos = np.asarray(
            (
                xoff + max(xr - yr, 0) / 2,
                yoff + max(yr - xr, 0) / 2,
                self.ui.spinBox_off_z_um.value(),
            )
        )

        self.currentImage_size = np.asarray(
            (min(xr, yr), min(xr, yr), self.ui.spinBox_range_z.value())
        )

        self.currentImage_pixels = np.asarray(
            (
                self.ui.spinBox_nx.value(),
                self.ui.spinBox_ny.value(),
                self.ui.spinBox_nframe.value(),
            )
        )

        if self.started_preview or self.started_normal:
            self.plotPreviewImage()
        else:
            self.plotPreviewImage(self.currentImage)
        self.AutoRange_im_widget()

    @Slot()
    @trace_action
    def AutoRange_im_widget(self):
        """Fit the central image without padding, excluding ROI and marker overlays."""
        lock_range_changing = self.lock_range_changing
        roi_visible = self.rect_roi.isVisible()

        self.lock_range_changing = True
        self.rect_roi.hide()
        self.marker_plot.hide()
        self.marker_plot_circular_scan.hide()

        self.im_widget.getView().autoRange(padding=0)

        if roi_visible:
            self.rect_roi.show()

        self.marker_plot_circular_scan.show()
        self.marker_plot.show()
        self.lock_range_changing = lock_range_changing
        self.updateRoiPanaorama()

    def updateRoiPanaorama(self):
        """
        update the panorama ROI
        """
        logger.debug("updateRoiPanaorama")
        self.rect_roi_panorama_modified_lock = True

        pos = (
            self.currentImage_pos[0] - self.currentImage_size[0] / 2.0,
            self.currentImage_pos[1] - self.currentImage_size[1] / 2.0,
        )

        size = (self.currentImage_size[0], self.currentImage_size[1])

        self.rect_roi_panorama.setPos(pos)
        self.rect_roi_panorama.setSize(size)
        self.rect_roi_panorama_modified_lock = False

    @trace_action
    def roiModified(self, event):
        """
        roiModified event - DUMMY
        """
        logger.debug("SKIP roiModified")
        return
        # self.rect_roi_panorama.setPos(self.rect_roi.pos())
        # self.rect_roi_panorama.setSize(self.rect_roi.size())
        # debug(event.pos().x(), event.pos().y(), event.size().x(), event.size().y())
        # if not self.rect_roi_modified_lock:
        #     # print(event.pos().x(), event.pos().y(), event.size().x(), event.size().y())
        #
        #     self.lock_parameters_changed_call = True
        #     debug("roiModified self.lock_parameters_changed_call SET True")
        #
        #     self.ui.spinBox_off_x_um.setValue(self.rect_roi.pos().x())
        #     self.ui.spinBox_off_y_um.setValue(self.rect_roi.pos().y())
        #
        #     self.ui.spinBox_range_x.setValue(self.rect_roi.size().x())
        #     self.ui.spinBox_range_y.setValue(self.rect_roi.size().y())
        #     self.offset_um_Changed(force=True)
        #     self.lock_parameters_changed_call = False
        #     debug("roiModified self.lock_parameters_changed_call UNSET False")
        # else:
        #     debug("self.rect_roi_modified_lock")

    def setSelectedChannel(self, ch):
        """
        set the selected channel
        """
        self.selected_channel = ch
        logger.debug("%s %s", "setSelectedChannel", ch)
        i = self.ui.comboBox_plot_channel.findText("%d" % ch)
        logger.debug(i)
        if 0 <= i < self.spad_channels:
            self.ui.comboBox_plot_channel.setCurrentIndex(i)
        else:
            ii = self.ui.comboBox_plot_channel.findText("Sum")
            logger.debug(ii)
            self.ui.comboBox_plot_channel.setCurrentIndex(ii)

    @Slot()
    def about(self):
        """Select the permanent central About tab."""

        if getattr(self, "about_widget", None) is not None:
            self.ui.tabWidget.setCurrentWidget(self.about_widget)

    def _createAboutTab(self):
        """Create the credits and licenses page as the final central tab."""

        self.about_widget = QWidget(self.ui.tabWidget)
        self.about_widget.setObjectName("tab_about")
        layout = QVBoxLayout(self.about_widget)
        layout.setContentsMargins(8, 8, 8, 8)
        self.about_browser = QTextBrowser(self.about_widget)
        self.about_browser.setObjectName("about_browser")
        self.about_browser.setOpenExternalLinks(True)
        about_html = resource_path("ui/qt/about.html").read_text(encoding="utf-8")
        self.about_browser.setHtml(
            about_html.replace("{{BRIGHTEYES_MCS_VERSION}}", __version__)
        )
        layout.addWidget(self.about_browser)
        self.ui.tabWidget.addTab(self.about_widget, "About")

    def imageMoved(self, event):
        """
        image moved event
        """
        mouse_point = event
        pos = self.im_widget.view.vb.mapToView(mouse_point)
        self.statusBar_mousePosition.setText("x: %f   y: %f" % (pos.x(), pos.y()))

    @trace_action
    def imageClicked(self, event):
        """
        Handle a double-click as either move-to or add-marker.

        Ctrl selects move-to by default.  The preview inversion control swaps
        the two actions.
        """
        mouse_event = event
        if not mouse_event.double():
            return
        # Scene-wide clicks may have no currentItem (or an axis/overlay item).
        # Map from scene coordinates instead of depending on that item's pos().
        mouse_point = mouse_event.scenePos()
        projection = self.ui.comboBox_view_projection.currentText()

        if mouse_event.double():
            logger.debug("Double click")
            logger.debug(mouse_point)
            pos = self.im_widget.view.vb.mapSceneToView(mouse_point)

            if projection == "xy":
                a = (pos.x(), pos.y(), self.ui.spinBox_off_z_um.value())
            elif projection == "zy":
                a = (self.ui.spinBox_off_x_um.value(), pos.y(), pos.x())
            elif projection == "xz":
                a = (pos.x(), self.ui.spinBox_off_y_um.value(), pos.y())
            elif projection == "yx":
                a = (pos.y(), pos.x(), self.ui.spinBox_off_z_um.value())
            elif projection == "yz":
                a = (self.ui.spinBox_off_x_um.value(), pos.x(), pos.y())
            elif projection == "zx":
                a = (pos.y(), self.ui.spinBox_off_y_um.value(), pos.x())

            logger.debug("%s %s", "event.modifiers()", event.modifiers())

            if self.preview_view_box.navigation_allowed(event.modifiers()):
                logger.debug("imageClicked(): move to position")
                self.ui.spinBox_off_x_um.setValue(a[0])
                self.ui.spinBox_off_y_um.setValue(a[1])
                self.ui.spinBox_off_z_um.setValue(a[2])
                self.offset_um_Changed()
            else:
                conf = self.getGUI_data()

                conf["offset_x_um"] = a[0]
                conf["offset_y_um"] = a[1]
                conf["offset_z_um"] = a[2]

                self.markers_list.append(conf)
                self.drawMarkers()
                self.markersViewTable()

    @Slot(bool)
    @trace_action
    def previewControlModeChanged(self, inverted):
        """Apply and explain the selected Ctrl interaction mode."""
        inverted = bool(inverted)
        self.preview_view_box.set_control_inverted(inverted)
        if inverted:
            self.ui.label_106.setText(
                "Ctrl+Drag/Wheel: image only\n"
                "Drag/Wheel/Double-Click: microscope"
            )
            self.ui.label_107.setText(
                "Ctrl+Shift+Drag: Aux position; Ctrl+Double-Click: set a Marker"
            )
        else:
            self.ui.label_106.setText(
                "Drag/Wheel: image only\n"
                "Ctrl+Drag/Wheel/Double-Click: microscope"
            )
            self.ui.label_107.setText(
                "Ctrl+Shift+Drag: Aux position; Double-Click: set a Marker"
            )

    @Slot(bool)
    @trace_action
    def previewGridOverImageChanged(self, enabled):
        """Draw the main-preview grid either above or below the image."""
        z_value = 1.0 if enabled else -1.0
        view = self.im_widget.getView()
        view.getAxis("left").setZValue(z_value)
        view.getAxis("bottom").setZValue(z_value)


    def drawMarkers(self):
        """
        draw the markers on the image
        """
        projection = self.ui.comboBox_view_projection.currentText()

        i = "offset_x_um"
        j = "offset_y_um"
        if projection == "xy":
            i = "offset_x_um"
            j = "offset_y_um"
        elif projection == "zy":
            i = "offset_z_um"
            j = "offset_y_um"
        elif projection == "xz":
            i = "offset_x_um"
            j = "offset_z_um"
        elif projection == "yx":
            i = "offset_y_um"
            j = "offset_x_um"
        elif projection == "yz":
            i = "offset_y_um"
            j = "offset_z_um"
        elif projection == "zx":
            i = "offset_z_um"
            j = "offset_x_um"
        else:
            i = "offset_x_um"
            j = "offset_y_um"
            logger.debug("NO PROJECTION IN DRAWMARKES")

        self.marker_plot.clear()

        for n, k in enumerate(self.markers_list):
            self.marker_plot.addPoints(
                x=[
                    k[i],
                ],
                y=[
                    k[j],
                ],
                pen="w",
                brush="b",
                size=10,
                symbol="+",
            )

    @trace_action
    def fingerprintClicked(self, event):
        """
        fingerprint clicked event
        """
        mouse_point = event.pos()

        if event.double():
            logger.debug("Double click")

        self.fingerprint_widget.scene.itemsBoundingRect().contains(mouse_point)
        logger.debug("%s %s %s %s", "x=", mouse_point.x(), " y=", mouse_point.y())
        pos = self.fingerprint_widget.view.mapSceneToView(mouse_point)
        logger.debug(pos)
        logger.debug(event)
        selected_ch_x = int((pos.x()))
        selected_ch_y = int((pos.y()))
        logger.debug(event.modifiers())
        if event.modifiers() & Qt.ControlModifier:
            logger.debug("Qt.CTRL")
            if self.fingerprint_mask[selected_ch_y, selected_ch_x] == 1:
                self.fingerprint_mask[selected_ch_y, selected_ch_x] = 0
            else:
                self.fingerprint_mask[selected_ch_y, selected_ch_x] = 1
            self.update_fingerprint_mask()

        else:
            self.setSelectedChannel(selected_ch_x + 5 * selected_ch_y)
            logger.debug("%s %s %s %s %s %s %s", "You clicked on the channel ", self.selected_channel, "(x:", selected_ch_x, " y:", selected_ch_y, ")")
            # self.plotCurrentImage()

    def update_fingerprint_mask(self):
        """
        update the fingerprint mask
        """
        logger.debug("update_fingerprint_mask")
        self.fingerprint_markers_mask.clear()
        for xxx in range(self.spad_channels_x):
            for yyy in range(self.spad_channels_y):
                if self.fingerprint_mask[yyy, xxx] != 1:
                    self.fingerprint_markers_mask.addPoints(
                        x=[
                            xxx + 0.5,
                        ],
                        y=[
                            yyy + 0.5,
                        ],
                        pen="w",
                        brush="b",
                        size=5,
                        symbol="o",
                    )

        flare = getattr(self, "flare", None)
        if flare is not None and flare.selected is True:
            flare.update_display()
            return
        if self.mcs_manager.shared_arrays_ready:
            logger.debug("ready self.mcs_manager.shared_arrays_ready")
            self.mcs_manager.set_fingerprint_mask(
                np.ravel(self.fingerprint_mask)
            )
        else:
            logger.debug("not ready self.mcs_manager.shared_arrays_ready")

    @Slot()
    def radioButton_ttm_type_ttm_toggle(self):
        with remote_controls(self) as workflow:
            return workflow.radioButton_ttm_type_ttm_toggle()

    @Slot()
    def radioButton_ttm_type_uttm_toggle(self):
        with remote_controls(self) as workflow:
            return workflow.radioButton_ttm_type_uttm_toggle()



    @Slot()
    @trace_action
    def radio_ttm_local(self):
        with remote_controls(self) as workflow:
            return workflow.radio_ttm_local()

    @Slot()
    @trace_action
    def radio_ttm_remote(self):
        with remote_controls(self) as workflow:
            return workflow.radio_ttm_remote()

    @Slot()
    @trace_action
    def selectedAutoscaleImg(self):
        """
        Slot for the autoscale image checkbox
        """
        self.autoscale_image = self.ui.checkBox_autoscale_img.isChecked()
        logger.debug("%s %s", "selectedAutoscaleImg()", self.autoscale_image)

    @Slot()
    @trace_action
    def selectedAutoscaleFingerprint(self):
        """
        Slot for the autoscale fingerprint checkbox
        """
        self.autoscale_fingerprint = self.ui.checkBox_autoscale_fingerprint.isChecked()
        logger.debug("%s %s", "selectedAutoscaleFingerprint", self.autoscale_fingerprint)

    @Slot()
    @trace_action
    def microimageType(self, num):
        """
        Slot for the microimage type selection
        """
        logger.debug("%s %s", "microimageType ", num)
        self.fingerprint_visualization = num
        # if num == 0:    # cumulative
        # elif num == 1:  # 10000 bins
        # elif num == 2:  # fingerprint

    @Slot()
    @trace_action
    def addToBatch(self):
        self.table_manager.add_dict(self.getGUI_data())

    def finalizeImage(self):
        logger.debug("finalizeImage()")
        self.plotCurrentImage()
        data_finger_print = self.mcs_manager.getFingerprint()
        if data_finger_print is None:
            pass
        else:
            if self.autoscale_fingerprint:
                self.fingerprint_widget.setImage(
                    data_finger_print.T,
                    autoLevels=True,
                    autoRange=True,
                    autoHistogramRange=True,
                )
            else:
                self.fingerprint_widget.setImage(
                    data_finger_print.T,
                    autoLevels=False,
                    autoRange=False,
                    autoHistogramRange=False,
                )

    def _status_tree_source(self, tree):
        if tree is self.ui.treeView_2:
            return "Conf. FPGA dict.", self.configurationFPGA_dict
        if tree is self.ui.treeView_3:
            return "Conf. GUI dict.", self.configurationGUI_dict
        return "Read Conf. FPGA", self._latest_status_registers

    def _write_status_value(self, tree, path, value):
        accepted = self.register_editor.write(tree, path, value)
        QTimer.singleShot(0, self._refresh_status_register_browsers)
        return accepted

    def _refresh_status_register_browsers(self):
        self.configurationGUI_dict.update(self.getGUI_data())
        with self.register_editor.refresh_snapshot():
            for tree, browser in self._register_browsers.items():
                browser.update_data(self._status_tree_source(tree)[1])

    def statusRegisterContextMenu(self, tree, position):
        """Offer live edits, copying and numeric register monitoring."""
        index = tree.indexAt(position)
        if not index.isValid():
            return
        name_index = index.sibling(index.row(), 0)
        value_index = index.sibling(index.row(), 1)
        source_name, _ = self._status_tree_source(tree)
        path = name_index.data(PATH_ROLE)
        if not path:
            return  # Section headings do not refer to an individual register.
        register_name = path[0]
        wrapped_value = value_index.data(VALUE_ROLE)
        value = wrapped_value.value if wrapped_value is not None else None
        numeric_value = self._coerce_monitor_value(value) if len(path) == 1 else None

        menu = QMenu(self)
        edit_action = menu.addAction("Edit current value…")
        edit_action.setEnabled(bool(value_index.flags() & Qt.ItemFlag.ItemIsEditable))
        copy_name = menu.addAction("Copy parameter path")
        copy_value = menu.addAction("Copy value")
        menu.addSeparator()
        action = menu.addAction("Add to Monitor")
        monitor_id = (source_name, register_name)
        action.setEnabled(
            numeric_value is not None
            and monitor_id not in self._monitored_registers
        )
        selected_action = menu.exec(
            tree.viewport().mapToGlobal(position)
        )
        if selected_action is edit_action:
            tree.setCurrentIndex(value_index)
            self._register_browsers[tree].edit_current()
        elif selected_action is copy_name:
            QGuiApplication.clipboard().setText(" / ".join(map(str, path)))
        elif selected_action is copy_value:
            QGuiApplication.clipboard().setText(str(value))
        elif selected_action is action:
            self.addRegisterToMonitor(
                register_name,
                source_name=source_name,
                value=numeric_value,
            )

    @staticmethod
    def _coerce_monitor_value(value):
        if isinstance(value, (bool, np.bool_, str, bytes)):
            return None
        try:
            array = np.asarray(value)
            if array.ndim != 0:
                return None
            numeric_value = float(array.item())
        except (TypeError, ValueError, OverflowError):
            return None
        return numeric_value if np.isfinite(numeric_value) else None

    @classmethod
    def _is_monitorable_value(cls, value):
        return cls._coerce_monitor_value(value) is not None

    def addRegisterToMonitor(
        self,
        register_name,
        source_name="Read Conf. FPGA",
        value=None,
    ):
        """Add one FPGA register and its latest value to the time trace."""
        monitor_id = (source_name, register_name)
        if monitor_id in self._monitored_registers:
            return
        if value is None:
            _, source = self._status_tree_source(
                {
                    "Read Conf. FPGA": self.ui.treeView,
                    "Conf. FPGA dict.": self.ui.treeView_2,
                    "Conf. GUI dict.": self.ui.treeView_3,
                }[source_name]
            )
            value = self._coerce_monitor_value(source.get(register_name))
        if value is None:
            raise ValueError(
                f"Register {register_name!r} does not contain a numeric scalar."
            )

        # TEMP DEBUG: remove after monitor selection is verified.
        print(
            "[Monitor debug] adding",
            {
                "tree": source_name,
                "register": register_name,
                "value": value,
            },
        )

        color = pg.intColor(
            len(self._monitored_registers),
            hues=max(8, len(self._monitored_registers) + 1),
        )
        curve_name = f"{source_name} / {register_name}"
        curve = self.monitor_plot_widget.plot(
            pen=pg.mkPen(color, width=2),
            name=curve_name,
        )
        elapsed = time.monotonic() - self._monitor_started_at
        self._monitored_registers[monitor_id] = {
            "source_name": source_name,
            "register_name": register_name,
            "times": [elapsed],
            "values": [float(value)],
            "curve": curve,
        }
        curve.setData([elapsed], [float(value)])

    def _append_monitor_points(self, sources, timestamp=None):
        if not self._monitored_registers:
            return
        elapsed = (
            time.monotonic() - self._monitor_started_at
            if timestamp is None
            else float(timestamp)
        )
        for trace in self._monitored_registers.values():
            source = sources.get(trace["source_name"], {})
            value = self._coerce_monitor_value(
                source.get(trace["register_name"])
            )
            if value is None:
                continue
            trace["times"].append(elapsed)
            trace["values"].append(value)
            trace["curve"].setData(trace["times"], trace["values"])

    @Slot()
    @trace_action
    def resetMonitor(self):
        """Remove all selected registers and their accumulated samples."""
        self._monitored_registers.clear()
        self.monitor_plot_widget.clear()
        legend = self.monitor_plot_widget.plotItem.legend
        if legend is not None:
            legend.clear()
        self._monitor_started_at = time.monotonic()

    @staticmethod
    def _circular_points_for_projection(
        registers,
        projection,
        calibration,
        offset,
        point_count,
        scan_range=None,
        pixel_counts=None,
    ):
        """Add calibrated circular displacements to raster-pixel centers."""
        arrays = []
        for register_name in (
            "circular_scan_x_volts",
            "circular_scan_y_volts",
            "circular_scan_z_volts",
        ):
            try:
                array = np.asarray(
                    registers.get(register_name, []), dtype=float
                ).reshape(-1)
            except (TypeError, ValueError):
                return np.asarray([]), np.asarray([])
            arrays.append(array)

        count = min(
            max(0, int(point_count)),
            *(len(array) for array in arrays),
        )
        if count == 0:
            return np.asarray([]), np.asarray([])

        circular_displacements = [
            arrays[axis][:count] * float(calibration[axis])
            for axis in range(3)
        ]
        axes = {
            "xy": (0, 1),
            "yx": (1, 0),
            "zy": (2, 1),
            "yz": (1, 2),
            "zx": (2, 0),
            "xz": (0, 2),
        }.get(projection, (0, 1))

        if scan_range is None or pixel_counts is None:
            raster_centers = [
                np.asarray([float(offset[axis])]) for axis in range(3)
            ]
        else:
            raster_centers = []
            for axis in range(3):
                axis_count = max(1, int(pixel_counts[axis]))
                axis_range = float(scan_range[axis])
                pixel_size = axis_range / axis_count
                raster_centers.append(
                    float(offset[axis])
                    - axis_range / 2.0
                    + (np.arange(axis_count, dtype=float) + 0.5)
                    * pixel_size
                )

        projected_center_x, projected_center_y = np.meshgrid(
            raster_centers[axes[0]],
            raster_centers[axes[1]],
            indexing="xy",
        )
        center_x = projected_center_x.reshape(-1, 1)
        center_y = projected_center_y.reshape(-1, 1)
        projected_x = (
            center_x + circular_displacements[axes[0]].reshape(1, -1)
        ).reshape(-1)
        projected_y = (
            center_y + circular_displacements[axes[1]].reshape(1, -1)
        ).reshape(-1)
        return projected_x, projected_y

    def updateCircularPoints(self):
        """Read, calibrate, offset, and display the circular voltage arrays."""
        registers = dict(self._latest_status_registers)
        # Prefer the values most recently configured by this application. The
        # live readback may still contain the previous point count briefly.
        registers.update(self.configurationFPGA_dict)
        projection = self.ui.comboBox_view_projection.currentText()
        calibration = (
            self.ui.spinBox_calib_x.value(),
            self.ui.spinBox_calib_y.value(),
            self.ui.spinBox_calib_z.value(),
        )
        # Use exactly the same geometry as getCurrentPreviewImage(). This keeps
        # the calibrated trajectory aligned with the image even when the live
        # GUI controls have changed since that image was acquired.
        offset = tuple(float(value) for value in self.currentImage_pos)
        scan_range = tuple(float(value) for value in self.currentImage_size)
        pixel_counts = tuple(
            max(1, int(value)) for value in self.currentImage_pixels
        )
        point_count = self.ui.spinBox_circular_points.value()
        x_points, y_points = self._circular_points_for_projection(
            registers=registers,
            projection=projection,
            calibration=calibration,
            offset=offset,
            point_count=point_count,
            scan_range=scan_range,
            pixel_counts=pixel_counts,
        )

        self.circular_scan_points.setData(x=x_points, y=y_points)
        try:
            trajectory_point_count = min(
                int(point_count),
                *(
                    np.asarray(registers.get(register_name, [])).size
                    for register_name in (
                        "circular_scan_x_volts",
                        "circular_scan_y_volts",
                        "circular_scan_z_volts",
                    )
                ),
            )
        except (TypeError, ValueError):
            trajectory_point_count = 0
        if trajectory_point_count > 0:
            self.circular_scan_first_points.setData(
                x=x_points[::trajectory_point_count],
                y=y_points[::trajectory_point_count],
            )
        else:
            self.circular_scan_first_points.setData(x=[], y=[])
        self.circular_preview_plot_item.setLabel(
            "bottom", projection[0], units="um"
        )
        self.circular_preview_plot_item.setLabel(
            "left", projection[1], units="um"
        )
        if len(x_points):
            self.circular_preview_plot_item.autoRange()

    @trace_action
    def updateCircularPreview(self):
        """Mirror the central preview and overlay calibrated circular points."""
        self.updateCircularPoints()
        try:
            preview = self.getCurrentPreviewImage()
            if preview is None:
                return
            (
                preview_img,
                channel,
                auto_levels,
                _auto_range,
                position,
                scale,
            ) = preview

            if self.isLifetimeColorChannel(channel):
                tcycle_ns = 1e3 / (
                    max(float(self.dfd_cycle_mhz), 1e-12)
                    * max(int(self.mcs_manager.clk_multiplier), 1)
                )
                h_shift = 0.0
                if tcycle_ns > 0.0 and self.getLifetimeEstimator() == "circular":
                    h_shift = (
                        self.ui.doubleSpinBox_delta_tau_ns.value() % tcycle_ns
                    ) / tcycle_ns
                self.circular_preview_widget.setFlimImage(
                    preview_img,
                    valid=preview_img[:, :, 2],
                    h_display_max=tcycle_ns,
                    h_shift=h_shift,
                    render_mode=self.getLifetimeColorRenderMode(channel),
                    hue_display_range=self.getLifetimeHueDisplayRange(),
                    force_quality_full=self.getLifetimeForceQualityFull(),
                    **self.getLifetimeScalingOptions(),
                    autoLevels=auto_levels,
                    autoRange=True,
                    pos=position,
                    scale=scale,
                )
            else:
                level_mode = "rgba" if channel.startswith("RGB") else "mono"
                self.circular_preview_widget.setImage(
                    preview_img,
                    levelMode=level_mode,
                    autoLevels=auto_levels,
                    autoRange=True,
                    pos=position,
                    scale=scale,
                )
        except Exception:
            logger.exception("Could not update the Circular status preview")

    @trace_action
    def updateCircularViewAvailability(self, active):
        """Enable the circular-view refresh only while Circular is active."""
        self.ui.pushButton_updateCircularView.setEnabled(bool(active))

    @Slot()
    def updateTables(self):
        """
        Update the Status tables
        """
        flare = getattr(self, "flare", None)
        if flare is not None and flare.selected is True:
            return flare.diagnostic("read_all")
        if self.mcs_manager.is_connected == True:
            fff = self.mcs_manager.fpga_handle.register_read_all()
        else:
            fff = self.mcs_manager.get_registers_configuration()
        self._latest_status_registers = dict(fff)

        try:
            t = [
                str(fff[i])
                for i in (
                    "current_time_bin_index",
                    "current_x_index",
                    "current_y_index",
                    "current_z_index",
                    "current_repetition_index",
                    # "current_cycle",
                )
            ]
        except KeyError:
            logger.debug('Position registers are not available yet', exc_info=True)
            t = ["na"] * 5

        self.statusBar_currentPosition.setText(
            "B:%s X:%s Y:%s Z:%s R:%s" % (t[0], t[1], t[2], t[3], t[4])
        )



        self._refresh_status_register_browsers()

        self._append_monitor_points(
            {
                "Read Conf. FPGA": self._latest_status_registers,
                "Conf. FPGA dict.": self.configurationFPGA_dict,
                "Conf. GUI dict.": self.configurationGUI_dict,
            }
        )


    @Slot()
    @trace_action
    def test1(self):
        """
        dummy button clicked event for test
        """
        logger.debug("test1()")
        self.finalizeImage()

    @Slot()
    @trace_action
    def test2(self):
        """
        dummy button clicked event for test
        """
        logger.debug("test2()")
        self.webcam_capture = iio.get_reader("<video0>")

    @Slot()
    @trace_action
    def test3(self):
        """
        dummy button clicked event for test
        """
        frame = self.webcam_capture.get_next_data()
        logger.debug(frame.shape)
        self.webcam_widget.setImage(np.moveaxis(frame, [0, 1, 2], [1, 0, 2]))
        logger.debug("test3()")

    @Slot()
    @trace_action
    def test4(self):
        """
        dummy button clicked event for test
        """
        pass
        # self.openConsoleWidget()

    @Slot()
    @trace_action
    def test5(self):
        """
        dummy button clicked event for test
        """
        logger.debug("test5()")
        import ipykernel.kernelbase

        class a(ipykernel.kernelbase.Kernel):
            pass

        from ipykernel.kernelapp import IPKernelApp

        IPKernelApp.launch_instance(kernel_class=a)

        fff = a()

    @Slot()
    @trace_action
    def test6(self):
        """
        dummy button clicked event for test
        """
        self.updateTables()

    @Slot()
    @trace_action
    def test7(self):
        """
        dummy button clicked event for test
        """
        logger.debug("test7() as start but no run")

        if self.ui.checkBox_ttmActivate.isChecked():
            self.ttm_activate_change_state()

        # self.myfpgainst.acquisitionThread.reset_data()
        self.ui.pushButton_acquisitionStart.setEnabled(False)
        self.ui.pushButton_externalProgram.setEnabled(False)
        self.ui.pushButton_stop.setEnabled(True)

        if not self.mcs_manager.is_connected:
            logger.debug("not self.mcs_manager.is_connected")
            self.connectFPGA()
        else:
            logger.debug("FPGA Already connected!")

        self.updatePreviewConfiguration()

        self.currentImage = None
        self.activeFile = False

        self.started_normal = True
        self.started_preview = False

        self.rect_roi.hide()

        self.ui.progressBar_repetition.setValue(0)
        self.ui.progressBar_frame.setMaximum(0)
        self.ui.progressBar_fifo_digital.setMaximum(5)
        self.ui.progressBar_fifo_analog.setMaximum(5)
        self.ui.progressBar_saving.setMaximum(5)

        self.configurationGUI_dict_beforeStart = self.getGUI_data()
        # self.configurationGUI_dict_beforeStart = self.configurationGUI_dict.copy()

        self.initializeAcquisition(do_not_save=True, do_run=False)
        self.last_acquisition_started_at = self._make_status_timestamp()
        self._set_program_state(self.PROGRAM_STATE_ACQUISITION, "test_mode_started")

    @Slot()
    @trace_action
    def test8(self):
        """
        dummy button clicked event for test
        """
        pass
        # self.define_circular()

    @Slot(bool)
    @trace_action
    def lissajousModeChanged(self, enabled):
        """Enable Lissajous controls or restore the standard unit circle."""
        self.ui.checkBox_lissajous_opencurve.setEnabled(enabled)
        self.ui.spinBox_lissajous_omega_x.setEnabled(enabled)
        self.ui.spinBox_lissajous_omega_y.setEnabled(enabled)
        self.ui.spinBox_lissajous_phase_deg.setEnabled(enabled)
        self.ui.spinBox_lissajous_firstposition.setEnabled(enabled)
        if not enabled:
            for spinbox in (
                self.ui.spinBox_lissajous_omega_x,
                self.ui.spinBox_lissajous_omega_y,
            ):
                signals_were_blocked = spinbox.blockSignals(True)
                spinbox.setValue(1)
                spinbox.blockSignals(signals_were_blocked)
            signals_were_blocked = (
                self.ui.spinBox_lissajous_phase_deg.blockSignals(True)
            )
            self.ui.spinBox_lissajous_phase_deg.setValue(0)
            self.ui.spinBox_lissajous_phase_deg.blockSignals(
                signals_were_blocked
            )
            signals_were_blocked = (
                self.ui.spinBox_lissajous_firstposition.blockSignals(True)
            )
            self.ui.spinBox_lissajous_firstposition.setValue(0)
            self.ui.spinBox_lissajous_firstposition.blockSignals(
                signals_were_blocked
            )

        self.updateLissajousMiniPlot()
        if (
            hasattr(self, "mcs_manager")
            and self.ui.checkBox_circular.isChecked()
        ):
            self.circularMotionActivateChanged()

    @Slot(bool)
    @Slot(int)
    @trace_action
    def lissajousFrequencyChanged(self, _value):
        """Regenerate the active trajectory after an omega change."""
        if not self.ui.checkBox_lissajous.isChecked():
            self.lissajousModeChanged(False)
            return
        self.updateLissajousMiniPlot()
        if (
            hasattr(self, "mcs_manager")
            and self.ui.checkBox_circular.isChecked()
        ):
            self.circularMotionActivateChanged()

    @staticmethod
    def _lissajous_offsets(
        radius,
        point_count,
        omega_x=1,
        omega_y=1,
        phase_deg=0,
        first_position=0,
        open_curve=False,
    ):
        """Return a rotated trajectory with the selected point at index zero."""
        point_count = int(point_count)
        if point_count <= 0:
            return np.asarray([], dtype=float), np.asarray([], dtype=float)

        if open_curve:
            # The odd x frequency gives opposite x coordinates at the two
            # endpoints, while the integer y frequency returns y to zero.
            t = np.linspace(0.0, 1.0, point_count)
            x_unrotated = (
                -np.cos((2 * int(omega_x) + 1) * np.pi * t)
                * float(radius)
            )
            y_unrotated = (
                np.sin(int(omega_y) * np.pi * t) * float(radius)
            )
        else:
            t = np.linspace(0, 2 * np.pi, point_count + 1)[:-1]
            x_unrotated = np.cos(int(omega_x) * t) * float(radius)
            y_unrotated = np.sin(int(omega_y) * t) * float(radius)
        phase_rad = np.deg2rad(float(phase_deg))
        cos_phase = np.cos(phase_rad)
        sin_phase = np.sin(phase_rad)
        x_values = (
            x_unrotated * cos_phase - y_unrotated * sin_phase,
            x_unrotated * sin_phase + y_unrotated * cos_phase,
        )
        first_index = int(first_position) % point_count
        return (
            np.roll(x_values[0], -first_index),
            np.roll(x_values[1], -first_index),
        )

    def updateLissajousMiniPlot(self):
        """Draw a normalized dense preview of the selected trajectory."""
        if self.ui.checkBox_lissajous.isChecked():
            open_curve = self.ui.checkBox_lissajous_opencurve.isChecked()
            omega_x = self.ui.spinBox_lissajous_omega_x.value()
            omega_y = self.ui.spinBox_lissajous_omega_y.value()
            phase_deg = self.ui.spinBox_lissajous_phase_deg.value()
            first_position = (
                self.ui.spinBox_lissajous_firstposition.value()
            )
        else:
            open_curve = False
            omega_x = 1
            omega_y = 1
            phase_deg = 0
            first_position = 0
        selected_point_count = self.ui.spinBox_circular_points.value()
        maximum_first_position = max(0, selected_point_count - 1)
        signals_were_blocked = (
            self.ui.spinBox_lissajous_firstposition.blockSignals(True)
        )
        self.ui.spinBox_lissajous_firstposition.setMaximum(
            maximum_first_position
        )
        if first_position > maximum_first_position:
            first_position %= selected_point_count
            self.ui.spinBox_lissajous_firstposition.setValue(
                first_position
            )
        self.ui.spinBox_lissajous_firstposition.blockSignals(
            signals_were_blocked
        )
        x_values, y_values = self._lissajous_offsets(
            radius=1.0,
            point_count=512,
            omega_x=omega_x,
            omega_y=omega_y,
            phase_deg=phase_deg,
            open_curve=open_curve,
        )
        if open_curve:
            self.lissajous_mini_curve.setData(x_values, y_values)
        else:
            self.lissajous_mini_curve.setData(
                np.append(x_values, x_values[0]),
                np.append(y_values, y_values[0]),
            )
        sampled_x, sampled_y = self._lissajous_offsets(
            radius=1.0,
            point_count=selected_point_count,
            omega_x=omega_x,
            omega_y=omega_y,
            phase_deg=phase_deg,
            first_position=first_position,
            open_curve=open_curve,
        )
        self.lissajous_mini_points.setData(x=sampled_x, y=sampled_y)
        self.lissajous_mini_first_point.setData(
            x=sampled_x[:1],
            y=sampled_y[:1],
        )
        self.lissajous_mini_plot.autoRange(padding=0.08)

    def define_circular(self, circular_points):
        """
        Define the points for the circular or Lissajous scan.
        """
        radius = self.ui.spinBox_circular_radius_nm.value() / 1000.

        calib_xx = self.ui.spinBox_calib_x.value()
        calib_yy = self.ui.spinBox_calib_y.value()
        calib_zz = self.ui.spinBox_calib_z.value()

        if self.ui.checkBox_lissajous.isChecked():
            open_curve = self.ui.checkBox_lissajous_opencurve.isChecked()
            omega_x = self.ui.spinBox_lissajous_omega_x.value()
            omega_y = self.ui.spinBox_lissajous_omega_y.value()
            phase_deg = self.ui.spinBox_lissajous_phase_deg.value()
            first_position = (
                self.ui.spinBox_lissajous_firstposition.value()
            )
        else:
            open_curve = False
            omega_x = 1
            omega_y = 1
            phase_deg = 0
            first_position = 0
        self.X_array_um, self.Y_array_um = self._lissajous_offsets(
            radius,
            circular_points,
            omega_x,
            omega_y,
            phase_deg,
            first_position,
            open_curve=open_curve,
        )
        self.Z_array_um = np.zeros(circular_points)

        self.X_array = self.X_array_um / calib_xx
        self.Y_array = self.Y_array_um / calib_yy
        self.Z_array = self.Z_array_um / calib_zz

        self.marker_plot_circular_scan.clear()

        self.markers_list_circular = []
        #
        # for i in range(circular_points):
        #     conf = {}
        #     # conf["offset_x_um"] = (self.X_array[i] - (offExtra_x_V + offset_xx))/calib_xx
        #     # conf["offset_y_um"] = (self.Y_array[i] - (offExtra_y_V + offset_yy))/calib_yy
        #     # conf["offset_z_um"] = (self.Z_array[i] - (offExtra_z_V + offset_zz))/calib_zz
        #
        #     conf["offset_x_um"] = self.X_array[i] * calib_xx
        #     conf["offset_y_um"] = self.Y_array[i] * calib_yy
        #     conf["offset_z_um"] = self.Z_array[i] * calib_zz
        #
        #     self.markers_list_circular.append(conf)
        #
        # projection = self.ui.comboBox_view_projection.currentText()
        #
        # i = "offset_x_um"
        # j = "offset_y_um"
        # if projection == "xy":
        #     i = "offset_x_um"
        #     j = "offset_y_um"
        # elif projection == "zy":
        #     i = "offset_z_um"
        #     j = "offset_y_um"
        # elif projection == "xz":
        #     i = "offset_x_um"
        #     j = "offset_z_um"
        # elif projection == "yx":
        #     i = "offset_y_um"
        #     j = "offset_x_um"
        # elif projection == "yz":
        #     i = "offset_y_um"
        #     j = "offset_z_um"
        # elif projection == "zx":
        #     j = "offset_x_um"
        #     i = "offset_z_um"
        # else:
        #     i = "offset_x_um"
        #     j = "offset_y_um"
        #     debug("NO PROJECTION IN DRAWMARKES")
        #
        # for n, k in enumerate(self.markers_list_circular):
        #     self.marker_plot_circular_scan.addPoints(
        #         x=[
        #             k[i],
        #         ],
        #         y=[
        #             k[j],
        #         ],
        #         pen="w",
        #         brush="r",
        #         size=10,
        #         symbol="x",
        #     )

    @Slot()
    @trace_action
    def test9(self):
        """
        dummy button clicked event for test
        """
        self.load_circular()

    @Slot()
    @trace_action
    def circularMotionActivateChanged(self):
        """
        activate or disactivate the circular motion
        """
        self.updateLissajousMiniPlot()
        if self.ui.checkBox_circular.isChecked():
            circular_points = self.ui.spinBox_circular_points.value()
            self.define_circular(circular_points)
            # self.ui.spinBox_time_bin_per_px.setValue(32)
            # self.ui.spinBox_nx.setValue(circular_points)
            # self.ui.spinBox_ny.setValue(100)
            # self.ui.spinBox_time_bin_per_px.setValue(32)
            self.load_circular()
            self.temporalSettingsChanged()
        else:
            self.markers_list_circular = []
            self.marker_plot_circular_scan.clear()
            self.temporalSettingsChanged()

    def load_circular(self, ARRAY_SIZE=32):
        """
        load the circular scan position to the FPGA registers
        """
        flare = getattr(self, "flare", None)
        if flare is not None and flare.selected is True:
            # FLARE uploads calibrated native arrays atomically with configuration.
            # The NI path below expects floating volts and remains unchanged.
            return
        # CIRCULAR MODE
        # ScanXVoltages <==== self.X_array
        # ScanYVoltages <==== self.Y_array
        # ScanZVoltages <==== self.Z_array

        # self.ui.spinBox_time_bin_per_px.setValue(31)

        # debug("previewLoop CIRCULAR <======================================================")
        #
        # self.nrepetition_before_run_preview = self.ui.spinBox_nrepetition.value()
        #
        # # self.myfpgainst.acquisitionThread.reset_data()
        # if not self.mcs_manager.is_connected:
        #     debug("not self.mcs_manager.is_connected")
        #     self.connectFPGA()
        #
        # self.positionSettingsChanged_apply()
        # self.temporalSettingsChanged()
        # self.plotSettingsChanged()

        X_arr = self.X_array
        Y_arr = self.Y_array
        Z_arr = self.Z_array

        if X_arr.shape[0] < 32:
            X_arr = np.pad(X_arr, (0, 32 - X_arr.shape[0]), mode="edge")

        if Y_arr.shape[0] < 32:
            Y_arr = np.pad(Y_arr, (0, 32 - Y_arr.shape[0]), mode="edge")

        if Z_arr.shape[0] < 32:
            Z_arr = np.pad(Z_arr, (0, 32 - Z_arr.shape[0]), mode="edge")

        self.setRegistersDict(
            {
                "circular_scan_x_volts": X_arr,
                "circular_scan_y_volts": Y_arr,
                "circular_scan_z_volts": Z_arr,
            }
        )

        # debug("Start")
        # self.currentImage = None
        # self.activeFile = False
        #
        # self.ui.pushButton_previewStart.setEnabled(False)
        # self.ui.pushButton_acquisitionStart.setEnabled(False)
        # self.ui.pushButton_stop.setEnabled(True)
        #
        #
        # self.rect_roi.hide()
        #
        # self.ui.progressBar_repetition.setValue(0)
        # self.ui.progressBar_frame.setMaximum(0)
        #
        # self.startAcquisition(do_not_save=True)
    @Slot()
    @trace_action
    def addcurrentconfmacro(self):
        """
        Slot for the add current configuration to the table for macros
        """
        logger.debug("addcurrentconfmacro")
        conf = self.getGUI_data()
        self.table_manager.add_dict(conf)
    @Slot()
    @trace_action
    def addcurrentconfmacrofcs(self):
        """
        Slot for the add current configuration to the table for macros
        activating FCS preview and forcing to zero the range
        """
        logger.debug("addcurrentconfmacrofcs")
        conf = self.getGUI_data()
        conf["range_x"] = 0.
        conf["range_y"] = 0.
        conf["range_z"] = 0.
        conf["fcs"] = True
        print(conf)
        self.table_manager.add_dict(conf)
    @Slot()
    @trace_action
    def copyPositionsMarkers(self):
        """
        copy the markers to the table for macros
        """
        logger.debug("copyPositionMarkers")
        self.table_manager.add_list_of_dict(self.markers_list)

    @Slot()
    @trace_action
    def copyPositionsMarkersFCS(self):
        """
        copy the markers to the table for macros
        activating FCS preview and forcing to zero the range
        """
        logger.debug("copyPositionMarkersFCS")
        self.table_manager.add_list_of_dict(self.markers_list,  fcs=True)

    @Slot()
    @trace_action
    def startBatchFCS(self):
        """
        start the batch event
        """
        flare = getattr(self, "flare", None)
        if flare is not None and flare.selected is True:
            self.ui.statusBar.showMessage("Flare batch acquisition is not yet supported", 10000)
            return
        self.runBatchFCS = True
        self.batchFCS()

    @Slot()
    def batchFCS(self):
        """
        the actual loop for the batch event
        """
        logger.debug("startBatchFCS started")
        column = self.ui.tableWidget.columnCount()
        self.ui.label_batch.setText("Starting...")
        self.ui.progressBar_batch.setValue(0)
        self.ui.progressBar_batch.setMaximum(column)
        self.ui.progressBar_batch.setEnabled(True)
        self.ui.tableWidget.setEnabled(True)
        for i in range(column):
            self.ui.label_batch.setText("Running column %d..." % (i + 1))

            try:
                delay_software = float(
                    self.table_manager.get_value("Delay Software (s)", i)
                )
            except (TypeError, ValueError):
                logger.debug('Invalid table software delay; using zero seconds', exc_info=True)
                delay_software = 0.0

            active = self.ui.tableWidget.item(0, i).checkState() == Qt.Checked
            if not active:
                continue

            QCoreApplication.processEvents()

            self.moveToSelectedColumnFCS(i)
            self.start()
            self.ui.progressBar_batch.setValue(i)

            QCoreApplication.processEvents()
            time.sleep(0.1)

            while not self.ui.pushButton_acquisitionStart.isEnabled():
                QCoreApplication.processEvents()
                if not self.runBatchFCS:
                    break

            t = QElapsedTimer()
            t.start()
            while t.elapsed() < delay_software * 1000:
                QCoreApplication.processEvents()
                self.ui.label_batch.setText(
                    "Column %d done! Waiting %.3f s... "
                    % (i + 1, delay_software - t.elapsed() / 1000.0)
                )
                if not self.runBatchFCS:
                    break
            # except Exception as e:
            #     print("ERROR", e)
            #     self.ui.label_batch.setText("Error.")

        self.ui.progressBar_batch.setValue(column)
        self.ui.label_batch.setText("Done!")

        self.ui.progressBar_batch.setEnabled(False)
        self.ui.tableWidget.setEnabled(True)
        self.ui.checkBox_fcs_preview.setChecked(False)
        logger.debug("startedBatch FCS ended")

    @Slot()
    @trace_action
    def stopBatchFCS(self):
        """
        stop the batch event
        """
        self.runBatchFCS = False
        logger.debug("stopBatchFCS")

    @Slot()
    def timerConfigurationViewer_tick(self):
        """
        timer tick event for the configuration viewer
        it set the status bar with the CPU and RAM usage
        """
        self.timerConfigurationViewer_tick_mutex.lock()
        if self.ui.checkBox_updateStatus.isChecked():
            self.updateTables()

        P = "⏹"
        D = "⏹"
        F = "⏹"
        try:
            if self.mcs_manager.previewProcess_isAlive():
                P = "⏩"
        except (AttributeError, ValueError, OSError):
            logger.debug('Preview process status is unavailable', exc_info=True)

        try:
            if self.mcs_manager.dataProcess_isAlive():
                D = "⏩"
        except (AttributeError, ValueError, OSError):
            logger.debug('Data process status is unavailable', exc_info=True)

        try:
            if self.mcs_manager.fpga_handle.fpga_handle_process_isAlive():
                F = "⏩"
        except (AttributeError, ValueError, OSError):
            logger.debug('FPGA process status is unavailable', exc_info=True)
        self.updatePISPAD23GreetingStatus()
        self.statusBar_cpu.setText("CPU: %d%%" % psutil.cpu_percent())
        self.statusBar_mem.setText("RAM: %d%%" % psutil.virtual_memory().percent)

        self.statusBar_processes.setText(P + D + F)
        self.timerConfigurationViewer_tick_mutex.unlock()

    def updatePISPAD23GreetingStatus(self):
        if not hasattr(self.ui, "textEdit_pispad23_greeting_raw"):
            return
        try:
            raw_greeting = self.mcs_manager.startup_settings.get("pispad23_greeting_raw", "")
            decoded_greeting = self.mcs_manager.startup_settings.get(
                "pispad23_greeting_decoded",
                "",
            )
        except Exception:
            return
        if raw_greeting != self.ui.textEdit_pispad23_greeting_raw.toPlainText():
            self.ui.textEdit_pispad23_greeting_raw.setPlainText(raw_greeting)
        if decoded_greeting != self.ui.textEdit_pispad23_greeting_decoded.toPlainText():
            self.ui.textEdit_pispad23_greeting_decoded.setPlainText(decoded_greeting)

    @Slot()
    @trace_action
    def cmd_call_external(self):
        import subprocess

        line = self.ui.lineEdit_externalProgram.text()
        line = line.replace("%python", sys.executable)
        line = line.replace("%lastfilename", self.last_saved_filename)
        cmds = line.split(" ")
        logger.debug("%s %s", "cmd_call_external", cmds)
        logger.debug(sys.platform)
        if "win" in sys.platform:
            subprocess.Popen(
                cmds,
                creationflags=subprocess.DETACHED_PROCESS
                              | subprocess.CREATE_NEW_PROCESS_GROUP,
            )
        else:
            subprocess.Popen(cmds, start_new_session=True)

    @Slot()
    def markersViewTable(self):
        """
        update the markers table
        """
        self.ui.tableWidget_markers.setRowCount(len(self.markers_list))
        self.ui.tableWidget_markers.setColumnCount(4)

        for k, v in enumerate(self.markers_list):
            for n, i in enumerate(
                    ["offset_x_um", "offset_y_um", "offset_z_um"]
            ):  # assumed to be length 3
                self.ui.tableWidget_markers.setItem(k, n, QTableWidgetItem(str(v[i])))

    def set_expected_duration(self, seconds):
        """Keep seconds for ETA calculations and display hours:seconds:minutes."""
        self._expected_duration_seconds = max(0.0, float(seconds))
        self.ui.label_expected_dur_val.setText(
            format_total_duration(self._expected_duration_seconds)
        )

    @Slot()
    def update_idle_eta(self):
        """Show when the configured scan would finish if started now."""
        if self.started_normal or self.started_preview:
            return
        duration = getattr(self, "_expected_duration_seconds", None)
        if duration is None:
            return
        self.ui.label_ETA.setText(completion_eta(duration, now=datetime.now()))

    def update_acquisition_eta(self, fifo_elements, expected_fifo_elements):
        """Show local completion time from the configured duration and FIFO progress."""
        trigger = getattr(self, "software_trigger", None)
        if trigger is not None and trigger.active:
            self.ui.label_ETA.setText("Waiting for trigger" if trigger.session.state == "armed" else "--")
            return
        if not self.started_normal or not expected_fifo_elements:
            self.ui.label_ETA.setText("--")
            return

        self.ui.label_ETA.setText(
            acquisition_eta(
                getattr(self, "_expected_duration_seconds", 0.0),
                fifo_elements,
                expected_fifo_elements,
                now=datetime.now(),
            )
        )

    @Slot()
    def timerPreviewImg_tick(self):
        with preview_presenter(self) as workflow:
            return workflow.timerPreviewImg_tick()

    def draw_fingerprint(self, data_finger_print, saturation_data):
        """

        """
        # TEST data_finger_printdata_finger_printdata_finger_printdata_finger_printdata_finger_printdata_finger_printdata_finger_printdata_finger_printdata_finger_print

        # data_finger_print = log(copy(data_finger_print)+1)
        # #print(data_finger_print.shape)

        # data_finger_print = data_finger_print * self.fingerprint_mask

        if np.sum(data_finger_print) > 0:
            if self.autoscale_fingerprint:
                self.fingerprint_widget.setImage(
                    data_finger_print.T,
                    autoLevels=False,
                    autoRange=False,
                    autoHistogramRange=False,
                )

                self.fingerprint_widget.setLevels(np.min(data_finger_print[self.fingerprint_mask == 1]),
                                                  np.max(data_finger_print[self.fingerprint_mask == 1]))
            else:
                self.fingerprint_widget.setImage(
                    data_finger_print.T,
                    autoLevels=False,
                    autoRange=False,
                    autoHistogramRange=False,
                )
        else:
            self.fingerprint_widget.setImage(
                data_finger_print.T,
                autoLevels=False,
                autoRange=False,
                autoHistogramRange=False,
            )

        self.fingerprint_saturation_mask.clear()

        coeff = 25. / self.spad_channels

        for xxx in range(self.spad_channels_x):
            for yyy in range(self.spad_channels_y):
                if saturation_data[yyy, xxx] > 0:
                    if getattr(getattr(self, "flare", None), "selected", False):
                        # Flare supplies the fraction of physical counter cells
                        # at the negotiated maximum, including DFD phase bins.
                        ratio = saturation_data[yyy, xxx]
                    else:
                        v = self.mcs_manager.getFingerprintCumulative() * 1.
                        ratio = saturation_data[yyy, xxx] / v[yyy, xxx]
                    size = 1 + min(ratio * 8 * 100, 8)

                    self.fingerprint_saturation_mask.addPoints(
                        x=[
                            xxx + 0.5,
                        ],
                        y=[
                            yyy + 0.5,
                        ],
                        pen="b",
                        brush="b",
                        size=size * coeff,
                        symbol="s",
                    )

    def openConsoleWidget(self):
        """
        open the console widget
        """
        logger.debug("Start QTConsole")
        namespace = {
            "np": np,
            "h5py": h5py,
            "pg": pg,
            "main_window": self,
            "mcs_manager": self.mcs_manager,
            "filename": None
            # 'list_plugins': plugin_list,
            # 'load_plugin': lambda x: plugin_loader(x, self)
        }

        banner = """
Welcome to BrightEyes-MCS console.
            
It is an instance of Jupyter Qt Console "InProcess".
In the current namespace to the following objects:            

'np' for numpy
'h5py' for h5py
'pg' for pyqtgraph
'plt' includes matplotlib.pyplot (i.e. plt.plot(x,y), plt.imshow(img) etc etc... )\n

'main_window' for the current QT window instantiation
'mcs_manager' for the current mcs_manager instantiation\n\n
'filename' contains the last h5 file saved or the last file selected

Have fun!


"""

        # "- 'list_plugins()' to list the plugins\n" + \
        # "- 'load_plugin(plugin_name)' to load a plugin \n" + \

        self.console_widget = ConsoleWidget(customBanner=banner)
        self.console_widget.set_default_style(colors="linux")
        # self.ui.tabWidget.addTab(self.console_widget, "Terminal")
        self.ui.gridLayout_Terminal.addWidget(self.console_widget)
        self.console_widget.show()
        self.console_widget.kernel_manager.kernel.shell.user_ns.update(namespace)

    def _publish_filename_to_console(self, filename):
        """Expose the latest completed file in the embedded Python console."""
        console = getattr(self, "console_widget", None)
        if console is None or not filename:
            return
        try:
            # Keep this in the core lifecycle instead of relying on the optional
            # Script Launcher plug-in.  The plug-in may be removed or disabled,
            # but ``filename`` is part of the console's documented namespace.
            console.push_vars({"filename": os.path.abspath(filename)})
        except Exception:
            logger.exception("Unable to publish filename to Python console")

    def microimage_analysis(self, data_finger_print):
        """
        microimage analysis in live, useful for alligment
        """
        data_finger_print = data_finger_print.astype(float)
        n = np.sum(data_finger_print)
        if n > 0:
            X, Y = np.meshgrid(np.arange(5), np.arange(5))
            x0 = np.sum(data_finger_print / n * X)
            y0 = np.sum(data_finger_print / n * Y)

            self.fingerprint_markers_centroid.clear()
            self.fingerprint_markers_centroid.addPoints(
                x=[
                    x0 + 0.5,
                ],
                y=[
                    y0 + 0.5,
                ],
                pen="w",
                brush="b",
                size=10,
                symbol="x",
            )

            sigma_XX = np.sum(data_finger_print / n * ((X - x0) * (X - x0)))
            sigma_YY = np.sum(data_finger_print / n * ((Y - y0) * (Y - y0)))
            sigma_XY = np.sum(data_finger_print / n * ((X - x0) * (Y - y0)))

            try:
                eigenvalues, eigenvectors = np.linalg.eig(
                    np.matrix([[sigma_XX, sigma_XY], [sigma_XY, sigma_YY]])
                )
            except np.linalg.LinAlgError:
                logger.debug('Could not calculate fingerprint eigenvectors', exc_info=True)
                return

            theta = np.arctan2(eigenvectors[0, 1], eigenvectors[0, 0])
            self.ui.label_dummy.setText(
                "%0.3f\t%0.3f\n\n%0.3f\t%0.3f\n%0.3f\t%0.3f\n\n%0.3f\t%0.3f\n%0.3f\t%0.3f\n\n%0.3f\n%0.3f\n\n%0.3f"
                % (
                    x0 - 2,
                    y0 - 2,
                    sigma_XX,
                    sigma_XY,
                    sigma_XY,
                    sigma_YY,
                    eigenvectors[0, 0],
                    eigenvectors[0, 1],
                    eigenvectors[1, 0],
                    eigenvectors[1, 1],
                    eigenvalues[0],
                    eigenvalues[1],
                    theta,
                )
            )

    def tagClockDurationCycles(self):
        """Return the pixel (X) tag pulse width in FPGA clock cycles."""
        fixed = self.ui.comboBox_tag_clock_mode.currentText() == "Fixed cycles"
        self.ui.doubleSpinBox_tag_clock_duty_cycle.setEnabled(not fixed)
        self.ui.spinBox_tag_clock_fixed_cycles.setEnabled(fixed)
        cycles = tag_duration_cycles(
            self.ui.comboBox_tag_clock_mode.currentText(),
            self.ui.spinBox_timeresolution.value()
            * self.ui.spinBox_time_bin_per_px.value() * self.clock_base,
            self.ui.doubleSpinBox_tag_clock_duty_cycle.value(),
            self.ui.spinBox_tag_clock_fixed_cycles.value(), maximum=0xFFFFFFFF,
        )
        self.ui.label_tag_clock_cycles.setText(f"{cycles} cycles")
        return cycles

    def tagClockRegisters(self):
        """Calculate axis widths, preserving zero for the firmware's X fallback."""
        circular = self.ui.checkBox_circular.isChecked()
        pixel_period, line_period, frame_period = tag_period_cycles(
            int(self.ui.spinBox_timeresolution.value() * self.clock_base),
            self.ui.spinBox_time_bin_per_px.value(),
            self.ui.spinBox_nx.value(), self.ui.spinBox_ny.value(),
            circular_points=self.ui.spinBox_circular_points.value() if circular else 1,
            circular_repetitions=self.ui.spinBox_circular_repetition.value() if circular else 1,
        )
        registers = {
            "tag_clock_duration_cycles": self.tagClockDurationCycles(),
            "tag_x_clock_invert": self.ui.checkBox_tag_x_clock_invert.isChecked(),
            "tag_y_clock_invert": self.ui.checkBox_tag_y_clock_invert.isChecked(),
            "tag_z_clock_invert": self.ui.checkBox_tag_z_clock_invert.isChecked(),
            "tag_exclude_first_x": self.ui.checkBox_tag_exclude_first_x.isChecked(),
            "tag_exclude_first_y": self.ui.checkBox_tag_exclude_first_y.isChecked(),
            "tag_exclude_first_y_for_x": self.ui.checkBox_tag_exclude_first_y_for_x.isChecked(),
            "tag_exclude_last_x": self.ui.checkBox_tag_exclude_last_x.isChecked(),
            "tag_exclude_last_y": self.ui.checkBox_tag_exclude_last_y.isChecked(),
            "tag_exclude_last_y_for_x": self.ui.checkBox_tag_exclude_last_y_for_x.isChecked(),
        }
        for axis, period in (("y", line_period), ("z", frame_period)):
            mode = getattr(self.ui, f"comboBox_tag_{axis}_clock_mode").currentText()
            duty = getattr(self.ui, f"doubleSpinBox_tag_{axis}_clock_duty_cycle")
            fixed = getattr(self.ui, f"spinBox_tag_{axis}_clock_fixed_cycles")
            duty.setEnabled(mode == "Duty cycle")
            fixed.setEnabled(mode == "Fixed cycles")
            cycles = tag_duration_cycles(mode, period, duty.value(), fixed.value())
            registers[f"tag_{axis}_clock_duration_cycles"] = cycles
            effective = cycles if cycles else registers["tag_clock_duration_cycles"]
            text = f"{effective} cycles" + (" (X)" if cycles == 0 else "")
            getattr(self.ui, f"label_tag_{axis}_clock_cycles").setText(text)
        self.ui.widget_tag_signal_preview.set_registers(
            registers, self.clock_base, (pixel_period, line_period, frame_period)
        )
        return registers

    @Slot()
    @trace_action
    def temporalSettingsChanged(self):
        """

        """
        time_res = self.ui.spinBox_timeresolution.value()
        time_bin = self.ui.spinBox_time_bin_per_px.value()

        if self.ui.checkBox_circular.isChecked():
            circ_repetition = self.ui.spinBox_circular_repetition.value()
            circ_points = self.ui.spinBox_circular_points.value()
        else:
            circ_repetition = 1
            circ_points = 1

        tag_registers = self.tagClockRegisters()
        Cx = time_res * self.clock_base
        logger.debug("temporalSettingsChanged")

        waitForLaserInCycle = self.ui.spinBox_waitForLaser.value() * 40e6
        waitAfterFrame = self.ui.spinBox_waitAfterFrame.value() * 40e6
        waitOnlyFirstTime = self.ui.checkBox_waitOnlyFirstTime.isChecked()

        logger.debug("temporalSettingsChanged")

        self.setRegistersDict(
            {
                "time_bin_dwell_cycles": int(Cx),
                "max_time_bins_per_pixel": int(time_bin),
                **tag_registers,
                "wait_laser_startup_cycles": int(waitForLaserInCycle),
                "wait_post_frame_cycles": int(waitAfterFrame),
                "wait_laser_first_time_only_enable": waitOnlyFirstTime,
                "max_circular_point": circ_points,
                "max_circular_repetition": circ_repetition
            }
        )

        numbers_xx = self.ui.spinBox_nx.value()
        numbers_yy = self.ui.spinBox_ny.value()
        numbers_ff = self.ui.spinBox_nframe.value()
        rep = self.ui.spinBox_nrepetition.value()

        frame_seconds = scan_duration_seconds(
            time_res, time_bin, numbers_xx, numbers_yy,
            circular_points=circ_points, circular_repetitions=circ_repetition,
        )
        self.ui.label_dwell_time_val.setText("%0.3f" % (time_res * time_bin))
        self.ui.label_frame_time_val.setText("%0.3f" % frame_seconds)
        self.set_expected_duration(frame_seconds * numbers_ff * rep)

        self.checkAlerts()

    @Slot()
    @trace_action
    def checkBoxLockRatioChanged(self):
        """
        lock the ratio of the ROI
        """
        self.ui.spinBox_range_y.setEnabled(not self.ui.checkBoxLockRatio.isChecked())
        self.rect_roi.aspectLocked = self.ui.checkBoxLockRatio.isChecked()
        self.rect_roi_panorama.aspectLocked = self.ui.checkBoxLockRatio.isChecked()

    @Slot()
    @trace_action
    def loadPreset(self):
        """
        load the preset configuration
        """
        logger.debug("loadPreset")
        combo_str = self.ui.comboBox_preset.currentText()
        self.setGUI_data(self.preset_dict[combo_str])
        logger.debug("preset %s loaded" % combo_str)

    @Slot()
    @trace_action
    def savePreset(self):
        """
        save the preset configuration
        """
        logger.debug("savePreset")
        combo_str = self.ui.comboBox_preset.currentText()
        self.preset_dict[combo_str] = self.getGUI_data()
        logger.debug("preset %s saved" % combo_str)

    @Slot()
    @trace_action
    def calibrationFactorChanged(self):
        """
        calibration factor changed event
        """
        self.positionSettingsChanged_apply()

    def _offset_volts(self, add_offset_extra_V = False):
        """Return the displayed X/Y/Z scan-centre offsets in volts."""
        offset_extra_V  = (
                    self.ui.spinBox_offExtra_x_V.value(),
                    self.ui.spinBox_offExtra_y_V.value(),
                    self.ui.spinBox_offExtra_z_V.value(),
                    )
               
        offsets_um = (
            self.ui.spinBox_off_x_um.value(),
            self.ui.spinBox_off_y_um.value(),
            self.ui.spinBox_off_z_um.value(),
        )
        calibrations = (
            self.ui.spinBox_calib_x.value(),
            self.ui.spinBox_calib_y.value(),
            self.ui.spinBox_calib_z.value(),
        )

        if add_offset_extra_V:
            return tuple(
                offset / calibration + extra_offset
                for offset, calibration, extra_offset in zip(offsets_um, calibrations, offset_extra_V)
            )
        else:
            return tuple(
                offset / calibration
                for offset, calibration in zip(offsets_um, calibrations)
            )

    def _update_offset_voltage_labels(self):
        """Refresh the derived X/Y/Z voltage labels and return their values."""
        values = self._offset_volts(add_offset_extra_V=True)
        
        for label, value in zip(
            (self.ui.label_off_x_V, self.ui.label_off_y_V, self.ui.label_off_z_V),
            values,
        ):
            label.setText(f"{value:.6f}")    

        # return the central position for the scanning (NO offset extra)
        return self._offset_volts() 

    @Slot()
    @trace_action
    def offset_um_Changed(self, force=False):
        """
        offset in um changed event
        """

        self.offset_um_update(force)
        self.rangeValueChanged()

    @Slot()
    @trace_action
    def updatePixelValueChanged(self, number=None):
        """
        update the number of pixel, line, frame changed event
        """
        logger.debug("updatePixelValueChanged")

        if self.ui.spinBox_nx.value() == 1:
            self.ui.comboBox_view_projection.setCurrentIndex(
                self.ui.comboBox_view_projection.findText("zy")
            )
        if self.ui.spinBox_ny.value() == 1:
            self.ui.comboBox_view_projection.setCurrentIndex(
                self.ui.comboBox_view_projection.findText("xz")
            )
        if self.ui.spinBox_nframe.value() == 1:
            self.ui.comboBox_view_projection.setCurrentIndex(
                self.ui.comboBox_view_projection.findText("xy")
            )

        self.ui.pushButton_18.setStyleSheet("")

        proj = self.ui.comboBox_view_projection.currentText()

        self.currentImage_pos = np.asarray(
            (
                self.ui.spinBox_off_x_um.value(),  # - self.ui.spinBox_range_x.value()/2,
                self.ui.spinBox_off_y_um.value(),  # - self.ui.spinBox_range_y.value()/2,
                self.ui.spinBox_off_z_um.value(),
            )
        )  # - self.ui.spinBox_range_z.value()/2,))

        self.currentImage_size = np.asarray(
            (
                self.ui.spinBox_range_x.value(),
                self.ui.spinBox_range_y.value(),
                self.ui.spinBox_range_z.value(),
            )
        )

        self.currentImage_pixels = np.asarray(
            (
                self.ui.spinBox_nx.value(),
                self.ui.spinBox_ny.value(),
                self.ui.spinBox_nframe.value(),
            )
        )

        xxx = self.currentImage_pixels[0]
        yyy = self.currentImage_pixels[1]
        zzz = self.currentImage_pixels[2]

        if proj == "xy":
            a = xxx
            b = yyy
        elif proj == "zy":
            a = zzz
            b = yyy
        elif proj == "xz":
            a = xxx
            b = zzz
        elif proj == "yx":
            a = yyy
            b = xxx
        elif proj == "yz":
            a = yyy
            b = zzz
        elif proj == "zx":
            a = zzz
            b = xxx

        self.current_plot_size_x_um = self.ui.spinBox_range_x.value()
        self.current_plot_size_y_um = self.ui.spinBox_range_y.value()
        self.current_plot_size_z_um = self.ui.spinBox_range_z.value()

        self.current_number_px_x = self.ui.spinBox_nx.value()
        self.current_number_px_y = self.ui.spinBox_ny.value()
        self.current_number_px_z = self.ui.spinBox_nframe.value()

        xx = self.ui.spinBox_range_x.value()
        yy = self.ui.spinBox_range_y.value()
        zz = self.ui.spinBox_range_z.value()

        calib_xx = self.ui.spinBox_calib_x.value()
        calib_yy = self.ui.spinBox_calib_y.value()
        calib_zz = self.ui.spinBox_calib_z.value()

        offset_xx_um = self.ui.spinBox_off_x_um.value()
        offset_yy_um = self.ui.spinBox_off_y_um.value()
        offset_zz_um = self.ui.spinBox_off_z_um.value()

        offset_xx, offset_yy, offset_zz = self._update_offset_voltage_labels()

        numbers_xx = self.ui.spinBox_nx.value()
        numbers_yy = self.ui.spinBox_ny.value()
        numbers_ff = self.ui.spinBox_nframe.value()
        numbers_repetition = self.ui.spinBox_nrepetition.value()

        calibration_v_step = (
                np.asarray([xx, yy, zz])
                / np.asarray([calib_xx, calib_yy, calib_zz])
                / np.asarray([numbers_xx, numbers_yy, numbers_ff])
        )

        offExtra_x_V = self.ui.spinBox_offExtra_x_V.value()
        offExtra_y_V = self.ui.spinBox_offExtra_y_V.value()
        offExtra_z_V = self.ui.spinBox_offExtra_z_V.value()

        laserEnable0 = self.ui.checkBox_laser0.isChecked()
        laserEnable1 = self.ui.checkBox_laser1.isChecked()
        laserEnable2 = self.ui.checkBox_laser2.isChecked()
        laserEnable3 = self.ui.checkBox_laser3.isChecked()

        start_offset = np.asarray(
            [
                offset_xx - (0.5 * xx / calib_xx) + offExtra_x_V,
                offset_yy - (0.5 * yy / calib_yy) + offExtra_y_V,
                offset_zz - (0.5 * zz / calib_zz) + offExtra_z_V,
            ]
        )

        #

        #
        #
        #

        dummy_img = np.zeros((a, b))
        self.currentImage = dummy_img
        self.plotPreviewImage(dummy_img)
        self.AutoRange_im_widget()

        self.current_plot_size_x_um = self.ui.spinBox_range_x.value()
        self.current_plot_size_y_um = self.ui.spinBox_range_y.value()
        self.current_plot_size_z_um = self.ui.spinBox_range_z.value()

        self.current_number_px_x = self.ui.spinBox_nx.value()
        self.current_number_px_y = self.ui.spinBox_ny.value()
        self.current_number_px_z = self.ui.spinBox_nframe.value()

        # self.rect_roi_modified_lock = True

        self.rect_roi.setSize(
            self.ui.spinBox_range_x.value(), self.ui.spinBox_range_y.value()
        )
        # self.rect_roi.setPos(-self.ui.spinBox_range_x.value() / 2 + self.ui.spinBox_off_x_um.value(),
        #                      -self.ui.spinBox_range_y.value() / 2 + self.ui.spinBox_off_y_um.value())
        self.rect_roi.setPos(
            self.ui.spinBox_off_x_um.value(), self.ui.spinBox_off_y_um.value()
        )
        # self.rect_roi.setSize(self.ui.spinBox_nx.value(), self.ui.spinBox_ny.value())
        # self.rect_roi.setPos(0., 0.) # for some bug this must be after setSize
        self.rect_roi.update()

        logger.debug(self.rect_roi.state)
        # self.rect_roi_modified_lock = False

        self.rect_roi.hide()

        self.positionSettingsChanged_apply()
        self.temporalSettingsChanged()
        self.plotSettingsChanged()

        #
        self.axesRangeChanged()
        # self.positionSettingsChanged()

        # pass
        logger.debug("self.im_widget.autoRange()")
        self.im_widget.autoRange()

    def updateLabelPixelSize(self):
        if self.ui.spinBox_nx.value() != 1:
            self.ui.label_pixelsize_x.setText(
                "%.3f nm" % (1000 * self.ui.spinBox_range_x.value() / (self.ui.spinBox_nx.value() - 1.)))
        else:
            self.ui.label_pixelsize_x.setText(
                "∞")

        if self.ui.spinBox_ny.value() != 1:
            self.ui.label_pixelsize_y.setText(
                "%.3f nm" % (1000 * self.ui.spinBox_range_y.value() / (self.ui.spinBox_ny.value() - 1.)))
        else:
            self.ui.label_pixelsize_y.setText(
                "∞")

        if self.ui.spinBox_nframe.value() != 1:
            self.ui.label_pixelsize_z.setText(
                "%.3f nm" % (1000 * self.ui.spinBox_range_z.value() / (self.ui.spinBox_nframe.value() - 1.)))
        else:
            self.ui.label_pixelsize_z.setText(
                "∞")

    @Slot()
    @trace_action
    def rangeValueChanged(self, number=None):
        """
        the range in um is changed event
        """

        lock = self.lock_range_changing
        self.lock_range_changing = False
        self.positionSettingsChanged_apply(force=True)
        self.offset_um_update()

        self.updateLabelPixelSize()

        self.lock_range_changing = lock

    @Slot()
    def offset_um_update(self, force=False):
        """
        called when the offset in um is changed
        """
        flare = getattr(self, "flare", None)
        if flare is not None and flare.selected is True and (self.started_preview or self.started_normal):
            # Flare remaps cached pixels immediately and sends DAC arrays
            # asynchronously; the legacy redraw must not replace that view.
            self._update_offset_voltage_labels()
            return
        oldlock_range_changing = self.lock_range_changing
        oldlock_parameters_changed_call = self.lock_parameters_changed_call
        if not self.lock_parameters_changed_call or force:
            self.lock_parameters_changed_call = True
            logger.debug("offset_um_update self.lock_parameters_changed_call SET True")
            self.lock_range_changing = True
            calib_xx = self.ui.spinBox_calib_x.value()
            calib_yy = self.ui.spinBox_calib_y.value()
            calib_zz = self.ui.spinBox_calib_z.value()

            offset_xx_um = self.ui.spinBox_off_x_um.value()
            offset_yy_um = self.ui.spinBox_off_y_um.value()
            offset_zz_um = self.ui.spinBox_off_z_um.value()

            self._update_offset_voltage_labels()
            logger.debug("%s %s", self.started_normal, self.started_preview)
            self.currentImage_pos = np.asarray(
                (
                    self.ui.spinBox_off_x_um.value(),  # - self.ui.spinBox_range_x.value()/2,
                    self.ui.spinBox_off_y_um.value(),  # - self.ui.spinBox_range_y.value()/2,
                    self.ui.spinBox_off_z_um.value(),
                )
            )  # - self.ui.spinBox_range_z.value()/2,))

            self.currentImage_size = np.asarray(
                (
                    self.ui.spinBox_range_x.value(),
                    self.ui.spinBox_range_y.value(),
                    self.ui.spinBox_range_z.value(),
                )
            )

            self.currentImage_pixels = np.asarray(
                (
                    self.ui.spinBox_nx.value(),
                    self.ui.spinBox_ny.value(),
                    self.ui.spinBox_nframe.value(),
                )
            )

            # self.im_widget.setImage(self.im_widget.image,
            #                         autoLevels=self.autoscale_image,
            #                         pos=(self.ui.spinBox_off_x_um.value()-self.ui.spinBox_range_x.value()/2.,
            #                              self.ui.spinBox_off_y_um.value()-self.ui.spinBox_range_y.value()/2.),
            #                         scale=(self.ui.spinBox_range_x.value() / self.ui.spinBox_nx.value(),
            #                                self.ui.spinBox_range_y.value() / self.ui.spinBox_ny.value()))

            if self.started_normal or self.started_preview:
                self.plotPreviewImage()
            else:
                self.plotPreviewImage(self.currentImage)

            self.AutoRange_im_widget()
            if self.started_normal or self.started_preview:
                self.axesRangeChanged()
        else:
            logger.debug("offset_um_update lock_parameters_changed_call is True")

        self.lock_parameters_changed_call = oldlock_parameters_changed_call
        self.lock_range_changing = oldlock_range_changing

    @Slot()
    @trace_action
    def spatialSettingsChanged(self, force=False):
        """
        spatial settings changed event
        """
        if self.lockspatialSettingsChanged == False:
            # Update only the statistics the configuration will be updated during the start acquisition

            time_res = self.ui.spinBox_timeresolution.value()
            time_bin = self.ui.spinBox_time_bin_per_px.value()

            if self.ui.checkBox_circular.isChecked():
                circ_repetition = self.ui.spinBox_circular_repetition.value()
                circ_points = self.ui.spinBox_circular_points.value()
            else:
                circ_repetition = 1
                circ_points = 1

            numbers_xx = self.ui.spinBox_nx.value()
            numbers_yy = self.ui.spinBox_ny.value()
            numbers_ff = self.ui.spinBox_nframe.value()
            rep = self.ui.spinBox_nrepetition.value()

            frame_seconds = scan_duration_seconds(
                time_res, time_bin, numbers_xx, numbers_yy,
                circular_points=circ_points, circular_repetitions=circ_repetition,
            )
            self.ui.label_dwell_time_val.setText("%0.3f" % (time_res * time_bin))
            self.ui.label_frame_time_val.setText("%0.3f" % frame_seconds)
            self.set_expected_duration(frame_seconds * numbers_ff * rep)

            # Geometry is staged until Apply; refresh the calculated tag widths now.
            self.tagClockRegisters()

            self.checkAlerts()

            self.ui.pushButton_18.setStyleSheet("border: 1px solid red;")

        self.updateLabelPixelSize()


    @Slot()
    @trace_action
    def positionSettingsChanged(self, force=False):
        """
        position settings changed event
        """
        self.offset_um_update(force)
        self.positionSettingsChanged_apply(force)

    def positionSettingsChanged_apply(self, force=False):
        """
        actuation of the position settings changed event
        """
        if not self.lock_parameters_changed_call or force:
            logger.debug("positionSettingsChanged_apply")
            xx = self.ui.spinBox_range_x.value()
            if self.ui.checkBoxLockRatio.isChecked():
                self.ui.spinBox_range_y.setValue(self.ui.spinBox_range_x.value())
            yy = self.ui.spinBox_range_y.value()
            zz = self.ui.spinBox_range_z.value()

            calib_xx = self.ui.spinBox_calib_x.value()
            calib_yy = self.ui.spinBox_calib_y.value()
            calib_zz = self.ui.spinBox_calib_z.value()

            offset_xx_um = self.ui.spinBox_off_x_um.value()
            offset_yy_um = self.ui.spinBox_off_y_um.value()
            offset_zz_um = self.ui.spinBox_off_z_um.value()

            offset_xx, offset_yy, offset_zz = self._update_offset_voltage_labels()

            numbers_xx = self.ui.spinBox_nx.value()
            numbers_yy = self.ui.spinBox_ny.value()
            numbers_ff = self.ui.spinBox_nframe.value()
            numbers_repetition = self.ui.spinBox_nrepetition.value()

            calibration_v_step = (
                    np.asarray([xx, yy, zz])
                    / np.asarray([calib_xx, calib_yy, calib_zz])
                    / np.asarray([numbers_xx, numbers_yy, numbers_ff])
            )

            offExtra_x_V = self.ui.spinBox_offExtra_x_V.value()
            offExtra_y_V = self.ui.spinBox_offExtra_y_V.value()
            offExtra_z_V = self.ui.spinBox_offExtra_z_V.value()

            start_offset = np.asarray(
                [
                    offset_xx - (0.5 * xx / calib_xx) + offExtra_x_V,
                    offset_yy - (0.5 * yy / calib_yy) + offExtra_y_V,
                    offset_zz - (0.5 * zz / calib_zz) + offExtra_z_V,
                ]
            )

            self.setRegistersDict(
                {
                    "axis_calibration_volts_per_step": calibration_v_step,
                    "axis_start_offset_volts": start_offset,
                    "max_pixel": numbers_xx,
                    "max_line": numbers_yy,
                    "max_frame": numbers_ff,
                    "max_repetition": numbers_repetition + 1,
                }
            )

            # self.rect_roi_modified_lock = True

            self.rect_roi.setSize(
                self.ui.spinBox_range_x.value(), self.ui.spinBox_range_y.value()
            )

            self.rect_roi.setPos(
                self.ui.spinBox_off_x_um.value(), self.ui.spinBox_off_y_um.value()
            )

            # for some bug this must be after setSize
            self.rect_roi.update()
            logger.debug(self.rect_roi.state)
            # self.rect_roi_modified_lock = False

            self.updateRectLimit() #update the rectangle in the panaorma

        else:
            logger.debug("positionSettingsChanged_apply lock_parameters_changed_call is True")

        self.checkAlerts()

    @Slot()
    @trace_action
    def DFD_clicked(self):
        """
        activate the DFD mode
        """
        self.DFD_nbins = self.ui.spinBox_DFD_nbins.value()
        self.trace_dfd_widget.setVisible(self.ui.checkBox_DFD.isChecked())
        if self.ui.checkBox_DFD.isChecked():
            self.ui.comboBox_plot_channel.setCurrentText("Sum")
            self.ui.spinBox_time_bin_per_px.setValue(self.DFD_nbins)
            self.ui.spinBox_timeresolution.setValue(2.0)
        self.trace_parameters_changed()
        self.checkAlerts()
        self.updateLaserForcePulsingAvailability()

    def _currentLaserRegisterValue(self, register_name):
        """Return the latest configured value for a laser register, if known."""
        for configuration in (
            self.configurationFPGA_dict,
            self.mcs_manager.registers_configuration,
            self.mcs_manager.default_configuration,
        ):
            if register_name in configuration and configuration[register_name] is not None:
                return True, configuration[register_name]
        return False, None

    @Slot(bool)
    @trace_action
    def laserForcePulsingChanged(self, enabled):
        """Apply force-pulsing registers and restore their prior values."""
        if enabled and self.ui.checkBox_DFD.isChecked():
            self.ui.checkBox_pulsing_forced.setChecked(False)
            return

        restored_registers = ("laser_time_bin_mode_enable", "max_laser_time_bin")
        if enabled:
            previous = {}
            for register_name in restored_registers:
                found, value = self._currentLaserRegisterValue(register_name)
                if found:
                    previous[register_name] = value
            self._laser_force_pulsing_previous = previous
            self.setRegistersDict(
                {
                    "laser_time_bin_mode_enable": True,
                    "max_laser_time_bin": 1,
                    "laser_force_pulsing_enable": True,
                }
            )
            return

        previous = self._laser_force_pulsing_previous
        if previous is None:
            # The unchecked initial UI state must not emit a hardware write.
            return

        restore = dict(previous)
        restore["laser_force_pulsing_enable"] = False
        for register_name in restored_registers:
            if register_name not in previous:
                # No value was configured before activation (normally this only
                # occurs before connecting); stop carrying the temporary forced
                # value into a later FPGA connection.
                self.configurationFPGA_dict.pop(register_name, None)
        self._laser_force_pulsing_previous = None
        self.setRegistersDict(restore)

    @trace_action
    def updateLaserForcePulsingAvailability(self, _checked=None):
        """Force pulsing and DFD are mutually exclusive."""
        dfd_enabled = self.ui.checkBox_DFD.isChecked()
        if dfd_enabled and self.ui.checkBox_pulsing_forced.isChecked():
            self.ui.checkBox_pulsing_forced.setChecked(False)
        self.ui.checkBox_pulsing_forced.setEnabled(not dfd_enabled)

    @Slot(int)
    @trace_action
    def compensationDelayForSnakeChanged(self, value):
        """
        Keep the snake-walk compensation delay synced with the runtime manager.
        """
        if hasattr(self, "mcs_manager") and self.mcs_manager is not None:
            self.mcs_manager.set_compensation_delay_for_snake(value)

    @Slot()
    def updateMaxMinVoltages(self):
        """
        event when the max and min voltages are changed
        """
        logger.debug("updateMaxMinVoltages")
        min_x_V = self.ui.spinBox_min_x_V.value()
        min_y_V = self.ui.spinBox_min_y_V.value()
        min_z_V = self.ui.spinBox_min_z_V.value()

        max_x_V = self.ui.spinBox_max_x_V.value()
        max_y_V = self.ui.spinBox_max_y_V.value()
        max_z_V = self.ui.spinBox_max_z_V.value()

        self.setRegistersDict(
            {
                "min_x_volts": min_x_V,
                "min_y_volts": min_y_V,
                "min_z_volts": min_z_V,
                "max_x_volts": max_x_V,
                "max_y_volts": max_y_V,
                "max_z_volts": max_z_V,
            }
        )

    @Slot()
    @trace_action
    def plotSettingsChanged(self):
        """

        """
        logger.debug("plotSettingsChanged")
        self._syncAutoLifetimeCorrectionWithPlotSelection()
        self.updateColorLifetimeShiftControls()
        self.updatePreviewConfiguration()
        self.checkAlerts()

    def _syncAutoLifetimeCorrectionWithPlotSelection(self):
        """Arm the one-shot HSV correction while an acquisition is running."""
        acquisition_active = bool(
            getattr(self, "started_normal", False)
            or getattr(self, "started_preview", False)
        )
        eligible = bool(
            acquisition_active
            and not getattr(self, "raw_stream_mode", False)
            and self.ui.checkBox_DFD.isChecked()
            and self.ui.comboBox_plot_channel.currentText() == "LIFETIME_HSV"
            and self.getLifetimeEstimator() == "circular"
        )
        self._auto_lifetime_correction_pending = bool(
            eligible
            and not getattr(self, "_auto_lifetime_correction_completed", False)
        )

    def _maybeAutoCorrectLifetimeAfterFirstFrameProgress(
        self,
        processed_elements,
        expected_elements_per_frame,
    ):
        """Apply correction once at or after 20% of the first processed frame."""
        if (
            not getattr(self, "_auto_lifetime_correction_pending", False)
            or getattr(self, "_auto_lifetime_correction_completed", False)
        ):
            return False

        self._syncAutoLifetimeCorrectionWithPlotSelection()
        if not self._auto_lifetime_correction_pending:
            return False

        expected_elements_per_frame = int(expected_elements_per_frame)
        processed_elements = int(processed_elements)
        if (
            expected_elements_per_frame <= 0
            or processed_elements * 5 < expected_elements_per_frame
        ):
            return False

        # A failed attempt remains pending. This lets the next preview tick retry
        # when the displayed lifetime mean and cumulative DFD fit are both valid.
        return bool(self.colorLifetimeDeltaTauUseHistogramMean())

    def renderDfdTrace(self, trace_live, trace_sum, cycle_hz, nbins, peak_callback=None):
        with preview_presenter(self) as workflow:
            return workflow.renderDfdTrace(trace_live, trace_sum, cycle_hz, nbins, peak_callback)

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
        with preview_presenter(self) as workflow:
            return workflow.estimateDfdDecayLifetimeNs(trace_sum, trace_x_seconds, bin_width_ns, nbins, tcycle_s, start_level, end_level)

    def updateColorLifetimeShiftControls(self):
        current_channel = self.ui.comboBox_plot_channel.currentText()
        visible = self.isLifetimeColorChannel(current_channel)
        self.ui.label_delta_tau_ns.setVisible(visible)
        self.ui.doubleSpinBox_delta_tau_ns.setVisible(visible)
        self.ui.pushButton_delta_tau_auto.setVisible(visible)
        circular = self.getLifetimeEstimator() == "circular"
        for widget in (self.ui.label_delta_tau_ns, self.ui.doubleSpinBox_delta_tau_ns,
                       self.ui.pushButton_delta_tau_auto):
            widget.setEnabled(circular)
        dfd_source = visible or current_channel in ("LIFETIME", "QUALITY", "RGBDFD")
        self.ui.widget_lifetime_controls.set_lifetime_mode(visible, dfd_source_active=dfd_source)
        self.ui.comboBox_lifetime_channel.setEnabled(self.ui.checkBox_DFD.isChecked())
        hsv = self.getLifetimeColorRenderMode(current_channel) == "hsv"
        self.ui.label_lifetime_gamma.setText("Gamma V (HSV)" if visible else "Gamma")
        for widget in (self.ui.label_lifetime_gamma, self.ui.doubleSpinBox_lifetime_value_gamma,
                       self.ui.slider_lifetime_value_gamma):
            widget.setEnabled(not visible or hsv)
        for name in ("im_widget", "circular_preview_widget"):
            view = getattr(self, name, None)
            if view is not None:
                view.setImageGamma(self.ui.doubleSpinBox_lifetime_value_gamma.value())
        self.ui.comboBox_lifetime_wrap_mode.setEnabled(self.ui.checkBox_lifetime_hue_wrap.isChecked())
        self.ui.checkBox_lifetime_auto_quality.setEnabled(
            not self.ui.checkBox_lifetime_force_quality_full.isChecked()
        )
        self.updateImageInteractionHints()

        clk_multiplier = 1
        if hasattr(self, "mcs_manager") and self.mcs_manager is not None:
            clk_multiplier = max(int(self.mcs_manager.clk_multiplier), 1)
        dfd_cycle_mhz = max(float(getattr(self, "dfd_cycle_mhz", 40.0)), 1e-12)
        tcycle_ns = 1e3 / (dfd_cycle_mhz * clk_multiplier)
        if getattr(getattr(self, "flare", None), "selected", False) is True:
            tcycle_ns = 25.0  # Negotiated 40MHz_91 profile, independent of NI metadata.
        self.ui.label_delta_tau_ns.setText("Lifetime correction")
        self.ui.label_delta_tau_ns.setToolTip(f"Lifetime correction; laser period {tcycle_ns:.4f} ns")

        self.ui.doubleSpinBox_delta_tau_ns.blockSignals(True)
        self.ui.doubleSpinBox_delta_tau_ns.setRange(0.0, max(tcycle_ns, 1e-12))
        self.ui.doubleSpinBox_delta_tau_ns.setSingleStep(max(tcycle_ns / 100.0, 1e-4))
        if tcycle_ns > 0.0:
            wrapped_value = self.ui.doubleSpinBox_delta_tau_ns.value() % tcycle_ns
            self.ui.doubleSpinBox_delta_tau_ns.setValue(wrapped_value)
        self.ui.doubleSpinBox_delta_tau_ns.blockSignals(False)

    @Slot()
    @trace_action
    def colorLifetimeDeltaTauChanged(self):
        self.updateColorLifetimeShiftControls()
        if self.isLifetimeColorChannel():
            self.plotPreviewImage()

    @Slot()
    @trace_action
    def colorLifetimeDeltaTauUseHistogramMean(self):
        if not self.isLifetimeColorChannel() or self.getLifetimeEstimator() != "circular":
            return False

        tcycle_ns = 1e3 / (
            max(float(self.dfd_cycle_mhz), 1e-12)
            * max(int(self.mcs_manager.clk_multiplier), 1)
        )
        if getattr(getattr(self, "flare", None), "selected", False) is True:
            tcycle_ns = 25.0
        h_mean = self.im_widget.getDisplayedHMean()
        tau_fit_ns = self.latest_dfd_tau_fit_ns
        if h_mean is None or tau_fit_ns is None:
            return False

        current_mean_ns = float(h_mean) * tcycle_ns
        corrected_value = (
            self.ui.doubleSpinBox_delta_tau_ns.value()
            + current_mean_ns
            - float(tau_fit_ns)
        ) % tcycle_ns

        self.ui.doubleSpinBox_delta_tau_ns.blockSignals(True)
        self.ui.doubleSpinBox_delta_tau_ns.setValue(corrected_value)
        self.ui.doubleSpinBox_delta_tau_ns.blockSignals(False)
        self._auto_lifetime_correction_pending = False
        self._auto_lifetime_correction_completed = True
        self.plotPreviewImage()
        return True

    def getLifetimeColorRenderMode(self, channel_name=None):
        if channel_name is None:
            channel_name = self.ui.comboBox_plot_channel.currentText()
        render_modes = {
            "COLOR_LIFETIME": "hcl",
            "LIFETIME_HCL": "hcl",
            "LIFETIME_HSV": "hsv",
            "LIFETIME_HSL": "hsl",
        }
        return render_modes.get(channel_name)

    def isLifetimeColorChannel(self, channel_name=None):
        return self.getLifetimeColorRenderMode(channel_name) is not None

    def getLifetimeHueDisplayRange(self):
        return (
            float(self.ui.doubleSpinBox_lifetime_hue_min.value()),
            float(self.ui.doubleSpinBox_lifetime_hue_max.value()),
        )

    def getLifetimeForceQualityFull(self):
        return bool(self.ui.checkBox_lifetime_force_quality_full.isChecked())

    def getLifetimeScalingOptions(self):
        return dict(
            auto_counts=self.ui.checkBox_lifetime_auto_counts.isChecked(),
            auto_counts_zero=self.ui.checkBox_lifetime_auto_counts_zero.isChecked(),
            auto_quality=self.ui.checkBox_lifetime_auto_quality.isChecked(),
            hue_wrap=self.ui.checkBox_lifetime_hue_wrap.isChecked(),
            hue_wrap_mode="arc" if self.ui.comboBox_lifetime_wrap_mode.currentIndex() == 1 else "repeat",
            hue_offset=self.ui.doubleSpinBox_lifetime_hue_shift.value() / 360.0,
            value_gamma=self.ui.doubleSpinBox_lifetime_value_gamma.value(),
            equalize_hue=self.ui.checkBox_lifetime_equalize_hue.isChecked(),
            equalize_counts=self.ui.checkBox_lifetime_equalize_counts.isChecked(),
            analysis_interval=self.ui.doubleSpinBox_lifetime_analysis_interval.value(),
            percentiles=(self.ui.doubleSpinBox_lifetime_percentile_low.value(),
                         self.ui.doubleSpinBox_lifetime_percentile_high.value()),
        )

    def getLifetimeSourceChannel(self):
        channel = self.ui.comboBox_lifetime_channel.currentData()
        count = int(self.ui.comboBox_spad_channels.currentText())
        return channel if isinstance(channel, int) and 0 <= channel < count else None

    def getLifetimeEstimator(self):
        return self.ui.comboBox_lifetime_estimator.currentData() or "circular"

    @Slot()
    def lifetimeEstimatorChanged(self):
        self._syncAutoLifetimeCorrectionWithPlotSelection()
        self.updateColorLifetimeShiftControls()
        self.lifetimeDisplaySettingsChanged()

    @Slot()
    def lifetimeDisplaySettingsChanged(self):
        self.plotSettingsChanged()
        # Flare refreshes the current snapshot in update_display. Refresh the
        # retained NI image too, so display edits work while acquisition is idle.
        if (not getattr(getattr(self, "flare", None), "selected", False)
                and self.isLifetimeColorChannel()
                and getattr(getattr(self, "im_widget", None), "_hcl_source", None) is not None):
            self.plotPreviewImage()

    def refreshLifetimeEqualization(self, channel):
        for view in (self.im_widget, getattr(self, "circular_preview_widget", None)):
            if view is not None and hasattr(view, "refreshEqualization"):
                view.refreshEqualization(channel)

    def updateImageInteractionHints(self):
        visible = not self.isLifetimeColorChannel()
        for label_name in ("label_106", "label_107"):
            label = getattr(self.ui, label_name, None)
            if label is not None:
                label.setVisible(visible)

    @Slot()
    @trace_action
    def previewButtonClicked(self):
        """
        preview button clicked event
        """
        self.previewLoop()

    @Slot()
    @trace_action
    def startButtonClicked(self):
        """
        start button clicked event
        """
        self.start()

    @Slot()
    @trace_action
    def stopButtonClicked(self):
        """
        stop button clicked event
        """
        # An explicit click must stop the recorder even during automatic
        # completion, which otherwise allows its recording tail to finish.
        self._pending_program_state_after_stop = None
        self.stop()

    def _update_fpga_connection_button(self):
        """Reflect whether FPGA firmware is currently loaded."""
        flare = getattr(self, "flare", None)
        if flare is not None and flare.selected is True:
            self.ui.pushButton_fpga_connection_cmd.setText("Disconnect Flare" if flare.connected else "Connect Flare")
            self.ui.pushButton_fpga_connection_cmd.setChecked(flare.connected)
            self.ui.label_FPGA_status.setText("Flare connected" if flare.connected else "Flare disconnected")
            return
        connected = bool(self.mcs_manager.is_connected)
        keep_requested = bool(
            getattr(self, "_keep_fpga_on_requested", False)
        )
        button = self.ui.pushButton_fpga_connection_cmd
        button.setChecked(connected and keep_requested)
        button.setText(
            "Disconnect FPGA"
            if connected and keep_requested
            else "Keep FPGA On"
        )
        button.setToolTip(
            "Stop any active acquisition, reset, and disconnect the FPGA"
            if connected
            else "Load the FPGA firmware and keep it connected"
        )
        if not connected:
            self._fpga_watchdog_blink_on = False
            self.ui.label_FPGA_status.setText("● FPGA disconnected")
            self.ui.label_FPGA_status.setStyleSheet("color: #808080;")
            self.ui.label_FPGA_status.setToolTip("Waiting for a Preview / Acquisition or the Keep FPGA On button.")

    @Slot()
    def _fpgaWatchdogTick(self):
        """Poll the FPGA and blink its status label after successful reads."""
        flare = getattr(self, "flare", None)
        if flare is not None and flare.selected is True:
            self._update_fpga_connection_button()
            return
        if not self.mcs_manager.is_connected:
            self._update_fpga_connection_button()
            return

        try:
            status = self.mcs_manager.check_fpga_alive()
        except Exception as error:
            self._fpga_watchdog_blink_on = False
            self.ui.label_FPGA_status.setText("● FPGA not responding")
            self.ui.label_FPGA_status.setStyleSheet("color: #d32f2f;")
            self.ui.label_FPGA_status.setToolTip(str(error))
            logger.warning("FPGA watchdog read failed: %s", error)
            return

        self._fpga_watchdog_blink_on = not self._fpga_watchdog_blink_on
        color = "#00e676" if self._fpga_watchdog_blink_on else "#006b3c"
        self.ui.label_FPGA_status.setText("● FPGA connected")
        self.ui.label_FPGA_status.setStyleSheet(f"color: {color};")
        self.ui.label_FPGA_status.setToolTip(
            f"Watchdog OK — debug_scan_fsm_status: {status}"
        )

    def _show_fpga_initialization_error(self, error):
        """Show an actionable hardware or firmware connection error."""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setWindowTitle("FPGA initialization failed")
        msg.setText("The FPGA could not be initialized.\n"
                    "Probably the firmware selected is not compatible with the hardware, " \
                    "or the hardware is not connected. Check that the firmware is correct" \
                    "and the FPGA is powered on and connected.")
        msg.setInformativeText(str(error))
        msg.setDetailedText(
            "Check that:\n"
            "- the FPGA is powered on and connected;\n"
            "- FPGA BitFile matches the FPGA model and BrightEyes-MCS;\n"
            "- FPGA Addr is correct (usually RIO0)."
        )
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.exec()

    def disconnectFPGA(self):
        """Stop FPGA activity and close the hardware session."""
        flare = getattr(self, "flare", None)
        if flare is not None and flare.selected is True:
            return flare.diagnostic("disconnect")
        self._keep_fpga_on_requested = False
        if not self.mcs_manager.is_connected:
            self._update_fpga_connection_button()
            return

        reset_error = None
        try:
            self.mcs_manager.quick_reset_fpga(
                timeout=self.FPGA_IDLE_TIMEOUT_SECONDS
            )
        except Exception as error:
            reset_error = error
            logger.exception(
                "FPGA quick reset failed; forcing the session to close"
            )

        try:
            self.mcs_manager.stopPreview()
            self.timerPreviewImg.stop()
            self.mcs_manager.stopFPGA()
        finally:
            self.mcs_manager.stopAcquisition(keep_fpga_loaded=False)
            self.mcs_manager.is_connected = False
            self._update_fpga_connection_button()

        if reset_error is not None:
            raise reset_error

    @Slot(bool)
    @trace_action
    def fpgaConnectionButtonClicked(self, checked):
        """Connect when checked; stop, reset, and disconnect when unchecked."""
        route = getattr(getattr(self.ui, "scan_selector", None), "route", None)
        if checked and isinstance(route, ScanRouting) and (route.external_pi or route.flare_pi):
            self._update_fpga_connection_button()
            if route.flare_pi:
                self.ui.statusBar.showMessage("Flare connects automatically when PI is armed.", 15000)
                return
            self.ui.statusBar.showMessage("External PI capture uses the PI connection only.", 15000)
            return
        if checked and isinstance(route, ScanRouting) and route.unavailable:
            self._update_fpga_connection_button()
            self.ui.statusBar.showMessage(route.unavailable, 15000)
            return
        flare = getattr(self, "flare", None)
        if flare is not None and flare.selected is True:
            return flare.diagnostic("connect" if checked else "disconnect")
        self._keep_fpga_on_requested = bool(checked)
        try:
            if not checked:
                if self.started_normal or self.started_preview:
                    self.stop()
                if self.mcs_manager.is_connected:
                    self.disconnectFPGA()
                self.ui.statusBar.showMessage("FPGA disconnected.", 5000)
            elif not self.mcs_manager.is_connected:
                self.connectFPGA()
                self._fpgaWatchdogTick()
                self.ui.statusBar.showMessage("FPGA connected and idle.", 5000)
        except Exception as error:
            logger.exception("Could not change the FPGA connection state")
            self._keep_fpga_on_requested = False
            self.ui.pushButton_fpga_connection_cmd.setChecked(False)
            self._show_fpga_initialization_error(error)
        finally:
            self._update_fpga_connection_button()

    def initializeAcquisition(self, do_not_save=False, do_run=True, raw_stream_mode=False):
        with acquisition_presenter(self) as workflow:
            return workflow.initializeAcquisition(do_not_save, do_run, raw_stream_mode)

    @Slot()
    @trace_action
    def test_analog_digital(self):
        """experimental mixed analog and digital mode"""
        logger.debug("test_analog_digital()")
        self.ui.checkBox_fifo_analog.setAutoExclusive(False)
        self.ui.checkBox_fifo_digital.setAutoExclusive(False)
        logger.debug("now the ratioButton can be on at the same time")

    @Slot()
    @trace_action
    def trace_parameters_changed(self):
        """trace parameters changed event"""
        time_resolution = self.ui.spinBox_timeresolution.value()
        if not np.isfinite(time_resolution) or time_resolution <= 0:
            self.ui.label_trace_total_bins.setText("Invalid time resolution")
            self.ui.label_trace_total_bins.setStyleSheet("border: 1px solid red;")
            return
        # Integrate beyond a complete DFD phase histogram. Round upward to
        # the precision offered by the millisecond control.
        minimum = max(0.01, np.ceil(time_resolution * 10.0) / 10000.0)
        if self.ui.checkBox_DFD.isChecked():
            minimum = max(minimum, np.ceil(
                (self.ui.spinBox_DFD_nbins.value() + 1)
                * time_resolution * 10.0
            ) / 10000.0)
        flare = getattr(self, "flare", None)
        control = self.ui.doubleSpinBox_binsize
        with QSignalBlocker(control):
            if flare is not None and flare.selected is True and self.ui.checkBox_DFD.isChecked():
                # A Flare record contains all phase bins and spans one pixel
                # (or circular point). Respect both granularities if the user
                # changes the scan time bins per pixel from the DFD default.
                phase_bins = max(1, self.ui.spinBox_DFD_nbins.value())
                scan_bins = max(1, self.ui.spinBox_time_bin_per_px.value())
                block_bins = int(np.lcm(phase_bins, scan_bins))
                block_ms = block_bins * time_resolution / 1000.0
                minimum = records_per_trace_bin(minimum, block_ms) * block_ms
                value = records_per_trace_bin(max(control.value(), minimum), block_ms) * block_ms
                control.setDecimals(7)
                control.setMaximum(max(99.99, value))
                control.setMinimum(minimum)
                control.setSingleStep(block_ms)
                control.setValue(value)
                control.setToolTip(
                    f"Integrates complete DFD records, summing all {phase_bins} phase bins. "
                    f"Bin size is rounded up in steps of {block_ms:g} ms."
                )
            else:
                control.setDecimals(4)
                control.setMinimum(minimum)
                control.setMaximum(max(99.99, minimum))
                control.setSingleStep(1.0)
                control.setToolTip("")

        if flare is not None and flare.selected is True:
            flare.update_display()
        trace_bins = max(1, int(
            self.ui.doubleSpinBox_binsize.value()
            * 1e3
            / time_resolution
        ))
        trace_length = (
                self.ui.doubleSpinBox_maxlength.value()
                * 1e6
                / time_resolution
        )
        trace_sample_per_bins = int(trace_length // trace_bins)
        self.ui.label_trace_total_bins.setText("%s" % trace_sample_per_bins)
        if trace_sample_per_bins > 100000:
            self.ui.label_trace_total_bins.setStyleSheet("border: 1px solid red;")
        else:
            self.ui.label_trace_total_bins.setStyleSheet("")

    def configure_analog(self):
        with acquisition_presenter(self) as workflow:
            return workflow.configure_analog()

    def activateShowPreview(self, enable):
        """
        activate the preview mode
        """
        self.mcs_manager.activateShowPreview(enable)

    def configure_stream_enables(self):
        with acquisition_presenter(self) as workflow:
            return workflow.configure_stream_enables()

    def updateRectLimit(self):
        """
        init the panorama image
        """

        lim_x = (self.ui.spinBox_max_x_V.value() - self.ui.spinBox_min_x_V.value()) * self.ui.spinBox_calib_x.value()
        lim_y = (self.ui.spinBox_max_y_V.value() - self.ui.spinBox_min_y_V.value()) * self.ui.spinBox_calib_y.value()

        self.rect_roi_panorama_limit.setSize(lim_x, lim_y)

        self.rect_roi_panorama_limit.setPos(-lim_x/2., -lim_y/2.)

        # debug("Panorama")
        #
        # pos_x = 0.
        # pos_y = 0.
        # size_x = (self.ui.spinBox_max_x_V.value() - self.ui.spinBox_min_x_V.value()) * self.ui.spinBox_calib_x.value()
        # size_y = (self.ui.spinBox_max_y_V.value() - self.ui.spinBox_min_y_V.value()) * self.ui.spinBox_calib_y.value()
        # img = np.zeros((101, 101))
        # img[0, :] = 1
        # img[:, 0] = 1
        # img[100, :] = 1
        # img[:, 100] = 1
        #
        # self.im_panorama_widget.setImage(
        #     img=img,
        #     pos=(
        #         -size_x / 2.,
        #         -size_y / 2.,
        #     ),
        #     scale=(
        #         size_x / img.shape[0],
        #         size_y / img.shape[1],
        #     ),
        # )
        # debug(pos_x, pos_y, size_x, size_y)
        # self.im_widget_panorama.setItem(img)


    @Slot()
    @trace_action
    def grabPanorama(self):
        """
        grab the panorama image
        """
        logger.debug("Panorama")

        pos_x = self.im_widget.getImageItem().x()
        pos_y = self.im_widget.getImageItem().y()
        size_x = self.im_widget.getImageItem().width()
        size_y = self.im_widget.getImageItem().height()
        img = self.im_widget.getImageItem().image

        self.im_panorama_widget.setImage(
            img=img,
            pos=(
                self.currentImage_pos[0] - self.currentImage_size[0] / 2.0,
                self.currentImage_pos[1] - self.currentImage_size[1] / 2.0,
            ),
            scale=(
                self.currentImage_size[0] / self.currentImage_pixels[0],
                self.currentImage_size[1] / self.currentImage_pixels[1],
            ),
        )
        self.im_panorama_widget.show()
        logger.debug("%s %s %s %s", pos_x, pos_y, size_x, size_y)
        # self.im_widget_panorama.setItem(img)

    @trace_action
    def updatePreviewConfiguration(self):
        with preview_presenter(self) as workflow:
            return workflow.updatePreviewConfiguration()

    def defineFilename(self, with_folder=True):
        """
        helper for define the filename of the data output
        """
        folder = self.ui.lineEdit_destinationfolder.text()
        filename = self.ui.lineEdit_filename.text()
        if not ".h5" in filename:
            filename = filename + ".h5"

        if folder != "":
            folder = folder + "/"

        if filename == "DEFAULT.h5":
            filename = "data-" + datetime.now().strftime("%d-%m-%Y-%H-%M-%S") + ".h5"
        else:
            if QFile(folder + filename).exists():
                filename = (
                        filename.replace(".h5", "")
                        + datetime.now().strftime("%d-%m-%Y-%H-%M-%S")
                        + ".h5"
                )
                logger.debug("FILE EXISTS")
        logger.debug(filename)
        if with_folder:
            return folder + filename
        else:
            return filename

    def defineMetadataFilename(self, with_folder=True):
        """
        Derive the metadata-only H5 filename used by preview-less RAW acquisitions.
        """
        return metadata_filename(self.defineFilename(with_folder=with_folder))

    def defineRawOutputFiles(self, metadata_filename):
        """
        Derive raw FIFO output paths from the metadata H5 filename.
        """
        return raw_output_files(
            metadata_filename,
            digital=self.ui.checkBox_fifo_digital.isChecked(),
            analog=self.ui.checkBox_fifo_analog.isChecked(),
        )

    @Slot()
    @trace_action
    def start(self):
        """
        Start acquisition in normal mode (full duration, with saving).
        Wrapper for backward compatibility.
        """
        self.beginAcquisition(is_preview=False)

    def _prepare_fpga_for_acquisition(self):
        with acquisition_presenter(self) as workflow:
            return workflow._prepare_fpga_for_acquisition()

    @Slot()
    @trace_action
    def beginAcquisition(self, is_preview=False, *, continuous_preview=True):
        with acquisition_presenter(self) as workflow:
            return workflow.beginAcquisition(is_preview, continuous_preview=continuous_preview)

    def _browse_pispad23_path(self, field, directory):
        if directory:
            path = QFileDialog.getExistingDirectory(self, "PI SPAD23R data folder", field.text())
        else:
            path, _ = QFileDialog.getOpenFileName(self, "PI SPAD23R recorder", field.text(), "Executables (*.exe);;All files (*)")
        if path:
            field.setText(path)

    def _pispad23_metadata_snapshot(self):
        return dict(comment=self.ui.lineEdit_comment.toPlainText(),
            mcs_filename=self.mcs_manager.filenameh5, groups={
            "configurationSpadFCSmanager": dict(self.mcs_manager.registers_configuration),
            "configurationFPGA": dict(self.configurationFPGA_dict),
            "configurationGUI": self._gui_config_for_h5(self.getGUI_data()),
            "configurationGUI_beforeStart": self._gui_config_for_h5(self.configurationGUI_dict_beforeStart),
        })

    def _prepare_managed_flare_scan(self):
        self._managed_scan = self.flare.prepare_managed_scan(self.getGUI_data(), self._managed_flare_finished)
        self.ui.flare_sync_outputs.setEnabled(False)

    def _start_managed_flare_scan(self):
        managed = getattr(self, "_managed_scan", None)
        if isinstance(managed, ManagedScan):
            self.ui.statusBar.showMessage("Detector armed. Starting Flare scan.")
            managed.detector_ready()

    def _managed_flare_finished(self, complete, error):
        self._managed_scan = None
        self.ui.flare_sync_outputs.setEnabled(True)
        if complete and self.started_normal:
            self.finalizeAcquisition()
        else:
            self.stop()
            if error:
                self.ui.statusBar.showMessage(error, 15000)

    def _start_after_pispad23_ready(self):
        if self._waiting_for_pispad23 and (self.started_normal or self.started_preview):
            self._waiting_for_pispad23 = False
            try:
                managed = getattr(self, "_managed_scan", None)
                if isinstance(managed, ManagedScan):
                    self._start_managed_flare_scan()
                    return
                route = getattr(getattr(self.ui, "scan_selector", None), "route", None)
                if isinstance(route, ScanRouting) and route.external_pi:
                    message = "PI SPAD23R armed. Start the external scanner."
                    if detector_uses_pispad23_timestamp(route.detector):
                        from .pispad23_timetagging import EXTERNAL_TIMESTAMP_START_SECONDS
                        message = f"PI SPAD23R armed. Start the external scanner within {EXTERNAL_TIMESTAMP_START_SECONDS} seconds."
                    self.ui.statusBar.showMessage(message)
                    return
                trigger = getattr(self, "software_trigger", None)
                if trigger is not None and trigger.active:
                    trigger.arm()
                else:
                    self.sendCmdRun()
            except Exception as error:
                self._pispad23_recording_failed(str(error))

    def _pispad23_recording_failed(self, message):
        self.pispad23_timetagging.log(message)
        if self.started_normal or self.started_preview or self._waiting_for_pispad23:
            self.stop()
        self.ui.statusBar.showMessage(message, 15000)

    def _pispad23_recording_finished(self):
        managed = getattr(self, "_managed_scan", None)
        if isinstance(managed, ManagedScan):
            managed.detector_finished()
            return
        if detector_uses_pispad23(self._current_detector_model()) and not self.pispad23_timetagging.stopping:
            if not self._software_trigger_can_finalize():
                return
            if self.started_normal:
                self.finalizeAcquisition()
            elif self.started_preview:
                self.stop()
        if not self.started_normal and not self.started_preview:
            self.ui.pushButton_previewStart.setEnabled(True)
            self.ui.pushButton_previewConfiguredRepetitions.setEnabled(True)
            self.ui.pushButton_acquisitionStart.setEnabled(True)
            self.ui.pushButton_stop.setEnabled(False)
            self.ui.comboBox_detector_model.setEnabled(True)
            self._sync_pispad23_ttm_detector()

    def _plot_pispad23_microimage(self):
        with preview_presenter(self) as workflow:
            return workflow._plot_pispad23_microimage()

    @Slot()
    @trace_action
    def ttm_activate_change_state(self):
        with remote_controls(self) as workflow:
            return workflow.ttm_activate_change_state()

    def ttm_remote_is_up(self):
        with remote_controls(self) as workflow:
            return workflow.ttm_remote_is_up()

    @Slot()
    @trace_action
    def pushButton_uttm_start_clicked(self):
        with remote_controls(self) as workflow:
            return workflow.pushButton_uttm_start_clicked()

    @Slot()
    @trace_action
    def pushButton_uttm_stop_clicked(self):
        with remote_controls(self) as workflow:
            return workflow.pushButton_uttm_stop_clicked()

    def sizeof_fmt(self, num, suffix="B"):
        with remote_controls(self) as workflow:
            return workflow.sizeof_fmt(num, suffix)

    def pretty_html(self, data) -> str:
        with remote_controls(self) as workflow:
            return workflow.pretty_html(data)

    def progress_bar_html(self, percent: float, color="#00cc66") -> str:
        with remote_controls(self) as workflow:
            return workflow.progress_bar_html(percent, color)

    @Slot()
    @trace_action
    def pushButton_uttm_status_clicked(self):
        with remote_controls(self) as workflow:
            return workflow.pushButton_uttm_status_clicked()

    @trace_action
    def pushButton_uttm_test_clicked(self):
        with remote_controls(self) as workflow:
            return workflow.pushButton_uttm_test_clicked()

    @trace_action
    def pushButton_uttm_check_laser_clicked(self):
        with remote_controls(self) as workflow:
            return workflow.pushButton_uttm_check_laser_clicked()

    @Slot()
    @trace_action
    def checkBox_uttm_watchdog_clicked(self):
        with remote_controls(self) as workflow:
            return workflow.checkBox_uttm_watchdog_clicked()

    def uttm_watchdog_trigger(self):
        with remote_controls(self) as workflow:
            return workflow.uttm_watchdog_trigger()

    @Slot()
    @trace_action
    def checkAlerts(self):
        """
        check the GUI alerts i.e. potential wrong parameters
        """
        logger.debug("checkAlerts")

        current_plot_size_x_um = self.ui.spinBox_range_x.value()
        current_plot_size_y_um = self.ui.spinBox_range_y.value()
        current_plot_size_z_um = self.ui.spinBox_range_z.value()

        current_number_px_x = self.ui.spinBox_nx.value()
        current_number_px_y = self.ui.spinBox_ny.value()
        current_number_px_z = self.ui.spinBox_nframe.value()

        self.ui.spinBox_range_x.setStyleSheet("")
        self.ui.spinBox_range_y.setStyleSheet("")
        self.ui.spinBox_range_z.setStyleSheet("")

        self.ui.spinBox_nx.setStyleSheet("")
        self.ui.spinBox_ny.setStyleSheet("")
        self.ui.spinBox_nframe.setStyleSheet("")

        self.ui.comboBox_view_projection.setStyleSheet("")
        self.ui.comboBox_view_projection.setStyleSheet("")
        self.ui.comboBox_view_projection.setStyleSheet("")

        self.ui.comboBox_plot_channel.setStyleSheet("")
        channel = self.ui.comboBox_plot_channel.currentText()
        lifetime_without_dfd = (
            channel.startswith(("LIFETIME", "COLOR_LIFETIME")) or channel in ("QUALITY", "RGBDFD")
        ) and not self.ui.checkBox_DFD.isChecked()
        self.ui.comboBox_plot_channel.setToolTip(
            "Lifetime previews require DFD mode. Enable DFD or select Sum/a detector channel."
            if lifetime_without_dfd else ""
        )
        if lifetime_without_dfd:
            self.ui.comboBox_plot_channel.setStyleSheet("border: 1px solid red;")
        self.ui.checkBox_fifo_analog.setStyleSheet("")
        self.ui.checkBox_fifo_digital.setStyleSheet("")

        # x
        if ((current_plot_size_x_um == 0.0) and (current_number_px_x > 1)) or (
                (current_plot_size_x_um > 0.0) and (current_number_px_x == 1)
        ):
            self.ui.spinBox_range_x.setStyleSheet("border: 1px solid red;")
            self.ui.spinBox_nx.setStyleSheet("border: 1px solid red;")
        # y
        if ((current_plot_size_y_um == 0.0) and (current_number_px_y > 1)) or (
                (current_plot_size_y_um > 0.0) and (current_number_px_y == 1)
        ):
            self.ui.spinBox_range_y.setStyleSheet("border: 1px solid red;")
            self.ui.spinBox_ny.setStyleSheet("border: 1px solid red;")
        # z
        if ((current_plot_size_z_um == 0.0) and (current_number_px_z > 1)) or (
                (current_plot_size_z_um > 0.0) and (current_number_px_z == 1)
        ):
            self.ui.spinBox_range_z.setStyleSheet("border: 1px solid red;")
            self.ui.spinBox_nframe.setStyleSheet("border: 1px solid red;")

        # x
        if (self.ui.comboBox_view_projection.currentText().find("x") != -1) and (
                current_number_px_x == 1
        ):
            self.ui.comboBox_view_projection.setStyleSheet("border: 1px solid red;")
            self.ui.spinBox_nx.setStyleSheet("border: 1px solid red;")
        # y
        if (self.ui.comboBox_view_projection.currentText().find("y") != -1) and (
                current_number_px_y == 1
        ):
            self.ui.comboBox_view_projection.setStyleSheet("border: 1px solid red;")
            self.ui.spinBox_nx.setStyleSheet("border: 1px solid red;")
        # z
        if (self.ui.comboBox_view_projection.currentText().find("z") != -1) and (
                current_number_px_z == 1
        ):
            self.ui.comboBox_view_projection.setStyleSheet("border: 1px solid red;")
            self.ui.spinBox_nframe.setStyleSheet("border: 1px solid red;")

        if "analog" in (self.ui.comboBox_plot_channel.currentText().lower()) and (
                not self.ui.checkBox_fifo_analog.isChecked()
        ):
            self.ui.comboBox_plot_channel.setStyleSheet("border: 1px solid red;")
            self.ui.checkBox_fifo_analog.setStyleSheet("border: 1px solid red;")

        if not ("analog" in (self.ui.comboBox_plot_channel.currentText().lower())) and (
                not self.ui.checkBox_fifo_digital.isChecked()
        ):
            self.ui.comboBox_plot_channel.setStyleSheet("border: 1px solid red;")
            self.ui.checkBox_fifo_digital.setStyleSheet("border: 1px solid red;")



    @Slot()
    @trace_action
    def previewLoop(self):
        """
        Start acquisition in preview mode (limited repetitions, no saving).
        This is now a wrapper around beginAcquisition for backward compatibility.
        """
        logger.debug("previewLoop() - starting preview acquisition")
        self.beginAcquisition(is_preview=True)

    @Slot()
    def previewConfiguredRepetitions(self):
        """Preview without replacing the configured repetition count."""
        self.beginAcquisition(is_preview=True, continuous_preview=False)

    @Slot()
    @trace_action
    def projChanged(self):
        with preview_presenter(self) as workflow:
            return workflow.projChanged()

    def finalizeAcquisition(self):
        managed = getattr(self, "_managed_scan", None)
        if isinstance(managed, ManagedScan):
            managed.detector_finished()
            return
        with acquisition_presenter(self) as workflow:
            return workflow.finalizeAcquisition()

    @staticmethod
    def _gui_config_for_h5(configuration):
        """
        Write GUI metadata with the legacy public H5 keys.

        Python-side names now distinguish SPAD-specific settings from the MCS
        manager, but existing H5 readers expect these original attribute names.
        """
        return legacy_gui_metadata(configuration, spad_array_model=DETECTOR_SPAD_ARRAY)

    @Slot()
    @trace_action
    def cmd_filename_ttm(self):
        """
        call the dialog for setting the filename for the TTM data receiver
        """
        dialog = QFileDialog(self)
        dialog.setFileMode(QFileDialog.Directory)
        if dialog.exec_():
            self.ui.lineEdit_destinationfolder.setText(dialog.selectedFiles()[0])
            self.ui.lineEdit_ttm_filename.setText(dialog.selectedFiles()[0])

    def analog_before_stop(self):
        with acquisition_presenter(self) as workflow:
            return workflow.analog_before_stop()
        # time.sleep(0.2)

    @trace_action
    def stopAcquisition(self):
        with acquisition_presenter(self) as workflow:
            return workflow.stopAcquisition()

    @Slot()
    def stop(self):
        managed = getattr(self, "_managed_scan", None)
        if isinstance(managed, ManagedScan):
            if managed.cancel():
                self.ui.statusBar.showMessage("Stopping Flare before closing the detector capture.")
                return
            self._managed_scan = None
            self.ui.flare_sync_outputs.setEnabled(True)
        with acquisition_presenter(self) as workflow:
            return workflow.stop()

    def _software_trigger_can_finalize(self):
        with acquisition_presenter(self) as workflow:
            return workflow._software_trigger_can_finalize()

    def sendCmdRun(self):
        with acquisition_presenter(self) as workflow:
            return workflow.sendCmdRun()

    def sendCmdStop(self):
        with acquisition_presenter(self) as workflow:
            return workflow.sendCmdStop()

    def getPreviewImage(self, projection="xy", rgb=False):
        with preview_presenter(self) as workflow:
            return workflow.getPreviewImage(projection, rgb)

    def getPreviewFlatData(self):
        with preview_presenter(self) as workflow:
            return workflow.getPreviewFlatData()

    def getCurrentPreviewImage(self, preview_img=None):
        with preview_presenter(self) as workflow:
            return workflow.getCurrentPreviewImage(preview_img)

    def plotPreviewImage(self, img=None):
        with preview_presenter(self) as workflow:
            return workflow.plotPreviewImage(img)
    def plotCurrentImage(self):
        with preview_presenter(self) as workflow:
            return workflow.plotCurrentImage()

    @Slot()
    @trace_action
    def selectChannelSum(self):
        """
        select the sum channel
        """
        self.setSelectedChannel(-1)
        # self.plotCurrentImage()

    @Slot()
    @trace_action
    def SaveConfigurationCmd(self):
        with configuration_form(self) as workflow:
            return workflow.SaveConfigurationCmd()

    def _show_save_configuration_menu(self):
        with configuration_form(self) as workflow:
            return workflow._show_save_configuration_menu()

    def _preserved_default_fov_keys(self):
        with configuration_form(self) as workflow:
            return workflow._preserved_default_fov_keys()

    def _load_cfg_payload_if_exists(self, filecfg):
        with configuration_form(self) as workflow:
            return workflow._load_cfg_payload_if_exists(filecfg)

    def _preserve_default_fov_settings(self, configuration, filecfg):
        with configuration_form(self) as workflow:
            return workflow._preserve_default_fov_settings(configuration, filecfg)

    @Slot()
    def SaveConfiguration(
        self,
        preserve_default_fov=False,
        save_plugins=False,
        plugin_names=None,
        make_permanent=None,
    ):
        with configuration_form(self) as workflow:
            return workflow.SaveConfiguration(preserve_default_fov, save_plugins, plugin_names, make_permanent)

    @Slot()
    @trace_action
    def LoadConfigurationCmd(self):
        with configuration_form(self) as workflow:
            return workflow.LoadConfigurationCmd()

    @Slot()
    def LoadConfiguration(self, filecfg=""):
        with configuration_form(self) as workflow:
            return workflow.LoadConfiguration(filecfg)

    @Slot()
    @trace_action
    def openLogFolder(self):
        folder = default_log_dir().resolve()
        try:
            folder.mkdir(parents=True, exist_ok=True)
            if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder))):
                raise OSError(f"The desktop could not open {folder}")
        except OSError as error:
            logger.exception("Could not open log folder %s", folder)
            QMessageBox.warning(self, "Open log folder", str(error))

    @Slot()
    @trace_action
    def openInExplorer(self):
        folder_path = os.path.abspath((self.ui.lineEdit_destinationfolder.text().replace("/","\\")))
        logger.debug(folder_path)
        url = QUrl.fromLocalFile(folder_path)
        QDesktopServices.openUrl(url)

    def script_plot_fingerprint(self, fingerprint):
        """
        plot the fingerprint, handle for scripts
        """
        self.fingerprint_widget.setImage(fingerprint.T)

    def script_plot_shiftvector(self, sv=None):
        """
        plot the shift vector, handle for scripts
        """
        if sv is not None:
            if hasattr(self, "panorama_marker_text"):
                for i in self.panorama_marker_text:
                    self.im_plugin_plot_item.removeItem(i)
            self.panorama_marker_text = []

            if hasattr(self, "panorama_marker"):
                self.panorama_marker.clear()
            self.panorama_marker = pg.ScatterPlotItem()

            self.im_plugin_plot_item.addItem(self.panorama_marker)

            for n, (x, y) in enumerate(sv.tolist()):
                self.panorama_marker.addPoints(
                    x=[
                        x,
                    ],
                    y=[
                        y,
                    ],
                    pen="w",
                    brush="w",
                    size=3,
                    symbol="o",
                )
                self.panorama_marker_text.append(pg.TextItem("%d" % n))
                self.im_plugin_plot_item.addItem(self.panorama_marker_text[-1])
                self.panorama_marker_text[-1].setPos(x * 1.0, y * 1.0)
                print("%d\t%f\t%f" % (n, x, y))
            self.ui.dockWidget_pluginImage.raise_()
        else:
            if hasattr(self, "panorama_marker_text"):
                for i in self.panorama_marker_text:
                    self.im_plugin_plot_item.removeItem(i)
            self.panorama_marker_text = []

            if hasattr(self, "panorama_marker"):
                self.panorama_marker.clear()

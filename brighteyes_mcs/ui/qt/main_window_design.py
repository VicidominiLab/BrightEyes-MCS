# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'main_window_design.ui'
##
## Created by: Qt User Interface Compiler version 6.11.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QCheckBox, QComboBox,
    QDockWidget, QDoubleSpinBox, QGridLayout, QGroupBox,
    QHBoxLayout, QHeaderView, QLabel, QLayout,
    QLineEdit, QListWidget, QListWidgetItem, QMainWindow,
    QPlainTextEdit, QProgressBar, QPushButton, QRadioButton,
    QScrollArea, QSizePolicy, QSpacerItem, QSpinBox,
    QStatusBar, QTabWidget, QTableWidget, QTableWidgetItem,
    QTextEdit, QToolButton, QTreeView, QVBoxLayout,
    QWidget)

from .scispinbox import sciSpinBox
from .support import ElidedComboBox
from brighteyes_mcs.ui.qt.tag_signal_preview import TagSignalPreview

class Ui_MainWindowDesign(object):
    def setupUi(self, MainWindowDesign):
        if not MainWindowDesign.objectName():
            MainWindowDesign.setObjectName(u"MainWindowDesign")
        MainWindowDesign.resize(1921, 2079)
        self.centralwidget = QWidget(MainWindowDesign)
        self.centralwidget.setObjectName(u"centralwidget")
        self.gridLayout_2 = QGridLayout(self.centralwidget)
        self.gridLayout_2.setObjectName(u"gridLayout_2")
        self.gridLayout_11 = QGridLayout()
        self.gridLayout_11.setObjectName(u"gridLayout_11")
        self.tabWidget = QTabWidget(self.centralwidget)
        self.tabWidget.setObjectName(u"tabWidget")
        self.tabWidget.setMovable(True)
        self.tab_preview = QWidget()
        self.tab_preview.setObjectName(u"tab_preview")
        self.gridLayout_32 = QGridLayout(self.tab_preview)
        self.gridLayout_32.setObjectName(u"gridLayout_32")
        self.gridLayout_im = QGridLayout()
        self.gridLayout_im.setObjectName(u"gridLayout_im")
        self.verticalSpacer_5 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_im.addItem(self.verticalSpacer_5, 0, 0, 1, 1)

        self.gridLayout_4 = QGridLayout()
        self.gridLayout_4.setObjectName(u"gridLayout_4")
        self.comboBox_view_projection = QComboBox(self.tab_preview)
        self.comboBox_view_projection.addItem("")
        self.comboBox_view_projection.addItem("")
        self.comboBox_view_projection.addItem("")
        self.comboBox_view_projection.addItem("")
        self.comboBox_view_projection.addItem("")
        self.comboBox_view_projection.addItem("")
        self.comboBox_view_projection.setObjectName(u"comboBox_view_projection")

        self.gridLayout_4.addWidget(self.comboBox_view_projection, 0, 3, 1, 1)

        self.checkBox_autoscale_img = QCheckBox(self.tab_preview)
        self.checkBox_autoscale_img.setObjectName(u"checkBox_autoscale_img")
        self.checkBox_autoscale_img.setChecked(True)

        self.gridLayout_4.addWidget(self.checkBox_autoscale_img, 2, 0, 1, 1)

        self.checkBox_gridOverImage = QCheckBox(self.tab_preview)
        self.checkBox_gridOverImage.setObjectName(u"checkBox_gridOverImage")

        self.gridLayout_4.addWidget(self.checkBox_gridOverImage, 2, 1, 1, 1)

        self.label_plot_ch = QLabel(self.tab_preview)
        self.label_plot_ch.setObjectName(u"label_plot_ch")

        self.gridLayout_4.addWidget(self.label_plot_ch, 2, 2, 1, 1)

        self.comboBox_plot_channel = QComboBox(self.tab_preview)
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.addItem("")
        self.comboBox_plot_channel.setObjectName(u"comboBox_plot_channel")
        self.comboBox_plot_channel.setEditable(True)

        self.gridLayout_4.addWidget(self.comboBox_plot_channel, 2, 3, 1, 1)

        self.pushButton_autoresize_img = QPushButton(self.tab_preview)
        self.pushButton_autoresize_img.setObjectName(u"pushButton_autoresize_img")

        self.gridLayout_4.addWidget(self.pushButton_autoresize_img, 0, 1, 1, 1)

        self.label_60 = QLabel(self.tab_preview)
        self.label_60.setObjectName(u"label_60")

        self.gridLayout_4.addWidget(self.label_60, 0, 2, 1, 1)

        self.checkBox_invertPreviewCtrl = QCheckBox(self.tab_preview)
        self.checkBox_invertPreviewCtrl.setObjectName(u"checkBox_invertPreviewCtrl")

        self.gridLayout_4.addWidget(self.checkBox_invertPreviewCtrl, 0, 0, 1, 1)

        self.horizontalSpacer_13 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_4.addItem(self.horizontalSpacer_13, 0, 4, 1, 1)

        self.label_106 = QLabel(self.tab_preview)
        self.label_106.setObjectName(u"label_106")
        font = QFont()
        font.setPointSize(8)
        self.label_106.setFont(font)

        self.gridLayout_4.addWidget(self.label_106, 0, 5, 1, 1)

        self.label_107 = QLabel(self.tab_preview)
        self.label_107.setObjectName(u"label_107")
        self.label_107.setFont(font)

        self.gridLayout_4.addWidget(self.label_107, 2, 5, 1, 1)


        self.gridLayout_im.addLayout(self.gridLayout_4, 2, 0, 1, 1)


        self.gridLayout_32.addLayout(self.gridLayout_im, 0, 1, 1, 1)

        self.tabWidget.addTab(self.tab_preview, "")
        self.tab_fcs = QWidget()
        self.tab_fcs.setObjectName(u"tab_fcs")
        self.gridLayout_39 = QGridLayout(self.tab_fcs)
        self.gridLayout_39.setObjectName(u"gridLayout_39")
        self.gridLayout_44 = QGridLayout()
        self.gridLayout_44.setObjectName(u"gridLayout_44")
        self.horizontalSpacer_8 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_44.addItem(self.horizontalSpacer_8, 0, 4, 1, 1)

        self.pushButton_13 = QPushButton(self.tab_fcs)
        self.pushButton_13.setObjectName(u"pushButton_13")

        self.gridLayout_44.addWidget(self.pushButton_13, 0, 5, 2, 1)

        self.pushButton_copyPositionsMarkersFCS = QPushButton(self.tab_fcs)
        self.pushButton_copyPositionsMarkersFCS.setObjectName(u"pushButton_copyPositionsMarkersFCS")

        self.gridLayout_44.addWidget(self.pushButton_copyPositionsMarkersFCS, 1, 2, 1, 1)

        self.pushButton_copyPositionsMarkers = QPushButton(self.tab_fcs)
        self.pushButton_copyPositionsMarkers.setObjectName(u"pushButton_copyPositionsMarkers")

        self.gridLayout_44.addWidget(self.pushButton_copyPositionsMarkers, 0, 2, 1, 1)

        self.pushButton_currentConfToBatch = QPushButton(self.tab_fcs)
        self.pushButton_currentConfToBatch.setObjectName(u"pushButton_currentConfToBatch")

        self.gridLayout_44.addWidget(self.pushButton_currentConfToBatch, 0, 1, 1, 1)

        self.pushButton_currentConfToBatchFCS = QPushButton(self.tab_fcs)
        self.pushButton_currentConfToBatchFCS.setObjectName(u"pushButton_currentConfToBatchFCS")

        self.gridLayout_44.addWidget(self.pushButton_currentConfToBatchFCS, 1, 1, 1, 1)

        self.label_103 = QLabel(self.tab_fcs)
        self.label_103.setObjectName(u"label_103")

        self.gridLayout_44.addWidget(self.label_103, 1, 3, 1, 1)


        self.gridLayout_39.addLayout(self.gridLayout_44, 0, 0, 1, 1)

        self.tableWidget = QTableWidget(self.tab_fcs)
        self.tableWidget.setObjectName(u"tableWidget")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Minimum)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.tableWidget.sizePolicy().hasHeightForWidth())
        self.tableWidget.setSizePolicy(sizePolicy)
        font1 = QFont()
        font1.setFamilies([u"MS Shell Dlg 2"])
        font1.setPointSize(8)
        self.tableWidget.setFont(font1)
        self.tableWidget.setRowCount(0)
        self.tableWidget.setColumnCount(0)
        self.tableWidget.horizontalHeader().setMinimumSectionSize(21)
        self.tableWidget.verticalHeader().setDefaultSectionSize(21)

        self.gridLayout_39.addWidget(self.tableWidget, 2, 0, 1, 1)

        self.gridLayout_FCS = QGridLayout()
        self.gridLayout_FCS.setObjectName(u"gridLayout_FCS")
        self.gridLayout_FCS.setSizeConstraint(QLayout.SizeConstraint.SetMaximumSize)

        self.gridLayout_39.addLayout(self.gridLayout_FCS, 4, 0, 1, 1)

        self.gridLayout_40 = QGridLayout()
        self.gridLayout_40.setObjectName(u"gridLayout_40")
        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalSpacer_3 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_2.addItem(self.horizontalSpacer_3)

        self.label_68 = QLabel(self.tab_fcs)
        self.label_68.setObjectName(u"label_68")

        self.horizontalLayout_2.addWidget(self.label_68)

        self.label_69 = QLabel(self.tab_fcs)
        self.label_69.setObjectName(u"label_69")

        self.horizontalLayout_2.addWidget(self.label_69)

        self.spinBox_FCSbins = QSpinBox(self.tab_fcs)
        self.spinBox_FCSbins.setObjectName(u"spinBox_FCSbins")
        self.spinBox_FCSbins.setMinimum(1)
        self.spinBox_FCSbins.setMaximum(30)
        self.spinBox_FCSbins.setValue(20)

        self.horizontalLayout_2.addWidget(self.spinBox_FCSbins)

        self.pushButton_FCS_reset = QPushButton(self.tab_fcs)
        self.pushButton_FCS_reset.setObjectName(u"pushButton_FCS_reset")

        self.horizontalLayout_2.addWidget(self.pushButton_FCS_reset)


        self.gridLayout_40.addLayout(self.horizontalLayout_2, 4, 0, 1, 1)

        self.progressBar_batch = QProgressBar(self.tab_fcs)
        self.progressBar_batch.setObjectName(u"progressBar_batch")
        self.progressBar_batch.setEnabled(False)
        self.progressBar_batch.setValue(0)

        self.gridLayout_40.addWidget(self.progressBar_batch, 0, 0, 1, 1)

        self.pushButton_12 = QPushButton(self.tab_fcs)
        self.pushButton_12.setObjectName(u"pushButton_12")

        self.gridLayout_40.addWidget(self.pushButton_12, 2, 1, 1, 1)

        self.label_batch = QLabel(self.tab_fcs)
        self.label_batch.setObjectName(u"label_batch")

        self.gridLayout_40.addWidget(self.label_batch, 2, 0, 1, 1)

        self.pushButton_startBatchFCS = QPushButton(self.tab_fcs)
        self.pushButton_startBatchFCS.setObjectName(u"pushButton_startBatchFCS")

        self.gridLayout_40.addWidget(self.pushButton_startBatchFCS, 0, 1, 1, 1)

        self.checkBox_fcs_preview = QCheckBox(self.tab_fcs)
        self.checkBox_fcs_preview.setObjectName(u"checkBox_fcs_preview")

        self.gridLayout_40.addWidget(self.checkBox_fcs_preview, 4, 1, 1, 1)


        self.gridLayout_39.addLayout(self.gridLayout_40, 3, 0, 1, 1)

        self.tabWidget.addTab(self.tab_fcs, "")
        self.tab_statusmonitor = QWidget()
        self.tab_statusmonitor.setObjectName(u"tab_statusmonitor")
        self.gridLayout = QGridLayout(self.tab_statusmonitor)
        self.gridLayout.setObjectName(u"gridLayout")
        self.checkBox_updateStatus = QCheckBox(self.tab_statusmonitor)
        self.checkBox_updateStatus.setObjectName(u"checkBox_updateStatus")
        self.checkBox_updateStatus.setChecked(False)

        self.gridLayout.addWidget(self.checkBox_updateStatus, 0, 0, 1, 1)

        self.horizontalSpacer_11 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout.addItem(self.horizontalSpacer_11, 0, 1, 1, 1)

        self.tabWidget_circular = QTabWidget(self.tab_statusmonitor)
        self.tabWidget_circular.setObjectName(u"tabWidget_circular")
        self.tab_10 = QWidget()
        self.tab_10.setObjectName(u"tab_10")
        self.gridLayout_10 = QGridLayout(self.tab_10)
        self.gridLayout_10.setObjectName(u"gridLayout_10")
        self.treeView = QTreeView(self.tab_10)
        self.treeView.setObjectName(u"treeView")

        self.gridLayout_10.addWidget(self.treeView, 0, 0, 1, 1)

        self.tabWidget_circular.addTab(self.tab_10, "")
        self.tab_11 = QWidget()
        self.tab_11.setObjectName(u"tab_11")
        self.gridLayout_31 = QGridLayout(self.tab_11)
        self.gridLayout_31.setObjectName(u"gridLayout_31")
        self.treeView_2 = QTreeView(self.tab_11)
        self.treeView_2.setObjectName(u"treeView_2")

        self.gridLayout_31.addWidget(self.treeView_2, 0, 0, 1, 1)

        self.tabWidget_circular.addTab(self.tab_11, "")
        self.tab_3 = QWidget()
        self.tab_3.setObjectName(u"tab_3")
        self.gridLayout_34 = QGridLayout(self.tab_3)
        self.gridLayout_34.setObjectName(u"gridLayout_34")
        self.treeView_3 = QTreeView(self.tab_3)
        self.treeView_3.setObjectName(u"treeView_3")

        self.gridLayout_34.addWidget(self.treeView_3, 0, 0, 1, 1)

        self.tabWidget_circular.addTab(self.tab_3, "")
        self.tab_4 = QWidget()
        self.tab_4.setObjectName(u"tab_4")
        self.gridLayout_50 = QGridLayout(self.tab_4)
        self.gridLayout_50.setObjectName(u"gridLayout_50")
        self.pushButton_updateCircularView = QPushButton(self.tab_4)
        self.pushButton_updateCircularView.setObjectName(u"pushButton_updateCircularView")

        self.gridLayout_50.addWidget(self.pushButton_updateCircularView, 0, 0, 1, 1)

        self.gridLayout_circularPreview = QGridLayout()
        self.gridLayout_circularPreview.setObjectName(u"gridLayout_circularPreview")

        self.gridLayout_50.addLayout(self.gridLayout_circularPreview, 1, 0, 1, 1)

        self.tabWidget_circular.addTab(self.tab_4, "")
        self.tab_monitor = QWidget()
        self.tab_monitor.setObjectName(u"tab_monitor")
        self.gridLayout_monitor = QGridLayout(self.tab_monitor)
        self.gridLayout_monitor.setObjectName(u"gridLayout_monitor")
        self.pushButton_resetMonitor = QPushButton(self.tab_monitor)
        self.pushButton_resetMonitor.setObjectName(u"pushButton_resetMonitor")

        self.gridLayout_monitor.addWidget(self.pushButton_resetMonitor, 0, 0, 1, 1)

        self.horizontalSpacer_monitor = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_monitor.addItem(self.horizontalSpacer_monitor, 0, 1, 1, 1)

        self.gridLayout_monitorPlot = QGridLayout()
        self.gridLayout_monitorPlot.setObjectName(u"gridLayout_monitorPlot")

        self.gridLayout_monitor.addLayout(self.gridLayout_monitorPlot, 1, 0, 1, 2)

        self.tabWidget_circular.addTab(self.tab_monitor, "")

        self.gridLayout.addWidget(self.tabWidget_circular, 1, 0, 1, 2)

        self.tabWidget.addTab(self.tab_statusmonitor, "")
        self.tab_terminal = QWidget()
        self.tab_terminal.setObjectName(u"tab_terminal")
        self.gridLayout_56 = QGridLayout(self.tab_terminal)
        self.gridLayout_56.setObjectName(u"gridLayout_56")
        self.gridLayout_Terminal = QGridLayout()
        self.gridLayout_Terminal.setObjectName(u"gridLayout_Terminal")

        self.gridLayout_56.addLayout(self.gridLayout_Terminal, 0, 0, 1, 1)

        self.tabWidget.addTab(self.tab_terminal, "")
        self.tab_config = QWidget()
        self.tab_config.setObjectName(u"tab_config")
        self.gridLayout_config = QGridLayout(self.tab_config)
        self.gridLayout_config.setObjectName(u"gridLayout_config")
        self.gridLayout_37 = QGridLayout()
        self.gridLayout_37.setObjectName(u"gridLayout_37")
        self.tabWidget_2 = QTabWidget(self.tab_config)
        self.tabWidget_2.setObjectName(u"tabWidget_2")
        self.tab_7 = QWidget()
        self.tab_7.setObjectName(u"tab_7")
        self.gridLayout_102 = QGridLayout(self.tab_7)
        self.gridLayout_102.setObjectName(u"gridLayout_102")
        self.gridLayout_101 = QGridLayout()
        self.gridLayout_101.setObjectName(u"gridLayout_101")
        self.pushButton_openLogFolder = QPushButton(self.tab_7)
        self.pushButton_openLogFolder.setObjectName(u"pushButton_openLogFolder")

        self.gridLayout_101.addWidget(self.pushButton_openLogFolder, 4, 2, 1, 1)

        self.pushButton_systemProfile = QPushButton(self.tab_7)
        self.pushButton_systemProfile.setObjectName(u"pushButton_systemProfile")

        self.gridLayout_101.addWidget(self.pushButton_systemProfile, 3, 2, 1, 1)

        self.label_75 = QLabel(self.tab_7)
        self.label_75.setObjectName(u"label_75")

        self.gridLayout_101.addWidget(self.label_75, 0, 0, 1, 1)

        self.label_67 = QLabel(self.tab_7)
        self.label_67.setObjectName(u"label_67")

        self.gridLayout_101.addWidget(self.label_67, 3, 0, 1, 1)

        self.label_loadedcfg = QLabel(self.tab_7)
        self.label_loadedcfg.setObjectName(u"label_loadedcfg")

        self.gridLayout_101.addWidget(self.label_loadedcfg, 2, 1, 1, 1)

        self.label_88 = QLabel(self.tab_7)
        self.label_88.setObjectName(u"label_88")

        self.gridLayout_101.addWidget(self.label_88, 2, 0, 1, 1)

        self.pushButton_loadCfg = QPushButton(self.tab_7)
        self.pushButton_loadCfg.setObjectName(u"pushButton_loadCfg")

        self.gridLayout_101.addWidget(self.pushButton_loadCfg, 0, 2, 1, 1)

        self.label_81 = QLabel(self.tab_7)
        self.label_81.setObjectName(u"label_81")

        self.gridLayout_101.addWidget(self.label_81, 1, 0, 1, 1)

        self.verticalSpacer_21 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_101.addItem(self.verticalSpacer_21, 5, 0, 1, 1)

        self.pushButton_saveCfg = QPushButton(self.tab_7)
        self.pushButton_saveCfg.setObjectName(u"pushButton_saveCfg")

        self.gridLayout_101.addWidget(self.pushButton_saveCfg, 1, 2, 1, 1)

        self.lineEdit_configurationfile = QLineEdit(self.tab_7)
        self.lineEdit_configurationfile.setObjectName(u"lineEdit_configurationfile")

        self.gridLayout_101.addWidget(self.lineEdit_configurationfile, 3, 1, 1, 1)


        self.gridLayout_102.addLayout(self.gridLayout_101, 0, 0, 1, 1)

        self.tabWidget_2.addTab(self.tab_7, "")
        self.tab_2 = QWidget()
        self.tab_2.setObjectName(u"tab_2")
        self.verticalLayout_fpga_backends = QVBoxLayout(self.tab_2)
        self.verticalLayout_fpga_backends.setObjectName(u"verticalLayout_fpga_backends")
        self.tabWidget_fpga_backends = QTabWidget(self.tab_2)
        self.tabWidget_fpga_backends.setObjectName(u"tabWidget_fpga_backends")
        self.tab_fpga_ni = QWidget()
        self.tab_fpga_ni.setObjectName(u"tab_fpga_ni")
        self.gridLayout_36 = QGridLayout(self.tab_fpga_ni)
        self.gridLayout_36.setObjectName(u"gridLayout_36")
        self.groupBox_22 = QGroupBox(self.tab_fpga_ni)
        self.groupBox_22.setObjectName(u"groupBox_22")
        self.gridLayout_99 = QGridLayout(self.groupBox_22)
        self.gridLayout_99.setObjectName(u"gridLayout_99")
        self.gridLayout_24 = QGridLayout()
        self.gridLayout_24.setObjectName(u"gridLayout_24")
        self.label_92 = QLabel(self.groupBox_22)
        self.label_92.setObjectName(u"label_92")

        self.gridLayout_24.addWidget(self.label_92, 12, 0, 1, 1)

        self.pushButton_FPGA2_file_selection = QPushButton(self.groupBox_22)
        self.pushButton_FPGA2_file_selection.setObjectName(u"pushButton_FPGA2_file_selection")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.pushButton_FPGA2_file_selection.sizePolicy().hasHeightForWidth())
        self.pushButton_FPGA2_file_selection.setSizePolicy(sizePolicy1)

        self.gridLayout_24.addWidget(self.pushButton_FPGA2_file_selection, 10, 2, 1, 1)

        self.lineEdit_fpga2bitfile = QLineEdit(self.groupBox_22)
        self.lineEdit_fpga2bitfile.setObjectName(u"lineEdit_fpga2bitfile")

        self.gridLayout_24.addWidget(self.lineEdit_fpga2bitfile, 10, 1, 1, 1)

        self.label_66 = QLabel(self.groupBox_22)
        self.label_66.setObjectName(u"label_66")

        self.gridLayout_24.addWidget(self.label_66, 7, 0, 1, 1)

        self.label_91 = QLabel(self.groupBox_22)
        self.label_91.setObjectName(u"label_91")

        self.gridLayout_24.addWidget(self.label_91, 10, 0, 1, 1)

        self.lineEdit_ni_addr = QLineEdit(self.groupBox_22)
        self.lineEdit_ni_addr.setObjectName(u"lineEdit_ni_addr")

        self.gridLayout_24.addWidget(self.lineEdit_ni_addr, 7, 1, 1, 1)

        self.label_122 = QLabel(self.groupBox_22)
        self.label_122.setObjectName(u"label_122")

        self.gridLayout_24.addWidget(self.label_122, 6, 0, 1, 1)

        self.pushButton_FPGA_file_selection = QPushButton(self.groupBox_22)
        self.pushButton_FPGA_file_selection.setObjectName(u"pushButton_FPGA_file_selection")
        sizePolicy1.setHeightForWidth(self.pushButton_FPGA_file_selection.sizePolicy().hasHeightForWidth())
        self.pushButton_FPGA_file_selection.setSizePolicy(sizePolicy1)

        self.gridLayout_24.addWidget(self.pushButton_FPGA_file_selection, 5, 2, 1, 1)

        self.lineEdit_fpgabitfile = QLineEdit(self.groupBox_22)
        self.lineEdit_fpgabitfile.setObjectName(u"lineEdit_fpgabitfile")

        self.gridLayout_24.addWidget(self.lineEdit_fpgabitfile, 5, 1, 1, 1)

        self.label_65 = QLabel(self.groupBox_22)
        self.label_65.setObjectName(u"label_65")

        self.gridLayout_24.addWidget(self.label_65, 5, 0, 1, 1)

        self.lineEdit_ni2addr = QLineEdit(self.groupBox_22)
        self.lineEdit_ni2addr.setObjectName(u"lineEdit_ni2addr")

        self.gridLayout_24.addWidget(self.lineEdit_ni2addr, 12, 1, 1, 1)

        self.label_98 = QLabel(self.groupBox_22)
        self.label_98.setObjectName(u"label_98")

        self.gridLayout_24.addWidget(self.label_98, 9, 0, 1, 1)

        self.label_123 = QLabel(self.groupBox_22)
        self.label_123.setObjectName(u"label_123")

        self.gridLayout_24.addWidget(self.label_123, 11, 0, 1, 1)

        self.label_bitfile_signature = QLabel(self.groupBox_22)
        self.label_bitfile_signature.setObjectName(u"label_bitfile_signature")

        self.gridLayout_24.addWidget(self.label_bitfile_signature, 6, 1, 1, 1)

        self.label_bitfile_signature_2 = QLabel(self.groupBox_22)
        self.label_bitfile_signature_2.setObjectName(u"label_bitfile_signature_2")

        self.gridLayout_24.addWidget(self.label_bitfile_signature_2, 11, 1, 1, 1)

        self.horizontalSpacer_24 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_24.addItem(self.horizontalSpacer_24, 8, 1, 1, 1)


        self.gridLayout_99.addLayout(self.gridLayout_24, 0, 0, 1, 1)


        self.gridLayout_36.addWidget(self.groupBox_22, 0, 0, 1, 1)

        self.verticalSpacer_22 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_36.addItem(self.verticalSpacer_22, 2, 0, 1, 1)

        self.groupBox_23 = QGroupBox(self.tab_fpga_ni)
        self.groupBox_23.setObjectName(u"groupBox_23")
        self.gridLayout_104 = QGridLayout(self.groupBox_23)
        self.gridLayout_104.setObjectName(u"gridLayout_104")
        self.gridLayout_103 = QGridLayout()
        self.gridLayout_103.setObjectName(u"gridLayout_103")
        self.label_79 = QLabel(self.groupBox_23)
        self.label_79.setObjectName(u"label_79")

        self.gridLayout_103.addWidget(self.label_79, 6, 0, 1, 1)

        self.spinBox_fifo_prebuffer_length = QSpinBox(self.groupBox_23)
        self.spinBox_fifo_prebuffer_length.setObjectName(u"spinBox_fifo_prebuffer_length")
        self.spinBox_fifo_prebuffer_length.setMaximum(10000000)
        self.spinBox_fifo_prebuffer_length.setValue(24000)

        self.gridLayout_103.addWidget(self.spinBox_fifo_prebuffer_length, 3, 1, 1, 1)

        self.label_63 = QLabel(self.groupBox_23)
        self.label_63.setObjectName(u"label_63")

        self.gridLayout_103.addWidget(self.label_63, 5, 0, 1, 1)

        self.label_preview_buffer_capacity_samples = QLabel(self.groupBox_23)
        self.label_preview_buffer_capacity_samples.setObjectName(u"label_preview_buffer_capacity_samples")

        self.gridLayout_103.addWidget(self.label_preview_buffer_capacity_samples, 6, 1, 1, 1)

        self.spinBox_requested_fifo_depth = QSpinBox(self.groupBox_23)
        self.spinBox_requested_fifo_depth.setObjectName(u"spinBox_requested_fifo_depth")
        self.spinBox_requested_fifo_depth.setMaximum(20000000)
        self.spinBox_requested_fifo_depth.setValue(200000)

        self.gridLayout_103.addWidget(self.spinBox_requested_fifo_depth, 0, 1, 1, 1)

        self.label_last_preprocessed_size = QLabel(self.groupBox_23)
        self.label_last_preprocessed_size.setObjectName(u"label_last_preprocessed_size")

        self.gridLayout_103.addWidget(self.label_last_preprocessed_size, 4, 1, 1, 1)

        self.label_64 = QLabel(self.groupBox_23)
        self.label_64.setObjectName(u"label_64")

        self.gridLayout_103.addWidget(self.label_64, 1, 0, 1, 1)

        self.label_97 = QLabel(self.groupBox_23)
        self.label_97.setObjectName(u"label_97")

        self.gridLayout_103.addWidget(self.label_97, 8, 0, 1, 1)

        self.label_78 = QLabel(self.groupBox_23)
        self.label_78.setObjectName(u"label_78")

        self.gridLayout_103.addWidget(self.label_78, 2, 0, 1, 1)

        self.spinBox_preview_buffer_samples = QSpinBox(self.groupBox_23)
        self.spinBox_preview_buffer_samples.setObjectName(u"spinBox_preview_buffer_samples")
        self.spinBox_preview_buffer_samples.setMaximum(1000000)
        self.spinBox_preview_buffer_samples.setValue(30000)

        self.gridLayout_103.addWidget(self.spinBox_preview_buffer_samples, 5, 1, 1, 1)

        self.label_62 = QLabel(self.groupBox_23)
        self.label_62.setObjectName(u"label_62")

        self.gridLayout_103.addWidget(self.label_62, 0, 0, 1, 1)

        self.label_96 = QLabel(self.groupBox_23)
        self.label_96.setObjectName(u"label_96")

        self.gridLayout_103.addWidget(self.label_96, 7, 0, 1, 1)

        self.label_89 = QLabel(self.groupBox_23)
        self.label_89.setObjectName(u"label_89")

        self.gridLayout_103.addWidget(self.label_89, 4, 0, 1, 1)

        self.label_90 = QLabel(self.groupBox_23)
        self.label_90.setObjectName(u"label_90")

        self.gridLayout_103.addWidget(self.label_90, 3, 0, 1, 1)

        self.label_fifo_last_pkt_size = QLabel(self.groupBox_23)
        self.label_fifo_last_pkt_size.setObjectName(u"label_fifo_last_pkt_size")

        self.gridLayout_103.addWidget(self.label_fifo_last_pkt_size, 2, 1, 1, 1)

        self.label_95 = QLabel(self.groupBox_23)
        self.label_95.setObjectName(u"label_95")

        self.gridLayout_103.addWidget(self.label_95, 9, 0, 1, 1)

        self.spinBox_fifo_timeout = QSpinBox(self.groupBox_23)
        self.spinBox_fifo_timeout.setObjectName(u"spinBox_fifo_timeout")
        self.spinBox_fifo_timeout.setMaximum(1000000)
        self.spinBox_fifo_timeout.setValue(10000)

        self.gridLayout_103.addWidget(self.spinBox_fifo_timeout, 7, 1, 1, 1)

        self.checkBox_DummyData = QCheckBox(self.groupBox_23)
        self.checkBox_DummyData.setObjectName(u"checkBox_DummyData")

        self.gridLayout_103.addWidget(self.checkBox_DummyData, 8, 1, 1, 1)

        self.comboBox_fifobackend = QComboBox(self.groupBox_23)
        self.comboBox_fifobackend.addItem("")
        self.comboBox_fifobackend.addItem("")
        self.comboBox_fifobackend.setObjectName(u"comboBox_fifobackend")

        self.gridLayout_103.addWidget(self.comboBox_fifobackend, 9, 1, 1, 1)

        self.label_configured_fifo_depth = QLabel(self.groupBox_23)
        self.label_configured_fifo_depth.setObjectName(u"label_configured_fifo_depth")

        self.gridLayout_103.addWidget(self.label_configured_fifo_depth, 1, 1, 1, 1)


        self.gridLayout_104.addLayout(self.gridLayout_103, 0, 0, 1, 1)


        self.gridLayout_36.addWidget(self.groupBox_23, 1, 0, 1, 1)

        self.tabWidget_fpga_backends.addTab(self.tab_fpga_ni, "")
        self.tab_fpga_flare = QWidget()
        self.tab_fpga_flare.setObjectName(u"tab_fpga_flare")
        self.verticalLayout_flare = QVBoxLayout(self.tab_fpga_flare)
        self.verticalLayout_flare.setObjectName(u"verticalLayout_flare")
        self.gridLayout_flare_settings = QGridLayout()
        self.gridLayout_flare_settings.setObjectName(u"gridLayout_flare_settings")
        self.label_flare_0 = QLabel(self.tab_fpga_flare)
        self.label_flare_0.setObjectName(u"label_flare_0")

        self.gridLayout_flare_settings.addWidget(self.label_flare_0, 0, 0, 1, 1)

        self.lineEdit_flare_host = QLineEdit(self.tab_fpga_flare)
        self.lineEdit_flare_host.setObjectName(u"lineEdit_flare_host")

        self.gridLayout_flare_settings.addWidget(self.lineEdit_flare_host, 0, 1, 1, 1)

        self.label_flare_1 = QLabel(self.tab_fpga_flare)
        self.label_flare_1.setObjectName(u"label_flare_1")

        self.gridLayout_flare_settings.addWidget(self.label_flare_1, 1, 0, 1, 1)

        self.spinBox_flare_port = QSpinBox(self.tab_fpga_flare)
        self.spinBox_flare_port.setObjectName(u"spinBox_flare_port")
        self.spinBox_flare_port.setMaximum(65535)
        self.spinBox_flare_port.setMinimum(1)
        self.spinBox_flare_port.setValue(8081)

        self.gridLayout_flare_settings.addWidget(self.spinBox_flare_port, 1, 1, 1, 1)

        self.label_flare_2 = QLabel(self.tab_fpga_flare)
        self.label_flare_2.setObjectName(u"label_flare_2")

        self.gridLayout_flare_settings.addWidget(self.label_flare_2, 2, 0, 1, 1)

        self.comboBox_flare_mode = QComboBox(self.tab_fpga_flare)
        self.comboBox_flare_mode.addItem("")
        self.comboBox_flare_mode.addItem("")
        self.comboBox_flare_mode.setObjectName(u"comboBox_flare_mode")

        self.gridLayout_flare_settings.addWidget(self.comboBox_flare_mode, 2, 1, 1, 1)

        self.label_flare_3 = QLabel(self.tab_fpga_flare)
        self.label_flare_3.setObjectName(u"label_flare_3")

        self.gridLayout_flare_settings.addWidget(self.label_flare_3, 3, 0, 1, 1)

        self.lineEdit_flare_bind_host = QLineEdit(self.tab_fpga_flare)
        self.lineEdit_flare_bind_host.setObjectName(u"lineEdit_flare_bind_host")

        self.gridLayout_flare_settings.addWidget(self.lineEdit_flare_bind_host, 3, 1, 1, 1)

        self.label_flare_4 = QLabel(self.tab_fpga_flare)
        self.label_flare_4.setObjectName(u"label_flare_4")

        self.gridLayout_flare_settings.addWidget(self.label_flare_4, 4, 0, 1, 1)

        self.lineEdit_flare_receiver_host = QLineEdit(self.tab_fpga_flare)
        self.lineEdit_flare_receiver_host.setObjectName(u"lineEdit_flare_receiver_host")

        self.gridLayout_flare_settings.addWidget(self.lineEdit_flare_receiver_host, 4, 1, 1, 1)

        self.label_flare_5 = QLabel(self.tab_fpga_flare)
        self.label_flare_5.setObjectName(u"label_flare_5")

        self.gridLayout_flare_settings.addWidget(self.label_flare_5, 5, 0, 1, 1)

        self.spinBox_flare_receiver_port = QSpinBox(self.tab_fpga_flare)
        self.spinBox_flare_receiver_port.setObjectName(u"spinBox_flare_receiver_port")
        self.spinBox_flare_receiver_port.setMaximum(65535)
        self.spinBox_flare_receiver_port.setValue(9000)

        self.gridLayout_flare_settings.addWidget(self.spinBox_flare_receiver_port, 5, 1, 1, 1)

        self.label_flare_6 = QLabel(self.tab_fpga_flare)
        self.label_flare_6.setObjectName(u"label_flare_6")

        self.gridLayout_flare_settings.addWidget(self.label_flare_6, 6, 0, 1, 1)

        self.spinBox_flare_packet_bins = QSpinBox(self.tab_fpga_flare)
        self.spinBox_flare_packet_bins.setObjectName(u"spinBox_flare_packet_bins")
        self.spinBox_flare_packet_bins.setMinimum(0)
        self.spinBox_flare_packet_bins.setMaximum(4096)
        self.spinBox_flare_packet_bins.setValue(0)

        self.gridLayout_flare_settings.addWidget(self.spinBox_flare_packet_bins, 6, 1, 1, 1)

        self.label_flare_7 = QLabel(self.tab_fpga_flare)
        self.label_flare_7.setObjectName(u"label_flare_7")

        self.gridLayout_flare_settings.addWidget(self.label_flare_7, 7, 0, 1, 1)

        self.doubleSpinBox_flare_buffer_seconds = QDoubleSpinBox(self.tab_fpga_flare)
        self.doubleSpinBox_flare_buffer_seconds.setObjectName(u"doubleSpinBox_flare_buffer_seconds")
        self.doubleSpinBox_flare_buffer_seconds.setMinimum(0.001000000000000)
        self.doubleSpinBox_flare_buffer_seconds.setMaximum(3600.000000000000000)
        self.doubleSpinBox_flare_buffer_seconds.setDecimals(3)
        self.doubleSpinBox_flare_buffer_seconds.setValue(0.250000000000000)

        self.gridLayout_flare_settings.addWidget(self.doubleSpinBox_flare_buffer_seconds, 7, 1, 1, 1)

        self.label_flare_8 = QLabel(self.tab_fpga_flare)
        self.label_flare_8.setObjectName(u"label_flare_8")

        self.gridLayout_flare_settings.addWidget(self.label_flare_8, 8, 0, 1, 1)

        self.doubleSpinBox_flare_timeout_seconds = QDoubleSpinBox(self.tab_fpga_flare)
        self.doubleSpinBox_flare_timeout_seconds.setObjectName(u"doubleSpinBox_flare_timeout_seconds")
        self.doubleSpinBox_flare_timeout_seconds.setMinimum(0.001000000000000)
        self.doubleSpinBox_flare_timeout_seconds.setMaximum(3600.000000000000000)
        self.doubleSpinBox_flare_timeout_seconds.setDecimals(3)
        self.doubleSpinBox_flare_timeout_seconds.setValue(2.000000000000000)

        self.gridLayout_flare_settings.addWidget(self.doubleSpinBox_flare_timeout_seconds, 8, 1, 1, 1)

        self.label_flare_9 = QLabel(self.tab_fpga_flare)
        self.label_flare_9.setObjectName(u"label_flare_9")

        self.gridLayout_flare_settings.addWidget(self.label_flare_9, 9, 0, 1, 1)

        self.doubleSpinBox_flare_http_timeout_seconds = QDoubleSpinBox(self.tab_fpga_flare)
        self.doubleSpinBox_flare_http_timeout_seconds.setObjectName(u"doubleSpinBox_flare_http_timeout_seconds")
        self.doubleSpinBox_flare_http_timeout_seconds.setMinimum(0.001000000000000)
        self.doubleSpinBox_flare_http_timeout_seconds.setMaximum(3600.000000000000000)
        self.doubleSpinBox_flare_http_timeout_seconds.setDecimals(3)
        self.doubleSpinBox_flare_http_timeout_seconds.setValue(5.000000000000000)

        self.gridLayout_flare_settings.addWidget(self.doubleSpinBox_flare_http_timeout_seconds, 9, 1, 1, 1)

        self.label_flare_reference_decimation = QLabel(self.tab_fpga_flare)
        self.label_flare_reference_decimation.setObjectName(u"label_flare_reference_decimation")

        self.gridLayout_flare_settings.addWidget(self.label_flare_reference_decimation, 10, 0, 1, 1)

        self.spinBox_flare_reference_decimation = QSpinBox(self.tab_fpga_flare)
        self.spinBox_flare_reference_decimation.setObjectName(u"spinBox_flare_reference_decimation")
        self.spinBox_flare_reference_decimation.setMinimum(1)
        self.spinBox_flare_reference_decimation.setMaximum(65535)
        self.spinBox_flare_reference_decimation.setValue(101)

        self.gridLayout_flare_settings.addWidget(self.spinBox_flare_reference_decimation, 10, 1, 1, 1)

        self.label_flare_reference_decimation_status = QLabel(self.tab_fpga_flare)
        self.label_flare_reference_decimation_status.setObjectName(u"label_flare_reference_decimation_status")
        self.label_flare_reference_decimation_status.setWordWrap(True)

        self.gridLayout_flare_settings.addWidget(self.label_flare_reference_decimation_status, 11, 0, 1, 2)

        self.label_flare_intensity_count_bits = QLabel(self.tab_fpga_flare)
        self.label_flare_intensity_count_bits.setObjectName(u"label_flare_intensity_count_bits")

        self.gridLayout_flare_settings.addWidget(self.label_flare_intensity_count_bits, 12, 0, 1, 1)

        self.comboBox_flare_intensity_count_bits = QComboBox(self.tab_fpga_flare)
        self.comboBox_flare_intensity_count_bits.addItem("")
        self.comboBox_flare_intensity_count_bits.addItem("")
        self.comboBox_flare_intensity_count_bits.addItem("")
        self.comboBox_flare_intensity_count_bits.setObjectName(u"comboBox_flare_intensity_count_bits")

        self.gridLayout_flare_settings.addWidget(self.comboBox_flare_intensity_count_bits, 12, 1, 1, 1)

        self.label_flare_dfd_count_bits = QLabel(self.tab_fpga_flare)
        self.label_flare_dfd_count_bits.setObjectName(u"label_flare_dfd_count_bits")

        self.gridLayout_flare_settings.addWidget(self.label_flare_dfd_count_bits, 13, 0, 1, 1)

        self.comboBox_flare_dfd_count_bits = QComboBox(self.tab_fpga_flare)
        self.comboBox_flare_dfd_count_bits.addItem("")
        self.comboBox_flare_dfd_count_bits.addItem("")
        self.comboBox_flare_dfd_count_bits.addItem("")
        self.comboBox_flare_dfd_count_bits.setObjectName(u"comboBox_flare_dfd_count_bits")

        self.gridLayout_flare_settings.addWidget(self.comboBox_flare_dfd_count_bits, 13, 1, 1, 1)

        self.label_flare_count_width_status = QLabel(self.tab_fpga_flare)
        self.label_flare_count_width_status.setObjectName(u"label_flare_count_width_status")
        self.label_flare_count_width_status.setWordWrap(True)

        self.gridLayout_flare_settings.addWidget(self.label_flare_count_width_status, 14, 0, 1, 2)


        self.verticalLayout_flare.addLayout(self.gridLayout_flare_settings)

        self.horizontalLayout_flare_commands = QHBoxLayout()
        self.horizontalLayout_flare_commands.setObjectName(u"horizontalLayout_flare_commands")
        self.pushButton_flare_connect = QPushButton(self.tab_fpga_flare)
        self.pushButton_flare_connect.setObjectName(u"pushButton_flare_connect")

        self.horizontalLayout_flare_commands.addWidget(self.pushButton_flare_connect)

        self.pushButton_flare_disconnect = QPushButton(self.tab_fpga_flare)
        self.pushButton_flare_disconnect.setObjectName(u"pushButton_flare_disconnect")

        self.horizontalLayout_flare_commands.addWidget(self.pushButton_flare_disconnect)

        self.pushButton_flare_status = QPushButton(self.tab_fpga_flare)
        self.pushButton_flare_status.setObjectName(u"pushButton_flare_status")

        self.horizontalLayout_flare_commands.addWidget(self.pushButton_flare_status)

        self.pushButton_flare_stop = QPushButton(self.tab_fpga_flare)
        self.pushButton_flare_stop.setObjectName(u"pushButton_flare_stop")

        self.horizontalLayout_flare_commands.addWidget(self.pushButton_flare_stop)

        self.pushButton_flare_reset = QPushButton(self.tab_fpga_flare)
        self.pushButton_flare_reset.setObjectName(u"pushButton_flare_reset")

        self.horizontalLayout_flare_commands.addWidget(self.pushButton_flare_reset)


        self.verticalLayout_flare.addLayout(self.horizontalLayout_flare_commands)

        self.label_flare_firmware = QLabel(self.tab_fpga_flare)
        self.label_flare_firmware.setObjectName(u"label_flare_firmware")
        self.label_flare_firmware.setWordWrap(True)
        self.label_flare_firmware.setTextInteractionFlags(Qt.TextSelectableByMouse)

        self.verticalLayout_flare.addWidget(self.label_flare_firmware)

        self.label_flare_status = QLabel(self.tab_fpga_flare)
        self.label_flare_status.setObjectName(u"label_flare_status")
        self.label_flare_status.setWordWrap(True)

        self.verticalLayout_flare.addWidget(self.label_flare_status)

        self.checkBox_flare_dummy = QCheckBox(self.tab_fpga_flare)
        self.checkBox_flare_dummy.setObjectName(u"checkBox_flare_dummy")

        self.verticalLayout_flare.addWidget(self.checkBox_flare_dummy)

        self.horizontalLayout_flare_debug = QHBoxLayout()
        self.horizontalLayout_flare_debug.setObjectName(u"horizontalLayout_flare_debug")
        self.lineEdit_flare_register = QLineEdit(self.tab_fpga_flare)
        self.lineEdit_flare_register.setObjectName(u"lineEdit_flare_register")

        self.horizontalLayout_flare_debug.addWidget(self.lineEdit_flare_register)

        self.lineEdit_flare_value = QLineEdit(self.tab_fpga_flare)
        self.lineEdit_flare_value.setObjectName(u"lineEdit_flare_value")

        self.horizontalLayout_flare_debug.addWidget(self.lineEdit_flare_value)

        self.pushButton_flare_read = QPushButton(self.tab_fpga_flare)
        self.pushButton_flare_read.setObjectName(u"pushButton_flare_read")

        self.horizontalLayout_flare_debug.addWidget(self.pushButton_flare_read)

        self.pushButton_flare_write = QPushButton(self.tab_fpga_flare)
        self.pushButton_flare_write.setObjectName(u"pushButton_flare_write")

        self.horizontalLayout_flare_debug.addWidget(self.pushButton_flare_write)

        self.pushButton_flare_read_all = QPushButton(self.tab_fpga_flare)
        self.pushButton_flare_read_all.setObjectName(u"pushButton_flare_read_all")

        self.horizontalLayout_flare_debug.addWidget(self.pushButton_flare_read_all)


        self.verticalLayout_flare.addLayout(self.horizontalLayout_flare_debug)

        self.tableWidget_flare_registers = QTableWidget(self.tab_fpga_flare)
        if (self.tableWidget_flare_registers.columnCount() < 6):
            self.tableWidget_flare_registers.setColumnCount(6)
        __qtablewidgetitem = QTableWidgetItem()
        self.tableWidget_flare_registers.setHorizontalHeaderItem(0, __qtablewidgetitem)
        __qtablewidgetitem1 = QTableWidgetItem()
        self.tableWidget_flare_registers.setHorizontalHeaderItem(1, __qtablewidgetitem1)
        __qtablewidgetitem2 = QTableWidgetItem()
        self.tableWidget_flare_registers.setHorizontalHeaderItem(2, __qtablewidgetitem2)
        __qtablewidgetitem3 = QTableWidgetItem()
        self.tableWidget_flare_registers.setHorizontalHeaderItem(3, __qtablewidgetitem3)
        __qtablewidgetitem4 = QTableWidgetItem()
        self.tableWidget_flare_registers.setHorizontalHeaderItem(4, __qtablewidgetitem4)
        __qtablewidgetitem5 = QTableWidgetItem()
        self.tableWidget_flare_registers.setHorizontalHeaderItem(5, __qtablewidgetitem5)
        self.tableWidget_flare_registers.setObjectName(u"tableWidget_flare_registers")
        self.tableWidget_flare_registers.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        self.verticalLayout_flare.addWidget(self.tableWidget_flare_registers)

        self.plainTextEdit_flare_log = QPlainTextEdit(self.tab_fpga_flare)
        self.plainTextEdit_flare_log.setObjectName(u"plainTextEdit_flare_log")
        self.plainTextEdit_flare_log.setReadOnly(True)
        self.plainTextEdit_flare_log.setMaximumBlockCount(1000)

        self.verticalLayout_flare.addWidget(self.plainTextEdit_flare_log)

        self.horizontalLayout_flare_log = QHBoxLayout()
        self.horizontalLayout_flare_log.setObjectName(u"horizontalLayout_flare_log")
        self.pushButton_flare_clear_log = QPushButton(self.tab_fpga_flare)
        self.pushButton_flare_clear_log.setObjectName(u"pushButton_flare_clear_log")

        self.horizontalLayout_flare_log.addWidget(self.pushButton_flare_clear_log)

        self.pushButton_flare_copy_log = QPushButton(self.tab_fpga_flare)
        self.pushButton_flare_copy_log.setObjectName(u"pushButton_flare_copy_log")

        self.horizontalLayout_flare_log.addWidget(self.pushButton_flare_copy_log)

        self.pushButton_flare_export_log = QPushButton(self.tab_fpga_flare)
        self.pushButton_flare_export_log.setObjectName(u"pushButton_flare_export_log")

        self.horizontalLayout_flare_log.addWidget(self.pushButton_flare_export_log)


        self.verticalLayout_flare.addLayout(self.horizontalLayout_flare_log)

        self.tabWidget_fpga_backends.addTab(self.tab_fpga_flare, "")

        self.verticalLayout_fpga_backends.addWidget(self.tabWidget_fpga_backends)

        self.tabWidget_2.addTab(self.tab_2, "")
        self.tab_8 = QWidget()
        self.tab_8.setObjectName(u"tab_8")
        self.gridLayout_46 = QGridLayout(self.tab_8)
        self.gridLayout_46.setObjectName(u"gridLayout_46")
        self.groupBox_tag_clock = QGroupBox(self.tab_8)
        self.groupBox_tag_clock.setObjectName(u"groupBox_tag_clock")
        self.verticalLayout_tag_outputs = QVBoxLayout(self.groupBox_tag_clock)
        self.verticalLayout_tag_outputs.setObjectName(u"verticalLayout_tag_outputs")
        self.groupBox_tag_timing = QGroupBox(self.groupBox_tag_clock)
        self.groupBox_tag_timing.setObjectName(u"groupBox_tag_timing")
        self.gridLayout_tag_clock = QGridLayout(self.groupBox_tag_timing)
        self.gridLayout_tag_clock.setObjectName(u"gridLayout_tag_clock")
        self.label_tag_x_header = QLabel(self.groupBox_tag_timing)
        self.label_tag_x_header.setObjectName(u"label_tag_x_header")
        self.label_tag_x_header.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.gridLayout_tag_clock.addWidget(self.label_tag_x_header, 0, 1, 1, 1)

        self.label_tag_y_header = QLabel(self.groupBox_tag_timing)
        self.label_tag_y_header.setObjectName(u"label_tag_y_header")
        self.label_tag_y_header.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.gridLayout_tag_clock.addWidget(self.label_tag_y_header, 0, 2, 1, 1)

        self.label_tag_z_header = QLabel(self.groupBox_tag_timing)
        self.label_tag_z_header.setObjectName(u"label_tag_z_header")
        self.label_tag_z_header.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.gridLayout_tag_clock.addWidget(self.label_tag_z_header, 0, 3, 1, 1)

        self.label_tag_clock_mode = QLabel(self.groupBox_tag_timing)
        self.label_tag_clock_mode.setObjectName(u"label_tag_clock_mode")

        self.gridLayout_tag_clock.addWidget(self.label_tag_clock_mode, 1, 0, 1, 1)

        self.label_tag_clock_duty_cycle = QLabel(self.groupBox_tag_timing)
        self.label_tag_clock_duty_cycle.setObjectName(u"label_tag_clock_duty_cycle")

        self.gridLayout_tag_clock.addWidget(self.label_tag_clock_duty_cycle, 2, 0, 1, 1)

        self.label_tag_clock_fixed_cycles = QLabel(self.groupBox_tag_timing)
        self.label_tag_clock_fixed_cycles.setObjectName(u"label_tag_clock_fixed_cycles")

        self.gridLayout_tag_clock.addWidget(self.label_tag_clock_fixed_cycles, 3, 0, 1, 1)

        self.label_tag_clock_effective = QLabel(self.groupBox_tag_timing)
        self.label_tag_clock_effective.setObjectName(u"label_tag_clock_effective")

        self.gridLayout_tag_clock.addWidget(self.label_tag_clock_effective, 4, 0, 1, 1)

        self.label_tag_clock_polarity = QLabel(self.groupBox_tag_timing)
        self.label_tag_clock_polarity.setObjectName(u"label_tag_clock_polarity")

        self.gridLayout_tag_clock.addWidget(self.label_tag_clock_polarity, 5, 0, 1, 1)

        self.comboBox_tag_clock_mode = QComboBox(self.groupBox_tag_timing)
        self.comboBox_tag_clock_mode.addItem("")
        self.comboBox_tag_clock_mode.addItem("")
        self.comboBox_tag_clock_mode.setObjectName(u"comboBox_tag_clock_mode")

        self.gridLayout_tag_clock.addWidget(self.comboBox_tag_clock_mode, 1, 1, 1, 1)

        self.doubleSpinBox_tag_clock_duty_cycle = QDoubleSpinBox(self.groupBox_tag_timing)
        self.doubleSpinBox_tag_clock_duty_cycle.setObjectName(u"doubleSpinBox_tag_clock_duty_cycle")
        self.doubleSpinBox_tag_clock_duty_cycle.setKeyboardTracking(False)
        self.doubleSpinBox_tag_clock_duty_cycle.setMaximum(100.000000000000000)
        self.doubleSpinBox_tag_clock_duty_cycle.setValue(50.000000000000000)

        self.gridLayout_tag_clock.addWidget(self.doubleSpinBox_tag_clock_duty_cycle, 2, 1, 1, 1)

        self.spinBox_tag_clock_fixed_cycles = QSpinBox(self.groupBox_tag_timing)
        self.spinBox_tag_clock_fixed_cycles.setObjectName(u"spinBox_tag_clock_fixed_cycles")
        self.spinBox_tag_clock_fixed_cycles.setEnabled(False)
        self.spinBox_tag_clock_fixed_cycles.setKeyboardTracking(False)
        self.spinBox_tag_clock_fixed_cycles.setMaximum(2147483647)
        self.spinBox_tag_clock_fixed_cycles.setValue(200)

        self.gridLayout_tag_clock.addWidget(self.spinBox_tag_clock_fixed_cycles, 3, 1, 1, 1)

        self.label_tag_clock_cycles = QLabel(self.groupBox_tag_timing)
        self.label_tag_clock_cycles.setObjectName(u"label_tag_clock_cycles")

        self.gridLayout_tag_clock.addWidget(self.label_tag_clock_cycles, 4, 1, 1, 1)

        self.comboBox_tag_y_clock_mode = QComboBox(self.groupBox_tag_timing)
        self.comboBox_tag_y_clock_mode.addItem("")
        self.comboBox_tag_y_clock_mode.addItem("")
        self.comboBox_tag_y_clock_mode.addItem("")
        self.comboBox_tag_y_clock_mode.setObjectName(u"comboBox_tag_y_clock_mode")

        self.gridLayout_tag_clock.addWidget(self.comboBox_tag_y_clock_mode, 1, 2, 1, 1)

        self.doubleSpinBox_tag_y_clock_duty_cycle = QDoubleSpinBox(self.groupBox_tag_timing)
        self.doubleSpinBox_tag_y_clock_duty_cycle.setObjectName(u"doubleSpinBox_tag_y_clock_duty_cycle")
        self.doubleSpinBox_tag_y_clock_duty_cycle.setEnabled(False)
        self.doubleSpinBox_tag_y_clock_duty_cycle.setKeyboardTracking(False)
        self.doubleSpinBox_tag_y_clock_duty_cycle.setMaximum(100.000000000000000)
        self.doubleSpinBox_tag_y_clock_duty_cycle.setValue(50.000000000000000)

        self.gridLayout_tag_clock.addWidget(self.doubleSpinBox_tag_y_clock_duty_cycle, 2, 2, 1, 1)

        self.spinBox_tag_y_clock_fixed_cycles = QSpinBox(self.groupBox_tag_timing)
        self.spinBox_tag_y_clock_fixed_cycles.setObjectName(u"spinBox_tag_y_clock_fixed_cycles")
        self.spinBox_tag_y_clock_fixed_cycles.setEnabled(False)
        self.spinBox_tag_y_clock_fixed_cycles.setKeyboardTracking(False)
        self.spinBox_tag_y_clock_fixed_cycles.setMaximum(2147483647)
        self.spinBox_tag_y_clock_fixed_cycles.setValue(200)

        self.gridLayout_tag_clock.addWidget(self.spinBox_tag_y_clock_fixed_cycles, 3, 2, 1, 1)

        self.label_tag_y_clock_cycles = QLabel(self.groupBox_tag_timing)
        self.label_tag_y_clock_cycles.setObjectName(u"label_tag_y_clock_cycles")

        self.gridLayout_tag_clock.addWidget(self.label_tag_y_clock_cycles, 4, 2, 1, 1)

        self.comboBox_tag_z_clock_mode = QComboBox(self.groupBox_tag_timing)
        self.comboBox_tag_z_clock_mode.addItem("")
        self.comboBox_tag_z_clock_mode.addItem("")
        self.comboBox_tag_z_clock_mode.addItem("")
        self.comboBox_tag_z_clock_mode.setObjectName(u"comboBox_tag_z_clock_mode")

        self.gridLayout_tag_clock.addWidget(self.comboBox_tag_z_clock_mode, 1, 3, 1, 1)

        self.doubleSpinBox_tag_z_clock_duty_cycle = QDoubleSpinBox(self.groupBox_tag_timing)
        self.doubleSpinBox_tag_z_clock_duty_cycle.setObjectName(u"doubleSpinBox_tag_z_clock_duty_cycle")
        self.doubleSpinBox_tag_z_clock_duty_cycle.setEnabled(False)
        self.doubleSpinBox_tag_z_clock_duty_cycle.setKeyboardTracking(False)
        self.doubleSpinBox_tag_z_clock_duty_cycle.setMaximum(100.000000000000000)
        self.doubleSpinBox_tag_z_clock_duty_cycle.setValue(50.000000000000000)

        self.gridLayout_tag_clock.addWidget(self.doubleSpinBox_tag_z_clock_duty_cycle, 2, 3, 1, 1)

        self.spinBox_tag_z_clock_fixed_cycles = QSpinBox(self.groupBox_tag_timing)
        self.spinBox_tag_z_clock_fixed_cycles.setObjectName(u"spinBox_tag_z_clock_fixed_cycles")
        self.spinBox_tag_z_clock_fixed_cycles.setEnabled(False)
        self.spinBox_tag_z_clock_fixed_cycles.setKeyboardTracking(False)
        self.spinBox_tag_z_clock_fixed_cycles.setMaximum(2147483647)
        self.spinBox_tag_z_clock_fixed_cycles.setValue(200)

        self.gridLayout_tag_clock.addWidget(self.spinBox_tag_z_clock_fixed_cycles, 3, 3, 1, 1)

        self.label_tag_z_clock_cycles = QLabel(self.groupBox_tag_timing)
        self.label_tag_z_clock_cycles.setObjectName(u"label_tag_z_clock_cycles")

        self.gridLayout_tag_clock.addWidget(self.label_tag_z_clock_cycles, 4, 3, 1, 1)

        self.checkBox_tag_x_clock_invert = QCheckBox(self.groupBox_tag_timing)
        self.checkBox_tag_x_clock_invert.setObjectName(u"checkBox_tag_x_clock_invert")

        self.gridLayout_tag_clock.addWidget(self.checkBox_tag_x_clock_invert, 5, 1, 1, 1)

        self.checkBox_tag_y_clock_invert = QCheckBox(self.groupBox_tag_timing)
        self.checkBox_tag_y_clock_invert.setObjectName(u"checkBox_tag_y_clock_invert")

        self.gridLayout_tag_clock.addWidget(self.checkBox_tag_y_clock_invert, 5, 2, 1, 1)

        self.checkBox_tag_z_clock_invert = QCheckBox(self.groupBox_tag_timing)
        self.checkBox_tag_z_clock_invert.setObjectName(u"checkBox_tag_z_clock_invert")

        self.gridLayout_tag_clock.addWidget(self.checkBox_tag_z_clock_invert, 5, 3, 1, 1)


        self.verticalLayout_tag_outputs.addWidget(self.groupBox_tag_timing)

        self.groupBox_tag_exclusions = QGroupBox(self.groupBox_tag_clock)
        self.groupBox_tag_exclusions.setObjectName(u"groupBox_tag_exclusions")
        self.gridLayout_tag_exclusions = QGridLayout(self.groupBox_tag_exclusions)
        self.gridLayout_tag_exclusions.setObjectName(u"gridLayout_tag_exclusions")
        self.checkBox_tag_exclude_first_x = QCheckBox(self.groupBox_tag_exclusions)
        self.checkBox_tag_exclude_first_x.setObjectName(u"checkBox_tag_exclude_first_x")

        self.gridLayout_tag_exclusions.addWidget(self.checkBox_tag_exclude_first_x, 0, 0, 1, 1)

        self.checkBox_tag_exclude_last_x = QCheckBox(self.groupBox_tag_exclusions)
        self.checkBox_tag_exclude_last_x.setObjectName(u"checkBox_tag_exclude_last_x")

        self.gridLayout_tag_exclusions.addWidget(self.checkBox_tag_exclude_last_x, 0, 1, 1, 1)

        self.checkBox_tag_exclude_first_y = QCheckBox(self.groupBox_tag_exclusions)
        self.checkBox_tag_exclude_first_y.setObjectName(u"checkBox_tag_exclude_first_y")

        self.gridLayout_tag_exclusions.addWidget(self.checkBox_tag_exclude_first_y, 1, 0, 1, 1)

        self.checkBox_tag_exclude_last_y = QCheckBox(self.groupBox_tag_exclusions)
        self.checkBox_tag_exclude_last_y.setObjectName(u"checkBox_tag_exclude_last_y")

        self.gridLayout_tag_exclusions.addWidget(self.checkBox_tag_exclude_last_y, 1, 1, 1, 1)

        self.checkBox_tag_exclude_first_y_for_x = QCheckBox(self.groupBox_tag_exclusions)
        self.checkBox_tag_exclude_first_y_for_x.setObjectName(u"checkBox_tag_exclude_first_y_for_x")

        self.gridLayout_tag_exclusions.addWidget(self.checkBox_tag_exclude_first_y_for_x, 2, 0, 1, 1)

        self.checkBox_tag_exclude_last_y_for_x = QCheckBox(self.groupBox_tag_exclusions)
        self.checkBox_tag_exclude_last_y_for_x.setObjectName(u"checkBox_tag_exclude_last_y_for_x")

        self.gridLayout_tag_exclusions.addWidget(self.checkBox_tag_exclude_last_y_for_x, 2, 1, 1, 1)


        self.verticalLayout_tag_outputs.addWidget(self.groupBox_tag_exclusions)

        self.widget_tag_signal_preview = TagSignalPreview(self.groupBox_tag_clock)
        self.widget_tag_signal_preview.setObjectName(u"widget_tag_signal_preview")

        self.verticalLayout_tag_outputs.addWidget(self.widget_tag_signal_preview)


        self.gridLayout_46.addWidget(self.groupBox_tag_clock, 7, 0, 1, 2)

        self.verticalSpacer_4 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_46.addItem(self.verticalSpacer_4, 8, 0, 1, 1)

        self.horizontalSpacer_15 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_46.addItem(self.horizontalSpacer_15, 4, 2, 1, 1)

        self.groupBox_20 = QGroupBox(self.tab_8)
        self.groupBox_20.setObjectName(u"groupBox_20")
        self.gridLayout_45 = QGridLayout(self.groupBox_20)
        self.gridLayout_45.setObjectName(u"gridLayout_45")
        self.label_16 = QLabel(self.groupBox_20)
        self.label_16.setObjectName(u"label_16")

        self.gridLayout_45.addWidget(self.label_16, 0, 0, 1, 1)

        self.gridLayout_16 = QGridLayout()
        self.gridLayout_16.setObjectName(u"gridLayout_16")
        self.spinBox_calib_x = QDoubleSpinBox(self.groupBox_20)
        self.spinBox_calib_x.setObjectName(u"spinBox_calib_x")
        self.spinBox_calib_x.setDecimals(6)
        self.spinBox_calib_x.setMinimum(-1000.000000000000000)
        self.spinBox_calib_x.setMaximum(1000.000000000000000)
        self.spinBox_calib_x.setValue(8.900000000000000)

        self.gridLayout_16.addWidget(self.spinBox_calib_x, 0, 1, 1, 1)

        self.label_19 = QLabel(self.groupBox_20)
        self.label_19.setObjectName(u"label_19")

        self.gridLayout_16.addWidget(self.label_19, 1, 2, 1, 1)

        self.label_18 = QLabel(self.groupBox_20)
        self.label_18.setObjectName(u"label_18")

        self.gridLayout_16.addWidget(self.label_18, 0, 2, 1, 1)

        self.label_6 = QLabel(self.groupBox_20)
        self.label_6.setObjectName(u"label_6")

        self.gridLayout_16.addWidget(self.label_6, 2, 0, 1, 1)

        self.label_2 = QLabel(self.groupBox_20)
        self.label_2.setObjectName(u"label_2")

        self.gridLayout_16.addWidget(self.label_2, 0, 0, 1, 1)

        self.spinBox_calib_z = QDoubleSpinBox(self.groupBox_20)
        self.spinBox_calib_z.setObjectName(u"spinBox_calib_z")
        self.spinBox_calib_z.setDecimals(6)
        self.spinBox_calib_z.setMinimum(-1000.000000000000000)
        self.spinBox_calib_z.setMaximum(1000.000000000000000)
        self.spinBox_calib_z.setValue(10.000000000000000)

        self.gridLayout_16.addWidget(self.spinBox_calib_z, 2, 1, 1, 1)

        self.label_20 = QLabel(self.groupBox_20)
        self.label_20.setObjectName(u"label_20")

        self.gridLayout_16.addWidget(self.label_20, 2, 2, 1, 1)

        self.label_5 = QLabel(self.groupBox_20)
        self.label_5.setObjectName(u"label_5")

        self.gridLayout_16.addWidget(self.label_5, 1, 0, 1, 1)

        self.spinBox_calib_y = QDoubleSpinBox(self.groupBox_20)
        self.spinBox_calib_y.setObjectName(u"spinBox_calib_y")
        self.spinBox_calib_y.setDecimals(6)
        self.spinBox_calib_y.setMinimum(-1000.000000000000000)
        self.spinBox_calib_y.setMaximum(1000.000000000000000)
        self.spinBox_calib_y.setValue(8.900000000000000)

        self.gridLayout_16.addWidget(self.spinBox_calib_y, 1, 1, 1, 1)

        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_16.addItem(self.horizontalSpacer, 0, 3, 1, 1)


        self.gridLayout_45.addLayout(self.gridLayout_16, 1, 0, 1, 1)

        self.gridLayout_26 = QGridLayout()
        self.gridLayout_26.setObjectName(u"gridLayout_26")
        self.spinBox_min_x_V = sciSpinBox(self.groupBox_20)
        self.spinBox_min_x_V.setObjectName(u"spinBox_min_x_V")
        self.spinBox_min_x_V.setDecimals(6)
        self.spinBox_min_x_V.setMinimum(-99.000000000000000)
        self.spinBox_min_x_V.setValue(-10.000000000000000)

        self.gridLayout_26.addWidget(self.spinBox_min_x_V, 1, 1, 1, 1)

        self.spinBox_max_z_V = sciSpinBox(self.groupBox_20)
        self.spinBox_max_z_V.setObjectName(u"spinBox_max_z_V")
        self.spinBox_max_z_V.setDecimals(6)
        self.spinBox_max_z_V.setMinimum(-99.000000000000000)
        self.spinBox_max_z_V.setValue(5.000000000000000)

        self.gridLayout_26.addWidget(self.spinBox_max_z_V, 3, 2, 1, 1)

        self.label_38 = QLabel(self.groupBox_20)
        self.label_38.setObjectName(u"label_38")

        self.gridLayout_26.addWidget(self.label_38, 1, 0, 1, 1)

        self.label_39 = QLabel(self.groupBox_20)
        self.label_39.setObjectName(u"label_39")

        self.gridLayout_26.addWidget(self.label_39, 2, 0, 1, 1)

        self.spinBox_max_y_V = sciSpinBox(self.groupBox_20)
        self.spinBox_max_y_V.setObjectName(u"spinBox_max_y_V")
        self.spinBox_max_y_V.setDecimals(6)
        self.spinBox_max_y_V.setMinimum(-99.000000000000000)
        self.spinBox_max_y_V.setValue(10.000000000000000)

        self.gridLayout_26.addWidget(self.spinBox_max_y_V, 2, 2, 1, 1)

        self.label_41 = QLabel(self.groupBox_20)
        self.label_41.setObjectName(u"label_41")

        self.gridLayout_26.addWidget(self.label_41, 0, 1, 1, 1)

        self.spinBox_max_x_V = sciSpinBox(self.groupBox_20)
        self.spinBox_max_x_V.setObjectName(u"spinBox_max_x_V")
        self.spinBox_max_x_V.setDecimals(6)
        self.spinBox_max_x_V.setMinimum(-99.000000000000000)
        self.spinBox_max_x_V.setValue(10.000000000000000)

        self.gridLayout_26.addWidget(self.spinBox_max_x_V, 1, 2, 1, 1)

        self.label_42 = QLabel(self.groupBox_20)
        self.label_42.setObjectName(u"label_42")

        self.gridLayout_26.addWidget(self.label_42, 0, 2, 1, 1)

        self.spinBox_min_z_V = sciSpinBox(self.groupBox_20)
        self.spinBox_min_z_V.setObjectName(u"spinBox_min_z_V")
        self.spinBox_min_z_V.setDecimals(6)
        self.spinBox_min_z_V.setMinimum(-99.000000000000000)
        self.spinBox_min_z_V.setValue(-5.000000000000000)

        self.gridLayout_26.addWidget(self.spinBox_min_z_V, 3, 1, 1, 1)

        self.label_40 = QLabel(self.groupBox_20)
        self.label_40.setObjectName(u"label_40")

        self.gridLayout_26.addWidget(self.label_40, 3, 0, 1, 1)

        self.spinBox_min_y_V = sciSpinBox(self.groupBox_20)
        self.spinBox_min_y_V.setObjectName(u"spinBox_min_y_V")
        self.spinBox_min_y_V.setDecimals(6)
        self.spinBox_min_y_V.setMinimum(-99.000000000000000)
        self.spinBox_min_y_V.setValue(-10.000000000000000)

        self.gridLayout_26.addWidget(self.spinBox_min_y_V, 2, 1, 1, 1)

        self.horizontalSpacer_6 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_26.addItem(self.horizontalSpacer_6, 2, 3, 1, 1)


        self.gridLayout_45.addLayout(self.gridLayout_26, 3, 1, 1, 1)

        self.label_36 = QLabel(self.groupBox_20)
        self.label_36.setObjectName(u"label_36")

        self.gridLayout_45.addWidget(self.label_36, 0, 1, 1, 1)

        self.gridLayout_21 = QGridLayout()
        self.gridLayout_21.setObjectName(u"gridLayout_21")
        self.label_10 = QLabel(self.groupBox_20)
        self.label_10.setObjectName(u"label_10")

        self.gridLayout_21.addWidget(self.label_10, 0, 2, 1, 1)

        self.label_off_x_V = QLabel(self.groupBox_20)
        self.label_off_x_V.setObjectName(u"label_off_x_V")
        self.label_off_x_V.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_21.addWidget(self.label_off_x_V, 0, 1, 1, 1)

        self.label_off_y_V = QLabel(self.groupBox_20)
        self.label_off_y_V.setObjectName(u"label_off_y_V")
        self.label_off_y_V.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_21.addWidget(self.label_off_y_V, 1, 1, 1, 1)

        self.label_off_z_V = QLabel(self.groupBox_20)
        self.label_off_z_V.setObjectName(u"label_off_z_V")
        self.label_off_z_V.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_21.addWidget(self.label_off_z_V, 2, 1, 1, 1)

        self.label_8 = QLabel(self.groupBox_20)
        self.label_8.setObjectName(u"label_8")

        self.gridLayout_21.addWidget(self.label_8, 1, 0, 1, 1)

        self.label_11 = QLabel(self.groupBox_20)
        self.label_11.setObjectName(u"label_11")

        self.gridLayout_21.addWidget(self.label_11, 1, 2, 1, 1)

        self.label_9 = QLabel(self.groupBox_20)
        self.label_9.setObjectName(u"label_9")

        self.gridLayout_21.addWidget(self.label_9, 2, 0, 1, 1)

        self.label_12 = QLabel(self.groupBox_20)
        self.label_12.setObjectName(u"label_12")

        self.gridLayout_21.addWidget(self.label_12, 2, 2, 1, 1)

        self.label_7 = QLabel(self.groupBox_20)
        self.label_7.setObjectName(u"label_7")

        self.gridLayout_21.addWidget(self.label_7, 0, 0, 1, 1)

        self.horizontalSpacer_2 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_21.addItem(self.horizontalSpacer_2, 2, 3, 1, 1)


        self.gridLayout_45.addLayout(self.gridLayout_21, 1, 1, 1, 1)

        self.gridLayout_25 = QGridLayout()
        self.gridLayout_25.setObjectName(u"gridLayout_25")
        self.label_45 = QLabel(self.groupBox_20)
        self.label_45.setObjectName(u"label_45")

        self.gridLayout_25.addWidget(self.label_45, 0, 0, 1, 1)

        self.label_33 = QLabel(self.groupBox_20)
        self.label_33.setObjectName(u"label_33")

        self.gridLayout_25.addWidget(self.label_33, 2, 0, 1, 1)

        self.spinBox_offExtra_z_V = sciSpinBox(self.groupBox_20)
        self.spinBox_offExtra_z_V.setObjectName(u"spinBox_offExtra_z_V")
        self.spinBox_offExtra_z_V.setDecimals(6)
        self.spinBox_offExtra_z_V.setMinimum(-99.000000000000000)

        self.gridLayout_25.addWidget(self.spinBox_offExtra_z_V, 2, 1, 1, 1)

        self.spinBox_offExtra_x_V = sciSpinBox(self.groupBox_20)
        self.spinBox_offExtra_x_V.setObjectName(u"spinBox_offExtra_x_V")
        self.spinBox_offExtra_x_V.setDecimals(6)
        self.spinBox_offExtra_x_V.setMinimum(-99.000000000000000)

        self.gridLayout_25.addWidget(self.spinBox_offExtra_x_V, 0, 1, 1, 1)

        self.label_30 = QLabel(self.groupBox_20)
        self.label_30.setObjectName(u"label_30")

        self.gridLayout_25.addWidget(self.label_30, 0, 2, 1, 1)

        self.horizontalSpacer_5 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_25.addItem(self.horizontalSpacer_5, 2, 3, 1, 1)

        self.label_34 = QLabel(self.groupBox_20)
        self.label_34.setObjectName(u"label_34")

        self.gridLayout_25.addWidget(self.label_34, 2, 2, 1, 1)

        self.label_31 = QLabel(self.groupBox_20)
        self.label_31.setObjectName(u"label_31")

        self.gridLayout_25.addWidget(self.label_31, 1, 0, 1, 1)

        self.label_32 = QLabel(self.groupBox_20)
        self.label_32.setObjectName(u"label_32")

        self.gridLayout_25.addWidget(self.label_32, 1, 2, 1, 1)

        self.spinBox_offExtra_y_V = sciSpinBox(self.groupBox_20)
        self.spinBox_offExtra_y_V.setObjectName(u"spinBox_offExtra_y_V")
        self.spinBox_offExtra_y_V.setDecimals(6)
        self.spinBox_offExtra_y_V.setMinimum(-99.000000000000000)

        self.gridLayout_25.addWidget(self.spinBox_offExtra_y_V, 1, 1, 1, 1)


        self.gridLayout_45.addLayout(self.gridLayout_25, 3, 0, 1, 1)

        self.label_17 = QLabel(self.groupBox_20)
        self.label_17.setObjectName(u"label_17")

        self.gridLayout_45.addWidget(self.label_17, 2, 0, 1, 1)

        self.label_37 = QLabel(self.groupBox_20)
        self.label_37.setObjectName(u"label_37")

        self.gridLayout_45.addWidget(self.label_37, 2, 1, 1, 1)


        self.gridLayout_46.addWidget(self.groupBox_20, 4, 0, 2, 1)

        self.groupBox_21 = QGroupBox(self.tab_8)
        self.groupBox_21.setObjectName(u"groupBox_21")
        self.gridLayout_91 = QGridLayout(self.groupBox_21)
        self.gridLayout_91.setObjectName(u"gridLayout_91")
        self.gridLayout_92 = QGridLayout()
        self.gridLayout_92.setObjectName(u"gridLayout_92")
        self.label_127 = QLabel(self.groupBox_21)
        self.label_127.setObjectName(u"label_127")

        self.gridLayout_92.addWidget(self.label_127, 0, 0, 1, 1)

        self.label_128 = QLabel(self.groupBox_21)
        self.label_128.setObjectName(u"label_128")

        self.gridLayout_92.addWidget(self.label_128, 2, 0, 1, 1)

        self.spinBox_offExtra_z_V_2 = sciSpinBox(self.groupBox_21)
        self.spinBox_offExtra_z_V_2.setObjectName(u"spinBox_offExtra_z_V_2")
        self.spinBox_offExtra_z_V_2.setDecimals(6)
        self.spinBox_offExtra_z_V_2.setMinimum(-99.000000000000000)

        self.gridLayout_92.addWidget(self.spinBox_offExtra_z_V_2, 2, 1, 1, 1)

        self.spinBox_offExtra_x_V_2 = sciSpinBox(self.groupBox_21)
        self.spinBox_offExtra_x_V_2.setObjectName(u"spinBox_offExtra_x_V_2")
        self.spinBox_offExtra_x_V_2.setDecimals(6)
        self.spinBox_offExtra_x_V_2.setMinimum(-99.000000000000000)

        self.gridLayout_92.addWidget(self.spinBox_offExtra_x_V_2, 0, 1, 1, 1)

        self.label_129 = QLabel(self.groupBox_21)
        self.label_129.setObjectName(u"label_129")

        self.gridLayout_92.addWidget(self.label_129, 0, 2, 1, 1)

        self.horizontalSpacer_17 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_92.addItem(self.horizontalSpacer_17, 2, 3, 1, 1)

        self.label_130 = QLabel(self.groupBox_21)
        self.label_130.setObjectName(u"label_130")

        self.gridLayout_92.addWidget(self.label_130, 2, 2, 1, 1)

        self.label_131 = QLabel(self.groupBox_21)
        self.label_131.setObjectName(u"label_131")

        self.gridLayout_92.addWidget(self.label_131, 1, 0, 1, 1)

        self.label_132 = QLabel(self.groupBox_21)
        self.label_132.setObjectName(u"label_132")

        self.gridLayout_92.addWidget(self.label_132, 1, 2, 1, 1)

        self.spinBox_offExtra_y_V_2 = sciSpinBox(self.groupBox_21)
        self.spinBox_offExtra_y_V_2.setObjectName(u"spinBox_offExtra_y_V_2")
        self.spinBox_offExtra_y_V_2.setDecimals(6)
        self.spinBox_offExtra_y_V_2.setMinimum(-99.000000000000000)

        self.gridLayout_92.addWidget(self.spinBox_offExtra_y_V_2, 1, 1, 1, 1)


        self.gridLayout_91.addLayout(self.gridLayout_92, 3, 0, 1, 1)

        self.gridLayout_95 = QGridLayout()
        self.gridLayout_95.setObjectName(u"gridLayout_95")
        self.spinBox_calib_x_2 = QDoubleSpinBox(self.groupBox_21)
        self.spinBox_calib_x_2.setObjectName(u"spinBox_calib_x_2")
        self.spinBox_calib_x_2.setDecimals(6)
        self.spinBox_calib_x_2.setMinimum(-1000.000000000000000)
        self.spinBox_calib_x_2.setMaximum(1000.000000000000000)
        self.spinBox_calib_x_2.setValue(1.000000000000000)

        self.gridLayout_95.addWidget(self.spinBox_calib_x_2, 0, 1, 1, 1)

        self.label_147 = QLabel(self.groupBox_21)
        self.label_147.setObjectName(u"label_147")

        self.gridLayout_95.addWidget(self.label_147, 1, 2, 1, 1)

        self.label_148 = QLabel(self.groupBox_21)
        self.label_148.setObjectName(u"label_148")

        self.gridLayout_95.addWidget(self.label_148, 0, 2, 1, 1)

        self.label_149 = QLabel(self.groupBox_21)
        self.label_149.setObjectName(u"label_149")

        self.gridLayout_95.addWidget(self.label_149, 2, 0, 1, 1)

        self.label_150 = QLabel(self.groupBox_21)
        self.label_150.setObjectName(u"label_150")

        self.gridLayout_95.addWidget(self.label_150, 0, 0, 1, 1)

        self.spinBox_calib_z_2 = QDoubleSpinBox(self.groupBox_21)
        self.spinBox_calib_z_2.setObjectName(u"spinBox_calib_z_2")
        self.spinBox_calib_z_2.setDecimals(6)
        self.spinBox_calib_z_2.setMinimum(-1000.000000000000000)
        self.spinBox_calib_z_2.setMaximum(1000.000000000000000)
        self.spinBox_calib_z_2.setValue(1.000000000000000)

        self.gridLayout_95.addWidget(self.spinBox_calib_z_2, 2, 1, 1, 1)

        self.label_151 = QLabel(self.groupBox_21)
        self.label_151.setObjectName(u"label_151")

        self.gridLayout_95.addWidget(self.label_151, 2, 2, 1, 1)

        self.label_152 = QLabel(self.groupBox_21)
        self.label_152.setObjectName(u"label_152")

        self.gridLayout_95.addWidget(self.label_152, 1, 0, 1, 1)

        self.spinBox_calib_y_2 = QDoubleSpinBox(self.groupBox_21)
        self.spinBox_calib_y_2.setObjectName(u"spinBox_calib_y_2")
        self.spinBox_calib_y_2.setDecimals(6)
        self.spinBox_calib_y_2.setMinimum(-1000.000000000000000)
        self.spinBox_calib_y_2.setMaximum(1000.000000000000000)
        self.spinBox_calib_y_2.setValue(1.000000000000000)

        self.gridLayout_95.addWidget(self.spinBox_calib_y_2, 1, 1, 1, 1)

        self.horizontalSpacer_20 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_95.addItem(self.horizontalSpacer_20, 0, 3, 1, 1)


        self.gridLayout_91.addLayout(self.gridLayout_95, 1, 0, 1, 1)

        self.gridLayout_93 = QGridLayout()
        self.gridLayout_93.setObjectName(u"gridLayout_93")
        self.label_133 = QLabel(self.groupBox_21)
        self.label_133.setObjectName(u"label_133")

        self.gridLayout_93.addWidget(self.label_133, 0, 2, 1, 1)

        self.label_off_x_V_2 = QLabel(self.groupBox_21)
        self.label_off_x_V_2.setObjectName(u"label_off_x_V_2")
        self.label_off_x_V_2.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_93.addWidget(self.label_off_x_V_2, 0, 1, 1, 1)

        self.label_off_y_V_2 = QLabel(self.groupBox_21)
        self.label_off_y_V_2.setObjectName(u"label_off_y_V_2")
        self.label_off_y_V_2.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_93.addWidget(self.label_off_y_V_2, 1, 1, 1, 1)

        self.label_off_z_V_2 = QLabel(self.groupBox_21)
        self.label_off_z_V_2.setObjectName(u"label_off_z_V_2")
        self.label_off_z_V_2.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_93.addWidget(self.label_off_z_V_2, 2, 1, 1, 1)

        self.label_134 = QLabel(self.groupBox_21)
        self.label_134.setObjectName(u"label_134")

        self.gridLayout_93.addWidget(self.label_134, 1, 0, 1, 1)

        self.label_135 = QLabel(self.groupBox_21)
        self.label_135.setObjectName(u"label_135")

        self.gridLayout_93.addWidget(self.label_135, 1, 2, 1, 1)

        self.label_136 = QLabel(self.groupBox_21)
        self.label_136.setObjectName(u"label_136")

        self.gridLayout_93.addWidget(self.label_136, 2, 0, 1, 1)

        self.label_137 = QLabel(self.groupBox_21)
        self.label_137.setObjectName(u"label_137")

        self.gridLayout_93.addWidget(self.label_137, 2, 2, 1, 1)

        self.label_138 = QLabel(self.groupBox_21)
        self.label_138.setObjectName(u"label_138")

        self.gridLayout_93.addWidget(self.label_138, 0, 0, 1, 1)

        self.horizontalSpacer_18 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_93.addItem(self.horizontalSpacer_18, 2, 3, 1, 1)


        self.gridLayout_91.addLayout(self.gridLayout_93, 1, 1, 1, 1)

        self.gridLayout_94 = QGridLayout()
        self.gridLayout_94.setObjectName(u"gridLayout_94")
        self.spinBox_min_x_V_2 = sciSpinBox(self.groupBox_21)
        self.spinBox_min_x_V_2.setObjectName(u"spinBox_min_x_V_2")
        self.spinBox_min_x_V_2.setDecimals(6)
        self.spinBox_min_x_V_2.setMinimum(-99.000000000000000)
        self.spinBox_min_x_V_2.setValue(-10.000000000000000)

        self.gridLayout_94.addWidget(self.spinBox_min_x_V_2, 1, 1, 1, 1)

        self.spinBox_max_z_V_2 = sciSpinBox(self.groupBox_21)
        self.spinBox_max_z_V_2.setObjectName(u"spinBox_max_z_V_2")
        self.spinBox_max_z_V_2.setDecimals(6)
        self.spinBox_max_z_V_2.setMinimum(-99.000000000000000)
        self.spinBox_max_z_V_2.setValue(5.000000000000000)

        self.gridLayout_94.addWidget(self.spinBox_max_z_V_2, 3, 2, 1, 1)

        self.label_139 = QLabel(self.groupBox_21)
        self.label_139.setObjectName(u"label_139")

        self.gridLayout_94.addWidget(self.label_139, 1, 0, 1, 1)

        self.label_140 = QLabel(self.groupBox_21)
        self.label_140.setObjectName(u"label_140")

        self.gridLayout_94.addWidget(self.label_140, 2, 0, 1, 1)

        self.spinBox_max_y_V_2 = sciSpinBox(self.groupBox_21)
        self.spinBox_max_y_V_2.setObjectName(u"spinBox_max_y_V_2")
        self.spinBox_max_y_V_2.setDecimals(6)
        self.spinBox_max_y_V_2.setMinimum(-99.000000000000000)
        self.spinBox_max_y_V_2.setValue(10.000000000000000)

        self.gridLayout_94.addWidget(self.spinBox_max_y_V_2, 2, 2, 1, 1)

        self.label_141 = QLabel(self.groupBox_21)
        self.label_141.setObjectName(u"label_141")

        self.gridLayout_94.addWidget(self.label_141, 0, 1, 1, 1)

        self.spinBox_max_x_V_2 = sciSpinBox(self.groupBox_21)
        self.spinBox_max_x_V_2.setObjectName(u"spinBox_max_x_V_2")
        self.spinBox_max_x_V_2.setDecimals(6)
        self.spinBox_max_x_V_2.setMinimum(-99.000000000000000)
        self.spinBox_max_x_V_2.setValue(10.000000000000000)

        self.gridLayout_94.addWidget(self.spinBox_max_x_V_2, 1, 2, 1, 1)

        self.label_142 = QLabel(self.groupBox_21)
        self.label_142.setObjectName(u"label_142")

        self.gridLayout_94.addWidget(self.label_142, 0, 2, 1, 1)

        self.spinBox_min_z_V_2 = sciSpinBox(self.groupBox_21)
        self.spinBox_min_z_V_2.setObjectName(u"spinBox_min_z_V_2")
        self.spinBox_min_z_V_2.setDecimals(6)
        self.spinBox_min_z_V_2.setMinimum(-99.000000000000000)
        self.spinBox_min_z_V_2.setValue(-5.000000000000000)

        self.gridLayout_94.addWidget(self.spinBox_min_z_V_2, 3, 1, 1, 1)

        self.label_143 = QLabel(self.groupBox_21)
        self.label_143.setObjectName(u"label_143")

        self.gridLayout_94.addWidget(self.label_143, 3, 0, 1, 1)

        self.spinBox_min_y_V_2 = sciSpinBox(self.groupBox_21)
        self.spinBox_min_y_V_2.setObjectName(u"spinBox_min_y_V_2")
        self.spinBox_min_y_V_2.setDecimals(6)
        self.spinBox_min_y_V_2.setMinimum(-99.000000000000000)
        self.spinBox_min_y_V_2.setValue(-10.000000000000000)

        self.gridLayout_94.addWidget(self.spinBox_min_y_V_2, 2, 1, 1, 1)

        self.horizontalSpacer_19 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_94.addItem(self.horizontalSpacer_19, 2, 3, 1, 1)


        self.gridLayout_91.addLayout(self.gridLayout_94, 3, 1, 1, 1)

        self.label_126 = QLabel(self.groupBox_21)
        self.label_126.setObjectName(u"label_126")

        self.gridLayout_91.addWidget(self.label_126, 0, 0, 1, 1)

        self.label_146 = QLabel(self.groupBox_21)
        self.label_146.setObjectName(u"label_146")

        self.gridLayout_91.addWidget(self.label_146, 0, 1, 1, 1)

        self.label_144 = QLabel(self.groupBox_21)
        self.label_144.setObjectName(u"label_144")

        self.gridLayout_91.addWidget(self.label_144, 2, 0, 1, 1)

        self.label_145 = QLabel(self.groupBox_21)
        self.label_145.setObjectName(u"label_145")

        self.gridLayout_91.addWidget(self.label_145, 2, 1, 1, 1)


        self.gridLayout_46.addWidget(self.groupBox_21, 6, 0, 1, 1)

        self.groupBox_24 = QGroupBox(self.tab_8)
        self.groupBox_24.setObjectName(u"groupBox_24")
        self.gridLayout_52 = QGridLayout(self.groupBox_24)
        self.gridLayout_52.setObjectName(u"gridLayout_52")
        self.gridLayout_33 = QGridLayout()
        self.gridLayout_33.setObjectName(u"gridLayout_33")
        self.spinBox_default_range_x = sciSpinBox(self.groupBox_24)
        self.spinBox_default_range_x.setObjectName(u"spinBox_default_range_x")
        self.spinBox_default_range_x.setDecimals(6)
        self.spinBox_default_range_x.setMaximum(300.000000000000000)

        self.gridLayout_33.addWidget(self.spinBox_default_range_x, 1, 5, 1, 1)

        self.label_58 = QLabel(self.groupBox_24)
        self.label_58.setObjectName(u"label_58")

        self.gridLayout_33.addWidget(self.label_58, 0, 1, 1, 1)

        self.spinBox_default_range_z = sciSpinBox(self.groupBox_24)
        self.spinBox_default_range_z.setObjectName(u"spinBox_default_range_z")
        self.spinBox_default_range_z.setDecimals(6)
        self.spinBox_default_range_z.setMaximum(300.000000000000000)

        self.gridLayout_33.addWidget(self.spinBox_default_range_z, 3, 5, 1, 1)

        self.label_50 = QLabel(self.groupBox_24)
        self.label_50.setObjectName(u"label_50")

        self.gridLayout_33.addWidget(self.label_50, 2, 6, 1, 1)

        self.label_59 = QLabel(self.groupBox_24)
        self.label_59.setObjectName(u"label_59")

        self.gridLayout_33.addWidget(self.label_59, 0, 5, 1, 1)

        self.label_56 = QLabel(self.groupBox_24)
        self.label_56.setObjectName(u"label_56")

        self.gridLayout_33.addWidget(self.label_56, 3, 2, 1, 1)

        self.spinBox_default_off_z_um = sciSpinBox(self.groupBox_24)
        self.spinBox_default_off_z_um.setObjectName(u"spinBox_default_off_z_um")
        self.spinBox_default_off_z_um.setDecimals(6)
        self.spinBox_default_off_z_um.setMinimum(-99.000000000000000)

        self.gridLayout_33.addWidget(self.spinBox_default_off_z_um, 3, 1, 1, 1)

        self.label_55 = QLabel(self.groupBox_24)
        self.label_55.setObjectName(u"label_55")

        self.gridLayout_33.addWidget(self.label_55, 3, 0, 1, 1)

        self.label_57 = QLabel(self.groupBox_24)
        self.label_57.setObjectName(u"label_57")

        self.gridLayout_33.addWidget(self.label_57, 1, 0, 1, 1)

        self.label_46 = QLabel(self.groupBox_24)
        self.label_46.setObjectName(u"label_46")

        self.gridLayout_33.addWidget(self.label_46, 1, 4, 1, 1)

        self.label_48 = QLabel(self.groupBox_24)
        self.label_48.setObjectName(u"label_48")

        self.gridLayout_33.addWidget(self.label_48, 3, 4, 1, 1)

        self.label_49 = QLabel(self.groupBox_24)
        self.label_49.setObjectName(u"label_49")

        self.gridLayout_33.addWidget(self.label_49, 1, 6, 1, 1)

        self.horizontalSpacer_9 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_33.addItem(self.horizontalSpacer_9, 1, 3, 1, 1)

        self.label_53 = QLabel(self.groupBox_24)
        self.label_53.setObjectName(u"label_53")

        self.gridLayout_33.addWidget(self.label_53, 2, 0, 1, 1)

        self.label_54 = QLabel(self.groupBox_24)
        self.label_54.setObjectName(u"label_54")

        self.gridLayout_33.addWidget(self.label_54, 2, 2, 1, 1)

        self.label_51 = QLabel(self.groupBox_24)
        self.label_51.setObjectName(u"label_51")

        self.gridLayout_33.addWidget(self.label_51, 3, 6, 1, 1)

        self.label_47 = QLabel(self.groupBox_24)
        self.label_47.setObjectName(u"label_47")

        self.gridLayout_33.addWidget(self.label_47, 2, 4, 1, 1)

        self.spinBox_default_off_y_um = sciSpinBox(self.groupBox_24)
        self.spinBox_default_off_y_um.setObjectName(u"spinBox_default_off_y_um")
        self.spinBox_default_off_y_um.setDecimals(6)
        self.spinBox_default_off_y_um.setMinimum(-99.000000000000000)

        self.gridLayout_33.addWidget(self.spinBox_default_off_y_um, 2, 1, 1, 1)

        self.label_52 = QLabel(self.groupBox_24)
        self.label_52.setObjectName(u"label_52")

        self.gridLayout_33.addWidget(self.label_52, 1, 2, 1, 1)

        self.spinBox_default_range_y = sciSpinBox(self.groupBox_24)
        self.spinBox_default_range_y.setObjectName(u"spinBox_default_range_y")
        self.spinBox_default_range_y.setDecimals(6)
        self.spinBox_default_range_y.setMaximum(300.000000000000000)

        self.gridLayout_33.addWidget(self.spinBox_default_range_y, 2, 5, 1, 1)

        self.spinBox_default_off_x_um = sciSpinBox(self.groupBox_24)
        self.spinBox_default_off_x_um.setObjectName(u"spinBox_default_off_x_um")
        self.spinBox_default_off_x_um.setDecimals(6)
        self.spinBox_default_off_x_um.setMinimum(-99.000000000000000)

        self.gridLayout_33.addWidget(self.spinBox_default_off_x_um, 1, 1, 1, 1)

        self.verticalSpacer_7 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_33.addItem(self.verticalSpacer_7, 4, 2, 1, 1)


        self.gridLayout_52.addLayout(self.gridLayout_33, 0, 0, 1, 1)


        self.gridLayout_46.addWidget(self.groupBox_24, 4, 1, 2, 1)

        self.tabWidget_2.addTab(self.tab_8, "")
        self.tab = QWidget()
        self.tab.setObjectName(u"tab")
        self.gridLayout_61 = QGridLayout(self.tab)
        self.gridLayout_61.setObjectName(u"gridLayout_61")
        self.label_119 = QLabel(self.tab)
        self.label_119.setObjectName(u"label_119")

        self.gridLayout_61.addWidget(self.label_119, 7, 0, 1, 1)

        self.horizontalSpacer_21 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_61.addItem(self.horizontalSpacer_21, 4, 1, 1, 1)

        self.gridLayout_59 = QGridLayout()
        self.gridLayout_59.setObjectName(u"gridLayout_59")
        self.lineEdit_spad_data = QLineEdit(self.tab)
        self.lineEdit_spad_data.setObjectName(u"lineEdit_spad_data")

        self.gridLayout_59.addWidget(self.lineEdit_spad_data, 1, 2, 1, 1)

        self.label_93 = QLabel(self.tab)
        self.label_93.setObjectName(u"label_93")

        self.gridLayout_59.addWidget(self.label_93, 0, 0, 1, 1)

        self.label_94 = QLabel(self.tab)
        self.label_94.setObjectName(u"label_94")

        self.gridLayout_59.addWidget(self.label_94, 1, 0, 1, 1)

        self.checkBox_spad_invert = QCheckBox(self.tab)
        self.checkBox_spad_invert.setObjectName(u"checkBox_spad_invert")

        self.gridLayout_59.addWidget(self.checkBox_spad_invert, 1, 3, 1, 1)

        self.lineEdit_spad_length = QLineEdit(self.tab)
        self.lineEdit_spad_length.setObjectName(u"lineEdit_spad_length")

        self.gridLayout_59.addWidget(self.lineEdit_spad_length, 0, 2, 1, 2)


        self.gridLayout_61.addLayout(self.gridLayout_59, 8, 0, 1, 1)

        self.gridLayout_97 = QGridLayout()
        self.gridLayout_97.setObjectName(u"gridLayout_97")
        self.label_124 = QLabel(self.tab)
        self.label_124.setObjectName(u"label_124")

        self.gridLayout_97.addWidget(self.label_124, 1, 0, 1, 1)

        self.checkBox_SPAD_VR1 = QCheckBox(self.tab)
        self.checkBox_SPAD_VR1.setObjectName(u"checkBox_SPAD_VR1")

        self.gridLayout_97.addWidget(self.checkBox_SPAD_VR1, 3, 0, 1, 1)

        self.checkBox_SPAD_VR0 = QCheckBox(self.tab)
        self.checkBox_SPAD_VR0.setObjectName(u"checkBox_SPAD_VR0")

        self.gridLayout_97.addWidget(self.checkBox_SPAD_VR0, 2, 0, 1, 1)


        self.gridLayout_61.addLayout(self.gridLayout_97, 4, 0, 1, 1)

        self.verticalSpacer_8 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_61.addItem(self.verticalSpacer_8, 9, 0, 1, 1)

        self.tabWidget_2.addTab(self.tab, "")
        self.tab_12 = QWidget()
        self.tab_12.setObjectName(u"tab_12")
        self.gridLayout_73 = QGridLayout(self.tab_12)
        self.gridLayout_73.setObjectName(u"gridLayout_73")
        self.verticalSpacer_10 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_73.addItem(self.verticalSpacer_10, 3, 0, 1, 1)

        self.gridLayout_72 = QGridLayout()
        self.gridLayout_72.setObjectName(u"gridLayout_72")
        self.lineEdit_httpAddr = QLineEdit(self.tab_12)
        self.lineEdit_httpAddr.setObjectName(u"lineEdit_httpAddr")
        sizePolicy1.setHeightForWidth(self.lineEdit_httpAddr.sizePolicy().hasHeightForWidth())
        self.lineEdit_httpAddr.setSizePolicy(sizePolicy1)

        self.gridLayout_72.addWidget(self.lineEdit_httpAddr, 2, 1, 1, 1)

        self.label_100 = QLabel(self.tab_12)
        self.label_100.setObjectName(u"label_100")

        self.gridLayout_72.addWidget(self.label_100, 1, 0, 1, 1)

        self.lineEdit_httpPort = QLineEdit(self.tab_12)
        self.lineEdit_httpPort.setObjectName(u"lineEdit_httpPort")
        sizePolicy1.setHeightForWidth(self.lineEdit_httpPort.sizePolicy().hasHeightForWidth())
        self.lineEdit_httpPort.setSizePolicy(sizePolicy1)

        self.gridLayout_72.addWidget(self.lineEdit_httpPort, 3, 1, 1, 1)

        self.label_44 = QLabel(self.tab_12)
        self.label_44.setObjectName(u"label_44")

        self.gridLayout_72.addWidget(self.label_44, 2, 0, 1, 1)

        self.label_httpLink = QLabel(self.tab_12)
        self.label_httpLink.setObjectName(u"label_httpLink")

        self.gridLayout_72.addWidget(self.label_httpLink, 4, 1, 1, 1)

        self.label_102 = QLabel(self.tab_12)
        self.label_102.setObjectName(u"label_102")

        self.gridLayout_72.addWidget(self.label_102, 4, 0, 1, 1)

        self.checkBox_httpServer = QCheckBox(self.tab_12)
        self.checkBox_httpServer.setObjectName(u"checkBox_httpServer")

        self.gridLayout_72.addWidget(self.checkBox_httpServer, 1, 1, 1, 1)

        self.label_99 = QLabel(self.tab_12)
        self.label_99.setObjectName(u"label_99")

        self.gridLayout_72.addWidget(self.label_99, 3, 0, 1, 1)

        self.horizontalSpacer_23 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_72.addItem(self.horizontalSpacer_23, 5, 1, 1, 1)


        self.gridLayout_73.addLayout(self.gridLayout_72, 0, 0, 1, 1)

        self.tabWidget_2.addTab(self.tab_12, "")
        self.tab_14 = QWidget()
        self.tab_14.setObjectName(u"tab_14")
        self.gridLayout_76 = QGridLayout(self.tab_14)
        self.gridLayout_76.setObjectName(u"gridLayout_76")
        self.tabWidget_3 = QTabWidget(self.tab_14)
        self.tabWidget_3.setObjectName(u"tabWidget_3")
        self.tab_5 = QWidget()
        self.tab_5.setObjectName(u"tab_5")
        self.gridLayout_58 = QGridLayout(self.tab_5)
        self.gridLayout_58.setObjectName(u"gridLayout_58")
        self.gridLayout_100 = QGridLayout()
        self.gridLayout_100.setObjectName(u"gridLayout_100")
        self.verticalSpacer_3 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_100.addItem(self.verticalSpacer_3, 1, 0, 1, 1)

        self.label_86 = QLabel(self.tab_5)
        self.label_86.setObjectName(u"label_86")

        self.gridLayout_100.addWidget(self.label_86, 0, 0, 1, 1)

        self.lineEdit_externalProgram = QLineEdit(self.tab_5)
        self.lineEdit_externalProgram.setObjectName(u"lineEdit_externalProgram")

        self.gridLayout_100.addWidget(self.lineEdit_externalProgram, 0, 1, 1, 1)


        self.gridLayout_58.addLayout(self.gridLayout_100, 0, 0, 1, 1)

        self.tabWidget_3.addTab(self.tab_5, "")
        self.tab_15 = QWidget()
        self.tab_15.setObjectName(u"tab_15")
        self.gridLayout_77 = QGridLayout(self.tab_15)
        self.gridLayout_77.setObjectName(u"gridLayout_77")
        self.tabWidget_4 = QTabWidget(self.tab_15)
        self.tabWidget_4.setObjectName(u"tabWidget_4")
        self.tab_9 = QWidget()
        self.tab_9.setObjectName(u"tab_9")
        self.gridLayout_107 = QGridLayout(self.tab_9)
        self.gridLayout_107.setObjectName(u"gridLayout_107")
        self.gridLayout_29 = QGridLayout()
        self.gridLayout_29.setObjectName(u"gridLayout_29")
        self.toolButton_ttm_executable_path = QToolButton(self.tab_9)
        self.toolButton_ttm_executable_path.setObjectName(u"toolButton_ttm_executable_path")

        self.gridLayout_29.addWidget(self.toolButton_ttm_executable_path, 7, 5, 1, 1)

        self.horizontalSpacer_16 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_29.addItem(self.horizontalSpacer_16, 4, 3, 1, 1)

        self.lineEdit_ttmPort = QLineEdit(self.tab_9)
        self.lineEdit_ttmPort.setObjectName(u"lineEdit_ttmPort")

        self.gridLayout_29.addWidget(self.lineEdit_ttmPort, 2, 6, 1, 1)

        self.lineEdit_ttm_filename = QLineEdit(self.tab_9)
        self.lineEdit_ttm_filename.setObjectName(u"lineEdit_ttm_filename")

        self.gridLayout_29.addWidget(self.lineEdit_ttm_filename, 6, 1, 1, 4)

        self.label_ttm_IP_6 = QLabel(self.tab_9)
        self.label_ttm_IP_6.setObjectName(u"label_ttm_IP_6")

        self.gridLayout_29.addWidget(self.label_ttm_IP_6, 4, 0, 1, 1)

        self.label_116 = QLabel(self.tab_9)
        self.label_116.setObjectName(u"label_116")

        self.gridLayout_29.addWidget(self.label_116, 2, 5, 1, 1)

        self.label_117 = QLabel(self.tab_9)
        self.label_117.setObjectName(u"label_117")

        self.gridLayout_29.addWidget(self.label_117, 3, 4, 1, 1)

        self.lineEdit_ttm_executable_path = QLineEdit(self.tab_9)
        self.lineEdit_ttm_executable_path.setObjectName(u"lineEdit_ttm_executable_path")

        self.gridLayout_29.addWidget(self.lineEdit_ttm_executable_path, 7, 1, 1, 4)

        self.label_ttm_IP = QLabel(self.tab_9)
        self.label_ttm_IP.setObjectName(u"label_ttm_IP")
        self.label_ttm_IP.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_29.addWidget(self.label_ttm_IP, 2, 4, 1, 1)

        self.toolButton_ttm_filename = QToolButton(self.tab_9)
        self.toolButton_ttm_filename.setObjectName(u"toolButton_ttm_filename")

        self.gridLayout_29.addWidget(self.toolButton_ttm_filename, 6, 5, 1, 1)

        self.label_ttm_IP_4 = QLabel(self.tab_9)
        self.label_ttm_IP_4.setObjectName(u"label_ttm_IP_4")

        self.gridLayout_29.addWidget(self.label_ttm_IP_4, 2, 0, 1, 1)

        self.radioButton_ttm_local = QRadioButton(self.tab_9)
        self.radioButton_ttm_local.setObjectName(u"radioButton_ttm_local")
        self.radioButton_ttm_local.setChecked(True)
        self.radioButton_ttm_local.setAutoExclusive(False)

        self.gridLayout_29.addWidget(self.radioButton_ttm_local, 4, 1, 1, 1)

        self.label_ttm_IP_3 = QLabel(self.tab_9)
        self.label_ttm_IP_3.setObjectName(u"label_ttm_IP_3")

        self.gridLayout_29.addWidget(self.label_ttm_IP_3, 7, 0, 1, 1)

        self.label_ttm_IP_5 = QLabel(self.tab_9)
        self.label_ttm_IP_5.setObjectName(u"label_ttm_IP_5")

        self.gridLayout_29.addWidget(self.label_ttm_IP_5, 6, 0, 1, 1)

        self.radioButton_ttm_remote = QRadioButton(self.tab_9)
        self.radioButton_ttm_remote.setObjectName(u"radioButton_ttm_remote")
        self.radioButton_ttm_remote.setAutoExclusive(False)

        self.gridLayout_29.addWidget(self.radioButton_ttm_remote, 4, 2, 1, 1)


        self.gridLayout_107.addLayout(self.gridLayout_29, 0, 0, 1, 1)

        self.verticalSpacer_6 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_107.addItem(self.verticalSpacer_6, 1, 0, 1, 1)

        self.tabWidget_4.addTab(self.tab_9, "")
        self.tab_uTTM = QWidget()
        self.tab_uTTM.setObjectName(u"tab_uTTM")
        self.gridLayout_83 = QGridLayout(self.tab_uTTM)
        self.gridLayout_83.setObjectName(u"gridLayout_83")
        self.gridLayout_82 = QGridLayout()
        self.gridLayout_82.setObjectName(u"gridLayout_82")
        self.label_113 = QLabel(self.tab_uTTM)
        self.label_113.setObjectName(u"label_113")

        self.gridLayout_82.addWidget(self.label_113, 0, 0, 1, 1)

        self.label_uttm_port = QLabel(self.tab_uTTM)
        self.label_uttm_port.setObjectName(u"label_uttm_port")

        self.gridLayout_82.addWidget(self.label_uttm_port, 2, 1, 1, 1)

        self.label_118 = QLabel(self.tab_uTTM)
        self.label_118.setObjectName(u"label_118")

        self.gridLayout_82.addWidget(self.label_118, 1, 0, 1, 1)

        self.label_115 = QLabel(self.tab_uTTM)
        self.label_115.setObjectName(u"label_115")

        self.gridLayout_82.addWidget(self.label_115, 2, 0, 1, 1)

        self.lineEdit_uttm_addr = QLineEdit(self.tab_uTTM)
        self.lineEdit_uttm_addr.setObjectName(u"lineEdit_uttm_addr")

        self.gridLayout_82.addWidget(self.lineEdit_uttm_addr, 0, 1, 1, 1)

        self.label_uttm_ip = QLabel(self.tab_uTTM)
        self.label_uttm_ip.setObjectName(u"label_uttm_ip")

        self.gridLayout_82.addWidget(self.label_uttm_ip, 1, 1, 1, 1)


        self.gridLayout_83.addLayout(self.gridLayout_82, 0, 0, 3, 1)

        self.checkBox_uttm_auto = QCheckBox(self.tab_uTTM)
        self.checkBox_uttm_auto.setObjectName(u"checkBox_uttm_auto")
        self.checkBox_uttm_auto.setEnabled(True)
        self.checkBox_uttm_auto.setChecked(True)

        self.gridLayout_83.addWidget(self.checkBox_uttm_auto, 1, 1, 1, 2)

        self.gridLayout_84 = QGridLayout()
        self.gridLayout_84.setObjectName(u"gridLayout_84")
        self.label_121 = QLabel(self.tab_uTTM)
        self.label_121.setObjectName(u"label_121")

        self.gridLayout_84.addWidget(self.label_121, 0, 1, 1, 1)

        self.textEdit_uttm_log = QTextEdit(self.tab_uTTM)
        self.textEdit_uttm_log.setObjectName(u"textEdit_uttm_log")

        self.gridLayout_84.addWidget(self.textEdit_uttm_log, 1, 3, 1, 1)

        self.gridLayout_uttm_preview = QGridLayout()
        self.gridLayout_uttm_preview.setObjectName(u"gridLayout_uttm_preview")

        self.gridLayout_84.addLayout(self.gridLayout_uttm_preview, 3, 3, 1, 1)

        self.label_114 = QLabel(self.tab_uTTM)
        self.label_114.setObjectName(u"label_114")

        self.gridLayout_84.addWidget(self.label_114, 0, 3, 1, 1)

        self.label_uttm_laser_freq = QLabel(self.tab_uTTM)
        self.label_uttm_laser_freq.setObjectName(u"label_uttm_laser_freq")
        sizePolicy2 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(0)
        sizePolicy2.setHeightForWidth(self.label_uttm_laser_freq.sizePolicy().hasHeightForWidth())
        self.label_uttm_laser_freq.setSizePolicy(sizePolicy2)

        self.gridLayout_84.addWidget(self.label_uttm_laser_freq, 4, 3, 1, 1)

        self.textEdit_uttm_status = QTextEdit(self.tab_uTTM)
        self.textEdit_uttm_status.setObjectName(u"textEdit_uttm_status")

        self.gridLayout_84.addWidget(self.textEdit_uttm_status, 1, 1, 4, 1)


        self.gridLayout_83.addLayout(self.gridLayout_84, 5, 0, 9, 3)

        self.pushButton_uttm_start = QPushButton(self.tab_uTTM)
        self.pushButton_uttm_start.setObjectName(u"pushButton_uttm_start")

        self.gridLayout_83.addWidget(self.pushButton_uttm_start, 0, 1, 1, 1)

        self.pushButton_uttm_stop = QPushButton(self.tab_uTTM)
        self.pushButton_uttm_stop.setObjectName(u"pushButton_uttm_stop")

        self.gridLayout_83.addWidget(self.pushButton_uttm_stop, 0, 2, 1, 1)

        self.pushButton_uttm_status = QPushButton(self.tab_uTTM)
        self.pushButton_uttm_status.setObjectName(u"pushButton_uttm_status")

        self.gridLayout_83.addWidget(self.pushButton_uttm_status, 4, 1, 1, 1)

        self.pushButton_uttm_loop = QPushButton(self.tab_uTTM)
        self.pushButton_uttm_loop.setObjectName(u"pushButton_uttm_loop")

        self.gridLayout_83.addWidget(self.pushButton_uttm_loop, 3, 2, 1, 1)

        self.pushButton_uttm_check_laser = QPushButton(self.tab_uTTM)
        self.pushButton_uttm_check_laser.setObjectName(u"pushButton_uttm_check_laser")

        self.gridLayout_83.addWidget(self.pushButton_uttm_check_laser, 3, 1, 1, 1)

        self.checkBox_uttm_watchdog = QCheckBox(self.tab_uTTM)
        self.checkBox_uttm_watchdog.setObjectName(u"checkBox_uttm_watchdog")

        self.gridLayout_83.addWidget(self.checkBox_uttm_watchdog, 2, 1, 1, 1)

        self.tabWidget_4.addTab(self.tab_uTTM, "")

        self.gridLayout_77.addWidget(self.tabWidget_4, 0, 0, 1, 1)

        self.tabWidget_3.addTab(self.tab_15, "")
        self.tab_pi_timetagging = QWidget()
        self.tab_pi_timetagging.setObjectName(u"tab_pi_timetagging")
        self.gridLayout_pi_timetagging = QGridLayout(self.tab_pi_timetagging)
        self.gridLayout_pi_timetagging.setObjectName(u"gridLayout_pi_timetagging")
        self.pushButton_pispad23_status = QPushButton(self.tab_pi_timetagging)
        self.pushButton_pispad23_status.setObjectName(u"pushButton_pispad23_status")

        self.gridLayout_pi_timetagging.addWidget(self.pushButton_pispad23_status, 17, 0, 1, 3)

        self.label_pispad23ttm_folder = QLabel(self.tab_pi_timetagging)
        self.label_pispad23ttm_folder.setObjectName(u"label_pispad23ttm_folder")

        self.gridLayout_pi_timetagging.addWidget(self.label_pispad23ttm_folder, 1, 0, 1, 1)

        self.lineEdit_pispad23ttm_folder = QLineEdit(self.tab_pi_timetagging)
        self.lineEdit_pispad23ttm_folder.setObjectName(u"lineEdit_pispad23ttm_folder")

        self.gridLayout_pi_timetagging.addWidget(self.lineEdit_pispad23ttm_folder, 1, 1, 1, 1)

        self.toolButton_pispad23ttm_folder = QToolButton(self.tab_pi_timetagging)
        self.toolButton_pispad23ttm_folder.setObjectName(u"toolButton_pispad23ttm_folder")

        self.gridLayout_pi_timetagging.addWidget(self.toolButton_pispad23ttm_folder, 1, 2, 1, 1)

        self.label_pispad23ttm_format = QLabel(self.tab_pi_timetagging)
        self.label_pispad23ttm_format.setObjectName(u"label_pispad23ttm_format")

        self.gridLayout_pi_timetagging.addWidget(self.label_pispad23ttm_format, 2, 0, 1, 1)

        self.comboBox_pispad23ttm_format = QComboBox(self.tab_pi_timetagging)
        self.comboBox_pispad23ttm_format.addItem("")
        self.comboBox_pispad23ttm_format.addItem("")
        self.comboBox_pispad23ttm_format.setObjectName(u"comboBox_pispad23ttm_format")

        self.gridLayout_pi_timetagging.addWidget(self.comboBox_pispad23ttm_format, 2, 1, 1, 1)

        self.label_pispad23ttm_address = QLabel(self.tab_pi_timetagging)
        self.label_pispad23ttm_address.setObjectName(u"label_pispad23ttm_address")

        self.gridLayout_pi_timetagging.addWidget(self.label_pispad23ttm_address, 0, 0, 1, 1)

        self.lineEdit_pispad23ttm_address = QLineEdit(self.tab_pi_timetagging)
        self.lineEdit_pispad23ttm_address.setObjectName(u"lineEdit_pispad23ttm_address")

        self.gridLayout_pi_timetagging.addWidget(self.lineEdit_pispad23ttm_address, 0, 1, 1, 1)

        self.label_pispad23ttm_margin = QLabel(self.tab_pi_timetagging)
        self.label_pispad23ttm_margin.setObjectName(u"label_pispad23ttm_margin")

        self.gridLayout_pi_timetagging.addWidget(self.label_pispad23ttm_margin, 10, 0, 1, 1)

        self.doubleSpinBox_pispad23ttm_margin = QDoubleSpinBox(self.tab_pi_timetagging)
        self.doubleSpinBox_pispad23ttm_margin.setObjectName(u"doubleSpinBox_pispad23ttm_margin")
        self.doubleSpinBox_pispad23ttm_margin.setMinimum(0.100000000000000)
        self.doubleSpinBox_pispad23ttm_margin.setMaximum(86400.000000000000000)

        self.gridLayout_pi_timetagging.addWidget(self.doubleSpinBox_pispad23ttm_margin, 10, 1, 1, 1)

        self.label_pispad23ttm_settle = QLabel(self.tab_pi_timetagging)
        self.label_pispad23ttm_settle.setObjectName(u"label_pispad23ttm_settle")

        self.gridLayout_pi_timetagging.addWidget(self.label_pispad23ttm_settle, 8, 0, 1, 1)

        self.doubleSpinBox_pispad23ttm_settle = QDoubleSpinBox(self.tab_pi_timetagging)
        self.doubleSpinBox_pispad23ttm_settle.setObjectName(u"doubleSpinBox_pispad23ttm_settle")
        self.doubleSpinBox_pispad23ttm_settle.setMaximum(3600.000000000000000)

        self.gridLayout_pi_timetagging.addWidget(self.doubleSpinBox_pispad23ttm_settle, 8, 1, 1, 1)

        self.label_pispad23ttm_timeout = QLabel(self.tab_pi_timetagging)
        self.label_pispad23ttm_timeout.setObjectName(u"label_pispad23ttm_timeout")

        self.gridLayout_pi_timetagging.addWidget(self.label_pispad23ttm_timeout, 9, 0, 1, 1)

        self.doubleSpinBox_pispad23ttm_timeout = QDoubleSpinBox(self.tab_pi_timetagging)
        self.doubleSpinBox_pispad23ttm_timeout.setObjectName(u"doubleSpinBox_pispad23ttm_timeout")
        self.doubleSpinBox_pispad23ttm_timeout.setMinimum(1.000000000000000)
        self.doubleSpinBox_pispad23ttm_timeout.setMaximum(3600.000000000000000)

        self.gridLayout_pi_timetagging.addWidget(self.doubleSpinBox_pispad23ttm_timeout, 9, 1, 1, 1)

        self.label_pispad23ttm_preview_margin = QLabel(self.tab_pi_timetagging)
        self.label_pispad23ttm_preview_margin.setObjectName(u"label_pispad23ttm_preview_margin")

        self.gridLayout_pi_timetagging.addWidget(self.label_pispad23ttm_preview_margin, 11, 0, 1, 1)

        self.doubleSpinBox_pispad23ttm_preview_margin = QDoubleSpinBox(self.tab_pi_timetagging)
        self.doubleSpinBox_pispad23ttm_preview_margin.setObjectName(u"doubleSpinBox_pispad23ttm_preview_margin")
        self.doubleSpinBox_pispad23ttm_preview_margin.setDecimals(3)
        self.doubleSpinBox_pispad23ttm_preview_margin.setMinimum(0.001000000000000)
        self.doubleSpinBox_pispad23ttm_preview_margin.setMaximum(86400.000000000000000)
        self.doubleSpinBox_pispad23ttm_preview_margin.setSingleStep(0.100000000000000)
        self.doubleSpinBox_pispad23ttm_preview_margin.setValue(0.500000000000000)

        self.gridLayout_pi_timetagging.addWidget(self.doubleSpinBox_pispad23ttm_preview_margin, 11, 1, 1, 1)

        self.label_pispad23ttm_uimg_buffer = QLabel(self.tab_pi_timetagging)
        self.label_pispad23ttm_uimg_buffer.setObjectName(u"label_pispad23ttm_uimg_buffer")

        self.gridLayout_pi_timetagging.addWidget(self.label_pispad23ttm_uimg_buffer, 3, 0, 1, 1)

        self.spinBox_pispad23ttm_uimg_buffer = QSpinBox(self.tab_pi_timetagging)
        self.spinBox_pispad23ttm_uimg_buffer.setObjectName(u"spinBox_pispad23ttm_uimg_buffer")
        self.spinBox_pispad23ttm_uimg_buffer.setMinimum(1)
        self.spinBox_pispad23ttm_uimg_buffer.setMaximum(8388608)
        self.spinBox_pispad23ttm_uimg_buffer.setValue(1048576)

        self.gridLayout_pi_timetagging.addWidget(self.spinBox_pispad23ttm_uimg_buffer, 3, 1, 1, 1)

        self.label_pispad23ttm_uimg_batch = QLabel(self.tab_pi_timetagging)
        self.label_pispad23ttm_uimg_batch.setObjectName(u"label_pispad23ttm_uimg_batch")

        self.gridLayout_pi_timetagging.addWidget(self.label_pispad23ttm_uimg_batch, 4, 0, 1, 1)

        self.spinBox_pispad23ttm_uimg_batch = QSpinBox(self.tab_pi_timetagging)
        self.spinBox_pispad23ttm_uimg_batch.setObjectName(u"spinBox_pispad23ttm_uimg_batch")
        self.spinBox_pispad23ttm_uimg_batch.setMinimum(1)
        self.spinBox_pispad23ttm_uimg_batch.setMaximum(65536)
        self.spinBox_pispad23ttm_uimg_batch.setValue(4096)

        self.gridLayout_pi_timetagging.addWidget(self.spinBox_pispad23ttm_uimg_batch, 4, 1, 1, 1)

        self.pushButton_pispad23ttm_force_calibration = QPushButton(self.tab_pi_timetagging)
        self.pushButton_pispad23ttm_force_calibration.setObjectName(u"pushButton_pispad23ttm_force_calibration")

        self.gridLayout_pi_timetagging.addWidget(self.pushButton_pispad23ttm_force_calibration, 13, 0, 1, 3)

        self.label_pispad23ttm_status = QLabel(self.tab_pi_timetagging)
        self.label_pispad23ttm_status.setObjectName(u"label_pispad23ttm_status")
        self.label_pispad23ttm_status.setWordWrap(True)

        self.gridLayout_pi_timetagging.addWidget(self.label_pispad23ttm_status, 15, 0, 1, 3)

        self.plainTextEdit_pispad23ttm_log = QPlainTextEdit(self.tab_pi_timetagging)
        self.plainTextEdit_pispad23ttm_log.setObjectName(u"plainTextEdit_pispad23ttm_log")
        self.plainTextEdit_pispad23ttm_log.setReadOnly(True)
        self.plainTextEdit_pispad23ttm_log.setMaximumBlockCount(5000)

        self.gridLayout_pi_timetagging.addWidget(self.plainTextEdit_pispad23ttm_log, 16, 0, 1, 3)

        self.label_pispad23_mode = QLabel(self.tab_pi_timetagging)
        self.label_pispad23_mode.setObjectName(u"label_pispad23_mode")

        self.gridLayout_pi_timetagging.addWidget(self.label_pispad23_mode, 0, 2, 1, 1)

        self.label_pispad23_channels = QLabel(self.tab_pi_timetagging)
        self.label_pispad23_channels.setObjectName(u"label_pispad23_channels")

        self.gridLayout_pi_timetagging.addWidget(self.label_pispad23_channels, 5, 0, 1, 1)

        self.spinBox_pispad23_channels = QSpinBox(self.tab_pi_timetagging)
        self.spinBox_pispad23_channels.setObjectName(u"spinBox_pispad23_channels")
        self.spinBox_pispad23_channels.setMinimum(1)
        self.spinBox_pispad23_channels.setMaximum(25)
        self.spinBox_pispad23_channels.setValue(25)

        self.gridLayout_pi_timetagging.addWidget(self.spinBox_pispad23_channels, 5, 1, 1, 1)

        self.checkBox_pispad23_external_frame = QCheckBox(self.tab_pi_timetagging)
        self.checkBox_pispad23_external_frame.setObjectName(u"checkBox_pispad23_external_frame")
        self.checkBox_pispad23_external_frame.setChecked(True)

        self.gridLayout_pi_timetagging.addWidget(self.checkBox_pispad23_external_frame, 6, 0, 1, 3)

        self.label_pispad23_intensity_dwell = QLabel(self.tab_pi_timetagging)
        self.label_pispad23_intensity_dwell.setObjectName(u"label_pispad23_intensity_dwell")

        self.gridLayout_pi_timetagging.addWidget(self.label_pispad23_intensity_dwell, 7, 0, 1, 1)

        self.doubleSpinBox_pispad23_intensity_dwell = QDoubleSpinBox(self.tab_pi_timetagging)
        self.doubleSpinBox_pispad23_intensity_dwell.setObjectName(u"doubleSpinBox_pispad23_intensity_dwell")
        self.doubleSpinBox_pispad23_intensity_dwell.setMaximum(1000000.000000000000000)
        self.doubleSpinBox_pispad23_intensity_dwell.setDecimals(3)

        self.gridLayout_pi_timetagging.addWidget(self.doubleSpinBox_pispad23_intensity_dwell, 7, 1, 1, 1)

        self.label_pispad23_verbosity = QLabel(self.tab_pi_timetagging)
        self.label_pispad23_verbosity.setObjectName(u"label_pispad23_verbosity")

        self.gridLayout_pi_timetagging.addWidget(self.label_pispad23_verbosity, 12, 0, 1, 1)

        self.comboBox_pispad23_verbosity = QComboBox(self.tab_pi_timetagging)
        self.comboBox_pispad23_verbosity.addItem("")
        self.comboBox_pispad23_verbosity.addItem("")
        self.comboBox_pispad23_verbosity.addItem("")
        self.comboBox_pispad23_verbosity.setObjectName(u"comboBox_pispad23_verbosity")

        self.gridLayout_pi_timetagging.addWidget(self.comboBox_pispad23_verbosity, 12, 1, 1, 2)

        self.pushButton_pispad23_convert_tdc = QPushButton(self.tab_pi_timetagging)
        self.pushButton_pispad23_convert_tdc.setObjectName(u"pushButton_pispad23_convert_tdc")

        self.gridLayout_pi_timetagging.addWidget(self.pushButton_pispad23_convert_tdc, 14, 0, 1, 3)

        self.tabWidget_3.addTab(self.tab_pi_timetagging, "")

        self.gridLayout_76.addWidget(self.tabWidget_3, 2, 0, 1, 2)

        self.tabWidget_2.addTab(self.tab_14, "")

        self.gridLayout_37.addWidget(self.tabWidget_2, 0, 0, 1, 1)


        self.gridLayout_config.addLayout(self.gridLayout_37, 4, 0, 1, 1)

        self.tabWidget.addTab(self.tab_config, "")

        self.gridLayout_11.addWidget(self.tabWidget, 0, 0, 1, 1)


        self.gridLayout_2.addLayout(self.gridLayout_11, 0, 0, 1, 1)

        MainWindowDesign.setCentralWidget(self.centralwidget)
        self.dockWidget_preview = QDockWidget(MainWindowDesign)
        self.dockWidget_preview.setObjectName(u"dockWidget_preview")
        sizePolicy3 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy3.setHorizontalStretch(0)
        sizePolicy3.setVerticalStretch(0)
        sizePolicy3.setHeightForWidth(self.dockWidget_preview.sizePolicy().hasHeightForWidth())
        self.dockWidget_preview.setSizePolicy(sizePolicy3)
        self.dockWidget_preview.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetFloatable|QDockWidget.DockWidgetFeature.DockWidgetMovable)
        self.dockWidgetContents_8 = QWidget()
        self.dockWidgetContents_8.setObjectName(u"dockWidgetContents_8")
        self.gridLayout_15 = QGridLayout(self.dockWidgetContents_8)
        self.gridLayout_15.setSpacing(4)
        self.gridLayout_15.setObjectName(u"gridLayout_15")
        self.gridLayout_15.setContentsMargins(4, 4, 4, 4)
        self.gridLayout_108 = QGridLayout()
        self.gridLayout_108.setObjectName(u"gridLayout_108")
        self.groupBox_9 = QGroupBox(self.dockWidgetContents_8)
        self.groupBox_9.setObjectName(u"groupBox_9")
        self.gridLayout_30 = QGridLayout(self.groupBox_9)
        self.gridLayout_30.setSpacing(4)
        self.gridLayout_30.setObjectName(u"gridLayout_30")
        self.gridLayout_30.setContentsMargins(4, 4, 4, 4)
        self.gridLayout_105 = QGridLayout()
        self.gridLayout_105.setObjectName(u"gridLayout_105")
        self.groupBox_13 = QGroupBox(self.groupBox_9)
        self.groupBox_13.setObjectName(u"groupBox_13")
        self.gridLayout_86 = QGridLayout(self.groupBox_13)
        self.gridLayout_86.setSpacing(4)
        self.gridLayout_86.setObjectName(u"gridLayout_86")
        self.gridLayout_86.setContentsMargins(4, 4, 4, 4)
        self.comboBox_spad_channels = QComboBox(self.groupBox_13)
        self.comboBox_spad_channels.addItem("")
        self.comboBox_spad_channels.addItem("")
        self.comboBox_spad_channels.setObjectName(u"comboBox_spad_channels")

        self.gridLayout_86.addWidget(self.comboBox_spad_channels, 0, 0, 1, 1)


        self.gridLayout_105.addWidget(self.groupBox_13, 1, 1, 2, 1)

        self.checkBox_fifo_analog = QCheckBox(self.groupBox_9)
        self.checkBox_fifo_analog.setObjectName(u"checkBox_fifo_analog")

        self.gridLayout_105.addWidget(self.checkBox_fifo_analog, 2, 0, 1, 1)

        self.comboBox_detector_model = ElidedComboBox(self.groupBox_9)
        self.comboBox_detector_model.addItem("")
        self.comboBox_detector_model.addItem("")
        self.comboBox_detector_model.addItem("")
        self.comboBox_detector_model.addItem("")
        self.comboBox_detector_model.addItem("")
        self.comboBox_detector_model.setObjectName(u"comboBox_detector_model")
        self.comboBox_detector_model.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.comboBox_detector_model.setMinimumContentsLength(20)

        self.gridLayout_105.addWidget(self.comboBox_detector_model, 0, 1, 1, 2)

        self.label_detector_model = QLabel(self.groupBox_9)
        self.label_detector_model.setObjectName(u"label_detector_model")

        self.gridLayout_105.addWidget(self.label_detector_model, 0, 0, 1, 1)

        self.checkBox_fifo_digital = QCheckBox(self.groupBox_9)
        self.checkBox_fifo_digital.setObjectName(u"checkBox_fifo_digital")
        self.checkBox_fifo_digital.setChecked(True)

        self.gridLayout_105.addWidget(self.checkBox_fifo_digital, 1, 0, 1, 1)

        self.groupBox_12 = QGroupBox(self.groupBox_9)
        self.groupBox_12.setObjectName(u"groupBox_12")
        self.gridLayout_85 = QGridLayout(self.groupBox_12)
        self.gridLayout_85.setSpacing(4)
        self.gridLayout_85.setObjectName(u"gridLayout_85")
        self.gridLayout_85.setContentsMargins(4, 4, 4, 4)
        self.checkBox_DFD = QCheckBox(self.groupBox_12)
        self.checkBox_DFD.setObjectName(u"checkBox_DFD")
        sizePolicy.setHeightForWidth(self.checkBox_DFD.sizePolicy().hasHeightForWidth())
        self.checkBox_DFD.setSizePolicy(sizePolicy)

        self.gridLayout_85.addWidget(self.checkBox_DFD, 0, 0, 1, 1)


        self.gridLayout_105.addWidget(self.groupBox_12, 1, 2, 2, 1)


        self.gridLayout_30.addLayout(self.gridLayout_105, 1, 0, 1, 1)


        self.gridLayout_108.addWidget(self.groupBox_9, 1, 1, 1, 2)

        self.groupBox_11 = QGroupBox(self.dockWidgetContents_8)
        self.groupBox_11.setObjectName(u"groupBox_11")
        sizePolicy2.setHeightForWidth(self.groupBox_11.sizePolicy().hasHeightForWidth())
        self.groupBox_11.setSizePolicy(sizePolicy2)
        self.gridLayout_81 = QGridLayout(self.groupBox_11)
        self.gridLayout_81.setSpacing(4)
        self.gridLayout_81.setObjectName(u"gridLayout_81")
        self.gridLayout_81.setContentsMargins(4, 4, 4, 4)
        self.pushButton_previewStart = QPushButton(self.groupBox_11)
        self.pushButton_previewStart.setObjectName(u"pushButton_previewStart")
        font2 = QFont()
        font2.setPointSize(10)
        self.pushButton_previewStart.setFont(font2)
        self.pushButton_previewStart.setStyleSheet(u"QPushButton:disabled {\n"
"    qproperty-iconOpacity: 0.05;\n"
"}\n"
"")
        icon = QIcon(QIcon.fromTheme(QIcon.ThemeIcon.MediaPlaybackStart))
        self.pushButton_previewStart.setIcon(icon)
        self.pushButton_previewStart.setIconSize(QSize(20, 20))
        self.pushButton_previewStart.setFlat(False)

        self.gridLayout_81.addWidget(self.pushButton_previewStart, 0, 1, 1, 1)

        self.pushButton_stop = QPushButton(self.groupBox_11)
        self.pushButton_stop.setObjectName(u"pushButton_stop")
        self.pushButton_stop.setEnabled(False)
        sizePolicy1.setHeightForWidth(self.pushButton_stop.sizePolicy().hasHeightForWidth())
        self.pushButton_stop.setSizePolicy(sizePolicy1)
        self.pushButton_stop.setFont(font2)
        self.pushButton_stop.setStyleSheet(u"QPushButton:disabled {\n"
"    qproperty-iconOpacity: 0.05;\n"
"}\n"
"")
        icon1 = QIcon(QIcon.fromTheme(QIcon.ThemeIcon.MediaPlaybackStop))
        self.pushButton_stop.setIcon(icon1)
        self.pushButton_stop.setIconSize(QSize(20, 20))
        self.pushButton_stop.setFlat(False)

        self.gridLayout_81.addWidget(self.pushButton_stop, 2, 1, 1, 1)

        self.pushButton_acquisitionStart = QPushButton(self.groupBox_11)
        self.pushButton_acquisitionStart.setObjectName(u"pushButton_acquisitionStart")
        self.pushButton_acquisitionStart.setFont(font2)
        self.pushButton_acquisitionStart.setStyleSheet(u"QPushButton:disabled {\n"
"    qproperty-iconOpacity: 0.05;\n"
"}\n"
"")
        icon2 = QIcon(QIcon.fromTheme(QIcon.ThemeIcon.MediaRecord))
        self.pushButton_acquisitionStart.setIcon(icon2)
        self.pushButton_acquisitionStart.setIconSize(QSize(20, 20))
        self.pushButton_acquisitionStart.setFlat(False)

        self.gridLayout_81.addWidget(self.pushButton_acquisitionStart, 1, 1, 1, 1)

        self.groupBox_19 = QGroupBox(self.groupBox_11)
        self.groupBox_19.setObjectName(u"groupBox_19")
        sizePolicy3.setHeightForWidth(self.groupBox_19.sizePolicy().hasHeightForWidth())
        self.groupBox_19.setSizePolicy(sizePolicy3)
        self.gridLayout_90 = QGridLayout(self.groupBox_19)
        self.gridLayout_90.setSpacing(4)
        self.gridLayout_90.setObjectName(u"gridLayout_90")
        self.gridLayout_90.setContentsMargins(4, 4, 4, 4)
        self.checkBox_showPreview = QCheckBox(self.groupBox_19)
        self.checkBox_showPreview.setObjectName(u"checkBox_showPreview")
        sizePolicy1.setHeightForWidth(self.checkBox_showPreview.sizePolicy().hasHeightForWidth())
        self.checkBox_showPreview.setSizePolicy(sizePolicy1)
        self.checkBox_showPreview.setChecked(True)

        self.gridLayout_90.addWidget(self.checkBox_showPreview, 0, 0, 1, 1)


        self.gridLayout_81.addWidget(self.groupBox_19, 3, 1, 1, 1)


        self.gridLayout_108.addWidget(self.groupBox_11, 1, 0, 2, 1)

        self.groupBox_16 = QGroupBox(self.dockWidgetContents_8)
        self.groupBox_16.setObjectName(u"groupBox_16")
        sizePolicy3.setHeightForWidth(self.groupBox_16.sizePolicy().hasHeightForWidth())
        self.groupBox_16.setSizePolicy(sizePolicy3)
        self.gridLayout_87 = QGridLayout(self.groupBox_16)
        self.gridLayout_87.setSpacing(4)
        self.gridLayout_87.setObjectName(u"gridLayout_87")
        self.gridLayout_87.setContentsMargins(4, 4, 4, 4)
        self.label_FPGA_status = QLabel(self.groupBox_16)
        self.label_FPGA_status.setObjectName(u"label_FPGA_status")

        self.gridLayout_87.addWidget(self.label_FPGA_status, 0, 0, 1, 2)

        self.pushButton_fpga_connection_cmd = QPushButton(self.groupBox_16)
        self.pushButton_fpga_connection_cmd.setObjectName(u"pushButton_fpga_connection_cmd")
        self.pushButton_fpga_connection_cmd.setCheckable(True)

        self.gridLayout_87.addWidget(self.pushButton_fpga_connection_cmd, 1, 0, 1, 1)

        self.horizontalSpacer_31 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_87.addItem(self.horizontalSpacer_31, 1, 1, 1, 1)


        self.gridLayout_108.addWidget(self.groupBox_16, 2, 2, 1, 1)

        self.groupBox_18 = QGroupBox(self.dockWidgetContents_8)
        self.groupBox_18.setObjectName(u"groupBox_18")
        self.gridLayout_89 = QGridLayout(self.groupBox_18)
        self.gridLayout_89.setSpacing(4)
        self.gridLayout_89.setObjectName(u"gridLayout_89")
        self.gridLayout_89.setContentsMargins(4, 4, 4, 4)
        self.pushButton_14 = QPushButton(self.groupBox_18)
        self.pushButton_14.setObjectName(u"pushButton_14")

        self.gridLayout_89.addWidget(self.pushButton_14, 1, 0, 1, 1)

        self.pushButton_externalProgram = QPushButton(self.groupBox_18)
        self.pushButton_externalProgram.setObjectName(u"pushButton_externalProgram")
        self.pushButton_externalProgram.setEnabled(False)

        self.gridLayout_89.addWidget(self.pushButton_externalProgram, 2, 0, 1, 1)


        self.gridLayout_108.addWidget(self.groupBox_18, 2, 1, 1, 1)

        self.groupBox_10 = QGroupBox(self.dockWidgetContents_8)
        self.groupBox_10.setObjectName(u"groupBox_10")
        self.gridLayout_80 = QGridLayout(self.groupBox_10)
        self.gridLayout_80.setSpacing(4)
        self.gridLayout_80.setObjectName(u"gridLayout_80")
        self.gridLayout_80.setContentsMargins(4, 4, 4, 4)
        self.checkBox_ttmActivate = QCheckBox(self.groupBox_10)
        self.checkBox_ttmActivate.setObjectName(u"checkBox_ttmActivate")
        sizePolicy.setHeightForWidth(self.checkBox_ttmActivate.sizePolicy().hasHeightForWidth())
        self.checkBox_ttmActivate.setSizePolicy(sizePolicy)

        self.gridLayout_80.addWidget(self.checkBox_ttmActivate, 0, 0, 1, 1)

        self.checkBox_pispad23ttmActivate = QCheckBox(self.groupBox_10)
        self.checkBox_pispad23ttmActivate.setObjectName(u"checkBox_pispad23ttmActivate")

        self.gridLayout_80.addWidget(self.checkBox_pispad23ttmActivate, 0, 2, 1, 1)

        self.checkBox_uttmActivate = QCheckBox(self.groupBox_10)
        self.checkBox_uttmActivate.setObjectName(u"checkBox_uttmActivate")
        sizePolicy.setHeightForWidth(self.checkBox_uttmActivate.sizePolicy().hasHeightForWidth())
        self.checkBox_uttmActivate.setSizePolicy(sizePolicy)

        self.gridLayout_80.addWidget(self.checkBox_uttmActivate, 0, 1, 1, 1)

        self.horizontalSpacer_30 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_80.addItem(self.horizontalSpacer_30, 0, 3, 1, 1)


        self.gridLayout_108.addWidget(self.groupBox_10, 3, 0, 1, 3)


        self.gridLayout_15.addLayout(self.gridLayout_108, 0, 0, 1, 1)

        self.dockWidget_preview.setWidget(self.dockWidgetContents_8)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.dockWidget_preview)
        self.dockWidget_temporal = QDockWidget(MainWindowDesign)
        self.dockWidget_temporal.setObjectName(u"dockWidget_temporal")
        self.dockWidget_temporal.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetFloatable|QDockWidget.DockWidgetFeature.DockWidgetMovable)
        self.dockWidgetContents_3 = QWidget()
        self.dockWidgetContents_3.setObjectName(u"dockWidgetContents_3")
        self.gridLayout_9 = QGridLayout(self.dockWidgetContents_3)
        self.gridLayout_9.setSpacing(4)
        self.gridLayout_9.setObjectName(u"gridLayout_9")
        self.gridLayout_9.setContentsMargins(4, 4, 4, 4)
        self.verticalSpacer_11 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_9.addItem(self.verticalSpacer_11, 2, 0, 1, 1)

        self.gridLayout_8 = QGridLayout()
        self.gridLayout_8.setSpacing(4)
        self.gridLayout_8.setObjectName(u"gridLayout_8")
        self.gridLayout_8.setContentsMargins(4, 4, 4, 4)
        self.label_frame_time = QLabel(self.dockWidgetContents_3)
        self.label_frame_time.setObjectName(u"label_frame_time")

        self.gridLayout_8.addWidget(self.label_frame_time, 3, 0, 1, 1)

        self.label_timeresolution = QLabel(self.dockWidgetContents_3)
        self.label_timeresolution.setObjectName(u"label_timeresolution")

        self.gridLayout_8.addWidget(self.label_timeresolution, 0, 0, 1, 1)

        self.checkBox_waitOnlyFirstTime = QCheckBox(self.dockWidgetContents_3)
        self.checkBox_waitOnlyFirstTime.setObjectName(u"checkBox_waitOnlyFirstTime")

        self.gridLayout_8.addWidget(self.checkBox_waitOnlyFirstTime, 4, 0, 1, 2)

        self.label_dwell_time_2 = QLabel(self.dockWidgetContents_3)
        self.label_dwell_time_2.setObjectName(u"label_dwell_time_2")

        self.gridLayout_8.addWidget(self.label_dwell_time_2, 2, 0, 1, 1)

        self.spinBox_time_bin_per_px = QSpinBox(self.dockWidgetContents_3)
        self.spinBox_time_bin_per_px.setObjectName(u"spinBox_time_bin_per_px")
        self.spinBox_time_bin_per_px.setKeyboardTracking(False)
        self.spinBox_time_bin_per_px.setMaximum(100000)
        self.spinBox_time_bin_per_px.setValue(10)

        self.gridLayout_8.addWidget(self.spinBox_time_bin_per_px, 1, 1, 1, 1)

        self.checkBox_laserOffAfterMeas = QCheckBox(self.dockWidgetContents_3)
        self.checkBox_laserOffAfterMeas.setObjectName(u"checkBox_laserOffAfterMeas")
        self.checkBox_laserOffAfterMeas.setChecked(True)

        self.gridLayout_8.addWidget(self.checkBox_laserOffAfterMeas, 6, 1, 1, 1)

        self.label_frame_time_2 = QLabel(self.dockWidgetContents_3)
        self.label_frame_time_2.setObjectName(u"label_frame_time_2")

        self.gridLayout_8.addWidget(self.label_frame_time_2, 5, 0, 1, 1)

        self.spinBox_waitForLaser = QDoubleSpinBox(self.dockWidgetContents_3)
        self.spinBox_waitForLaser.setObjectName(u"spinBox_waitForLaser")
        self.spinBox_waitForLaser.setKeyboardTracking(False)
        self.spinBox_waitForLaser.setMaximum(3600000.000000000000000)

        self.gridLayout_8.addWidget(self.spinBox_waitForLaser, 3, 1, 1, 1)

        self.spinBox_timeresolution = QDoubleSpinBox(self.dockWidgetContents_3)
        self.spinBox_timeresolution.setObjectName(u"spinBox_timeresolution")
        self.spinBox_timeresolution.setKeyboardTracking(False)
        self.spinBox_timeresolution.setDecimals(4)
        self.spinBox_timeresolution.setMinimum(0.000100000000000)
        self.spinBox_timeresolution.setMaximum(10000000000000.000000000000000)
        self.spinBox_timeresolution.setValue(1.000000000000000)

        self.gridLayout_8.addWidget(self.spinBox_timeresolution, 0, 1, 1, 1)

        self.label_dwell_time_val = QLabel(self.dockWidgetContents_3)
        self.label_dwell_time_val.setObjectName(u"label_dwell_time_val")

        self.gridLayout_8.addWidget(self.label_dwell_time_val, 2, 1, 1, 1)

        self.spinBox_waitAfterFrame = QDoubleSpinBox(self.dockWidgetContents_3)
        self.spinBox_waitAfterFrame.setObjectName(u"spinBox_waitAfterFrame")
        self.spinBox_waitAfterFrame.setKeyboardTracking(False)
        self.spinBox_waitAfterFrame.setMaximum(3600000.000000000000000)

        self.gridLayout_8.addWidget(self.spinBox_waitAfterFrame, 5, 1, 1, 1)

        self.label_time_bin_per_px = QLabel(self.dockWidgetContents_3)
        self.label_time_bin_per_px.setObjectName(u"label_time_bin_per_px")

        self.gridLayout_8.addWidget(self.label_time_bin_per_px, 1, 0, 1, 1)

        self.label_29 = QLabel(self.dockWidgetContents_3)
        self.label_29.setObjectName(u"label_29")

        self.gridLayout_8.addWidget(self.label_29, 6, 0, 1, 1)


        self.gridLayout_9.addLayout(self.gridLayout_8, 1, 0, 1, 1)

        self.dockWidget_temporal.setWidget(self.dockWidgetContents_3)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.dockWidget_temporal)
        self.dockWidget_2 = QDockWidget(MainWindowDesign)
        self.dockWidget_2.setObjectName(u"dockWidget_2")
        self.dockWidget_2.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetFloatable|QDockWidget.DockWidgetFeature.DockWidgetMovable)
        self.dockWidgetContents_2 = QWidget()
        self.dockWidgetContents_2.setObjectName(u"dockWidgetContents_2")
        self.gridLayout_6 = QGridLayout(self.dockWidgetContents_2)
        self.gridLayout_6.setObjectName(u"gridLayout_6")
        self.gridLayout_5 = QGridLayout()
        self.gridLayout_5.setObjectName(u"gridLayout_5")
        self.gridLayout_5.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        self.pushButton_18 = QPushButton(self.dockWidgetContents_2)
        self.pushButton_18.setObjectName(u"pushButton_18")

        self.gridLayout_5.addWidget(self.pushButton_18, 3, 3, 1, 2)

        self.label_nx = QLabel(self.dockWidgetContents_2)
        self.label_nx.setObjectName(u"label_nx")

        self.gridLayout_5.addWidget(self.label_nx, 0, 0, 1, 1)

        self.label_pixelsize_x = QLabel(self.dockWidgetContents_2)
        self.label_pixelsize_x.setObjectName(u"label_pixelsize_x")

        self.gridLayout_5.addWidget(self.label_pixelsize_x, 0, 4, 1, 1)

        self.spinBox_nrepetition = QSpinBox(self.dockWidgetContents_2)
        self.spinBox_nrepetition.setObjectName(u"spinBox_nrepetition")
        self.spinBox_nrepetition.setMinimum(1)
        self.spinBox_nrepetition.setMaximum(200000)
        self.spinBox_nrepetition.setValue(1)

        self.gridLayout_5.addWidget(self.spinBox_nrepetition, 3, 1, 1, 1)

        self.label_105 = QLabel(self.dockWidgetContents_2)
        self.label_105.setObjectName(u"label_105")

        self.gridLayout_5.addWidget(self.label_105, 0, 3, 1, 1)

        self.label_pixelsize_y = QLabel(self.dockWidgetContents_2)
        self.label_pixelsize_y.setObjectName(u"label_pixelsize_y")

        self.gridLayout_5.addWidget(self.label_pixelsize_y, 1, 4, 1, 1)

        self.label_nframe = QLabel(self.dockWidgetContents_2)
        self.label_nframe.setObjectName(u"label_nframe")

        self.gridLayout_5.addWidget(self.label_nframe, 2, 0, 1, 1)

        self.spinBox_nx = QSpinBox(self.dockWidgetContents_2)
        self.spinBox_nx.setObjectName(u"spinBox_nx")
        self.spinBox_nx.setMinimum(1)
        self.spinBox_nx.setMaximum(999999999)
        self.spinBox_nx.setValue(512)

        self.gridLayout_5.addWidget(self.spinBox_nx, 0, 1, 1, 1)

        self.label_ny = QLabel(self.dockWidgetContents_2)
        self.label_ny.setObjectName(u"label_ny")

        self.gridLayout_5.addWidget(self.label_ny, 1, 0, 1, 1)

        self.spinBox_ny = QSpinBox(self.dockWidgetContents_2)
        self.spinBox_ny.setObjectName(u"spinBox_ny")
        self.spinBox_ny.setMinimum(1)
        self.spinBox_ny.setMaximum(999999999)
        self.spinBox_ny.setValue(512)

        self.gridLayout_5.addWidget(self.spinBox_ny, 1, 1, 1, 1)

        self.label_nrepetition = QLabel(self.dockWidgetContents_2)
        self.label_nrepetition.setObjectName(u"label_nrepetition")

        self.gridLayout_5.addWidget(self.label_nrepetition, 3, 0, 1, 1)

        self.label_104 = QLabel(self.dockWidgetContents_2)
        self.label_104.setObjectName(u"label_104")

        self.gridLayout_5.addWidget(self.label_104, 1, 3, 1, 1)

        self.label_101 = QLabel(self.dockWidgetContents_2)
        self.label_101.setObjectName(u"label_101")

        self.gridLayout_5.addWidget(self.label_101, 2, 3, 1, 1)

        self.spinBox_nframe = QSpinBox(self.dockWidgetContents_2)
        self.spinBox_nframe.setObjectName(u"spinBox_nframe")
        self.spinBox_nframe.setMinimum(1)
        self.spinBox_nframe.setMaximum(999999999)
        self.spinBox_nframe.setValue(1)

        self.gridLayout_5.addWidget(self.spinBox_nframe, 2, 1, 1, 1)

        self.label_pixelsize_z = QLabel(self.dockWidgetContents_2)
        self.label_pixelsize_z.setObjectName(u"label_pixelsize_z")

        self.gridLayout_5.addWidget(self.label_pixelsize_z, 2, 4, 1, 1)

        self.horizontalSpacer_28 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_5.addItem(self.horizontalSpacer_28, 1, 2, 1, 1)


        self.gridLayout_6.addLayout(self.gridLayout_5, 0, 0, 1, 1)

        self.verticalSpacer_17 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_6.addItem(self.verticalSpacer_17, 1, 0, 1, 1)

        self.dockWidget_2.setWidget(self.dockWidgetContents_2)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.dockWidget_2)
        self.dockWidget_fingerprint = QDockWidget(MainWindowDesign)
        self.dockWidget_fingerprint.setObjectName(u"dockWidget_fingerprint")
        self.dockWidget_fingerprint.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetFloatable|QDockWidget.DockWidgetFeature.DockWidgetMovable)
        self.dockWidgetContents_5 = QWidget()
        self.dockWidgetContents_5.setObjectName(u"dockWidgetContents_5")
        self.gridLayout_12 = QGridLayout(self.dockWidgetContents_5)
        self.gridLayout_12.setObjectName(u"gridLayout_12")
        self.scrollArea_6 = QScrollArea(self.dockWidgetContents_5)
        self.scrollArea_6.setObjectName(u"scrollArea_6")
        self.scrollArea_6.setWidgetResizable(True)
        self.scrollAreaWidgetContents_4 = QWidget()
        self.scrollAreaWidgetContents_4.setObjectName(u"scrollAreaWidgetContents_4")
        self.scrollAreaWidgetContents_4.setGeometry(QRect(0, 0, 478, 125))
        self.gridLayout_68 = QGridLayout(self.scrollAreaWidgetContents_4)
        self.gridLayout_68.setObjectName(u"gridLayout_68")
        self.gridLayout_3434 = QGridLayout()
        self.gridLayout_3434.setObjectName(u"gridLayout_3434")
        self.gridLayout_3434.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        self.gridLayout_47 = QGridLayout()
        self.gridLayout_47.setObjectName(u"gridLayout_47")
        self.gridLayout_microimage = QGridLayout()
        self.gridLayout_microimage.setObjectName(u"gridLayout_microimage")

        self.gridLayout_47.addLayout(self.gridLayout_microimage, 0, 0, 4, 4)

        self.label_microimage = QLabel(self.scrollAreaWidgetContents_4)
        self.label_microimage.setObjectName(u"label_microimage")

        self.gridLayout_47.addWidget(self.label_microimage, 0, 4, 1, 1)

        self.comboBox_fingerprint = QComboBox(self.scrollAreaWidgetContents_4)
        self.comboBox_fingerprint.addItem("")
        self.comboBox_fingerprint.addItem("")
        self.comboBox_fingerprint.addItem("")
        self.comboBox_fingerprint.setObjectName(u"comboBox_fingerprint")
        sizePolicy1.setHeightForWidth(self.comboBox_fingerprint.sizePolicy().hasHeightForWidth())
        self.comboBox_fingerprint.setSizePolicy(sizePolicy1)
        self.comboBox_fingerprint.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)

        self.gridLayout_47.addWidget(self.comboBox_fingerprint, 0, 5, 1, 1)

        self.pushButton_4 = QPushButton(self.scrollAreaWidgetContents_4)
        self.pushButton_4.setObjectName(u"pushButton_4")

        self.gridLayout_47.addWidget(self.pushButton_4, 1, 4, 1, 2)

        self.checkBox_autoscale_fingerprint = QCheckBox(self.scrollAreaWidgetContents_4)
        self.checkBox_autoscale_fingerprint.setObjectName(u"checkBox_autoscale_fingerprint")
        self.checkBox_autoscale_fingerprint.setChecked(True)

        self.gridLayout_47.addWidget(self.checkBox_autoscale_fingerprint, 2, 4, 1, 2)

        self.verticalSpacer_15 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_47.addItem(self.verticalSpacer_15, 3, 4, 1, 1)


        self.gridLayout_3434.addLayout(self.gridLayout_47, 0, 0, 1, 1)


        self.gridLayout_68.addLayout(self.gridLayout_3434, 0, 0, 1, 1)

        self.scrollArea_6.setWidget(self.scrollAreaWidgetContents_4)

        self.gridLayout_12.addWidget(self.scrollArea_6, 0, 0, 1, 1)

        self.dockWidget_fingerprint.setWidget(self.dockWidgetContents_5)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.dockWidget_fingerprint)
        self.dockWidget_trace = QDockWidget(MainWindowDesign)
        self.dockWidget_trace.setObjectName(u"dockWidget_trace")
        self.dockWidget_trace.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetFloatable|QDockWidget.DockWidgetFeature.DockWidgetMovable)
        self.dockWidgetContents_19 = QWidget()
        self.dockWidgetContents_19.setObjectName(u"dockWidgetContents_19")
        self.gridLayout_19 = QGridLayout(self.dockWidgetContents_19)
        self.gridLayout_19.setObjectName(u"gridLayout_19")
        self.gridLayout_trace = QGridLayout()
        self.gridLayout_trace.setObjectName(u"gridLayout_trace")

        self.gridLayout_19.addLayout(self.gridLayout_trace, 0, 0, 1, 1)

        self.dockWidget_trace.setWidget(self.dockWidgetContents_19)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.dockWidget_trace)
        self.dockWidget_statistics = QDockWidget(MainWindowDesign)
        self.dockWidget_statistics.setObjectName(u"dockWidget_statistics")
        self.dockWidget_statistics.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetFloatable|QDockWidget.DockWidgetFeature.DockWidgetMovable)
        self.dockWidgetContents_6 = QWidget()
        self.dockWidgetContents_6.setObjectName(u"dockWidgetContents_6")
        self.gridLayout_14 = QGridLayout(self.dockWidgetContents_6)
        self.gridLayout_14.setObjectName(u"gridLayout_14")
        self.gridLayout_14.setContentsMargins(6, 6, 6, 6)
        self.gridLayout_statistics = QGridLayout()
        self.gridLayout_statistics.setObjectName(u"gridLayout_statistics")
        self.gridLayout_statistics.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.gridLayout_statistics.setHorizontalSpacing(4)
        self.gridLayout_statistics.setVerticalSpacing(3)
        self.progressBar_repetition = QProgressBar(self.dockWidgetContents_6)
        self.progressBar_repetition.setObjectName(u"progressBar_repetition")
        sizePolicy4 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        sizePolicy4.setHorizontalStretch(0)
        sizePolicy4.setVerticalStretch(0)
        sizePolicy4.setHeightForWidth(self.progressBar_repetition.sizePolicy().hasHeightForWidth())
        self.progressBar_repetition.setSizePolicy(sizePolicy4)
        self.progressBar_repetition.setStyleSheet(u"height: 8px;")
        self.progressBar_repetition.setValue(24)

        self.gridLayout_statistics.addWidget(self.progressBar_repetition, 8, 2, 1, 2)

        self.label_70 = QLabel(self.dockWidgetContents_6)
        self.label_70.setObjectName(u"label_70")
        sizePolicy5 = QSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred)
        sizePolicy5.setHorizontalStretch(0)
        sizePolicy5.setVerticalStretch(0)
        sizePolicy5.setHeightForWidth(self.label_70.sizePolicy().hasHeightForWidth())
        self.label_70.setSizePolicy(sizePolicy5)

        self.gridLayout_statistics.addWidget(self.label_70, 7, 0, 1, 1)

        self.label_current_repetition_val = QLabel(self.dockWidgetContents_6)
        self.label_current_repetition_val.setObjectName(u"label_current_repetition_val")
        sizePolicy5.setHeightForWidth(self.label_current_repetition_val.sizePolicy().hasHeightForWidth())
        self.label_current_repetition_val.setSizePolicy(sizePolicy5)
        self.label_current_repetition_val.setAlignment(Qt.AlignmentFlag.AlignLeading|Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_statistics.addWidget(self.label_current_repetition_val, 8, 1, 1, 1)

        self.label_expected_dur = QLabel(self.dockWidgetContents_6)
        self.label_expected_dur.setObjectName(u"label_expected_dur")
        sizePolicy5.setHeightForWidth(self.label_expected_dur.sizePolicy().hasHeightForWidth())
        self.label_expected_dur.setSizePolicy(sizePolicy5)
        self.label_expected_dur.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_statistics.addWidget(self.label_expected_dur, 2, 0, 1, 1)

        self.label_71 = QLabel(self.dockWidgetContents_6)
        self.label_71.setObjectName(u"label_71")
        sizePolicy5.setHeightForWidth(self.label_71.sizePolicy().hasHeightForWidth())
        self.label_71.setSizePolicy(sizePolicy5)

        self.gridLayout_statistics.addWidget(self.label_71, 8, 0, 1, 1)

        self.progressBar_saving = QProgressBar(self.dockWidgetContents_6)
        self.progressBar_saving.setObjectName(u"progressBar_saving")
        sizePolicy4.setHeightForWidth(self.progressBar_saving.sizePolicy().hasHeightForWidth())
        self.progressBar_saving.setSizePolicy(sizePolicy4)
        self.progressBar_saving.setStyleSheet(u"height: 8px;")
        self.progressBar_saving.setValue(0)

        self.gridLayout_statistics.addWidget(self.progressBar_saving, 4, 1, 1, 3)

        self.progressBar_fifo_digital = QProgressBar(self.dockWidgetContents_6)
        self.progressBar_fifo_digital.setObjectName(u"progressBar_fifo_digital")
        sizePolicy4.setHeightForWidth(self.progressBar_fifo_digital.sizePolicy().hasHeightForWidth())
        self.progressBar_fifo_digital.setSizePolicy(sizePolicy4)
        self.progressBar_fifo_digital.setStyleSheet(u"height: 8px;")
        self.progressBar_fifo_digital.setValue(24)
        self.progressBar_fifo_digital.setTextVisible(True)

        self.gridLayout_statistics.addWidget(self.progressBar_fifo_digital, 5, 1, 1, 3)

        self.label_current_frame_val = QLabel(self.dockWidgetContents_6)
        self.label_current_frame_val.setObjectName(u"label_current_frame_val")
        sizePolicy5.setHeightForWidth(self.label_current_frame_val.sizePolicy().hasHeightForWidth())
        self.label_current_frame_val.setSizePolicy(sizePolicy5)
        self.label_current_frame_val.setAlignment(Qt.AlignmentFlag.AlignLeading|Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_statistics.addWidget(self.label_current_frame_val, 7, 1, 1, 1)

        self.progressBar_frame = QProgressBar(self.dockWidgetContents_6)
        self.progressBar_frame.setObjectName(u"progressBar_frame")
        sizePolicy4.setHeightForWidth(self.progressBar_frame.sizePolicy().hasHeightForWidth())
        self.progressBar_frame.setSizePolicy(sizePolicy4)
        self.progressBar_frame.setStyleSheet(u"height: 8px;")
        self.progressBar_frame.setValue(24)

        self.gridLayout_statistics.addWidget(self.progressBar_frame, 7, 2, 1, 2)

        self.label_72 = QLabel(self.dockWidgetContents_6)
        self.label_72.setObjectName(u"label_72")
        sizePolicy5.setHeightForWidth(self.label_72.sizePolicy().hasHeightForWidth())
        self.label_72.setSizePolicy(sizePolicy5)

        self.gridLayout_statistics.addWidget(self.label_72, 5, 0, 1, 1)

        self.progressBar_fifo_analog = QProgressBar(self.dockWidgetContents_6)
        self.progressBar_fifo_analog.setObjectName(u"progressBar_fifo_analog")
        sizePolicy4.setHeightForWidth(self.progressBar_fifo_analog.sizePolicy().hasHeightForWidth())
        self.progressBar_fifo_analog.setSizePolicy(sizePolicy4)
        self.progressBar_fifo_analog.setStyleSheet(u"height: 8px;")
        self.progressBar_fifo_analog.setValue(24)

        self.gridLayout_statistics.addWidget(self.progressBar_fifo_analog, 6, 1, 1, 3)

        self.label_85 = QLabel(self.dockWidgetContents_6)
        self.label_85.setObjectName(u"label_85")
        sizePolicy5.setHeightForWidth(self.label_85.sizePolicy().hasHeightForWidth())
        self.label_85.setSizePolicy(sizePolicy5)

        self.gridLayout_statistics.addWidget(self.label_85, 6, 0, 1, 1)

        self.label_87 = QLabel(self.dockWidgetContents_6)
        self.label_87.setObjectName(u"label_87")
        sizePolicy5.setHeightForWidth(self.label_87.sizePolicy().hasHeightForWidth())
        self.label_87.setSizePolicy(sizePolicy5)

        self.gridLayout_statistics.addWidget(self.label_87, 4, 0, 1, 1)

        self.label_tot_num_dat_point = QLabel(self.dockWidgetContents_6)
        self.label_tot_num_dat_point.setObjectName(u"label_tot_num_dat_point")
        sizePolicy6 = QSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Minimum)
        sizePolicy6.setHorizontalStretch(0)
        sizePolicy6.setVerticalStretch(0)
        sizePolicy6.setHeightForWidth(self.label_tot_num_dat_point.sizePolicy().hasHeightForWidth())
        self.label_tot_num_dat_point.setSizePolicy(sizePolicy6)
        self.label_tot_num_dat_point.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_statistics.addWidget(self.label_tot_num_dat_point, 0, 0, 1, 1)

        self.label_current_time = QLabel(self.dockWidgetContents_6)
        self.label_current_time.setObjectName(u"label_current_time")
        sizePolicy5.setHeightForWidth(self.label_current_time.sizePolicy().hasHeightForWidth())
        self.label_current_time.setSizePolicy(sizePolicy5)
        self.label_current_time.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_statistics.addWidget(self.label_current_time, 1, 0, 1, 1)

        self.label_current_time_val = QLabel(self.dockWidgetContents_6)
        self.label_current_time_val.setObjectName(u"label_current_time_val")
        sizePolicy5.setHeightForWidth(self.label_current_time_val.sizePolicy().hasHeightForWidth())
        self.label_current_time_val.setSizePolicy(sizePolicy5)
        self.label_current_time_val.setAlignment(Qt.AlignmentFlag.AlignLeading|Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_statistics.addWidget(self.label_current_time_val, 1, 1, 1, 1)

        self.label_frame_time_val = QLabel(self.dockWidgetContents_6)
        self.label_frame_time_val.setObjectName(u"label_frame_time_val")
        sizePolicy5.setHeightForWidth(self.label_frame_time_val.sizePolicy().hasHeightForWidth())
        self.label_frame_time_val.setSizePolicy(sizePolicy5)
        self.label_frame_time_val.setAlignment(Qt.AlignmentFlag.AlignLeading|Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_statistics.addWidget(self.label_frame_time_val, 2, 1, 1, 1)

        self.label_tot_num_dat_point_val = QLabel(self.dockWidgetContents_6)
        self.label_tot_num_dat_point_val.setObjectName(u"label_tot_num_dat_point_val")
        sizePolicy7 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        sizePolicy7.setHorizontalStretch(0)
        sizePolicy7.setVerticalStretch(0)
        sizePolicy7.setHeightForWidth(self.label_tot_num_dat_point_val.sizePolicy().hasHeightForWidth())
        self.label_tot_num_dat_point_val.setSizePolicy(sizePolicy7)
        self.label_tot_num_dat_point_val.setAlignment(Qt.AlignmentFlag.AlignLeading|Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignVCenter)
        self.label_tot_num_dat_point_val.setWordWrap(True)

        self.gridLayout_statistics.addWidget(self.label_tot_num_dat_point_val, 0, 1, 1, 3)

        self.label_current_time_3 = QLabel(self.dockWidgetContents_6)
        self.label_current_time_3.setObjectName(u"label_current_time_3")
        sizePolicy5.setHeightForWidth(self.label_current_time_3.sizePolicy().hasHeightForWidth())
        self.label_current_time_3.setSizePolicy(sizePolicy5)
        self.label_current_time_3.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_statistics.addWidget(self.label_current_time_3, 1, 2, 1, 1)

        self.label_preview_delay_label = QLabel(self.dockWidgetContents_6)
        self.label_preview_delay_label.setObjectName(u"label_preview_delay_label")
        sizePolicy5.setHeightForWidth(self.label_preview_delay_label.sizePolicy().hasHeightForWidth())
        self.label_preview_delay_label.setSizePolicy(sizePolicy5)
        self.label_preview_delay_label.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_statistics.addWidget(self.label_preview_delay_label, 3, 0, 1, 1)

        self.label_preview_delay = QLabel(self.dockWidgetContents_6)
        self.label_preview_delay.setObjectName(u"label_preview_delay")
        sizePolicy5.setHeightForWidth(self.label_preview_delay.sizePolicy().hasHeightForWidth())
        self.label_preview_delay.setSizePolicy(sizePolicy5)
        self.label_preview_delay.setAlignment(Qt.AlignmentFlag.AlignLeading|Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_statistics.addWidget(self.label_preview_delay, 3, 1, 1, 1)

        self.label_expected_dur_val = QLabel(self.dockWidgetContents_6)
        self.label_expected_dur_val.setObjectName(u"label_expected_dur_val")
        sizePolicy8 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        sizePolicy8.setHorizontalStretch(0)
        sizePolicy8.setVerticalStretch(0)
        sizePolicy8.setHeightForWidth(self.label_expected_dur_val.sizePolicy().hasHeightForWidth())
        self.label_expected_dur_val.setSizePolicy(sizePolicy8)
        self.label_expected_dur_val.setAlignment(Qt.AlignmentFlag.AlignLeading|Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_statistics.addWidget(self.label_expected_dur_val, 1, 3, 1, 1)

        self.label_ETA = QLabel(self.dockWidgetContents_6)
        self.label_ETA.setObjectName(u"label_ETA")
        sizePolicy8.setHeightForWidth(self.label_ETA.sizePolicy().hasHeightForWidth())
        self.label_ETA.setSizePolicy(sizePolicy8)
        self.label_ETA.setAlignment(Qt.AlignmentFlag.AlignLeading|Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_statistics.addWidget(self.label_ETA, 2, 3, 1, 1)

        self.label_ETA_2 = QLabel(self.dockWidgetContents_6)
        self.label_ETA_2.setObjectName(u"label_ETA_2")
        sizePolicy5.setHeightForWidth(self.label_ETA_2.sizePolicy().hasHeightForWidth())
        self.label_ETA_2.setSizePolicy(sizePolicy5)
        self.label_ETA_2.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_statistics.addWidget(self.label_ETA_2, 2, 2, 1, 1)

        self.gridLayout_statistics.setColumnStretch(3, 1)

        self.gridLayout_14.addLayout(self.gridLayout_statistics, 4, 0, 1, 1)

        self.verticalSpacer_13 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_14.addItem(self.verticalSpacer_13, 5, 0, 1, 1)

        self.dockWidget_statistics.setWidget(self.dockWidgetContents_6)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.dockWidget_statistics)
        self.statusBar = QStatusBar(MainWindowDesign)
        self.statusBar.setObjectName(u"statusBar")
        MainWindowDesign.setStatusBar(self.statusBar)
        self.dockWidget_pos = QDockWidget(MainWindowDesign)
        self.dockWidget_pos.setObjectName(u"dockWidget_pos")
        self.dockWidget_pos.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetFloatable|QDockWidget.DockWidgetFeature.DockWidgetMovable)
        self.dockWidgetContents_9 = QWidget()
        self.dockWidgetContents_9.setObjectName(u"dockWidgetContents_9")
        self.gridLayout_17 = QGridLayout(self.dockWidgetContents_9)
        self.gridLayout_17.setObjectName(u"gridLayout_17")
        self.gridLayout_109 = QGridLayout()
        self.gridLayout_109.setObjectName(u"gridLayout_109")
        self.label_22 = QLabel(self.dockWidgetContents_9)
        self.label_22.setObjectName(u"label_22")

        self.gridLayout_109.addWidget(self.label_22, 2, 3, 1, 1)

        self.label_4 = QLabel(self.dockWidgetContents_9)
        self.label_4.setObjectName(u"label_4")

        self.gridLayout_109.addWidget(self.label_4, 3, 0, 1, 1)

        self.label_25 = QLabel(self.dockWidgetContents_9)
        self.label_25.setObjectName(u"label_25")

        self.gridLayout_109.addWidget(self.label_25, 0, 3, 1, 2)

        self.spinBox_off_z_um = sciSpinBox(self.dockWidgetContents_9)
        self.spinBox_off_z_um.setObjectName(u"spinBox_off_z_um")
        self.spinBox_off_z_um.setKeyboardTracking(False)
        self.spinBox_off_z_um.setDecimals(3)
        self.spinBox_off_z_um.setMinimum(-200.000000000000000)
        self.spinBox_off_z_um.setMaximum(200.000000000000000)

        self.gridLayout_109.addWidget(self.spinBox_off_z_um, 3, 1, 1, 1)

        self.label_24 = QLabel(self.dockWidgetContents_9)
        self.label_24.setObjectName(u"label_24")

        self.gridLayout_109.addWidget(self.label_24, 0, 0, 1, 2)

        self.spinBox_off_x_um = sciSpinBox(self.dockWidgetContents_9)
        self.spinBox_off_x_um.setObjectName(u"spinBox_off_x_um")
        self.spinBox_off_x_um.setKeyboardTracking(False)
        self.spinBox_off_x_um.setDecimals(3)
        self.spinBox_off_x_um.setMinimum(-200.000000000000000)
        self.spinBox_off_x_um.setMaximum(200.000000000000000)
        self.spinBox_off_x_um.setValue(0.000000000000000)

        self.gridLayout_109.addWidget(self.spinBox_off_x_um, 1, 1, 1, 1)

        self.label_3 = QLabel(self.dockWidgetContents_9)
        self.label_3.setObjectName(u"label_3")

        self.gridLayout_109.addWidget(self.label_3, 2, 0, 1, 1)

        self.spinBox_range_x = sciSpinBox(self.dockWidgetContents_9)
        self.spinBox_range_x.setObjectName(u"spinBox_range_x")
        self.spinBox_range_x.setKeyboardTracking(False)
        self.spinBox_range_x.setDecimals(3)
        self.spinBox_range_x.setMinimum(0.000000000000000)
        self.spinBox_range_x.setMaximum(1000.000000000000000)
        self.spinBox_range_x.setValue(200.000000000000000)

        self.gridLayout_109.addWidget(self.spinBox_range_x, 1, 4, 1, 1)

        self.label = QLabel(self.dockWidgetContents_9)
        self.label.setObjectName(u"label")

        self.gridLayout_109.addWidget(self.label, 1, 0, 1, 1)

        self.spinBox_off_y_um = sciSpinBox(self.dockWidgetContents_9)
        self.spinBox_off_y_um.setObjectName(u"spinBox_off_y_um")
        self.spinBox_off_y_um.setKeyboardTracking(False)
        self.spinBox_off_y_um.setDecimals(3)
        self.spinBox_off_y_um.setMinimum(-120.000000000000000)
        self.spinBox_off_y_um.setMaximum(120.000000000000000)
        self.spinBox_off_y_um.setValue(0.000000000000000)

        self.gridLayout_109.addWidget(self.spinBox_off_y_um, 2, 1, 1, 1)

        self.label_23 = QLabel(self.dockWidgetContents_9)
        self.label_23.setObjectName(u"label_23")

        self.gridLayout_109.addWidget(self.label_23, 3, 3, 1, 1)

        self.spinBox_range_y = sciSpinBox(self.dockWidgetContents_9)
        self.spinBox_range_y.setObjectName(u"spinBox_range_y")
        self.spinBox_range_y.setKeyboardTracking(False)
        self.spinBox_range_y.setDecimals(3)
        self.spinBox_range_y.setMinimum(0.000000000000000)
        self.spinBox_range_y.setMaximum(1000.000000000000000)
        self.spinBox_range_y.setValue(10.000000000000000)

        self.gridLayout_109.addWidget(self.spinBox_range_y, 2, 4, 1, 1)

        self.label_21 = QLabel(self.dockWidgetContents_9)
        self.label_21.setObjectName(u"label_21")

        self.gridLayout_109.addWidget(self.label_21, 1, 3, 1, 1)

        self.spinBox_range_z = sciSpinBox(self.dockWidgetContents_9)
        self.spinBox_range_z.setObjectName(u"spinBox_range_z")
        self.spinBox_range_z.setKeyboardTracking(False)
        self.spinBox_range_z.setDecimals(3)
        self.spinBox_range_z.setMinimum(0.000000000000000)
        self.spinBox_range_z.setMaximum(150.000000000000000)

        self.gridLayout_109.addWidget(self.spinBox_range_z, 3, 4, 1, 1)

        self.horizontalSpacer_29 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_109.addItem(self.horizontalSpacer_29, 2, 2, 1, 1)


        self.gridLayout_17.addLayout(self.gridLayout_109, 3, 0, 1, 1)

        self.gridLayout_18 = QGridLayout()
        self.gridLayout_18.setObjectName(u"gridLayout_18")
        self.checkBoxLockRatio = QCheckBox(self.dockWidgetContents_9)
        self.checkBoxLockRatio.setObjectName(u"checkBoxLockRatio")

        self.gridLayout_18.addWidget(self.checkBoxLockRatio, 0, 0, 1, 1)

        self.pushButton_Panorama = QPushButton(self.dockWidgetContents_9)
        self.pushButton_Panorama.setObjectName(u"pushButton_Panorama")

        self.gridLayout_18.addWidget(self.pushButton_Panorama, 0, 2, 1, 1)


        self.gridLayout_17.addLayout(self.gridLayout_18, 4, 0, 1, 2)

        self.horizontalSpacer_4 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_17.addItem(self.horizontalSpacer_4, 8, 0, 1, 2)

        self.groupBox = QGroupBox(self.dockWidgetContents_9)
        self.groupBox.setObjectName(u"groupBox")
        sizePolicy9 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        sizePolicy9.setHorizontalStretch(0)
        sizePolicy9.setVerticalStretch(0)
        sizePolicy9.setHeightForWidth(self.groupBox.sizePolicy().hasHeightForWidth())
        self.groupBox.setSizePolicy(sizePolicy9)
        self.gridLayout_69 = QGridLayout(self.groupBox)
        self.gridLayout_69.setSpacing(3)
        self.gridLayout_69.setObjectName(u"gridLayout_69")
        self.gridLayout_69.setContentsMargins(3, 3, 3, 3)
        self.pushButton_loadPreset = QPushButton(self.groupBox)
        self.pushButton_loadPreset.setObjectName(u"pushButton_loadPreset")
        self.pushButton_loadPreset.setStyleSheet(u"QPushButton { min-width: 0px; padding: 3px 4px; }")

        self.gridLayout_69.addWidget(self.pushButton_loadPreset, 1, 0, 1, 1)

        self.comboBox_preset = QComboBox(self.groupBox)
        self.comboBox_preset.addItem("")
        self.comboBox_preset.addItem("")
        self.comboBox_preset.addItem("")
        self.comboBox_preset.addItem("")
        self.comboBox_preset.addItem("")
        self.comboBox_preset.addItem("")
        self.comboBox_preset.addItem("")
        self.comboBox_preset.addItem("")
        self.comboBox_preset.addItem("")
        self.comboBox_preset.addItem("")
        self.comboBox_preset.setObjectName(u"comboBox_preset")

        self.gridLayout_69.addWidget(self.comboBox_preset, 0, 0, 1, 1)

        self.pushButton_savePreset = QPushButton(self.groupBox)
        self.pushButton_savePreset.setObjectName(u"pushButton_savePreset")
        self.pushButton_savePreset.setStyleSheet(u"QPushButton { min-width: 0px; padding: 3px 4px; }")

        self.gridLayout_69.addWidget(self.pushButton_savePreset, 2, 0, 1, 1)


        self.gridLayout_17.addWidget(self.groupBox, 3, 1, 1, 1)

        self.verticalSpacer_24 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_17.addItem(self.verticalSpacer_24, 5, 0, 1, 1)

        self.dockWidget_pos.setWidget(self.dockWidgetContents_9)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.dockWidget_pos)
        self.dockWidget_activatefifo = QDockWidget(MainWindowDesign)
        self.dockWidget_activatefifo.setObjectName(u"dockWidget_activatefifo")
        sizePolicy3.setHeightForWidth(self.dockWidget_activatefifo.sizePolicy().hasHeightForWidth())
        self.dockWidget_activatefifo.setSizePolicy(sizePolicy3)
        self.dockWidget_activatefifo.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetFloatable|QDockWidget.DockWidgetFeature.DockWidgetMovable)
        self.dockWidgetContents_4 = QWidget()
        self.dockWidgetContents_4.setObjectName(u"dockWidgetContents_4")
        self.gridLayout_27 = QGridLayout(self.dockWidgetContents_4)
        self.gridLayout_27.setSpacing(4)
        self.gridLayout_27.setObjectName(u"gridLayout_27")
        self.gridLayout_27.setContentsMargins(4, 4, 4, 4)
        self.groupBox_14 = QGroupBox(self.dockWidgetContents_4)
        self.groupBox_14.setObjectName(u"groupBox_14")
        self.gridLayout_55 = QGridLayout(self.groupBox_14)
        self.gridLayout_55.setSpacing(4)
        self.gridLayout_55.setObjectName(u"gridLayout_55")
        self.gridLayout_55.setContentsMargins(4, 4, 4, 4)
        self.checkBox_snake = QCheckBox(self.groupBox_14)
        self.checkBox_snake.setObjectName(u"checkBox_snake")

        self.gridLayout_55.addWidget(self.checkBox_snake, 0, 0, 1, 2)

        self.spinBox_compensation_delay = QSpinBox(self.groupBox_14)
        self.spinBox_compensation_delay.setObjectName(u"spinBox_compensation_delay")
        self.spinBox_compensation_delay.setMaximum(100000)

        self.gridLayout_55.addWidget(self.spinBox_compensation_delay, 2, 1, 1, 1)

        self.label_35 = QLabel(self.groupBox_14)
        self.label_35.setObjectName(u"label_35")

        self.gridLayout_55.addWidget(self.label_35, 2, 0, 1, 1)

        self.label_125 = QLabel(self.groupBox_14)
        self.label_125.setObjectName(u"label_125")

        self.gridLayout_55.addWidget(self.label_125, 2, 2, 1, 1)


        self.gridLayout_27.addWidget(self.groupBox_14, 1, 0, 1, 1)

        self.gridLayout_lissajousMiniPlot = QGridLayout()
        self.gridLayout_lissajousMiniPlot.setObjectName(u"gridLayout_lissajousMiniPlot")

        self.gridLayout_27.addLayout(self.gridLayout_lissajousMiniPlot, 1, 1, 2, 1)

        self.groupBox_2 = QGroupBox(self.dockWidgetContents_4)
        self.groupBox_2.setObjectName(u"groupBox_2")
        self.gridLayout_20 = QGridLayout(self.groupBox_2)
        self.gridLayout_20.setSpacing(4)
        self.gridLayout_20.setObjectName(u"gridLayout_20")
        self.gridLayout_20.setContentsMargins(4, 4, 4, 4)
        self.gridLayout_64 = QGridLayout()
        self.gridLayout_64.setSpacing(4)
        self.gridLayout_64.setObjectName(u"gridLayout_64")
        self.gridLayout_64.setContentsMargins(4, 4, 4, 4)
        self.label_lissajousPhase = QLabel(self.groupBox_2)
        self.label_lissajousPhase.setObjectName(u"label_lissajousPhase")

        self.gridLayout_64.addWidget(self.label_lissajousPhase, 2, 1, 1, 1)

        self.label_lissajousOmegaX = QLabel(self.groupBox_2)
        self.label_lissajousOmegaX.setObjectName(u"label_lissajousOmegaX")

        self.gridLayout_64.addWidget(self.label_lissajousOmegaX, 1, 1, 1, 1)

        self.horizontalSpacer_22 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_64.addItem(self.horizontalSpacer_22, 3, 3, 1, 1)

        self.checkBox_lissajous_opencurve = QCheckBox(self.groupBox_2)
        self.checkBox_lissajous_opencurve.setObjectName(u"checkBox_lissajous_opencurve")
        self.checkBox_lissajous_opencurve.setEnabled(False)

        self.gridLayout_64.addWidget(self.checkBox_lissajous_opencurve, 2, 0, 1, 1)

        self.spinBox_lissajous_omega_y = QSpinBox(self.groupBox_2)
        self.spinBox_lissajous_omega_y.setObjectName(u"spinBox_lissajous_omega_y")
        self.spinBox_lissajous_omega_y.setEnabled(False)
        self.spinBox_lissajous_omega_y.setMaximumSize(QSize(55, 16777215))
        self.spinBox_lissajous_omega_y.setMinimum(1)
        self.spinBox_lissajous_omega_y.setMaximum(32)
        self.spinBox_lissajous_omega_y.setValue(1)

        self.gridLayout_64.addWidget(self.spinBox_lissajous_omega_y, 0, 2, 1, 1)

        self.spinBox_lissajous_firstposition = QSpinBox(self.groupBox_2)
        self.spinBox_lissajous_firstposition.setObjectName(u"spinBox_lissajous_firstposition")
        self.spinBox_lissajous_firstposition.setEnabled(False)
        self.spinBox_lissajous_firstposition.setMaximumSize(QSize(72, 16777215))
        self.spinBox_lissajous_firstposition.setMinimum(0)
        self.spinBox_lissajous_firstposition.setMaximum(32)
        self.spinBox_lissajous_firstposition.setValue(0)

        self.gridLayout_64.addWidget(self.spinBox_lissajous_firstposition, 3, 2, 1, 1)

        self.spinBox_lissajous_omega_x = QSpinBox(self.groupBox_2)
        self.spinBox_lissajous_omega_x.setObjectName(u"spinBox_lissajous_omega_x")
        self.spinBox_lissajous_omega_x.setEnabled(False)
        self.spinBox_lissajous_omega_x.setMaximumSize(QSize(55, 16777215))
        self.spinBox_lissajous_omega_x.setMinimum(1)
        self.spinBox_lissajous_omega_x.setMaximum(32)
        self.spinBox_lissajous_omega_x.setValue(1)

        self.gridLayout_64.addWidget(self.spinBox_lissajous_omega_x, 1, 2, 1, 1)

        self.label_lissajousPhase_2 = QLabel(self.groupBox_2)
        self.label_lissajousPhase_2.setObjectName(u"label_lissajousPhase_2")

        self.gridLayout_64.addWidget(self.label_lissajousPhase_2, 3, 1, 1, 1)

        self.spinBox_lissajous_phase_deg = QSpinBox(self.groupBox_2)
        self.spinBox_lissajous_phase_deg.setObjectName(u"spinBox_lissajous_phase_deg")
        self.spinBox_lissajous_phase_deg.setEnabled(False)
        self.spinBox_lissajous_phase_deg.setMaximumSize(QSize(72, 16777215))
        self.spinBox_lissajous_phase_deg.setMinimum(-180)
        self.spinBox_lissajous_phase_deg.setMaximum(180)
        self.spinBox_lissajous_phase_deg.setValue(0)

        self.gridLayout_64.addWidget(self.spinBox_lissajous_phase_deg, 2, 2, 1, 1)

        self.label_43 = QLabel(self.groupBox_2)
        self.label_43.setObjectName(u"label_43")

        self.gridLayout_64.addWidget(self.label_43, 0, 3, 1, 1)

        self.checkBox_circular = QCheckBox(self.groupBox_2)
        self.checkBox_circular.setObjectName(u"checkBox_circular")

        self.gridLayout_64.addWidget(self.checkBox_circular, 0, 0, 1, 1)

        self.label_lissajousOmegaY = QLabel(self.groupBox_2)
        self.label_lissajousOmegaY.setObjectName(u"label_lissajousOmegaY")

        self.gridLayout_64.addWidget(self.label_lissajousOmegaY, 0, 1, 1, 1)

        self.checkBox_lissajous = QCheckBox(self.groupBox_2)
        self.checkBox_lissajous.setObjectName(u"checkBox_lissajous")

        self.gridLayout_64.addWidget(self.checkBox_lissajous, 1, 0, 1, 1)

        self.spinBox_circular_points = QSpinBox(self.groupBox_2)
        self.spinBox_circular_points.setObjectName(u"spinBox_circular_points")
        self.spinBox_circular_points.setMinimum(1)
        self.spinBox_circular_points.setMaximum(32)
        self.spinBox_circular_points.setValue(1)

        self.gridLayout_64.addWidget(self.spinBox_circular_points, 0, 4, 1, 1)

        self.label_110 = QLabel(self.groupBox_2)
        self.label_110.setObjectName(u"label_110")

        self.gridLayout_64.addWidget(self.label_110, 1, 3, 1, 1)

        self.spinBox_circular_repetition = QSpinBox(self.groupBox_2)
        self.spinBox_circular_repetition.setObjectName(u"spinBox_circular_repetition")
        self.spinBox_circular_repetition.setMinimum(1)
        self.spinBox_circular_repetition.setMaximum(999999)
        self.spinBox_circular_repetition.setValue(1)

        self.gridLayout_64.addWidget(self.spinBox_circular_repetition, 1, 4, 1, 1)

        self.label_108 = QLabel(self.groupBox_2)
        self.label_108.setObjectName(u"label_108")

        self.gridLayout_64.addWidget(self.label_108, 2, 3, 1, 1)

        self.spinBox_circular_radius_nm = sciSpinBox(self.groupBox_2)
        self.spinBox_circular_radius_nm.setObjectName(u"spinBox_circular_radius_nm")
        self.spinBox_circular_radius_nm.setKeyboardTracking(False)
        self.spinBox_circular_radius_nm.setDecimals(3)
        self.spinBox_circular_radius_nm.setMinimum(-1000000.000000000000000)
        self.spinBox_circular_radius_nm.setMaximum(1000000.000000000000000)
        self.spinBox_circular_radius_nm.setValue(0.000000000000000)

        self.gridLayout_64.addWidget(self.spinBox_circular_radius_nm, 2, 4, 1, 1)


        self.gridLayout_20.addLayout(self.gridLayout_64, 0, 0, 1, 3)

        self.horizontalSpacer_14 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_20.addItem(self.horizontalSpacer_14, 7, 2, 1, 1)


        self.gridLayout_27.addWidget(self.groupBox_2, 0, 0, 1, 2)

        self.verticalSpacer_20 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_27.addItem(self.verticalSpacer_20, 2, 0, 1, 1)

        self.verticalSpacer_23 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_27.addItem(self.verticalSpacer_23, 3, 1, 1, 1)

        self.dockWidget_activatefifo.setWidget(self.dockWidgetContents_4)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.dockWidget_activatefifo)
        self.dockWidget_laser = QDockWidget(MainWindowDesign)
        self.dockWidget_laser.setObjectName(u"dockWidget_laser")
        sizePolicy10 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
        sizePolicy10.setHorizontalStretch(0)
        sizePolicy10.setVerticalStretch(0)
        sizePolicy10.setHeightForWidth(self.dockWidget_laser.sizePolicy().hasHeightForWidth())
        self.dockWidget_laser.setSizePolicy(sizePolicy10)
        self.dockWidgetContents_13 = QWidget()
        self.dockWidgetContents_13.setObjectName(u"dockWidgetContents_13")
        self.gridLayout_42 = QGridLayout(self.dockWidgetContents_13)
        self.gridLayout_42.setSpacing(4)
        self.gridLayout_42.setObjectName(u"gridLayout_42")
        self.gridLayout_42.setContentsMargins(4, 4, 4, 4)
        self.groupBox_3 = QGroupBox(self.dockWidgetContents_13)
        self.groupBox_3.setObjectName(u"groupBox_3")
        sizePolicy.setHeightForWidth(self.groupBox_3.sizePolicy().hasHeightForWidth())
        self.groupBox_3.setSizePolicy(sizePolicy)
        self.gridLayout_75 = QGridLayout(self.groupBox_3)
        self.gridLayout_75.setSpacing(4)
        self.gridLayout_75.setObjectName(u"gridLayout_75")
        self.gridLayout_75.setContentsMargins(4, 4, 4, 4)
        self.checkBox_laser0 = QCheckBox(self.groupBox_3)
        self.checkBox_laser0.setObjectName(u"checkBox_laser0")
        self.checkBox_laser0.setChecked(True)

        self.gridLayout_75.addWidget(self.checkBox_laser0, 0, 0, 1, 1)

        self.checkBox_laser2 = QCheckBox(self.groupBox_3)
        self.checkBox_laser2.setObjectName(u"checkBox_laser2")

        self.gridLayout_75.addWidget(self.checkBox_laser2, 0, 2, 1, 1)

        self.checkBox_laser1 = QCheckBox(self.groupBox_3)
        self.checkBox_laser1.setObjectName(u"checkBox_laser1")

        self.gridLayout_75.addWidget(self.checkBox_laser1, 0, 1, 1, 1)

        self.checkBox_laser3 = QCheckBox(self.groupBox_3)
        self.checkBox_laser3.setObjectName(u"checkBox_laser3")

        self.gridLayout_75.addWidget(self.checkBox_laser3, 0, 3, 1, 1)


        self.gridLayout_42.addWidget(self.groupBox_3, 0, 0, 1, 2)

        self.groupBox_17 = QGroupBox(self.dockWidgetContents_13)
        self.groupBox_17.setObjectName(u"groupBox_17")
        self.gridLayout_88 = QGridLayout(self.groupBox_17)
        self.gridLayout_88.setSpacing(4)
        self.gridLayout_88.setObjectName(u"gridLayout_88")
        self.gridLayout_88.setContentsMargins(4, 4, 4, 4)
        self.checkBox_pulsing_forced = QCheckBox(self.groupBox_17)
        self.checkBox_pulsing_forced.setObjectName(u"checkBox_pulsing_forced")

        self.gridLayout_88.addWidget(self.checkBox_pulsing_forced, 0, 0, 1, 1)


        self.gridLayout_42.addWidget(self.groupBox_17, 1, 1, 1, 1)

        self.groupBox_7 = QGroupBox(self.dockWidgetContents_13)
        self.groupBox_7.setObjectName(u"groupBox_7")
        self.gridLayout_7 = QGridLayout(self.groupBox_7)
        self.gridLayout_7.setSpacing(4)
        self.gridLayout_7.setObjectName(u"gridLayout_7")
        self.gridLayout_7.setContentsMargins(4, 4, 4, 4)
        self.spinBox_clk_base_multiplier = QSpinBox(self.groupBox_7)
        self.spinBox_clk_base_multiplier.setObjectName(u"spinBox_clk_base_multiplier")
        sizePolicy1.setHeightForWidth(self.spinBox_clk_base_multiplier.sizePolicy().hasHeightForWidth())
        self.spinBox_clk_base_multiplier.setSizePolicy(sizePolicy1)
        self.spinBox_clk_base_multiplier.setMinimum(1)
        self.spinBox_clk_base_multiplier.setMaximum(6)

        self.gridLayout_7.addWidget(self.spinBox_clk_base_multiplier, 0, 1, 1, 1)

        self.label_120 = QLabel(self.groupBox_7)
        self.label_120.setObjectName(u"label_120")
        sizePolicy11 = QSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Preferred)
        sizePolicy11.setHorizontalStretch(0)
        sizePolicy11.setVerticalStretch(0)
        sizePolicy11.setHeightForWidth(self.label_120.sizePolicy().hasHeightForWidth())
        self.label_120.setSizePolicy(sizePolicy11)

        self.gridLayout_7.addWidget(self.label_120, 0, 0, 1, 1)


        self.gridLayout_42.addWidget(self.groupBox_7, 1, 0, 1, 1)

        self.groupBox_6 = QGroupBox(self.dockWidgetContents_13)
        self.groupBox_6.setObjectName(u"groupBox_6")
        sizePolicy10.setHeightForWidth(self.groupBox_6.sizePolicy().hasHeightForWidth())
        self.groupBox_6.setSizePolicy(sizePolicy10)
        self.gridLayout_41 = QGridLayout(self.groupBox_6)
        self.gridLayout_41.setSpacing(4)
        self.gridLayout_41.setObjectName(u"gridLayout_41")
        self.gridLayout_41.setContentsMargins(4, 4, 4, 4)
        self.comboLaserSeq_3 = QComboBox(self.groupBox_6)
        self.comboLaserSeq_3.addItem("")
        self.comboLaserSeq_3.addItem("")
        self.comboLaserSeq_3.addItem("")
        self.comboLaserSeq_3.addItem("")
        self.comboLaserSeq_3.addItem("")
        self.comboLaserSeq_3.setObjectName(u"comboLaserSeq_3")
        sizePolicy1.setHeightForWidth(self.comboLaserSeq_3.sizePolicy().hasHeightForWidth())
        self.comboLaserSeq_3.setSizePolicy(sizePolicy1)

        self.gridLayout_41.addWidget(self.comboLaserSeq_3, 0, 4, 1, 1)

        self.comboLaserSeq_11 = QComboBox(self.groupBox_6)
        self.comboLaserSeq_11.addItem("")
        self.comboLaserSeq_11.addItem("")
        self.comboLaserSeq_11.addItem("")
        self.comboLaserSeq_11.addItem("")
        self.comboLaserSeq_11.addItem("")
        self.comboLaserSeq_11.setObjectName(u"comboLaserSeq_11")
        sizePolicy1.setHeightForWidth(self.comboLaserSeq_11.sizePolicy().hasHeightForWidth())
        self.comboLaserSeq_11.setSizePolicy(sizePolicy1)

        self.gridLayout_41.addWidget(self.comboLaserSeq_11, 1, 6, 1, 1)

        self.comboLaserSeq_9 = QComboBox(self.groupBox_6)
        self.comboLaserSeq_9.addItem("")
        self.comboLaserSeq_9.addItem("")
        self.comboLaserSeq_9.addItem("")
        self.comboLaserSeq_9.addItem("")
        self.comboLaserSeq_9.addItem("")
        self.comboLaserSeq_9.setObjectName(u"comboLaserSeq_9")
        sizePolicy1.setHeightForWidth(self.comboLaserSeq_9.sizePolicy().hasHeightForWidth())
        self.comboLaserSeq_9.setSizePolicy(sizePolicy1)

        self.gridLayout_41.addWidget(self.comboLaserSeq_9, 1, 4, 1, 1)

        self.comboLaserSeq_8 = QComboBox(self.groupBox_6)
        self.comboLaserSeq_8.addItem("")
        self.comboLaserSeq_8.addItem("")
        self.comboLaserSeq_8.addItem("")
        self.comboLaserSeq_8.addItem("")
        self.comboLaserSeq_8.addItem("")
        self.comboLaserSeq_8.setObjectName(u"comboLaserSeq_8")
        sizePolicy1.setHeightForWidth(self.comboLaserSeq_8.sizePolicy().hasHeightForWidth())
        self.comboLaserSeq_8.setSizePolicy(sizePolicy1)

        self.gridLayout_41.addWidget(self.comboLaserSeq_8, 1, 2, 1, 1)

        self.comboLaserSeq_10 = QComboBox(self.groupBox_6)
        self.comboLaserSeq_10.addItem("")
        self.comboLaserSeq_10.addItem("")
        self.comboLaserSeq_10.addItem("")
        self.comboLaserSeq_10.addItem("")
        self.comboLaserSeq_10.addItem("")
        self.comboLaserSeq_10.setObjectName(u"comboLaserSeq_10")
        sizePolicy1.setHeightForWidth(self.comboLaserSeq_10.sizePolicy().hasHeightForWidth())
        self.comboLaserSeq_10.setSizePolicy(sizePolicy1)

        self.gridLayout_41.addWidget(self.comboLaserSeq_10, 1, 5, 1, 1)

        self.comboLaserSeq_1 = QComboBox(self.groupBox_6)
        self.comboLaserSeq_1.addItem("")
        self.comboLaserSeq_1.addItem("")
        self.comboLaserSeq_1.addItem("")
        self.comboLaserSeq_1.addItem("")
        self.comboLaserSeq_1.addItem("")
        self.comboLaserSeq_1.setObjectName(u"comboLaserSeq_1")
        sizePolicy1.setHeightForWidth(self.comboLaserSeq_1.sizePolicy().hasHeightForWidth())
        self.comboLaserSeq_1.setSizePolicy(sizePolicy1)

        self.gridLayout_41.addWidget(self.comboLaserSeq_1, 0, 1, 1, 1)

        self.comboLaserSeq_2 = QComboBox(self.groupBox_6)
        self.comboLaserSeq_2.addItem("")
        self.comboLaserSeq_2.addItem("")
        self.comboLaserSeq_2.addItem("")
        self.comboLaserSeq_2.addItem("")
        self.comboLaserSeq_2.addItem("")
        self.comboLaserSeq_2.setObjectName(u"comboLaserSeq_2")
        sizePolicy1.setHeightForWidth(self.comboLaserSeq_2.sizePolicy().hasHeightForWidth())
        self.comboLaserSeq_2.setSizePolicy(sizePolicy1)

        self.gridLayout_41.addWidget(self.comboLaserSeq_2, 0, 2, 1, 1)

        self.comboLaserSeq_6 = QComboBox(self.groupBox_6)
        self.comboLaserSeq_6.addItem("")
        self.comboLaserSeq_6.addItem("")
        self.comboLaserSeq_6.addItem("")
        self.comboLaserSeq_6.addItem("")
        self.comboLaserSeq_6.addItem("")
        self.comboLaserSeq_6.setObjectName(u"comboLaserSeq_6")
        sizePolicy1.setHeightForWidth(self.comboLaserSeq_6.sizePolicy().hasHeightForWidth())
        self.comboLaserSeq_6.setSizePolicy(sizePolicy1)

        self.gridLayout_41.addWidget(self.comboLaserSeq_6, 0, 7, 1, 1)

        self.comboLaserSeq_7 = QComboBox(self.groupBox_6)
        self.comboLaserSeq_7.addItem("")
        self.comboLaserSeq_7.addItem("")
        self.comboLaserSeq_7.addItem("")
        self.comboLaserSeq_7.addItem("")
        self.comboLaserSeq_7.addItem("")
        self.comboLaserSeq_7.setObjectName(u"comboLaserSeq_7")
        sizePolicy1.setHeightForWidth(self.comboLaserSeq_7.sizePolicy().hasHeightForWidth())
        self.comboLaserSeq_7.setSizePolicy(sizePolicy1)

        self.gridLayout_41.addWidget(self.comboLaserSeq_7, 1, 1, 1, 1)

        self.comboLaserSeq_5 = QComboBox(self.groupBox_6)
        self.comboLaserSeq_5.addItem("")
        self.comboLaserSeq_5.addItem("")
        self.comboLaserSeq_5.addItem("")
        self.comboLaserSeq_5.addItem("")
        self.comboLaserSeq_5.addItem("")
        self.comboLaserSeq_5.setObjectName(u"comboLaserSeq_5")
        sizePolicy1.setHeightForWidth(self.comboLaserSeq_5.sizePolicy().hasHeightForWidth())
        self.comboLaserSeq_5.setSizePolicy(sizePolicy1)

        self.gridLayout_41.addWidget(self.comboLaserSeq_5, 0, 6, 1, 1)

        self.comboLaserSeq_12 = QComboBox(self.groupBox_6)
        self.comboLaserSeq_12.addItem("")
        self.comboLaserSeq_12.addItem("")
        self.comboLaserSeq_12.addItem("")
        self.comboLaserSeq_12.addItem("")
        self.comboLaserSeq_12.addItem("")
        self.comboLaserSeq_12.setObjectName(u"comboLaserSeq_12")
        sizePolicy1.setHeightForWidth(self.comboLaserSeq_12.sizePolicy().hasHeightForWidth())
        self.comboLaserSeq_12.setSizePolicy(sizePolicy1)

        self.gridLayout_41.addWidget(self.comboLaserSeq_12, 1, 7, 1, 1)

        self.comboLaserSeq_4 = QComboBox(self.groupBox_6)
        self.comboLaserSeq_4.addItem("")
        self.comboLaserSeq_4.addItem("")
        self.comboLaserSeq_4.addItem("")
        self.comboLaserSeq_4.addItem("")
        self.comboLaserSeq_4.addItem("")
        self.comboLaserSeq_4.setObjectName(u"comboLaserSeq_4")
        sizePolicy1.setHeightForWidth(self.comboLaserSeq_4.sizePolicy().hasHeightForWidth())
        self.comboLaserSeq_4.setSizePolicy(sizePolicy1)

        self.gridLayout_41.addWidget(self.comboLaserSeq_4, 0, 5, 1, 1)


        self.gridLayout_42.addWidget(self.groupBox_6, 2, 0, 1, 2)

        self.verticalSpacer_19 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_42.addItem(self.verticalSpacer_19, 3, 0, 1, 2)

        self.dockWidget_laser.setWidget(self.dockWidgetContents_13)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.dockWidget_laser)
        self.dockWidget_debug = QDockWidget(MainWindowDesign)
        self.dockWidget_debug.setObjectName(u"dockWidget_debug")
        self.dockWidgetContents = QWidget()
        self.dockWidgetContents.setObjectName(u"dockWidgetContents")
        self.gridLayout_38 = QGridLayout(self.dockWidgetContents)
        self.gridLayout_38.setObjectName(u"gridLayout_38")
        self.scrollArea_5 = QScrollArea(self.dockWidgetContents)
        self.scrollArea_5.setObjectName(u"scrollArea_5")
        self.scrollArea_5.setWidgetResizable(True)
        self.scrollAreaWidgetContents_6 = QWidget()
        self.scrollAreaWidgetContents_6.setObjectName(u"scrollAreaWidgetContents_6")
        self.scrollAreaWidgetContents_6.setGeometry(QRect(0, 0, 466, 290))
        self.gridLayout_67 = QGridLayout(self.scrollAreaWidgetContents_6)
        self.gridLayout_67.setObjectName(u"gridLayout_67")
        self.checkBox_correlationMatrix = QCheckBox(self.scrollAreaWidgetContents_6)
        self.checkBox_correlationMatrix.setObjectName(u"checkBox_correlationMatrix")

        self.gridLayout_67.addWidget(self.checkBox_correlationMatrix, 1, 0, 1, 1)

        self.verticalSpacer_16 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_67.addItem(self.verticalSpacer_16, 6, 0, 1, 1)

        self.progressBar_3 = QProgressBar(self.scrollAreaWidgetContents_6)
        self.progressBar_3.setObjectName(u"progressBar_3")
        self.progressBar_3.setValue(24)

        self.gridLayout_67.addWidget(self.progressBar_3, 3, 0, 1, 1)

        self.label_dummy = QLabel(self.scrollAreaWidgetContents_6)
        self.label_dummy.setObjectName(u"label_dummy")
        self.label_dummy.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.gridLayout_67.addWidget(self.label_dummy, 5, 0, 1, 1)

        self.gridLayout_23 = QGridLayout()
        self.gridLayout_23.setObjectName(u"gridLayout_23")
        self.pushButton_previewConfiguredRepetitions = QPushButton(self.scrollAreaWidgetContents_6)
        self.pushButton_previewConfiguredRepetitions.setObjectName(u"pushButton_previewConfiguredRepetitions")

        self.gridLayout_23.addWidget(self.pushButton_previewConfiguredRepetitions, 5, 0, 1, 3)

        self.pushButton_8 = QPushButton(self.scrollAreaWidgetContents_6)
        self.pushButton_8.setObjectName(u"pushButton_8")

        self.gridLayout_23.addWidget(self.pushButton_8, 2, 2, 1, 1)

        self.pushButton = QPushButton(self.scrollAreaWidgetContents_6)
        self.pushButton.setObjectName(u"pushButton")

        self.gridLayout_23.addWidget(self.pushButton, 1, 0, 1, 1)

        self.pushButton_6 = QPushButton(self.scrollAreaWidgetContents_6)
        self.pushButton_6.setObjectName(u"pushButton_6")

        self.gridLayout_23.addWidget(self.pushButton_6, 2, 0, 1, 1)

        self.pushButton_2 = QPushButton(self.scrollAreaWidgetContents_6)
        self.pushButton_2.setObjectName(u"pushButton_2")

        self.gridLayout_23.addWidget(self.pushButton_2, 1, 1, 1, 1)

        self.pushButton_11 = QPushButton(self.scrollAreaWidgetContents_6)
        self.pushButton_11.setObjectName(u"pushButton_11")

        self.gridLayout_23.addWidget(self.pushButton_11, 3, 2, 1, 1)

        self.pushButton_convertRawAcquisition = QPushButton(self.scrollAreaWidgetContents_6)
        self.pushButton_convertRawAcquisition.setObjectName(u"pushButton_convertRawAcquisition")

        self.gridLayout_23.addWidget(self.pushButton_convertRawAcquisition, 4, 2, 1, 1)

        self.pushButton_3 = QPushButton(self.scrollAreaWidgetContents_6)
        self.pushButton_3.setObjectName(u"pushButton_3")

        self.gridLayout_23.addWidget(self.pushButton_3, 1, 2, 1, 1)

        self.pushButton_10 = QPushButton(self.scrollAreaWidgetContents_6)
        self.pushButton_10.setObjectName(u"pushButton_10")

        self.gridLayout_23.addWidget(self.pushButton_10, 3, 1, 1, 1)

        self.pushButton_9 = QPushButton(self.scrollAreaWidgetContents_6)
        self.pushButton_9.setObjectName(u"pushButton_9")

        self.gridLayout_23.addWidget(self.pushButton_9, 3, 0, 1, 1)

        self.pushButton_7 = QPushButton(self.scrollAreaWidgetContents_6)
        self.pushButton_7.setObjectName(u"pushButton_7")

        self.gridLayout_23.addWidget(self.pushButton_7, 2, 1, 1, 1)

        self.pushButton_19 = QPushButton(self.scrollAreaWidgetContents_6)
        self.pushButton_19.setObjectName(u"pushButton_19")

        self.gridLayout_23.addWidget(self.pushButton_19, 4, 0, 1, 1)


        self.gridLayout_67.addLayout(self.gridLayout_23, 0, 0, 1, 1)

        self.progressBar_2 = QProgressBar(self.scrollAreaWidgetContents_6)
        self.progressBar_2.setObjectName(u"progressBar_2")
        self.progressBar_2.setValue(24)

        self.gridLayout_67.addWidget(self.progressBar_2, 2, 0, 1, 1)

        self.checkBox_snake_z = QCheckBox(self.scrollAreaWidgetContents_6)
        self.checkBox_snake_z.setObjectName(u"checkBox_snake_z")

        self.gridLayout_67.addWidget(self.checkBox_snake_z, 4, 0, 1, 1)

        self.scrollArea_5.setWidget(self.scrollAreaWidgetContents_6)

        self.gridLayout_38.addWidget(self.scrollArea_5, 0, 0, 1, 1)

        self.dockWidget_debug.setWidget(self.dockWidgetContents)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.dockWidget_debug)
        self.dockWidget_panorama = QDockWidget(MainWindowDesign)
        self.dockWidget_panorama.setObjectName(u"dockWidget_panorama")
        self.dockWidget_panorama.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetFloatable|QDockWidget.DockWidgetFeature.DockWidgetMovable)
        self.dockWidgetContents_7 = QWidget()
        self.dockWidgetContents_7.setObjectName(u"dockWidgetContents_7")
        self.gridLayout_3 = QGridLayout(self.dockWidgetContents_7)
        self.gridLayout_3.setObjectName(u"gridLayout_3")
        self.gridLayout_22 = QGridLayout()
        self.gridLayout_22.setObjectName(u"gridLayout_22")

        self.gridLayout_3.addLayout(self.gridLayout_22, 0, 0, 1, 1)

        self.gridLayout_stage = QGridLayout()
        self.gridLayout_stage.setObjectName(u"gridLayout_stage")

        self.gridLayout_3.addLayout(self.gridLayout_stage, 0, 1, 2, 1)

        self.pushButton_grabPanorama = QPushButton(self.dockWidgetContents_7)
        self.pushButton_grabPanorama.setObjectName(u"pushButton_grabPanorama")

        self.gridLayout_3.addWidget(self.pushButton_grabPanorama, 1, 0, 1, 1)

        self.horizontalSpacer_25 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_3.addItem(self.horizontalSpacer_25, 2, 0, 1, 1)

        self.dockWidget_panorama.setWidget(self.dockWidgetContents_7)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.dockWidget_panorama)
        self.dockWidget_filename = QDockWidget(MainWindowDesign)
        self.dockWidget_filename.setObjectName(u"dockWidget_filename")
        self.dockWidget_filename.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetFloatable|QDockWidget.DockWidgetFeature.DockWidgetMovable)
        self.dockWidgetContents_11 = QWidget()
        self.dockWidgetContents_11.setObjectName(u"dockWidgetContents_11")
        self.gridLayout_51 = QGridLayout(self.dockWidgetContents_11)
        self.gridLayout_51.setObjectName(u"gridLayout_51")
        self.gridLayout_35 = QGridLayout()
        self.gridLayout_35.setObjectName(u"gridLayout_35")
        self.lineEdit_filename = QLineEdit(self.dockWidgetContents_11)
        self.lineEdit_filename.setObjectName(u"lineEdit_filename")

        self.gridLayout_35.addWidget(self.lineEdit_filename, 1, 1, 1, 1)

        self.label_61 = QLabel(self.dockWidgetContents_11)
        self.label_61.setObjectName(u"label_61")
        sizePolicy.setHeightForWidth(self.label_61.sizePolicy().hasHeightForWidth())
        self.label_61.setSizePolicy(sizePolicy)

        self.gridLayout_35.addWidget(self.label_61, 0, 0, 1, 1)

        self.label_77 = QLabel(self.dockWidgetContents_11)
        self.label_77.setObjectName(u"label_77")
        sizePolicy.setHeightForWidth(self.label_77.sizePolicy().hasHeightForWidth())
        self.label_77.setSizePolicy(sizePolicy)

        self.gridLayout_35.addWidget(self.label_77, 1, 0, 1, 1)

        self.toolButton_filename = QToolButton(self.dockWidgetContents_11)
        self.toolButton_filename.setObjectName(u"toolButton_filename")

        self.gridLayout_35.addWidget(self.toolButton_filename, 1, 2, 1, 1)

        self.lineEdit_destinationfolder = QLineEdit(self.dockWidgetContents_11)
        self.lineEdit_destinationfolder.setObjectName(u"lineEdit_destinationfolder")

        self.gridLayout_35.addWidget(self.lineEdit_destinationfolder, 0, 1, 1, 1)

        self.toolButton_destinationfolder = QToolButton(self.dockWidgetContents_11)
        self.toolButton_destinationfolder.setObjectName(u"toolButton_destinationfolder")

        self.gridLayout_35.addWidget(self.toolButton_destinationfolder, 0, 2, 1, 1)


        self.gridLayout_51.addLayout(self.gridLayout_35, 0, 0, 1, 1)

        self.lineEdit_comment = QTextEdit(self.dockWidgetContents_11)
        self.lineEdit_comment.setObjectName(u"lineEdit_comment")
        self.lineEdit_comment.setAcceptRichText(False)

        self.gridLayout_51.addWidget(self.lineEdit_comment, 2, 0, 1, 1)

        self.dockWidget_filename.setWidget(self.dockWidgetContents_11)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.dockWidget_filename)
        self.dockWidget_listfile = QDockWidget(MainWindowDesign)
        self.dockWidget_listfile.setObjectName(u"dockWidget_listfile")
        self.dockWidget_listfile.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetFloatable|QDockWidget.DockWidgetFeature.DockWidgetMovable)
        self.dockWidgetContents_12 = QWidget()
        self.dockWidgetContents_12.setObjectName(u"dockWidgetContents_12")
        self.gridLayout_49 = QGridLayout(self.dockWidgetContents_12)
        self.gridLayout_49.setObjectName(u"gridLayout_49")
        self.pushButton_openInExplorer = QPushButton(self.dockWidgetContents_12)
        self.pushButton_openInExplorer.setObjectName(u"pushButton_openInExplorer")

        self.gridLayout_49.addWidget(self.pushButton_openInExplorer, 1, 3, 1, 1)

        self.horizontalSpacer_12 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_49.addItem(self.horizontalSpacer_12, 1, 0, 1, 1)

        self.pushButton_17 = QPushButton(self.dockWidgetContents_12)
        self.pushButton_17.setObjectName(u"pushButton_17")

        self.gridLayout_49.addWidget(self.pushButton_17, 1, 1, 1, 1)

        self.listWidget = QListWidget(self.dockWidgetContents_12)
        self.listWidget.setObjectName(u"listWidget")
        self.listWidget.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
        self.listWidget.setSelectionRectVisible(True)

        self.gridLayout_49.addWidget(self.listWidget, 0, 0, 1, 4)

        self.pushButton_copyListFile = QPushButton(self.dockWidgetContents_12)
        self.pushButton_copyListFile.setObjectName(u"pushButton_copyListFile")

        self.gridLayout_49.addWidget(self.pushButton_copyListFile, 1, 2, 1, 1)

        self.dockWidget_listfile.setWidget(self.dockWidgetContents_12)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.dockWidget_listfile)
        self.dockWidget_AnalogCfg = QDockWidget(MainWindowDesign)
        self.dockWidget_AnalogCfg.setObjectName(u"dockWidget_AnalogCfg")
        self.dockWidget_AnalogCfg.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetFloatable|QDockWidget.DockWidgetFeature.DockWidgetMovable)
        self.dockWidgetContents_14 = QWidget()
        self.dockWidgetContents_14.setObjectName(u"dockWidgetContents_14")
        self.gridLayout_53 = QGridLayout(self.dockWidgetContents_14)
        self.gridLayout_53.setObjectName(u"gridLayout_53")
        self.scrollArea = QScrollArea(self.dockWidgetContents_14)
        self.scrollArea.setObjectName(u"scrollArea")
        self.scrollArea.setWidgetResizable(True)
        self.scrollAreaWidgetContents = QWidget()
        self.scrollAreaWidgetContents.setObjectName(u"scrollAreaWidgetContents")
        self.scrollAreaWidgetContents.setGeometry(QRect(0, 0, 433, 206))
        self.gridLayout_63 = QGridLayout(self.scrollAreaWidgetContents)
        self.gridLayout_63.setObjectName(u"gridLayout_63")
        self.groupBox_4 = QGroupBox(self.scrollAreaWidgetContents)
        self.groupBox_4.setObjectName(u"groupBox_4")
        self.horizontalLayout_7 = QHBoxLayout(self.groupBox_4)
        self.horizontalLayout_7.setObjectName(u"horizontalLayout_7")
        self.comboBox_analogSelect_A = QComboBox(self.groupBox_4)
        self.comboBox_analogSelect_A.addItem("")
        self.comboBox_analogSelect_A.addItem("")
        self.comboBox_analogSelect_A.addItem("")
        self.comboBox_analogSelect_A.addItem("")
        self.comboBox_analogSelect_A.addItem("")
        self.comboBox_analogSelect_A.addItem("")
        self.comboBox_analogSelect_A.addItem("")
        self.comboBox_analogSelect_A.addItem("")
        self.comboBox_analogSelect_A.addItem("")
        self.comboBox_analogSelect_A.addItem("")
        self.comboBox_analogSelect_A.addItem("")
        self.comboBox_analogSelect_A.addItem("")
        self.comboBox_analogSelect_A.addItem("")
        self.comboBox_analogSelect_A.addItem("")
        self.comboBox_analogSelect_A.addItem("")
        self.comboBox_analogSelect_A.addItem("")
        self.comboBox_analogSelect_A.addItem("")
        self.comboBox_analogSelect_A.setObjectName(u"comboBox_analogSelect_A")

        self.horizontalLayout_7.addWidget(self.comboBox_analogSelect_A)

        self.checkBox_analog_in_differentiate_A = QCheckBox(self.groupBox_4)
        self.checkBox_analog_in_differentiate_A.setObjectName(u"checkBox_analog_in_differentiate_A")

        self.horizontalLayout_7.addWidget(self.checkBox_analog_in_differentiate_A)


        self.gridLayout_63.addWidget(self.groupBox_4, 1, 0, 1, 1)

        self.gridLayout_48 = QGridLayout()
        self.gridLayout_48.setObjectName(u"gridLayout_48")
        self.gridLayout_54 = QGridLayout()
        self.gridLayout_54.setObjectName(u"gridLayout_54")
        self.checkBox_analog_in_invert_AI1 = QCheckBox(self.scrollAreaWidgetContents)
        self.checkBox_analog_in_invert_AI1.setObjectName(u"checkBox_analog_in_invert_AI1")

        self.gridLayout_54.addWidget(self.checkBox_analog_in_invert_AI1, 1, 1, 1, 1)

        self.label_83 = QLabel(self.scrollAreaWidgetContents)
        self.label_83.setObjectName(u"label_83")

        self.gridLayout_54.addWidget(self.label_83, 2, 0, 1, 1)

        self.checkBox_analog_in_integrate_AI0 = QCheckBox(self.scrollAreaWidgetContents)
        self.checkBox_analog_in_integrate_AI0.setObjectName(u"checkBox_analog_in_integrate_AI0")

        self.gridLayout_54.addWidget(self.checkBox_analog_in_integrate_AI0, 0, 2, 1, 1)

        self.label_82 = QLabel(self.scrollAreaWidgetContents)
        self.label_82.setObjectName(u"label_82")

        self.gridLayout_54.addWidget(self.label_82, 1, 0, 1, 1)

        self.checkBox_analog_in_invert_AI3 = QCheckBox(self.scrollAreaWidgetContents)
        self.checkBox_analog_in_invert_AI3.setObjectName(u"checkBox_analog_in_invert_AI3")

        self.gridLayout_54.addWidget(self.checkBox_analog_in_invert_AI3, 3, 1, 1, 1)

        self.checkBox_analog_in_invert_AI0 = QCheckBox(self.scrollAreaWidgetContents)
        self.checkBox_analog_in_invert_AI0.setObjectName(u"checkBox_analog_in_invert_AI0")

        self.gridLayout_54.addWidget(self.checkBox_analog_in_invert_AI0, 0, 1, 1, 1)

        self.checkBox_analog_in_invert_AI2 = QCheckBox(self.scrollAreaWidgetContents)
        self.checkBox_analog_in_invert_AI2.setObjectName(u"checkBox_analog_in_invert_AI2")

        self.gridLayout_54.addWidget(self.checkBox_analog_in_invert_AI2, 2, 1, 1, 1)

        self.label_80 = QLabel(self.scrollAreaWidgetContents)
        self.label_80.setObjectName(u"label_80")

        self.gridLayout_54.addWidget(self.label_80, 0, 0, 1, 1)

        self.label_84 = QLabel(self.scrollAreaWidgetContents)
        self.label_84.setObjectName(u"label_84")

        self.gridLayout_54.addWidget(self.label_84, 3, 0, 1, 1)

        self.checkBox_analog_in_integrate_AI1 = QCheckBox(self.scrollAreaWidgetContents)
        self.checkBox_analog_in_integrate_AI1.setObjectName(u"checkBox_analog_in_integrate_AI1")

        self.gridLayout_54.addWidget(self.checkBox_analog_in_integrate_AI1, 1, 2, 1, 1)

        self.checkBox_analog_in_integrate_AI2 = QCheckBox(self.scrollAreaWidgetContents)
        self.checkBox_analog_in_integrate_AI2.setObjectName(u"checkBox_analog_in_integrate_AI2")

        self.gridLayout_54.addWidget(self.checkBox_analog_in_integrate_AI2, 2, 2, 1, 1)

        self.checkBox_analog_in_integrate_AI3 = QCheckBox(self.scrollAreaWidgetContents)
        self.checkBox_analog_in_integrate_AI3.setObjectName(u"checkBox_analog_in_integrate_AI3")

        self.gridLayout_54.addWidget(self.checkBox_analog_in_integrate_AI3, 3, 2, 1, 1)


        self.gridLayout_48.addLayout(self.gridLayout_54, 0, 0, 1, 1)


        self.gridLayout_63.addLayout(self.gridLayout_48, 0, 0, 1, 2)

        self.groupBox_5 = QGroupBox(self.scrollAreaWidgetContents)
        self.groupBox_5.setObjectName(u"groupBox_5")
        self.horizontalLayout_8 = QHBoxLayout(self.groupBox_5)
        self.horizontalLayout_8.setObjectName(u"horizontalLayout_8")
        self.comboBox_analogSelect_B = QComboBox(self.groupBox_5)
        self.comboBox_analogSelect_B.addItem("")
        self.comboBox_analogSelect_B.addItem("")
        self.comboBox_analogSelect_B.addItem("")
        self.comboBox_analogSelect_B.addItem("")
        self.comboBox_analogSelect_B.addItem("")
        self.comboBox_analogSelect_B.addItem("")
        self.comboBox_analogSelect_B.addItem("")
        self.comboBox_analogSelect_B.addItem("")
        self.comboBox_analogSelect_B.addItem("")
        self.comboBox_analogSelect_B.addItem("")
        self.comboBox_analogSelect_B.addItem("")
        self.comboBox_analogSelect_B.addItem("")
        self.comboBox_analogSelect_B.addItem("")
        self.comboBox_analogSelect_B.addItem("")
        self.comboBox_analogSelect_B.addItem("")
        self.comboBox_analogSelect_B.addItem("")
        self.comboBox_analogSelect_B.addItem("")
        self.comboBox_analogSelect_B.setObjectName(u"comboBox_analogSelect_B")

        self.horizontalLayout_8.addWidget(self.comboBox_analogSelect_B)

        self.checkBox_analog_in_differentiate_B = QCheckBox(self.groupBox_5)
        self.checkBox_analog_in_differentiate_B.setObjectName(u"checkBox_analog_in_differentiate_B")

        self.horizontalLayout_8.addWidget(self.checkBox_analog_in_differentiate_B)


        self.gridLayout_63.addWidget(self.groupBox_5, 1, 1, 1, 1)

        self.scrollArea.setWidget(self.scrollAreaWidgetContents)

        self.gridLayout_53.addWidget(self.scrollArea, 1, 0, 1, 1)

        self.verticalSpacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_53.addItem(self.verticalSpacer, 2, 0, 1, 1)

        self.dockWidget_AnalogCfg.setWidget(self.dockWidgetContents_14)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.dockWidget_AnalogCfg)
        self.dockWidget_plugins = QDockWidget(MainWindowDesign)
        self.dockWidget_plugins.setObjectName(u"dockWidget_plugins")
        self.dockWidget_plugins.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetFloatable|QDockWidget.DockWidgetFeature.DockWidgetMovable)
        self.dockWidgetContents_17 = QWidget()
        self.dockWidgetContents_17.setObjectName(u"dockWidgetContents_17")
        self.gridLayout_57 = QGridLayout(self.dockWidgetContents_17)
        self.gridLayout_57.setObjectName(u"gridLayout_57")
        self.scrollArea_4 = QScrollArea(self.dockWidgetContents_17)
        self.scrollArea_4.setObjectName(u"scrollArea_4")
        self.scrollArea_4.setWidgetResizable(True)
        self.scrollAreaWidgetContents_5 = QWidget()
        self.scrollAreaWidgetContents_5.setObjectName(u"scrollAreaWidgetContents_5")
        self.scrollAreaWidgetContents_5.setGeometry(QRect(0, 0, 478, 198))
        self.gridLayout_66 = QGridLayout(self.scrollAreaWidgetContents_5)
        self.gridLayout_66.setObjectName(u"gridLayout_66")
        self.pushButton_loadPlugin = QPushButton(self.scrollAreaWidgetContents_5)
        self.pushButton_loadPlugin.setObjectName(u"pushButton_loadPlugin")

        self.gridLayout_66.addWidget(self.pushButton_loadPlugin, 1, 0, 1, 1)

        self.horizontalSpacer_10 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_66.addItem(self.horizontalSpacer_10, 1, 2, 1, 1)

        self.pushButton_5 = QPushButton(self.scrollAreaWidgetContents_5)
        self.pushButton_5.setObjectName(u"pushButton_5")

        self.gridLayout_66.addWidget(self.pushButton_5, 1, 3, 1, 1)

        self.pushButton_closePlugin = QPushButton(self.scrollAreaWidgetContents_5)
        self.pushButton_closePlugin.setObjectName(u"pushButton_closePlugin")

        self.gridLayout_66.addWidget(self.pushButton_closePlugin, 1, 1, 1, 1)

        self.listWidget_plugins = QListWidget(self.scrollAreaWidgetContents_5)
        self.listWidget_plugins.setObjectName(u"listWidget_plugins")

        self.gridLayout_66.addWidget(self.listWidget_plugins, 2, 0, 1, 4)

        self.scrollArea_4.setWidget(self.scrollAreaWidgetContents_5)

        self.gridLayout_57.addWidget(self.scrollArea_4, 0, 0, 1, 1)

        self.dockWidget_plugins.setWidget(self.dockWidgetContents_17)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.dockWidget_plugins)
        self.dockWidget_analogOut = QDockWidget(MainWindowDesign)
        self.dockWidget_analogOut.setObjectName(u"dockWidget_analogOut")
        self.dockWidget_analogOut.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetFloatable|QDockWidget.DockWidgetFeature.DockWidgetMovable)
        self.dockWidgetContents_18 = QWidget()
        self.dockWidgetContents_18.setObjectName(u"dockWidgetContents_18")
        self.gridLayout_60 = QGridLayout(self.dockWidgetContents_18)
        self.gridLayout_60.setObjectName(u"gridLayout_60")
        self.scrollArea_3 = QScrollArea(self.dockWidgetContents_18)
        self.scrollArea_3.setObjectName(u"scrollArea_3")
        self.scrollArea_3.setWidgetResizable(True)
        self.scrollAreaWidgetContents_3 = QWidget()
        self.scrollAreaWidgetContents_3.setObjectName(u"scrollAreaWidgetContents_3")
        self.scrollAreaWidgetContents_3.setGeometry(QRect(0, 0, 478, 90))
        self.gridLayout_65 = QGridLayout(self.scrollAreaWidgetContents_3)
        self.gridLayout_65.setObjectName(u"gridLayout_65")
        self.gridLayout_AO = QGridLayout()
        self.gridLayout_AO.setObjectName(u"gridLayout_AO")
        self.label_AnalogOut_checkbox_titl = QLabel(self.scrollAreaWidgetContents_3)
        self.label_AnalogOut_checkbox_titl.setObjectName(u"label_AnalogOut_checkbox_titl")

        self.gridLayout_AO.addWidget(self.label_AnalogOut_checkbox_titl, 0, 3, 1, 1)

        self.label_AnalogOut_title2 = QLabel(self.scrollAreaWidgetContents_3)
        self.label_AnalogOut_title2.setObjectName(u"label_AnalogOut_title2")

        self.gridLayout_AO.addWidget(self.label_AnalogOut_title2, 0, 1, 1, 1)

        self.spinBox_AnalogOut = QDoubleSpinBox(self.scrollAreaWidgetContents_3)
        self.spinBox_AnalogOut.setObjectName(u"spinBox_AnalogOut")
        self.spinBox_AnalogOut.setDecimals(4)
        self.spinBox_AnalogOut.setMinimum(-10.000000000000000)
        self.spinBox_AnalogOut.setMaximum(10.000000000000000)

        self.gridLayout_AO.addWidget(self.spinBox_AnalogOut, 1, 2, 1, 1)

        self.comboBox_AnalogOut = QComboBox(self.scrollAreaWidgetContents_3)
        self.comboBox_AnalogOut.addItem("")
        self.comboBox_AnalogOut.addItem("")
        self.comboBox_AnalogOut.addItem("")
        self.comboBox_AnalogOut.addItem("")
        self.comboBox_AnalogOut.setObjectName(u"comboBox_AnalogOut")

        self.gridLayout_AO.addWidget(self.comboBox_AnalogOut, 1, 1, 1, 1)

        self.label_AnalogOut = QLabel(self.scrollAreaWidgetContents_3)
        self.label_AnalogOut.setObjectName(u"label_AnalogOut")

        self.gridLayout_AO.addWidget(self.label_AnalogOut, 1, 0, 1, 1)

        self.label_AnalogOut_title1 = QLabel(self.scrollAreaWidgetContents_3)
        self.label_AnalogOut_title1.setObjectName(u"label_AnalogOut_title1")

        self.gridLayout_AO.addWidget(self.label_AnalogOut_title1, 0, 0, 1, 1)

        self.label_AnalogOut_title3 = QLabel(self.scrollAreaWidgetContents_3)
        self.label_AnalogOut_title3.setObjectName(u"label_AnalogOut_title3")

        self.gridLayout_AO.addWidget(self.label_AnalogOut_title3, 0, 2, 1, 1)

        self.checkBox_AnalogOut = QCheckBox(self.scrollAreaWidgetContents_3)
        self.checkBox_AnalogOut.setObjectName(u"checkBox_AnalogOut")

        self.gridLayout_AO.addWidget(self.checkBox_AnalogOut, 1, 3, 1, 1)


        self.gridLayout_65.addLayout(self.gridLayout_AO, 0, 0, 1, 1)

        self.verticalSpacer_14 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_65.addItem(self.verticalSpacer_14, 1, 0, 1, 1)

        self.scrollArea_3.setWidget(self.scrollAreaWidgetContents_3)

        self.gridLayout_60.addWidget(self.scrollArea_3, 0, 0, 1, 1)

        self.dockWidget_analogOut.setWidget(self.dockWidgetContents_18)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.dockWidget_analogOut)
        self.dockWidget_traceConf = QDockWidget(MainWindowDesign)
        self.dockWidget_traceConf.setObjectName(u"dockWidget_traceConf")
        self.dockWidget_traceConf.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetFloatable|QDockWidget.DockWidgetFeature.DockWidgetMovable)
        self.dockWidgetContents_20 = QWidget()
        self.dockWidgetContents_20.setObjectName(u"dockWidgetContents_20")
        self.gridLayout_70 = QGridLayout(self.dockWidgetContents_20)
        self.gridLayout_70.setObjectName(u"gridLayout_70")
        self.verticalSpacer_2 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_70.addItem(self.verticalSpacer_2, 1, 0, 1, 1)

        self.gridLayout_62 = QGridLayout()
        self.gridLayout_62.setObjectName(u"gridLayout_62")
        self.gridLayout_62.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        self.label_73 = QLabel(self.dockWidgetContents_20)
        self.label_73.setObjectName(u"label_73")

        self.gridLayout_62.addWidget(self.label_73, 2, 0, 1, 1)

        self.checkBox_trace_on = QCheckBox(self.dockWidgetContents_20)
        self.checkBox_trace_on.setObjectName(u"checkBox_trace_on")
        self.checkBox_trace_on.setChecked(True)

        self.gridLayout_62.addWidget(self.checkBox_trace_on, 0, 2, 1, 1)

        self.pushButton_trace = QPushButton(self.dockWidgetContents_20)
        self.pushButton_trace.setObjectName(u"pushButton_trace")

        self.gridLayout_62.addWidget(self.pushButton_trace, 0, 0, 1, 1)

        self.checkBox_trace_autorange = QCheckBox(self.dockWidgetContents_20)
        self.checkBox_trace_autorange.setObjectName(u"checkBox_trace_autorange")
        self.checkBox_trace_autorange.setChecked(True)

        self.gridLayout_62.addWidget(self.checkBox_trace_autorange, 0, 3, 1, 1)

        self.doubleSpinBox_binsize = QDoubleSpinBox(self.dockWidgetContents_20)
        self.doubleSpinBox_binsize.setObjectName(u"doubleSpinBox_binsize")
        self.doubleSpinBox_binsize.setDecimals(4)
        self.doubleSpinBox_binsize.setMinimum(0.010000000000000)
        self.doubleSpinBox_binsize.setValue(10.000000000000000)

        self.gridLayout_62.addWidget(self.doubleSpinBox_binsize, 2, 1, 1, 1)

        self.doubleSpinBox_maxlength = QDoubleSpinBox(self.dockWidgetContents_20)
        self.doubleSpinBox_maxlength.setObjectName(u"doubleSpinBox_maxlength")
        self.doubleSpinBox_maxlength.setDecimals(4)
        self.doubleSpinBox_maxlength.setMinimum(0.010000000000000)
        self.doubleSpinBox_maxlength.setMaximum(99999.990000000005239)
        self.doubleSpinBox_maxlength.setValue(300.000000000000000)

        self.gridLayout_62.addWidget(self.doubleSpinBox_maxlength, 2, 3, 1, 1)

        self.label_74 = QLabel(self.dockWidgetContents_20)
        self.label_74.setObjectName(u"label_74")

        self.gridLayout_62.addWidget(self.label_74, 2, 2, 1, 1)

        self.label_trace_total_bins = QLabel(self.dockWidgetContents_20)
        self.label_trace_total_bins.setObjectName(u"label_trace_total_bins")

        self.gridLayout_62.addWidget(self.label_trace_total_bins, 4, 3, 1, 1)

        self.label_76 = QLabel(self.dockWidgetContents_20)
        self.label_76.setObjectName(u"label_76")

        self.gridLayout_62.addWidget(self.label_76, 4, 2, 1, 1)

        self.label_plot_channel = QLabel(self.dockWidgetContents_20)
        self.label_plot_channel.setObjectName(u"label_plot_channel")
        sizePolicy.setHeightForWidth(self.label_plot_channel.sizePolicy().hasHeightForWidth())
        self.label_plot_channel.setSizePolicy(sizePolicy)

        self.gridLayout_62.addWidget(self.label_plot_channel, 4, 0, 1, 1)

        self.checkBox_trace_dfd_time_axis = QCheckBox(self.dockWidgetContents_20)
        self.checkBox_trace_dfd_time_axis.setObjectName(u"checkBox_trace_dfd_time_axis")

        self.gridLayout_62.addWidget(self.checkBox_trace_dfd_time_axis, 5, 0, 1, 1)

        self.checkBox_trace_dfd_align_peak = QCheckBox(self.dockWidgetContents_20)
        self.checkBox_trace_dfd_align_peak.setObjectName(u"checkBox_trace_dfd_align_peak")

        self.gridLayout_62.addWidget(self.checkBox_trace_dfd_align_peak, 5, 1, 1, 1)

        self.label_trace_dfd_fit_levels = QLabel(self.dockWidgetContents_20)
        self.label_trace_dfd_fit_levels.setObjectName(u"label_trace_dfd_fit_levels")

        self.gridLayout_62.addWidget(self.label_trace_dfd_fit_levels, 6, 0, 1, 1)

        self.doubleSpinBox_trace_dfd_start_percent = QDoubleSpinBox(self.dockWidgetContents_20)
        self.doubleSpinBox_trace_dfd_start_percent.setObjectName(u"doubleSpinBox_trace_dfd_start_percent")
        self.doubleSpinBox_trace_dfd_start_percent.setDecimals(1)
        self.doubleSpinBox_trace_dfd_start_percent.setMinimum(0.100000000000000)
        self.doubleSpinBox_trace_dfd_start_percent.setMaximum(99.900000000000006)
        self.doubleSpinBox_trace_dfd_start_percent.setSingleStep(1.000000000000000)
        self.doubleSpinBox_trace_dfd_start_percent.setValue(98.000000000000000)

        self.gridLayout_62.addWidget(self.doubleSpinBox_trace_dfd_start_percent, 6, 1, 1, 1)

        self.doubleSpinBox_trace_dfd_end_percent = QDoubleSpinBox(self.dockWidgetContents_20)
        self.doubleSpinBox_trace_dfd_end_percent.setObjectName(u"doubleSpinBox_trace_dfd_end_percent")
        self.doubleSpinBox_trace_dfd_end_percent.setDecimals(1)
        self.doubleSpinBox_trace_dfd_end_percent.setMinimum(0.100000000000000)
        self.doubleSpinBox_trace_dfd_end_percent.setMaximum(99.900000000000006)
        self.doubleSpinBox_trace_dfd_end_percent.setSingleStep(1.000000000000000)
        self.doubleSpinBox_trace_dfd_end_percent.setValue(60.000000000000000)

        self.gridLayout_62.addWidget(self.doubleSpinBox_trace_dfd_end_percent, 6, 2, 1, 1)


        self.gridLayout_70.addLayout(self.gridLayout_62, 0, 0, 1, 1)

        self.groupBox_26 = QGroupBox(self.dockWidgetContents_20)
        self.groupBox_26.setObjectName(u"groupBox_26")

        self.gridLayout_70.addWidget(self.groupBox_26, 2, 0, 1, 1)

        self.dockWidget_traceConf.setWidget(self.dockWidgetContents_20)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.dockWidget_traceConf)
        self.dockWidget_pluginImage = QDockWidget(MainWindowDesign)
        self.dockWidget_pluginImage.setObjectName(u"dockWidget_pluginImage")
        self.dockWidget_pluginImage.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetFloatable|QDockWidget.DockWidgetFeature.DockWidgetMovable)
        self.dockWidgetContents_21 = QWidget()
        self.dockWidgetContents_21.setObjectName(u"dockWidgetContents_21")
        self.gridLayout_71 = QGridLayout(self.dockWidgetContents_21)
        self.gridLayout_71.setObjectName(u"gridLayout_71")
        self.gridLayout_pluginImage = QGridLayout()
        self.gridLayout_pluginImage.setObjectName(u"gridLayout_pluginImage")

        self.gridLayout_71.addLayout(self.gridLayout_pluginImage, 0, 0, 1, 1)

        self.dockWidget_pluginImage.setWidget(self.dockWidgetContents_21)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.dockWidget_pluginImage)
        self.dockWidget_adv2 = QDockWidget(MainWindowDesign)
        self.dockWidget_adv2.setObjectName(u"dockWidget_adv2")
        self.dockWidgetContents_16 = QWidget()
        self.dockWidgetContents_16.setObjectName(u"dockWidgetContents_16")
        self.gridLayout_79 = QGridLayout(self.dockWidgetContents_16)
        self.gridLayout_79.setSpacing(4)
        self.gridLayout_79.setObjectName(u"gridLayout_79")
        self.gridLayout_79.setContentsMargins(4, 4, 4, 4)
        self.gridLayout_111 = QGridLayout()
        self.gridLayout_111.setObjectName(u"gridLayout_111")
        self.groupBox_15 = QGroupBox(self.dockWidgetContents_16)
        self.groupBox_15.setObjectName(u"groupBox_15")
        self.gridLayout_78 = QGridLayout(self.groupBox_15)
        self.gridLayout_78.setSpacing(4)
        self.gridLayout_78.setObjectName(u"gridLayout_78")
        self.gridLayout_78.setContentsMargins(4, 4, 4, 4)
        self.spinBox_DFD_nbins = QSpinBox(self.groupBox_15)
        self.spinBox_DFD_nbins.setObjectName(u"spinBox_DFD_nbins")
        self.spinBox_DFD_nbins.setMaximum(1023)
        self.spinBox_DFD_nbins.setValue(81)

        self.gridLayout_78.addWidget(self.spinBox_DFD_nbins, 2, 1, 1, 1)

        self.checkBox_DFD_LaserDebug = QCheckBox(self.groupBox_15)
        self.checkBox_DFD_LaserDebug.setObjectName(u"checkBox_DFD_LaserDebug")
        self.checkBox_DFD_LaserDebug.setChecked(True)

        self.gridLayout_78.addWidget(self.checkBox_DFD_LaserDebug, 1, 0, 1, 2)

        self.label_111 = QLabel(self.groupBox_15)
        self.label_111.setObjectName(u"label_111")

        self.gridLayout_78.addWidget(self.label_111, 2, 0, 1, 1)


        self.gridLayout_111.addWidget(self.groupBox_15, 0, 0, 1, 1)

        self.groupBox_8 = QGroupBox(self.dockWidgetContents_16)
        self.groupBox_8.setObjectName(u"groupBox_8")
        self.gridLayout_28 = QGridLayout(self.groupBox_8)
        self.gridLayout_28.setSpacing(4)
        self.gridLayout_28.setObjectName(u"gridLayout_28")
        self.gridLayout_28.setContentsMargins(4, 4, 4, 4)
        self.groupBox_27 = QGroupBox(self.groupBox_8)
        self.groupBox_27.setObjectName(u"groupBox_27")
        self.gridLayout_13 = QGridLayout(self.groupBox_27)
        self.gridLayout_13.setObjectName(u"gridLayout_13")
        self.checkBox_slavemode_enable = QCheckBox(self.groupBox_27)
        self.checkBox_slavemode_enable.setObjectName(u"checkBox_slavemode_enable")

        self.gridLayout_13.addWidget(self.checkBox_slavemode_enable, 0, 0, 1, 1)

        self.label_112 = QLabel(self.groupBox_27)
        self.label_112.setObjectName(u"label_112")

        self.gridLayout_13.addWidget(self.label_112, 1, 0, 1, 1)

        self.comboBox_slavemode_type = QComboBox(self.groupBox_27)
        self.comboBox_slavemode_type.addItem("")
        self.comboBox_slavemode_type.addItem("")
        self.comboBox_slavemode_type.addItem("")
        self.comboBox_slavemode_type.addItem("")
        self.comboBox_slavemode_type.addItem("")
        self.comboBox_slavemode_type.addItem("")
        self.comboBox_slavemode_type.setObjectName(u"comboBox_slavemode_type")

        self.gridLayout_13.addWidget(self.comboBox_slavemode_type, 2, 0, 1, 1)


        self.gridLayout_28.addWidget(self.groupBox_27, 2, 0, 1, 1)

        self.groupBox_28 = QGroupBox(self.groupBox_8)
        self.groupBox_28.setObjectName(u"groupBox_28")
        self.gridLayout_113 = QGridLayout(self.groupBox_28)
        self.gridLayout_113.setObjectName(u"gridLayout_113")
        self.checkBox_sw_trigger_enable = QCheckBox(self.groupBox_28)
        self.checkBox_sw_trigger_enable.setObjectName(u"checkBox_sw_trigger_enable")

        self.gridLayout_113.addWidget(self.checkBox_sw_trigger_enable, 0, 0, 1, 1)

        self.pushButton_sw_trigger_cmd = QPushButton(self.groupBox_28)
        self.pushButton_sw_trigger_cmd.setObjectName(u"pushButton_sw_trigger_cmd")

        self.gridLayout_113.addWidget(self.pushButton_sw_trigger_cmd, 1, 0, 1, 1)

        self.checkBox_sw_trigger_laser_off = QCheckBox(self.groupBox_28)
        self.checkBox_sw_trigger_laser_off.setObjectName(u"checkBox_sw_trigger_laser_off")

        self.gridLayout_113.addWidget(self.checkBox_sw_trigger_laser_off, 2, 0, 1, 1)


        self.gridLayout_28.addWidget(self.groupBox_28, 2, 1, 1, 1)


        self.gridLayout_111.addWidget(self.groupBox_8, 1, 0, 1, 1)

        self.groupBox_25 = QGroupBox(self.dockWidgetContents_16)
        self.groupBox_25.setObjectName(u"groupBox_25")
        sizePolicy3.setHeightForWidth(self.groupBox_25.sizePolicy().hasHeightForWidth())
        self.groupBox_25.setSizePolicy(sizePolicy3)
        self.gridLayout_112 = QGridLayout(self.groupBox_25)
        self.gridLayout_112.setObjectName(u"gridLayout_112")
        self.checkBox_noMcsSaveWithTtm = QCheckBox(self.groupBox_25)
        self.checkBox_noMcsSaveWithTtm.setObjectName(u"checkBox_noMcsSaveWithTtm")
        self.checkBox_noMcsSaveWithTtm.setChecked(True)

        self.gridLayout_112.addWidget(self.checkBox_noMcsSaveWithTtm, 1, 0, 1, 1)

        self.checkBox_rawStreamAcquisition = QCheckBox(self.groupBox_25)
        self.checkBox_rawStreamAcquisition.setObjectName(u"checkBox_rawStreamAcquisition")

        self.gridLayout_112.addWidget(self.checkBox_rawStreamAcquisition, 0, 0, 1, 1)

        self.checkBox_accumulate_preview_photons = QCheckBox(self.groupBox_25)
        self.checkBox_accumulate_preview_photons.setObjectName(u"checkBox_accumulate_preview_photons")

        self.gridLayout_112.addWidget(self.checkBox_accumulate_preview_photons, 3, 0, 1, 1)

        self.verticalSpacer_9 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_112.addItem(self.verticalSpacer_9, 4, 0, 1, 1)


        self.gridLayout_111.addWidget(self.groupBox_25, 0, 1, 2, 1)


        self.gridLayout_79.addLayout(self.gridLayout_111, 0, 0, 1, 1)

        self.verticalSpacer_18 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_79.addItem(self.verticalSpacer_18, 4, 0, 1, 1)

        self.dockWidget_adv2.setWidget(self.dockWidgetContents_16)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.dockWidget_adv2)
        self.dockWidget_pos_aux = QDockWidget(MainWindowDesign)
        self.dockWidget_pos_aux.setObjectName(u"dockWidget_pos_aux")
        self.dockWidgetContents_10 = QWidget()
        self.dockWidgetContents_10.setObjectName(u"dockWidgetContents_10")
        self.gridLayout_98 = QGridLayout(self.dockWidgetContents_10)
        self.gridLayout_98.setObjectName(u"gridLayout_98")
        self.gridLayout_96 = QGridLayout()
        self.gridLayout_96.setObjectName(u"gridLayout_96")
        self.label_154 = QLabel(self.dockWidgetContents_10)
        self.label_154.setObjectName(u"label_154")

        self.gridLayout_96.addWidget(self.label_154, 1, 0, 1, 1)

        self.spinBox_off_z2_um = sciSpinBox(self.dockWidgetContents_10)
        self.spinBox_off_z2_um.setObjectName(u"spinBox_off_z2_um")
        self.spinBox_off_z2_um.setKeyboardTracking(False)
        self.spinBox_off_z2_um.setDecimals(3)
        self.spinBox_off_z2_um.setMinimum(-200.000000000000000)
        self.spinBox_off_z2_um.setMaximum(200.000000000000000)
        self.spinBox_off_z2_um.setValue(0.000000000000000)

        self.gridLayout_96.addWidget(self.spinBox_off_z2_um, 2, 1, 1, 1)

        self.spinBox_off_x2_um = sciSpinBox(self.dockWidgetContents_10)
        self.spinBox_off_x2_um.setObjectName(u"spinBox_off_x2_um")
        self.spinBox_off_x2_um.setKeyboardTracking(False)
        self.spinBox_off_x2_um.setDecimals(3)
        self.spinBox_off_x2_um.setMinimum(-200.000000000000000)
        self.spinBox_off_x2_um.setMaximum(200.000000000000000)
        self.spinBox_off_x2_um.setValue(0.000000000000000)

        self.gridLayout_96.addWidget(self.spinBox_off_x2_um, 0, 1, 1, 1)

        self.label_13 = QLabel(self.dockWidgetContents_10)
        self.label_13.setObjectName(u"label_13")

        self.gridLayout_96.addWidget(self.label_13, 0, 2, 1, 1)

        self.label_157 = QLabel(self.dockWidgetContents_10)
        self.label_157.setObjectName(u"label_157")

        self.gridLayout_96.addWidget(self.label_157, 2, 2, 1, 1)

        self.horizontalSpacer_26 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_96.addItem(self.horizontalSpacer_26, 3, 1, 1, 1)

        self.spinBox_off_y2_um = sciSpinBox(self.dockWidgetContents_10)
        self.spinBox_off_y2_um.setObjectName(u"spinBox_off_y2_um")
        self.spinBox_off_y2_um.setKeyboardTracking(False)
        self.spinBox_off_y2_um.setDecimals(3)
        self.spinBox_off_y2_um.setMinimum(-200.000000000000000)
        self.spinBox_off_y2_um.setMaximum(200.000000000000000)
        self.spinBox_off_y2_um.setValue(0.000000000000000)

        self.gridLayout_96.addWidget(self.spinBox_off_y2_um, 1, 1, 1, 1)

        self.label_153 = QLabel(self.dockWidgetContents_10)
        self.label_153.setObjectName(u"label_153")

        self.gridLayout_96.addWidget(self.label_153, 0, 0, 1, 1)

        self.label_156 = QLabel(self.dockWidgetContents_10)
        self.label_156.setObjectName(u"label_156")

        self.gridLayout_96.addWidget(self.label_156, 1, 2, 1, 1)

        self.label_155 = QLabel(self.dockWidgetContents_10)
        self.label_155.setObjectName(u"label_155")

        self.gridLayout_96.addWidget(self.label_155, 2, 0, 1, 1)


        self.gridLayout_98.addLayout(self.gridLayout_96, 0, 0, 1, 1)

        self.verticalSpacer_12 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_98.addItem(self.verticalSpacer_12, 1, 0, 1, 1)

        self.horizontalSpacer_27 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_98.addItem(self.horizontalSpacer_27, 0, 1, 1, 1)

        self.dockWidget_pos_aux.setWidget(self.dockWidgetContents_10)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.dockWidget_pos_aux)
        self.dockWidget_scan_preset = QDockWidget(MainWindowDesign)
        self.dockWidget_scan_preset.setObjectName(u"dockWidget_scan_preset")
        self.dockWidgetContents_15 = QWidget()
        self.dockWidgetContents_15.setObjectName(u"dockWidgetContents_15")
        self.gridLayout_110 = QGridLayout(self.dockWidgetContents_15)
        self.gridLayout_110.setObjectName(u"gridLayout_110")
        self.pushButton_15 = QPushButton(self.dockWidgetContents_15)
        self.pushButton_15.setObjectName(u"pushButton_15")

        self.gridLayout_110.addWidget(self.pushButton_15, 0, 0, 1, 1)

        self.horizontalSpacer_7 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_110.addItem(self.horizontalSpacer_7, 0, 1, 1, 1)

        self.scrollArea_7 = QScrollArea(self.dockWidgetContents_15)
        self.scrollArea_7.setObjectName(u"scrollArea_7")
        sizePolicy12 = QSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Expanding)
        sizePolicy12.setHorizontalStretch(0)
        sizePolicy12.setVerticalStretch(0)
        sizePolicy12.setHeightForWidth(self.scrollArea_7.sizePolicy().hasHeightForWidth())
        self.scrollArea_7.setSizePolicy(sizePolicy12)
        self.scrollArea_7.setWidgetResizable(True)
        self.scrollAreaWidgetContents_7 = QWidget()
        self.scrollAreaWidgetContents_7.setObjectName(u"scrollAreaWidgetContents_7")
        self.scrollAreaWidgetContents_7.setGeometry(QRect(0, 0, 445, 85))
        self.gridLayout_74 = QGridLayout(self.scrollAreaWidgetContents_7)
        self.gridLayout_74.setObjectName(u"gridLayout_74")
        self.tableWidget_markers = QTableWidget(self.scrollAreaWidgetContents_7)
        if (self.tableWidget_markers.columnCount() < 4):
            self.tableWidget_markers.setColumnCount(4)
        __qtablewidgetitem6 = QTableWidgetItem()
        self.tableWidget_markers.setHorizontalHeaderItem(0, __qtablewidgetitem6)
        __qtablewidgetitem7 = QTableWidgetItem()
        self.tableWidget_markers.setHorizontalHeaderItem(1, __qtablewidgetitem7)
        __qtablewidgetitem8 = QTableWidgetItem()
        self.tableWidget_markers.setHorizontalHeaderItem(2, __qtablewidgetitem8)
        __qtablewidgetitem9 = QTableWidgetItem()
        self.tableWidget_markers.setHorizontalHeaderItem(3, __qtablewidgetitem9)
        self.tableWidget_markers.setObjectName(u"tableWidget_markers")
        self.tableWidget_markers.setFont(font1)
        self.tableWidget_markers.setColumnCount(4)
        self.tableWidget_markers.horizontalHeader().setMinimumSectionSize(10)
        self.tableWidget_markers.verticalHeader().setMinimumSectionSize(10)
        self.tableWidget_markers.verticalHeader().setDefaultSectionSize(10)

        self.gridLayout_74.addWidget(self.tableWidget_markers, 2, 0, 1, 2)

        self.scrollArea_7.setWidget(self.scrollAreaWidgetContents_7)

        self.gridLayout_110.addWidget(self.scrollArea_7, 1, 0, 1, 2)

        self.dockWidget_scan_preset.setWidget(self.dockWidgetContents_15)
        MainWindowDesign.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.dockWidget_scan_preset)
        QWidget.setTabOrder(self.spinBox_time_bin_per_px, self.spinBox_timeresolution)
        QWidget.setTabOrder(self.spinBox_timeresolution, self.pushButton)
        QWidget.setTabOrder(self.pushButton, self.pushButton_7)
        QWidget.setTabOrder(self.pushButton_7, self.pushButton_3)
        QWidget.setTabOrder(self.pushButton_3, self.pushButton_8)
        QWidget.setTabOrder(self.pushButton_8, self.pushButton_2)
        QWidget.setTabOrder(self.pushButton_2, self.pushButton_6)
        QWidget.setTabOrder(self.pushButton_6, self.pushButton_9)
        QWidget.setTabOrder(self.pushButton_9, self.pushButton_10)
        QWidget.setTabOrder(self.pushButton_10, self.pushButton_11)
        QWidget.setTabOrder(self.pushButton_11, self.spinBox_nframe)
        QWidget.setTabOrder(self.spinBox_nframe, self.spinBox_ny)
        QWidget.setTabOrder(self.spinBox_ny, self.spinBox_nx)
        QWidget.setTabOrder(self.spinBox_nx, self.spinBox_nrepetition)
        QWidget.setTabOrder(self.spinBox_nrepetition, self.spinBox_calib_x)
        QWidget.setTabOrder(self.spinBox_calib_x, self.spinBox_calib_z)
        QWidget.setTabOrder(self.spinBox_calib_z, self.spinBox_calib_y)

        self.retranslateUi(MainWindowDesign)
        self.spinBox_timeresolution.valueChanged.connect(MainWindowDesign.temporalSettingsChanged)
        self.spinBox_time_bin_per_px.valueChanged.connect(MainWindowDesign.temporalSettingsChanged)
        self.pushButton.clicked.connect(MainWindowDesign.test1)
        self.pushButton_2.clicked.connect(MainWindowDesign.test2)
        self.pushButton_3.clicked.connect(MainWindowDesign.test3)
        self.spinBox_off_x_um.valueChanged.connect(MainWindowDesign.offset_um_Changed)
        self.spinBox_off_y_um.valueChanged.connect(MainWindowDesign.offset_um_Changed)
        self.spinBox_off_z_um.valueChanged.connect(MainWindowDesign.offset_um_Changed)
        self.pushButton_6.clicked.connect(MainWindowDesign.test4)
        self.pushButton_7.clicked.connect(MainWindowDesign.test5)
        self.pushButton_8.clicked.connect(MainWindowDesign.test6)
        self.pushButton_9.clicked.connect(MainWindowDesign.test7)
        self.pushButton_10.clicked.connect(MainWindowDesign.test8)
        self.pushButton_11.clicked.connect(MainWindowDesign.test9)
        self.checkBoxLockRatio.clicked.connect(MainWindowDesign.checkBoxLockRatioChanged)
        self.spinBox_range_x.valueChanged.connect(MainWindowDesign.rangeValueChanged)
        self.spinBox_range_y.valueChanged.connect(MainWindowDesign.rangeValueChanged)
        self.spinBox_range_z.valueChanged.connect(MainWindowDesign.rangeValueChanged)
        self.comboBox_plot_channel.currentTextChanged.connect(MainWindowDesign.plotSettingsChanged)
        self.checkBox_autoscale_img.stateChanged.connect(MainWindowDesign.selectedAutoscaleImg)
        self.comboBox_view_projection.currentTextChanged.connect(MainWindowDesign.projChanged)
        self.pushButton_startBatchFCS.clicked.connect(MainWindowDesign.startBatchFCS)
        self.pushButton_copyPositionsMarkers.clicked.connect(MainWindowDesign.copyPositionsMarkers)
        self.pushButton_12.clicked.connect(MainWindowDesign.stopBatchFCS)
        self.checkBox_laser0.clicked.connect(MainWindowDesign.laserChanged)
        self.checkBox_laser1.clicked.connect(MainWindowDesign.laserChanged)
        self.checkBox_laser2.clicked.connect(MainWindowDesign.laserChanged)
        self.checkBox_laser3.clicked.connect(MainWindowDesign.laserChanged)
        self.pushButton_13.clicked.connect(MainWindowDesign.cmd_moveToSelectedColumnFCS)
        self.toolButton_destinationfolder.clicked.connect(MainWindowDesign.cmd_path_destinationfolder)
        self.pushButton_grabPanorama.clicked.connect(MainWindowDesign.grabPanorama)
        self.spinBox_nrepetition.valueChanged.connect(MainWindowDesign.spatialSettingsChanged)
        self.spinBox_nframe.valueChanged.connect(MainWindowDesign.spatialSettingsChanged)
        self.spinBox_nx.valueChanged.connect(MainWindowDesign.spatialSettingsChanged)
        self.pushButton_Panorama.clicked.connect(MainWindowDesign.panoramaButton)
        self.spinBox_ny.valueChanged.connect(MainWindowDesign.spatialSettingsChanged)
        self.pushButton_FCS_reset.clicked.connect(MainWindowDesign.FCSReset)
        self.toolButton_filename.clicked.connect(MainWindowDesign.cmd_filename)
        self.pushButton_loadPlugin.clicked.connect(MainWindowDesign.cmd_load_plugin)
        self.pushButton_closePlugin.clicked.connect(MainWindowDesign.cmd_close_plugin)
        self.pushButton_5.clicked.connect(MainWindowDesign.cmd_update_plugin_list)
        self.listWidget_plugins.itemDoubleClicked.connect(MainWindowDesign.cmd_load_plugin)
        self.pushButton_copyListFile.clicked.connect(MainWindowDesign.copy_list_file)
        self.pushButton_17.clicked.connect(MainWindowDesign.delete_list_file)
        self.spinBox_AnalogOut.valueChanged.connect(MainWindowDesign.analogOutChanged)
        self.comboBox_AnalogOut.currentIndexChanged.connect(MainWindowDesign.analogOutChanged)
        self.comboBox_fingerprint.currentIndexChanged.connect(MainWindowDesign.microimageType)
        self.checkBox_autoscale_fingerprint.stateChanged.connect(MainWindowDesign.selectedAutoscaleFingerprint)
        self.pushButton_4.clicked.connect(MainWindowDesign.selectChannelSum)
        self.pushButton_18.clicked.connect(MainWindowDesign.updatePixelValueChanged)
        self.pushButton_loadPreset.clicked.connect(MainWindowDesign.loadPreset)
        self.pushButton_savePreset.clicked.connect(MainWindowDesign.savePreset)
        self.pushButton_trace.clicked.connect(MainWindowDesign.traceReset)
        self.doubleSpinBox_binsize.valueChanged.connect(MainWindowDesign.trace_parameters_changed)
        self.doubleSpinBox_maxlength.valueChanged.connect(MainWindowDesign.trace_parameters_changed)
        self.checkBox_trace_autorange.clicked.connect(MainWindowDesign.trace_parameters_changed)
        self.checkBox_trace_on.clicked.connect(MainWindowDesign.trace_parameters_changed)
        self.checkBox_circular.clicked.connect(MainWindowDesign.circularMotionActivateChanged)
        self.spinBox_circular_points.valueChanged.connect(MainWindowDesign.circularMotionActivateChanged)
        self.pushButton_19.clicked.connect(MainWindowDesign.test_analog_digital)
        self.pushButton_currentConfToBatch.clicked.connect(MainWindowDesign.addcurrentconfmacro)
        self.pushButton_currentConfToBatchFCS.clicked.connect(MainWindowDesign.addcurrentconfmacrofcs)
        self.pushButton_copyPositionsMarkersFCS.clicked.connect(MainWindowDesign.copyPositionsMarkersFCS)
        self.spinBox_circular_radius_nm.valueChanged.connect(MainWindowDesign.circularMotionActivateChanged)
        self.spinBox_circular_repetition.valueChanged.connect(MainWindowDesign.circularMotionActivateChanged)
        self.pushButton_openInExplorer.clicked.connect(MainWindowDesign.openInExplorer)
        self.spinBox_offExtra_x_V.valueChanged.connect(MainWindowDesign.positionSettingsChanged)
        self.spinBox_offExtra_y_V.valueChanged.connect(MainWindowDesign.positionSettingsChanged)
        self.spinBox_offExtra_z_V.valueChanged.connect(MainWindowDesign.positionSettingsChanged)
        self.lineEdit_fpgabitfile.textChanged.connect(MainWindowDesign.bitfile_changed)
        self.lineEdit_fpga2bitfile.textChanged.connect(MainWindowDesign.bitfile_changed)
        self.pushButton_FPGA2_file_selection.clicked.connect(MainWindowDesign.bit_file_clicked2)
        self.spinBox_calib_z.valueChanged.connect(MainWindowDesign.calibrationFactorChanged)
        self.checkBox_httpServer.stateChanged.connect(MainWindowDesign.httpServerCheckBoxChanged)
        self.spinBox_calib_x.valueChanged.connect(MainWindowDesign.calibrationFactorChanged)
        self.pushButton_FPGA_file_selection.clicked.connect(MainWindowDesign.bit_file_clicked)
        self.spinBox_calib_y.valueChanged.connect(MainWindowDesign.calibrationFactorChanged)
        self.spinBox_off_x2_um.valueChanged.connect(MainWindowDesign.auxiliaryPositionChanged)
        self.spinBox_off_y2_um.valueChanged.connect(MainWindowDesign.auxiliaryPositionChanged)
        self.spinBox_off_z2_um.valueChanged.connect(MainWindowDesign.auxiliaryPositionChanged)
        self.checkBox_gridOverImage.toggled.connect(MainWindowDesign.previewGridOverImageChanged)
        self.checkBox_uttm_watchdog.clicked.connect(MainWindowDesign.checkBox_uttm_watchdog_clicked)
        self.pushButton_uttm_status.clicked.connect(MainWindowDesign.pushButton_uttm_status_clicked)
        self.pushButton_uttm_stop.clicked.connect(MainWindowDesign.pushButton_uttm_stop_clicked)
        self.pushButton_uttm_loop.clicked.connect(MainWindowDesign.pushButton_uttm_test_clicked)
        self.radioButton_ttm_local.toggled.connect(MainWindowDesign.radio_ttm_local)
        self.pushButton_uttm_start.clicked.connect(MainWindowDesign.pushButton_uttm_start_clicked)
        self.toolButton_ttm_executable_path.clicked.connect(MainWindowDesign.cmd_path_ttm)
        self.radioButton_ttm_remote.toggled.connect(MainWindowDesign.radio_ttm_remote)
        self.checkBox_uttm_auto.clicked.connect(MainWindowDesign.checkBox_uttm_watchdog_clicked)
        self.pushButton_uttm_check_laser.clicked.connect(MainWindowDesign.pushButton_uttm_check_laser_clicked)
        self.toolButton_ttm_filename.clicked.connect(MainWindowDesign.cmd_filename_ttm)
        self.pushButton_15.clicked.connect(MainWindowDesign.cmd_moveToSelectedRowMarker)
        self.checkBox_ttmActivate.stateChanged.connect(MainWindowDesign.ttm_activate_change_state)
        self.checkBox_DFD.clicked.connect(MainWindowDesign.DFD_clicked)
        self.pushButton_previewStart.clicked.connect(MainWindowDesign.previewButtonClicked)
        self.checkBox_fifo_analog.clicked.connect(MainWindowDesign.checkAlerts)
        self.pushButton_acquisitionStart.clicked.connect(MainWindowDesign.startButtonClicked)
        self.pushButton_stop.clicked.connect(MainWindowDesign.stopButtonClicked)
        self.pushButton_14.clicked.connect(MainWindowDesign.addToBatch)
        self.groupBox_9.clicked.connect(MainWindowDesign.checkAlerts)
        self.comboBox_spad_channels.textActivated.connect(MainWindowDesign.spadChannelsChanged)
        self.pushButton_externalProgram.clicked.connect(MainWindowDesign.cmd_call_external)
        self.pushButton_autoresize_img.clicked.connect(MainWindowDesign.AutoRange_im_widget)
        self.comboBox_tag_clock_mode.currentIndexChanged.connect(MainWindowDesign.temporalSettingsChanged)
        self.doubleSpinBox_tag_clock_duty_cycle.valueChanged.connect(MainWindowDesign.temporalSettingsChanged)
        self.spinBox_tag_clock_fixed_cycles.valueChanged.connect(MainWindowDesign.temporalSettingsChanged)
        self.spinBox_tag_y_clock_fixed_cycles.valueChanged.connect(MainWindowDesign.temporalSettingsChanged)
        self.spinBox_tag_z_clock_fixed_cycles.valueChanged.connect(MainWindowDesign.temporalSettingsChanged)
        self.checkBox_tag_x_clock_invert.toggled.connect(MainWindowDesign.temporalSettingsChanged)
        self.checkBox_tag_y_clock_invert.toggled.connect(MainWindowDesign.temporalSettingsChanged)
        self.checkBox_tag_z_clock_invert.toggled.connect(MainWindowDesign.temporalSettingsChanged)
        self.checkBox_tag_exclude_first_x.toggled.connect(MainWindowDesign.temporalSettingsChanged)
        self.checkBox_tag_exclude_first_y.toggled.connect(MainWindowDesign.temporalSettingsChanged)
        self.checkBox_tag_exclude_first_y_for_x.toggled.connect(MainWindowDesign.temporalSettingsChanged)
        self.pushButton_previewConfiguredRepetitions.clicked.connect(MainWindowDesign.previewConfiguredRepetitions)
        self.comboBox_tag_y_clock_mode.currentIndexChanged.connect(MainWindowDesign.temporalSettingsChanged)
        self.doubleSpinBox_tag_y_clock_duty_cycle.valueChanged.connect(MainWindowDesign.temporalSettingsChanged)
        self.comboBox_tag_z_clock_mode.currentIndexChanged.connect(MainWindowDesign.temporalSettingsChanged)
        self.doubleSpinBox_tag_z_clock_duty_cycle.valueChanged.connect(MainWindowDesign.temporalSettingsChanged)
        self.checkBox_tag_exclude_last_x.toggled.connect(MainWindowDesign.temporalSettingsChanged)
        self.checkBox_tag_exclude_last_y.toggled.connect(MainWindowDesign.temporalSettingsChanged)
        self.checkBox_tag_exclude_last_y_for_x.toggled.connect(MainWindowDesign.temporalSettingsChanged)

        self.tabWidget.setCurrentIndex(0)
        self.tabWidget_circular.setCurrentIndex(2)
        self.tabWidget_2.setCurrentIndex(0)
        self.comboBox_flare_intensity_count_bits.setCurrentIndex(2)
        self.comboBox_flare_dfd_count_bits.setCurrentIndex(2)
        self.tabWidget_3.setCurrentIndex(1)
        self.tabWidget_4.setCurrentIndex(0)
        self.comboBox_pispad23_verbosity.setCurrentIndex(1)
        self.comboLaserSeq_1.setCurrentIndex(1)
        self.comboBox_analogSelect_B.setCurrentIndex(1)
        self.comboBox_slavemode_type.setCurrentIndex(2)


        QMetaObject.connectSlotsByName(MainWindowDesign)
    # setupUi

    def retranslateUi(self, MainWindowDesign):
        MainWindowDesign.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"MainWindow", None))
        self.comboBox_view_projection.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"xy", None))
        self.comboBox_view_projection.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"zy", None))
        self.comboBox_view_projection.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"xz", None))
        self.comboBox_view_projection.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"yz", None))
        self.comboBox_view_projection.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"zx", None))
        self.comboBox_view_projection.setItemText(5, QCoreApplication.translate("MainWindowDesign", u"yx", None))

        self.checkBox_autoscale_img.setText(QCoreApplication.translate("MainWindowDesign", u"Autoscale", None))
#if QT_CONFIG(tooltip)
        self.checkBox_gridOverImage.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Draw the coordinate grid above the preview image instead of behind it.", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_gridOverImage.setText(QCoreApplication.translate("MainWindowDesign", u"Grid over image", None))
        self.label_plot_ch.setText(QCoreApplication.translate("MainWindowDesign", u"View Ch.", None))
        self.comboBox_plot_channel.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.comboBox_plot_channel.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"1", None))
        self.comboBox_plot_channel.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"2", None))
        self.comboBox_plot_channel.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"3", None))
        self.comboBox_plot_channel.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"4", None))
        self.comboBox_plot_channel.setItemText(5, QCoreApplication.translate("MainWindowDesign", u"5", None))
        self.comboBox_plot_channel.setItemText(6, QCoreApplication.translate("MainWindowDesign", u"6", None))
        self.comboBox_plot_channel.setItemText(7, QCoreApplication.translate("MainWindowDesign", u"7", None))
        self.comboBox_plot_channel.setItemText(8, QCoreApplication.translate("MainWindowDesign", u"8", None))
        self.comboBox_plot_channel.setItemText(9, QCoreApplication.translate("MainWindowDesign", u"9", None))
        self.comboBox_plot_channel.setItemText(10, QCoreApplication.translate("MainWindowDesign", u"10", None))
        self.comboBox_plot_channel.setItemText(11, QCoreApplication.translate("MainWindowDesign", u"11", None))
        self.comboBox_plot_channel.setItemText(12, QCoreApplication.translate("MainWindowDesign", u"12", None))
        self.comboBox_plot_channel.setItemText(13, QCoreApplication.translate("MainWindowDesign", u"13", None))
        self.comboBox_plot_channel.setItemText(14, QCoreApplication.translate("MainWindowDesign", u"14", None))
        self.comboBox_plot_channel.setItemText(15, QCoreApplication.translate("MainWindowDesign", u"15", None))
        self.comboBox_plot_channel.setItemText(16, QCoreApplication.translate("MainWindowDesign", u"16", None))
        self.comboBox_plot_channel.setItemText(17, QCoreApplication.translate("MainWindowDesign", u"17", None))
        self.comboBox_plot_channel.setItemText(18, QCoreApplication.translate("MainWindowDesign", u"18", None))
        self.comboBox_plot_channel.setItemText(19, QCoreApplication.translate("MainWindowDesign", u"19", None))
        self.comboBox_plot_channel.setItemText(20, QCoreApplication.translate("MainWindowDesign", u"20", None))
        self.comboBox_plot_channel.setItemText(21, QCoreApplication.translate("MainWindowDesign", u"21", None))
        self.comboBox_plot_channel.setItemText(22, QCoreApplication.translate("MainWindowDesign", u"22", None))
        self.comboBox_plot_channel.setItemText(23, QCoreApplication.translate("MainWindowDesign", u"23", None))
        self.comboBox_plot_channel.setItemText(24, QCoreApplication.translate("MainWindowDesign", u"24", None))
        self.comboBox_plot_channel.setItemText(25, QCoreApplication.translate("MainWindowDesign", u"Sum", None))
        self.comboBox_plot_channel.setItemText(26, QCoreApplication.translate("MainWindowDesign", u"Analog A", None))
        self.comboBox_plot_channel.setItemText(27, QCoreApplication.translate("MainWindowDesign", u"Analog B", None))

#if QT_CONFIG(tooltip)
        self.pushButton_autoresize_img.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Fit the central image to the view without added margins.", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_autoresize_img.setText(QCoreApplication.translate("MainWindowDesign", u"Autoresize", None))
        self.label_60.setText(QCoreApplication.translate("MainWindowDesign", u"View Projection", None))
#if QT_CONFIG(tooltip)
        self.checkBox_invertPreviewCtrl.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Pan and zoom always affect the displayed image. When enabled, changes apply to the microscope without Ctrl; adding a marker requires Ctrl instead.</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_invertPreviewCtrl.setText(QCoreApplication.translate("MainWindowDesign", u"Invert Ctrl behavior", None))
        self.label_106.setText(QCoreApplication.translate("MainWindowDesign", u"Drag/Wheel: image only\n"
"Ctrl+Drag/Wheel/Double-Click: microscope", None))
        self.label_107.setText(QCoreApplication.translate("MainWindowDesign", u"Ctrl+Shift+Drag: Aux position; Double-Click: set a Marker", None))
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab_preview), QCoreApplication.translate("MainWindowDesign", u"Preview", None))
        self.pushButton_13.setText(QCoreApplication.translate("MainWindowDesign", u"Move to selected offset", None))
        self.pushButton_copyPositionsMarkersFCS.setText(QCoreApplication.translate("MainWindowDesign", u"Add Markers in Batch acq. (FCS)", None))
        self.pushButton_copyPositionsMarkers.setText(QCoreApplication.translate("MainWindowDesign", u"Add Markers in Batch acq.", None))
        self.pushButton_currentConfToBatch.setText(QCoreApplication.translate("MainWindowDesign", u"Add current configuration in Batch acq.", None))
        self.pushButton_currentConfToBatchFCS.setText(QCoreApplication.translate("MainWindowDesign", u"Add current configuration in Batch acq. (FCS)", None))
        self.label_103.setText(QCoreApplication.translate("MainWindowDesign", u"FCS Mode: X,Y,Z range forced to 0", None))
        self.label_68.setText("")
        self.label_69.setText(QCoreApplication.translate("MainWindowDesign", u"Number of FCS bins", None))
        self.pushButton_FCS_reset.setText(QCoreApplication.translate("MainWindowDesign", u"Reset FCS Buffer", None))
        self.pushButton_12.setText(QCoreApplication.translate("MainWindowDesign", u"Stop Batch Acquisition", None))
        self.label_batch.setText("")
        self.pushButton_startBatchFCS.setText(QCoreApplication.translate("MainWindowDesign", u"Start Batch Acquisition", None))
        self.checkBox_fcs_preview.setText(QCoreApplication.translate("MainWindowDesign", u"FCS Preview", None))
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab_fcs), QCoreApplication.translate("MainWindowDesign", u" FCS && Batch acq.", None))
        self.checkBox_updateStatus.setText(QCoreApplication.translate("MainWindowDesign", u"Update automatically", None))
        self.tabWidget_circular.setTabText(self.tabWidget_circular.indexOf(self.tab_10), QCoreApplication.translate("MainWindowDesign", u"Read Conf. FPGA", None))
        self.tabWidget_circular.setTabText(self.tabWidget_circular.indexOf(self.tab_11), QCoreApplication.translate("MainWindowDesign", u"Conf. FPGA dict.", None))
        self.tabWidget_circular.setTabText(self.tabWidget_circular.indexOf(self.tab_3), QCoreApplication.translate("MainWindowDesign", u"Conf. GUI dict.", None))
#if QT_CONFIG(tooltip)
        self.pushButton_updateCircularView.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Refresh the preview and circular points from the current scan configuration", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_updateCircularView.setText(QCoreApplication.translate("MainWindowDesign", u"Update Circular View", None))
        self.tabWidget_circular.setTabText(self.tabWidget_circular.indexOf(self.tab_4), QCoreApplication.translate("MainWindowDesign", u"Circular", None))
#if QT_CONFIG(tooltip)
        self.pushButton_resetMonitor.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Remove all registers and traces from the monitor", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_resetMonitor.setText(QCoreApplication.translate("MainWindowDesign", u"Reset monitored registers", None))
        self.tabWidget_circular.setTabText(self.tabWidget_circular.indexOf(self.tab_monitor), QCoreApplication.translate("MainWindowDesign", u"Monitor", None))
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab_statusmonitor), QCoreApplication.translate("MainWindowDesign", u"Status", None))
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab_terminal), QCoreApplication.translate("MainWindowDesign", u"Terminal", None))
#if QT_CONFIG(tooltip)
        self.pushButton_openLogFolder.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Open the folder containing this session's application and worker logs", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_openLogFolder.setText(QCoreApplication.translate("MainWindowDesign", u"Open log folder", None))
#if QT_CONFIG(tooltip)
        self.pushButton_systemProfile.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Select the active microscope profile and its resource folders", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_systemProfile.setText(QCoreApplication.translate("MainWindowDesign", u"System\u2026", None))
        self.label_75.setText(QCoreApplication.translate("MainWindowDesign", u"Load .cfg file", None))
        self.label_67.setText(QCoreApplication.translate("MainWindowDesign", u"Default .cfg File", None))
        self.label_loadedcfg.setText(QCoreApplication.translate("MainWindowDesign", u".", None))
        self.label_88.setText(QCoreApplication.translate("MainWindowDesign", u"Loaded .cfg", None))
        self.pushButton_loadCfg.setText(QCoreApplication.translate("MainWindowDesign", u"...", None))
        self.label_81.setText(QCoreApplication.translate("MainWindowDesign", u"Save .cfg file", None))
        self.pushButton_saveCfg.setText(QCoreApplication.translate("MainWindowDesign", u"...", None))
        self.lineEdit_configurationfile.setText(QCoreApplication.translate("MainWindowDesign", u"default.cfg", None))
        self.tabWidget_2.setTabText(self.tabWidget_2.indexOf(self.tab_7), QCoreApplication.translate("MainWindowDesign", u"Load / Save Cfg", None))
        self.groupBox_22.setTitle(QCoreApplication.translate("MainWindowDesign", u"Firmware", None))
        self.label_92.setText(QCoreApplication.translate("MainWindowDesign", u"FPGA 2nd Addr.", None))
        self.pushButton_FPGA2_file_selection.setText(QCoreApplication.translate("MainWindowDesign", u"...", None))
        self.lineEdit_fpga2bitfile.setText("")
        self.label_66.setText(QCoreApplication.translate("MainWindowDesign", u"FPGA Addr.", None))
        self.label_91.setText(QCoreApplication.translate("MainWindowDesign", u"FPGA 2nd Bitfile", None))
        self.lineEdit_ni_addr.setText(QCoreApplication.translate("MainWindowDesign", u"RIO0", None))
        self.label_122.setText(QCoreApplication.translate("MainWindowDesign", u"Bitfile Sign.", None))
        self.pushButton_FPGA_file_selection.setText(QCoreApplication.translate("MainWindowDesign", u"...", None))
        self.lineEdit_fpgabitfile.setText(QCoreApplication.translate("MainWindowDesign", u"bitfiles/MyBitfileUSB.lvbitx", None))
        self.label_65.setText(QCoreApplication.translate("MainWindowDesign", u"FPGA Bitfile", None))
        self.lineEdit_ni2addr.setText("")
        self.label_98.setText("")
        self.label_123.setText(QCoreApplication.translate("MainWindowDesign", u"Bitfile Sign.", None))
        self.label_bitfile_signature.setText("")
        self.label_bitfile_signature_2.setText("")
        self.groupBox_23.setTitle(QCoreApplication.translate("MainWindowDesign", u"FIFOs / Buffers", None))
        self.label_79.setText(QCoreApplication.translate("MainWindowDesign", u"Preview Buffer size total", None))
        self.label_63.setText(QCoreApplication.translate("MainWindowDesign", u"Preview buffer samples", None))
        self.label_preview_buffer_capacity_samples.setText(QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.label_last_preprocessed_size.setText(QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.label_64.setText(QCoreApplication.translate("MainWindowDesign", u"Configured FIFO depth", None))
        self.label_97.setText(QCoreApplication.translate("MainWindowDesign", u"DummyData", None))
        self.label_78.setText(QCoreApplication.translate("MainWindowDesign", u"Last FIFO packet size", None))
        self.label_62.setText(QCoreApplication.translate("MainWindowDesign", u"Requested FIFO depth", None))
        self.label_96.setText(QCoreApplication.translate("MainWindowDesign", u"Timeout FIFO (us)", None))
        self.label_89.setText(QCoreApplication.translate("MainWindowDesign", u"FIFO Last PreProcessed actual size", None))
        self.label_90.setText(QCoreApplication.translate("MainWindowDesign", u"FIFO Last PreProcessed size", None))
        self.label_fifo_last_pkt_size.setText(QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.label_95.setText(QCoreApplication.translate("MainWindowDesign", u"FIFO reader backend", None))
        self.checkBox_DummyData.setText("")
        self.comboBox_fifobackend.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"Rust nifpga_fast_fifo_recv", None))
        self.comboBox_fifobackend.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"Python nifpga library", None))

        self.label_configured_fifo_depth.setText(QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.tabWidget_fpga_backends.setTabText(self.tabWidget_fpga_backends.indexOf(self.tab_fpga_ni), QCoreApplication.translate("MainWindowDesign", u"NI", None))
        self.label_flare_0.setText(QCoreApplication.translate("MainWindowDesign", u"Host", None))
        self.lineEdit_flare_host.setText(QCoreApplication.translate("MainWindowDesign", u"mmskria3", None))
        self.label_flare_1.setText(QCoreApplication.translate("MainWindowDesign", u"HTTP port", None))
        self.label_flare_2.setText(QCoreApplication.translate("MainWindowDesign", u"Mode", None))
        self.comboBox_flare_mode.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"master", None))
        self.comboBox_flare_mode.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"slave", None))

        self.label_flare_3.setText(QCoreApplication.translate("MainWindowDesign", u"Listener bind address", None))
        self.lineEdit_flare_bind_host.setText(QCoreApplication.translate("MainWindowDesign", u"0.0.0.0", None))
        self.label_flare_4.setText(QCoreApplication.translate("MainWindowDesign", u"Advertised GUI address (empty = automatic)", None))
        self.label_flare_5.setText(QCoreApplication.translate("MainWindowDesign", u"GUI receiver port (0 = automatic)", None))
        self.label_flare_6.setText(QCoreApplication.translate("MainWindowDesign", u"Bins per DMA packet", None))
#if QT_CONFIG(tooltip)
        self.spinBox_flare_packet_bins.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Auto estimates packet size for each acquisition from timing, record size and buffering. Positive values override it manually. In DFD mode the value counts histogram records per packet.", None))
#endif // QT_CONFIG(tooltip)
        self.spinBox_flare_packet_bins.setSpecialValueText(QCoreApplication.translate("MainWindowDesign", u"Auto", None))
        self.label_flare_7.setText(QCoreApplication.translate("MainWindowDesign", u"Buffer seconds", None))
        self.label_flare_8.setText(QCoreApplication.translate("MainWindowDesign", u"Socket timeout seconds", None))
        self.label_flare_9.setText(QCoreApplication.translate("MainWindowDesign", u"HTTP timeout seconds", None))
        self.label_flare_reference_decimation.setText(QCoreApplication.translate("MainWindowDesign", u"Reference decimation (Flare)", None))
#if QT_CONFIG(tooltip)
        self.spinBox_flare_reference_decimation.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Retain 1 in N reference triggers. Applies at the next acquisition start; calibration stays full-rate. Default 101 preserves phase coverage. Counts and rates show retained events.", None))
#endif // QT_CONFIG(tooltip)
        self.label_flare_reference_decimation_status.setText(QCoreApplication.translate("MainWindowDesign", u"Flare DFD reference counting", None))
        self.label_flare_intensity_count_bits.setText(QCoreApplication.translate("MainWindowDesign", u"Intensity counter bits", None))
        self.comboBox_flare_intensity_count_bits.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"8", None))
        self.comboBox_flare_intensity_count_bits.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"16", None))
        self.comboBox_flare_intensity_count_bits.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"32", None))

#if QT_CONFIG(tooltip)
        self.comboBox_flare_intensity_count_bits.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Counts per detector per time bin. Requires advertised firmware support. Overflow stops the acquisition; reset and reconfigure to recover.", None))
#endif // QT_CONFIG(tooltip)
        self.label_flare_dfd_count_bits.setText(QCoreApplication.translate("MainWindowDesign", u"DFD counter bits", None))
        self.comboBox_flare_dfd_count_bits.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"8", None))
        self.comboBox_flare_dfd_count_bits.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"16", None))
        self.comboBox_flare_dfd_count_bits.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"32", None))

#if QT_CONFIG(tooltip)
        self.comboBox_flare_dfd_count_bits.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Counts per detector per phase bin, including extra and reference channels. Requires advertised firmware support. Overflow stops the acquisition.", None))
#endif // QT_CONFIG(tooltip)
        self.label_flare_count_width_status.setText(QCoreApplication.translate("MainWindowDesign", u"32-bit counters (default)", None))
        self.pushButton_flare_connect.setText(QCoreApplication.translate("MainWindowDesign", u"Connect", None))
        self.pushButton_flare_disconnect.setText(QCoreApplication.translate("MainWindowDesign", u"Disconnect", None))
        self.pushButton_flare_status.setText(QCoreApplication.translate("MainWindowDesign", u"Status", None))
        self.pushButton_flare_stop.setText(QCoreApplication.translate("MainWindowDesign", u"Stop (hold outputs)", None))
        self.pushButton_flare_reset.setText(QCoreApplication.translate("MainWindowDesign", u"Reset (zero outputs)", None))
        self.label_flare_firmware.setText(QCoreApplication.translate("MainWindowDesign", u"Firmware: connect to read version and build date", None))
        self.label_flare_status.setText(QCoreApplication.translate("MainWindowDesign", u"Disconnected. Master supports finite raster scans and DFD with laser sequencing. Slave timing, ADC and TTM are unavailable.", None))
        self.checkBox_flare_dummy.setText(QCoreApplication.translate("MainWindowDesign", u"Synthetic detector events (physical inputs and outputs remain active)", None))
        self.lineEdit_flare_register.setPlaceholderText(QCoreApplication.translate("MainWindowDesign", u"Register name or 0x address", None))
        self.lineEdit_flare_value.setPlaceholderText(QCoreApplication.translate("MainWindowDesign", u"JSON integer or complete array", None))
        self.pushButton_flare_read.setText(QCoreApplication.translate("MainWindowDesign", u"Read", None))
        self.pushButton_flare_write.setText(QCoreApplication.translate("MainWindowDesign", u"Write", None))
        self.pushButton_flare_read_all.setText(QCoreApplication.translate("MainWindowDesign", u"Read all", None))
        ___qtablewidgetitem = self.tableWidget_flare_registers.horizontalHeaderItem(0)
        ___qtablewidgetitem.setText(QCoreApplication.translate("MainWindowDesign", u"Name", None))
        ___qtablewidgetitem1 = self.tableWidget_flare_registers.horizontalHeaderItem(1)
        ___qtablewidgetitem1.setText(QCoreApplication.translate("MainWindowDesign", u"Address", None))
        ___qtablewidgetitem2 = self.tableWidget_flare_registers.horizontalHeaderItem(2)
        ___qtablewidgetitem2.setText(QCoreApplication.translate("MainWindowDesign", u"Type", None))
        ___qtablewidgetitem3 = self.tableWidget_flare_registers.horizontalHeaderItem(3)
        ___qtablewidgetitem3.setText(QCoreApplication.translate("MainWindowDesign", u"Access", None))
        ___qtablewidgetitem4 = self.tableWidget_flare_registers.horizontalHeaderItem(4)
        ___qtablewidgetitem4.setText(QCoreApplication.translate("MainWindowDesign", u"Policy", None))
        ___qtablewidgetitem5 = self.tableWidget_flare_registers.horizontalHeaderItem(5)
        ___qtablewidgetitem5.setText(QCoreApplication.translate("MainWindowDesign", u"Value", None))
        self.pushButton_flare_clear_log.setText(QCoreApplication.translate("MainWindowDesign", u"Clear log", None))
        self.pushButton_flare_copy_log.setText(QCoreApplication.translate("MainWindowDesign", u"Copy log", None))
        self.pushButton_flare_export_log.setText(QCoreApplication.translate("MainWindowDesign", u"Export log", None))
        self.tabWidget_fpga_backends.setTabText(self.tabWidget_fpga_backends.indexOf(self.tab_fpga_flare), QCoreApplication.translate("MainWindowDesign", u"Kria Flare", None))
        self.tabWidget_2.setTabText(self.tabWidget_2.indexOf(self.tab_2), QCoreApplication.translate("MainWindowDesign", u"FPGA", None))
        self.groupBox_tag_clock.setTitle(QCoreApplication.translate("MainWindowDesign", u"Tag outputs", None))
        self.groupBox_tag_timing.setTitle(QCoreApplication.translate("MainWindowDesign", u"Pulse timing and polarity", None))
        self.label_tag_x_header.setText(QCoreApplication.translate("MainWindowDesign", u"Pixel (X)", None))
        self.label_tag_y_header.setText(QCoreApplication.translate("MainWindowDesign", u"Line (Y)", None))
        self.label_tag_z_header.setText(QCoreApplication.translate("MainWindowDesign", u"Frame (Z)", None))
        self.label_tag_clock_mode.setText(QCoreApplication.translate("MainWindowDesign", u"Mode", None))
        self.label_tag_clock_duty_cycle.setText(QCoreApplication.translate("MainWindowDesign", u"Duty cycle [%]", None))
        self.label_tag_clock_fixed_cycles.setText(QCoreApplication.translate("MainWindowDesign", u"Fixed cycles", None))
        self.label_tag_clock_effective.setText(QCoreApplication.translate("MainWindowDesign", u"Effective width", None))
        self.label_tag_clock_polarity.setText(QCoreApplication.translate("MainWindowDesign", u"Polarity", None))
        self.comboBox_tag_clock_mode.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"Duty cycle", None))
        self.comboBox_tag_clock_mode.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"Fixed cycles", None))

#if QT_CONFIG(tooltip)
        self.doubleSpinBox_tag_clock_duty_cycle.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Tag pulse width as a percentage of time resolution times time bins per pixel. Rounded down to FPGA cycles.", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.spinBox_tag_clock_fixed_cycles.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Fixed tag_clock_duration_cycles value, independent of pixel dwell time. One cycle is 25 ns at 40 MHz.", None))
#endif // QT_CONFIG(tooltip)
        self.label_tag_clock_cycles.setText(QCoreApplication.translate("MainWindowDesign", u"200 cycles", None))
        self.comboBox_tag_y_clock_mode.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"Follow X", None))
        self.comboBox_tag_y_clock_mode.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"Duty cycle", None))
        self.comboBox_tag_y_clock_mode.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"Fixed cycles", None))

#if QT_CONFIG(tooltip)
        self.comboBox_tag_y_clock_mode.setToolTip(QCoreApplication.translate("MainWindowDesign", u"MCSV2_1: Follow X uses the pixel tag width internally; duty cycle uses one active line.", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.doubleSpinBox_tag_y_clock_duty_cycle.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Percentage of FPGA cycles per line: time-bin cycles times time bins per pixel times pixels per line, including enabled circular points/repetitions. Excludes startup/post-frame waits. Rounded down; zero follows X.", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.spinBox_tag_y_clock_fixed_cycles.setToolTip(QCoreApplication.translate("MainWindowDesign", u"MCSV2_1: fixed tag width in FPGA cycles, independent of scan timing. One cycle is 25 ns at 40 MHz. Zero uses the pixel (X) tag width internally.", None))
#endif // QT_CONFIG(tooltip)
        self.label_tag_y_clock_cycles.setText(QCoreApplication.translate("MainWindowDesign", u"200 cycles (X)", None))
        self.comboBox_tag_z_clock_mode.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"Follow X", None))
        self.comboBox_tag_z_clock_mode.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"Duty cycle", None))
        self.comboBox_tag_z_clock_mode.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"Fixed cycles", None))

#if QT_CONFIG(tooltip)
        self.comboBox_tag_z_clock_mode.setToolTip(QCoreApplication.translate("MainWindowDesign", u"MCSV2_1: Follow X uses the pixel tag width internally; duty cycle uses one active frame.", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.doubleSpinBox_tag_z_clock_duty_cycle.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Percentage of FPGA cycles per frame: time-bin cycles times time bins per pixel times pixels per line times lines per frame, including enabled circular points/repetitions. Excludes startup/post-frame waits. Rounded down; zero follows X.", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.spinBox_tag_z_clock_fixed_cycles.setToolTip(QCoreApplication.translate("MainWindowDesign", u"MCSV2_1: fixed tag width in FPGA cycles, independent of scan timing. One cycle is 25 ns at 40 MHz. Zero uses the pixel (X) tag width internally.", None))
#endif // QT_CONFIG(tooltip)
        self.label_tag_z_clock_cycles.setText(QCoreApplication.translate("MainWindowDesign", u"200 cycles (X)", None))
#if QT_CONFIG(tooltip)
        self.checkBox_tag_x_clock_invert.setToolTip(QCoreApplication.translate("MainWindowDesign", u"MCSV2_1: invert the pixel (X) tag polarity.", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_tag_x_clock_invert.setText(QCoreApplication.translate("MainWindowDesign", u"Invert", None))
#if QT_CONFIG(tooltip)
        self.checkBox_tag_y_clock_invert.setToolTip(QCoreApplication.translate("MainWindowDesign", u"MCSV2_1: invert the line (Y) tag polarity.", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_tag_y_clock_invert.setText(QCoreApplication.translate("MainWindowDesign", u"Invert", None))
#if QT_CONFIG(tooltip)
        self.checkBox_tag_z_clock_invert.setToolTip(QCoreApplication.translate("MainWindowDesign", u"MCSV2_1: frame (Z) polarity inversion register.", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_tag_z_clock_invert.setText(QCoreApplication.translate("MainWindowDesign", u"Invert", None))
        self.groupBox_tag_exclusions.setTitle(QCoreApplication.translate("MainWindowDesign", u"Tag exclusions", None))
        self.checkBox_tag_exclude_first_x.setText(QCoreApplication.translate("MainWindowDesign", u"Skip first X tag per line", None))
#if QT_CONFIG(tooltip)
        self.checkBox_tag_exclude_first_x.setToolTip(QCoreApplication.translate("MainWindowDesign", u"MCSV2_1: suppress the first X tag of each line, before polarity inversion.", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_tag_exclude_last_x.setText(QCoreApplication.translate("MainWindowDesign", u"Skip last X tag per line", None))
#if QT_CONFIG(tooltip)
        self.checkBox_tag_exclude_last_x.setToolTip(QCoreApplication.translate("MainWindowDesign", u"MCSV2_1: suppress the last X tag of each line, before polarity inversion.", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_tag_exclude_first_y.setText(QCoreApplication.translate("MainWindowDesign", u"Skip first Y tag per frame", None))
#if QT_CONFIG(tooltip)
        self.checkBox_tag_exclude_first_y.setToolTip(QCoreApplication.translate("MainWindowDesign", u"MCSV2_1: suppress the first Y tag of each frame, before polarity inversion.", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_tag_exclude_last_y.setText(QCoreApplication.translate("MainWindowDesign", u"Skip last Y tag per frame", None))
#if QT_CONFIG(tooltip)
        self.checkBox_tag_exclude_last_y.setToolTip(QCoreApplication.translate("MainWindowDesign", u"MCSV2_1: suppress the last Y tag of each frame, before polarity inversion.", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_tag_exclude_first_y_for_x.setText(QCoreApplication.translate("MainWindowDesign", u"Skip X tags on first line", None))
#if QT_CONFIG(tooltip)
        self.checkBox_tag_exclude_first_y_for_x.setToolTip(QCoreApplication.translate("MainWindowDesign", u"MCSV2_1: suppress all X tags on the first line of each frame, before polarity inversion.", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_tag_exclude_last_y_for_x.setText(QCoreApplication.translate("MainWindowDesign", u"Skip X tags on last line", None))
#if QT_CONFIG(tooltip)
        self.checkBox_tag_exclude_last_y_for_x.setToolTip(QCoreApplication.translate("MainWindowDesign", u"MCSV2_1: suppress all X tags on the last line of each frame, before polarity inversion.", None))
#endif // QT_CONFIG(tooltip)
        self.groupBox_20.setTitle(QCoreApplication.translate("MainWindowDesign", u"Primary Position System (X Y Z)", None))
        self.label_16.setText(QCoreApplication.translate("MainWindowDesign", u"CalibrationFactors ", None))
        self.label_19.setText(QCoreApplication.translate("MainWindowDesign", u"[\u00b5m/V]", None))
        self.label_18.setText(QCoreApplication.translate("MainWindowDesign", u"[\u00b5m/V]", None))
        self.label_6.setText(QCoreApplication.translate("MainWindowDesign", u"Z", None))
        self.label_2.setText(QCoreApplication.translate("MainWindowDesign", u"X", None))
        self.label_20.setText(QCoreApplication.translate("MainWindowDesign", u"[\u00b5m/V]", None))
        self.label_5.setText(QCoreApplication.translate("MainWindowDesign", u"Y", None))
        self.label_38.setText(QCoreApplication.translate("MainWindowDesign", u"X", None))
        self.label_39.setText(QCoreApplication.translate("MainWindowDesign", u"Y", None))
        self.label_41.setText(QCoreApplication.translate("MainWindowDesign", u"Min.", None))
        self.label_42.setText(QCoreApplication.translate("MainWindowDesign", u"Max.", None))
        self.label_40.setText(QCoreApplication.translate("MainWindowDesign", u"Z", None))
        self.label_36.setText(QCoreApplication.translate("MainWindowDesign", u"Central Position in [V]", None))
        self.label_10.setText(QCoreApplication.translate("MainWindowDesign", u"[V]", None))
        self.label_off_x_V.setText(QCoreApplication.translate("MainWindowDesign", u"0.000000", None))
        self.label_off_y_V.setText(QCoreApplication.translate("MainWindowDesign", u"0.000000", None))
        self.label_off_z_V.setText(QCoreApplication.translate("MainWindowDesign", u"0.000000", None))
        self.label_8.setText(QCoreApplication.translate("MainWindowDesign", u"Y", None))
        self.label_11.setText(QCoreApplication.translate("MainWindowDesign", u"[V]", None))
        self.label_9.setText(QCoreApplication.translate("MainWindowDesign", u"Z", None))
        self.label_12.setText(QCoreApplication.translate("MainWindowDesign", u"[V]", None))
        self.label_7.setText(QCoreApplication.translate("MainWindowDesign", u"X", None))
        self.label_45.setText(QCoreApplication.translate("MainWindowDesign", u"X", None))
        self.label_33.setText(QCoreApplication.translate("MainWindowDesign", u"Z", None))
        self.label_30.setText(QCoreApplication.translate("MainWindowDesign", u"[V]", None))
        self.label_34.setText(QCoreApplication.translate("MainWindowDesign", u"[V]", None))
        self.label_31.setText(QCoreApplication.translate("MainWindowDesign", u"Y", None))
        self.label_32.setText(QCoreApplication.translate("MainWindowDesign", u"[V]", None))
        self.label_17.setText(QCoreApplication.translate("MainWindowDesign", u"Offset [V]", None))
        self.label_37.setText(QCoreApplication.translate("MainWindowDesign", u"Set Voltages Range [V]", None))
        self.groupBox_21.setTitle(QCoreApplication.translate("MainWindowDesign", u"Secondary Positional System", None))
        self.label_127.setText(QCoreApplication.translate("MainWindowDesign", u"X", None))
        self.label_128.setText(QCoreApplication.translate("MainWindowDesign", u"Z", None))
        self.label_129.setText(QCoreApplication.translate("MainWindowDesign", u"[V]", None))
        self.label_130.setText(QCoreApplication.translate("MainWindowDesign", u"[V]", None))
        self.label_131.setText(QCoreApplication.translate("MainWindowDesign", u"Y", None))
        self.label_132.setText(QCoreApplication.translate("MainWindowDesign", u"[V]", None))
        self.label_147.setText(QCoreApplication.translate("MainWindowDesign", u"[\u00b5m/V]", None))
        self.label_148.setText(QCoreApplication.translate("MainWindowDesign", u"[\u00b5m/V]", None))
        self.label_149.setText(QCoreApplication.translate("MainWindowDesign", u"Z", None))
        self.label_150.setText(QCoreApplication.translate("MainWindowDesign", u"X", None))
        self.label_151.setText(QCoreApplication.translate("MainWindowDesign", u"[\u00b5m/V]", None))
        self.label_152.setText(QCoreApplication.translate("MainWindowDesign", u"Y", None))
        self.label_133.setText(QCoreApplication.translate("MainWindowDesign", u"[V]", None))
        self.label_off_x_V_2.setText(QCoreApplication.translate("MainWindowDesign", u"0.000000", None))
        self.label_off_y_V_2.setText(QCoreApplication.translate("MainWindowDesign", u"0.000000", None))
        self.label_off_z_V_2.setText(QCoreApplication.translate("MainWindowDesign", u"0.000000", None))
        self.label_134.setText(QCoreApplication.translate("MainWindowDesign", u"Y", None))
        self.label_135.setText(QCoreApplication.translate("MainWindowDesign", u"[V]", None))
        self.label_136.setText(QCoreApplication.translate("MainWindowDesign", u"Z", None))
        self.label_137.setText(QCoreApplication.translate("MainWindowDesign", u"[V]", None))
        self.label_138.setText(QCoreApplication.translate("MainWindowDesign", u"X", None))
        self.label_139.setText(QCoreApplication.translate("MainWindowDesign", u"X", None))
        self.label_140.setText(QCoreApplication.translate("MainWindowDesign", u"Y", None))
        self.label_141.setText(QCoreApplication.translate("MainWindowDesign", u"Min.", None))
        self.label_142.setText(QCoreApplication.translate("MainWindowDesign", u"Max.", None))
        self.label_143.setText(QCoreApplication.translate("MainWindowDesign", u"Z", None))
        self.label_126.setText(QCoreApplication.translate("MainWindowDesign", u"CalibrationFactors ", None))
        self.label_146.setText(QCoreApplication.translate("MainWindowDesign", u"Central Position in [V]", None))
        self.label_144.setText(QCoreApplication.translate("MainWindowDesign", u"Offset [V]", None))
        self.label_145.setText(QCoreApplication.translate("MainWindowDesign", u"Set Voltages Range [V]", None))
        self.groupBox_24.setTitle(QCoreApplication.translate("MainWindowDesign", u"Default FOV", None))
        self.label_58.setText(QCoreApplication.translate("MainWindowDesign", u"Pos.", None))
        self.label_50.setText(QCoreApplication.translate("MainWindowDesign", u"[\u00b5m]", None))
        self.label_59.setText(QCoreApplication.translate("MainWindowDesign", u"Range", None))
        self.label_56.setText(QCoreApplication.translate("MainWindowDesign", u"[\u00b5m]", None))
        self.label_55.setText(QCoreApplication.translate("MainWindowDesign", u"Z", None))
        self.label_57.setText(QCoreApplication.translate("MainWindowDesign", u"X", None))
        self.label_46.setText(QCoreApplication.translate("MainWindowDesign", u"X", None))
        self.label_48.setText(QCoreApplication.translate("MainWindowDesign", u"Z", None))
        self.label_49.setText(QCoreApplication.translate("MainWindowDesign", u"[\u00b5m]", None))
        self.label_53.setText(QCoreApplication.translate("MainWindowDesign", u"Y", None))
        self.label_54.setText(QCoreApplication.translate("MainWindowDesign", u"[\u00b5m]", None))
        self.label_51.setText(QCoreApplication.translate("MainWindowDesign", u"[\u00b5m]", None))
        self.label_47.setText(QCoreApplication.translate("MainWindowDesign", u"Y", None))
        self.label_52.setText(QCoreApplication.translate("MainWindowDesign", u"[\u00b5m]", None))
        self.tabWidget_2.setTabText(self.tabWidget_2.indexOf(self.tab_8), QCoreApplication.translate("MainWindowDesign", u"Scanning Calibration && Limits", None))
        self.label_119.setText(QCoreApplication.translate("MainWindowDesign", u"(Legacy feature to program the old SPAD array prototype)", None))
        self.lineEdit_spad_data.setText(QCoreApplication.translate("MainWindowDesign", u"33554431", None))
        self.label_93.setText(QCoreApplication.translate("MainWindowDesign", u"Data length", None))
        self.label_94.setText(QCoreApplication.translate("MainWindowDesign", u"Data cmd", None))
        self.checkBox_spad_invert.setText(QCoreApplication.translate("MainWindowDesign", u"Invert", None))
        self.lineEdit_spad_length.setText(QCoreApplication.translate("MainWindowDesign", u"25", None))
        self.label_124.setText(QCoreApplication.translate("MainWindowDesign", u"SPAD 7x7 hold-off configuration:", None))
        self.checkBox_SPAD_VR1.setText(QCoreApplication.translate("MainWindowDesign", u"VR1", None))
        self.checkBox_SPAD_VR0.setText(QCoreApplication.translate("MainWindowDesign", u"VR0", None))
        self.tabWidget_2.setTabText(self.tabWidget_2.indexOf(self.tab), QCoreApplication.translate("MainWindowDesign", u"SPAD", None))
        self.lineEdit_httpAddr.setText(QCoreApplication.translate("MainWindowDesign", u"127.0.0.1", None))
        self.label_100.setText(QCoreApplication.translate("MainWindowDesign", u"Activate", None))
        self.lineEdit_httpPort.setText(QCoreApplication.translate("MainWindowDesign", u"8000", None))
        self.label_44.setText(QCoreApplication.translate("MainWindowDesign", u"Address", None))
        self.label_httpLink.setText(QCoreApplication.translate("MainWindowDesign", u".", None))
        self.label_102.setText(QCoreApplication.translate("MainWindowDesign", u"Link", None))
        self.checkBox_httpServer.setText(QCoreApplication.translate("MainWindowDesign", u"http API Server", None))
        self.label_99.setText(QCoreApplication.translate("MainWindowDesign", u"Port", None))
        self.tabWidget_2.setTabText(self.tabWidget_2.indexOf(self.tab_12), QCoreApplication.translate("MainWindowDesign", u"REST API (http server)", None))
        self.label_86.setText(QCoreApplication.translate("MainWindowDesign", u"External Call", None))
        self.lineEdit_externalProgram.setText(QCoreApplication.translate("MainWindowDesign", u"napari %lastfilename", None))
        self.tabWidget_3.setTabText(self.tabWidget_3.indexOf(self.tab_5), QCoreApplication.translate("MainWindowDesign", u"External Viewer", None))
        self.toolButton_ttm_executable_path.setText(QCoreApplication.translate("MainWindowDesign", u"...", None))
        self.lineEdit_ttmPort.setText(QCoreApplication.translate("MainWindowDesign", u"56000", None))
        self.lineEdit_ttm_filename.setText("")
        self.label_ttm_IP_6.setText(QCoreApplication.translate("MainWindowDesign", u"Data Receiver Location:", None))
        self.label_116.setText(QCoreApplication.translate("MainWindowDesign", u"Port:", None))
        self.label_117.setText("")
        self.lineEdit_ttm_executable_path.setText(QCoreApplication.translate("MainWindowDesign", u"C:/Users/Developer/BrightEyes-TTM/DataReceiverGUI/Debug/BrightEyesTTMrecv.exe", None))
        self.label_ttm_IP.setText(QCoreApplication.translate("MainWindowDesign", u"127.0.0.1", None))
        self.toolButton_ttm_filename.setText(QCoreApplication.translate("MainWindowDesign", u"...", None))
        self.label_ttm_IP_4.setText(QCoreApplication.translate("MainWindowDesign", u"Server IP (this machine):", None))
        self.radioButton_ttm_local.setText(QCoreApplication.translate("MainWindowDesign", u"Local", None))
        self.label_ttm_IP_3.setText(QCoreApplication.translate("MainWindowDesign", u"TTM reader:", None))
        self.label_ttm_IP_5.setText(QCoreApplication.translate("MainWindowDesign", u"TTM-File Folder", None))
        self.radioButton_ttm_remote.setText(QCoreApplication.translate("MainWindowDesign", u"Remote", None))
        self.tabWidget_4.setTabText(self.tabWidget_4.indexOf(self.tab_9), QCoreApplication.translate("MainWindowDesign", u"TTM (Kintex7)", None))
        self.label_113.setText(QCoreApplication.translate("MainWindowDesign", u"Address uTTM Client [addr:port]", None))
        self.label_uttm_port.setText(QCoreApplication.translate("MainWindowDesign", u"1234", None))
        self.label_118.setText(QCoreApplication.translate("MainWindowDesign", u"Address uTTM Client actual IP", None))
        self.label_115.setText(QCoreApplication.translate("MainWindowDesign", u"Port", None))
        self.lineEdit_uttm_addr.setText(QCoreApplication.translate("MainWindowDesign", u"mmskria2:1234", None))
        self.label_uttm_ip.setText(QCoreApplication.translate("MainWindowDesign", u"127.0.0.1", None))
        self.checkBox_uttm_auto.setText(QCoreApplication.translate("MainWindowDesign", u"Start/Stop automatic", None))
        self.label_121.setText(QCoreApplication.translate("MainWindowDesign", u"Status:", None))
        self.label_114.setText(QCoreApplication.translate("MainWindowDesign", u"Log:", None))
        self.label_uttm_laser_freq.setText(QCoreApplication.translate("MainWindowDesign", u"Laser freq. found:", None))
        self.pushButton_uttm_start.setText(QCoreApplication.translate("MainWindowDesign", u"Start uTTM", None))
        self.pushButton_uttm_stop.setText(QCoreApplication.translate("MainWindowDesign", u"Stop uTTM", None))
        self.pushButton_uttm_status.setText(QCoreApplication.translate("MainWindowDesign", u"Status", None))
        self.pushButton_uttm_loop.setText(QCoreApplication.translate("MainWindowDesign", u"Test_uttm_loop", None))
        self.pushButton_uttm_check_laser.setText(QCoreApplication.translate("MainWindowDesign", u"Check Laser", None))
        self.checkBox_uttm_watchdog.setText(QCoreApplication.translate("MainWindowDesign", u"Activate watchdog", None))
        self.tabWidget_4.setTabText(self.tabWidget_4.indexOf(self.tab_uTTM), QCoreApplication.translate("MainWindowDesign", u"u(TTM)", None))
        self.tabWidget_3.setTabText(self.tabWidget_3.indexOf(self.tab_15), QCoreApplication.translate("MainWindowDesign", u"BrightEyes-TTM", None))
        self.pushButton_pispad23_status.setText(QCoreApplication.translate("MainWindowDesign", u"Status (D\\n)", None))
#if QT_CONFIG(tooltip)
        self.pushButton_pispad23_status.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Send D followed by newline to read PI SPAD status. Available when the PI acquisition and calibration are idle.", None))
#endif // QT_CONFIG(tooltip)
        self.label_pispad23ttm_folder.setText(QCoreApplication.translate("MainWindowDesign", u"TDC data folder", None))
        self.lineEdit_pispad23ttm_folder.setPlaceholderText(QCoreApplication.translate("MainWindowDesign", u"Empty: use the MCS destination folder", None))
        self.toolButton_pispad23ttm_folder.setText(QCoreApplication.translate("MainWindowDesign", u"...", None))
        self.label_pispad23ttm_format.setText(QCoreApplication.translate("MainWindowDesign", u"TDC event format", None))
        self.comboBox_pispad23ttm_format.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"HDF5", None))
        self.comboBox_pispad23ttm_format.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"RAW", None))

        self.label_pispad23ttm_address.setText(QCoreApplication.translate("MainWindowDesign", u"Detector endpoint (host:port)", None))
        self.label_pispad23ttm_margin.setText(QCoreApplication.translate("MainWindowDesign", u"Recording margin", None))
#if QT_CONFIG(tooltip)
        self.doubleSpinBox_pispad23ttm_margin.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Extra recording time beyond the scan duration. Include external trigger delays here.", None))
#endif // QT_CONFIG(tooltip)
        self.doubleSpinBox_pispad23ttm_margin.setSuffix(QCoreApplication.translate("MainWindowDesign", u" s", None))
        self.label_pispad23ttm_settle.setText(QCoreApplication.translate("MainWindowDesign", u"Delay after armed / ready", None))
#if QT_CONFIG(tooltip)
        self.doubleSpinBox_pispad23ttm_settle.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Wait after the Rust receiver is armed before starting the FPGA. Applies to timestamp and intensity acquisition.", None))
#endif // QT_CONFIG(tooltip)
        self.doubleSpinBox_pispad23ttm_settle.setSuffix(QCoreApplication.translate("MainWindowDesign", u" s", None))
        self.label_pispad23ttm_timeout.setText(QCoreApplication.translate("MainWindowDesign", u"Calibration / startup timeout", None))
        self.doubleSpinBox_pispad23ttm_timeout.setSuffix(QCoreApplication.translate("MainWindowDesign", u" s", None))
        self.label_pispad23ttm_preview_margin.setText(QCoreApplication.translate("MainWindowDesign", u"Preview margin", None))
#if QT_CONFIG(tooltip)
        self.doubleSpinBox_pispad23ttm_preview_margin.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Extra time for each timestamp preview measurement, in addition to one frame, scan waits, and the ready delay. Increase this for communication or trigger delays.", None))
#endif // QT_CONFIG(tooltip)
        self.doubleSpinBox_pispad23ttm_preview_margin.setSuffix(QCoreApplication.translate("MainWindowDesign", u" s", None))
        self.label_pispad23ttm_uimg_buffer.setText(QCoreApplication.translate("MainWindowDesign", u"Uimg buffer (dwells)", None))
        self.label_pispad23ttm_uimg_batch.setText(QCoreApplication.translate("MainWindowDesign", u"Uimg batch size (dwells)", None))
#if QT_CONFIG(tooltip)
        self.pushButton_pispad23ttm_force_calibration.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Send T,c,1 to the configured PI SPAD23R TTM endpoint. Do not use while a recorder or PI SPAD23R image acquisition is active.", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_pispad23ttm_force_calibration.setText(QCoreApplication.translate("MainWindowDesign", u"Force Calibration", None))
        self.label_pispad23ttm_status.setText(QCoreApplication.translate("MainWindowDesign", u"Idle", None))
        self.label_pispad23_mode.setText(QCoreApplication.translate("MainWindowDesign", u"Timestamp", None))
        self.label_pispad23_channels.setText(QCoreApplication.translate("MainWindowDesign", u"Intensity detector channels", None))
#if QT_CONFIG(tooltip)
        self.spinBox_pispad23_channels.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Number of image planes: 25 for SPAD23R, 23 for SPAD23G. Remaining output channels are zero-filled.", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_pispad23_external_frame.setText(QCoreApplication.translate("MainWindowDesign", u"Intensity: use external frame clock", None))
        self.label_pispad23_intensity_dwell.setText(QCoreApplication.translate("MainWindowDesign", u"Intensity dwell (0 = external clock)", None))
        self.doubleSpinBox_pispad23_intensity_dwell.setSuffix(QCoreApplication.translate("MainWindowDesign", u" us", None))
        self.label_pispad23_verbosity.setText(QCoreApplication.translate("MainWindowDesign", u"pSPAD TCP verbosity", None))
        self.comboBox_pispad23_verbosity.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"Minimal", None))
        self.comboBox_pispad23_verbosity.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"Normal", None))
        self.comboBox_pispad23_verbosity.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"Full", None))

#if QT_CONFIG(tooltip)
        self.comboBox_pispad23_verbosity.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Independent of MCS logging. Minimal: lifecycle/errors. Normal: all commands, replies and receive sizes without data payloads. Full: also save every received byte; large logs and slower acquisition.", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_pispad23_convert_tdc.setText(QCoreApplication.translate("MainWindowDesign", u"Convert TDC RAW files\u2026", None))
#if QT_CONFIG(tooltip)
        self.pushButton_pispad23_convert_tdc.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Convert one or multiple pSPAD TDC RAW files to TDC HDF5 and/or standard MCS intensity HDF5, preserving acquisition metadata.", None))
#endif // QT_CONFIG(tooltip)
        self.tabWidget_3.setTabText(self.tabWidget_3.indexOf(self.tab_pi_timetagging), QCoreApplication.translate("MainWindowDesign", u"PI SPAD23R", None))
        self.tabWidget_2.setTabText(self.tabWidget_2.indexOf(self.tab_14), QCoreApplication.translate("MainWindowDesign", u"External Integration", None))
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab_config), QCoreApplication.translate("MainWindowDesign", u"Config", None))
        self.dockWidget_preview.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Commands", None))
        self.groupBox_9.setTitle("")
        self.groupBox_13.setTitle(QCoreApplication.translate("MainWindowDesign", u"Channels", None))
        self.comboBox_spad_channels.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"25", None))
        self.comboBox_spad_channels.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"49", None))

        self.checkBox_fifo_analog.setText(QCoreApplication.translate("MainWindowDesign", u"Analog", None))
        self.comboBox_detector_model.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"FPGA - SPAD", None))
        self.comboBox_detector_model.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"TCP/IP - PI SPAD23R (Intensity)", None))
        self.comboBox_detector_model.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"TCP/IP - PI SPAD23R (TS mode - uimg)", None))
        self.comboBox_detector_model.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"Disable", None))
        self.comboBox_detector_model.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"TCP/IP - FPGA Flare", None))

        self.label_detector_model.setText(QCoreApplication.translate("MainWindowDesign", u"Detector", None))
        self.checkBox_fifo_digital.setText(QCoreApplication.translate("MainWindowDesign", u"Digital", None))
        self.groupBox_12.setTitle(QCoreApplication.translate("MainWindowDesign", u"TCSPC", None))
#if QT_CONFIG(tooltip)
        self.checkBox_DFD.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Activate the Digital Frequency Domain data acquisition</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_DFD.setText(QCoreApplication.translate("MainWindowDesign", u"DFD", None))
        self.groupBox_11.setTitle("")
#if QT_CONFIG(tooltip)
        self.pushButton_previewStart.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Start the scanning without storing data</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_previewStart.setText(QCoreApplication.translate("MainWindowDesign", u"Preview", None))
#if QT_CONFIG(tooltip)
        self.pushButton_stop.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Stop the scan</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_stop.setText(QCoreApplication.translate("MainWindowDesign", u"Stop", None))
#if QT_CONFIG(tooltip)
        self.pushButton_acquisitionStart.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Start the scanning saving data</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_acquisitionStart.setText(QCoreApplication.translate("MainWindowDesign", u"Acquire", None))
        self.groupBox_19.setTitle(QCoreApplication.translate("MainWindowDesign", u"Preview", None))
#if QT_CONFIG(tooltip)
        self.checkBox_showPreview.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>The live-preview can be disabled.</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_showPreview.setText(QCoreApplication.translate("MainWindowDesign", u"Show Image", None))
        self.groupBox_16.setTitle(QCoreApplication.translate("MainWindowDesign", u"FPGA", None))
#if QT_CONFIG(tooltip)
        self.label_FPGA_status.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Waiting for a Preview / Acquisition or the Keep FPGA On button.", None))
#endif // QT_CONFIG(tooltip)
        self.label_FPGA_status.setText("")
#if QT_CONFIG(tooltip)
        self.pushButton_fpga_connection_cmd.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Keep the FPGA connected between acquisitions", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_fpga_connection_cmd.setText(QCoreApplication.translate("MainWindowDesign", u"Keep FPGA On", None))
        self.groupBox_18.setTitle("")
#if QT_CONFIG(tooltip)
        self.pushButton_14.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Add the current configuration to the Batch acquisition table</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_14.setText(QCoreApplication.translate("MainWindowDesign", u"Add to Batch", None))
#if QT_CONFIG(tooltip)
        self.pushButton_externalProgram.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Open the last saved file with Napari or another viewer as selected in the configuration</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_externalProgram.setText(QCoreApplication.translate("MainWindowDesign", u"Ext. Viewer/Analysis", None))
        self.groupBox_10.setTitle(QCoreApplication.translate("MainWindowDesign", u"Time Tagging", None))
#if QT_CONFIG(tooltip)
        self.checkBox_ttmActivate.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Activate the TTM data receiver (external software) when start the acquisition</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_ttmActivate.setText(QCoreApplication.translate("MainWindowDesign", u"TTM", None))
        self.checkBox_pispad23ttmActivate.setText(QCoreApplication.translate("MainWindowDesign", u"PI SPAD23R TDC recording", None))
#if QT_CONFIG(tooltip)
        self.checkBox_uttmActivate.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Activate the TTM data receiver (external software) when start the acquisition</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_uttmActivate.setText(QCoreApplication.translate("MainWindowDesign", u"uTTM", None))
        self.dockWidget_temporal.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Temporal settings", None))
        self.label_frame_time.setText(QCoreApplication.translate("MainWindowDesign", u"Delay Laser [s]", None))
        self.label_timeresolution.setText(QCoreApplication.translate("MainWindowDesign", u"Time Resolution [us]", None))
#if QT_CONFIG(tooltip)
        self.checkBox_waitOnlyFirstTime.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>The delay laser is applied only the first acquisition and not each repetition.</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_waitOnlyFirstTime.setText(QCoreApplication.translate("MainWindowDesign", u"Only First Time", None))
        self.label_dwell_time_2.setText(QCoreApplication.translate("MainWindowDesign", u"Pixel dwell time [\u00b5s]", None))
#if QT_CONFIG(tooltip)
        self.spinBox_time_bin_per_px.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>The number of bin in which the pixel is subdivided.</p><p>Pixel_dwell_time = time_resolution * time_bins_per_pixel</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.checkBox_laserOffAfterMeas.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>If activated between two repetition the laser is switched off.</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_laserOffAfterMeas.setText("")
        self.label_frame_time_2.setText(QCoreApplication.translate("MainWindowDesign", u"Delay between rep. [s]", None))
#if QT_CONFIG(tooltip)
        self.spinBox_waitForLaser.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>The laser is turned on and before the scanning a &quot;delay laser&quot; is waited. </p></body></html>", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.spinBox_timeresolution.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>The time resolution is the time duration of a single &quot;time bin&quot;.</p><p>Pixel_dwell_time = time_resolution * time_bins_per_pixel</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.label_dwell_time_val.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Pixel_dwell_time = time_resolution * time_bins_per_pixel</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.label_dwell_time_val.setText("")
#if QT_CONFIG(tooltip)
        self.spinBox_waitAfterFrame.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Delay betweent two repetition in second.</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.label_time_bin_per_px.setText(QCoreApplication.translate("MainWindowDesign", u"Time bins per pixel", None))
        self.label_29.setText(QCoreApplication.translate("MainWindowDesign", u"Turn OFF Laser bw. rep.", None))
        self.dockWidget_2.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Spatial settings", None))
#if QT_CONFIG(tooltip)
        self.pushButton_18.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Use this button each time you modified the number of pixel (X,Y,Z)</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_18.setText(QCoreApplication.translate("MainWindowDesign", u"Update View", None))
        self.label_nx.setText(QCoreApplication.translate("MainWindowDesign", u"N. of pixel X", None))
        self.label_pixelsize_x.setText(QCoreApplication.translate("MainWindowDesign", u"0.0 \u00b5m", None))
#if QT_CONFIG(tooltip)
        self.spinBox_nrepetition.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Number of repetition</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.label_105.setText(QCoreApplication.translate("MainWindowDesign", u"X pixel size", None))
        self.label_pixelsize_y.setText(QCoreApplication.translate("MainWindowDesign", u"0.0 \u00b5m", None))
        self.label_nframe.setText(QCoreApplication.translate("MainWindowDesign", u"N. of pixel Z", None))
#if QT_CONFIG(tooltip)
        self.spinBox_nx.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Number of pixel along X</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.label_ny.setText(QCoreApplication.translate("MainWindowDesign", u"N. of pixel Y", None))
#if QT_CONFIG(tooltip)
        self.spinBox_ny.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Number of pixel along Y</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.label_nrepetition.setText(QCoreApplication.translate("MainWindowDesign", u"N. of repetition", None))
        self.label_104.setText(QCoreApplication.translate("MainWindowDesign", u"Y pixel size", None))
        self.label_101.setText(QCoreApplication.translate("MainWindowDesign", u"Z pixel size", None))
#if QT_CONFIG(tooltip)
        self.spinBox_nframe.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Number of pixel along Z</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.label_pixelsize_z.setText(QCoreApplication.translate("MainWindowDesign", u"0.0 \u00b5m", None))
        self.dockWidget_fingerprint.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Micro image", None))
        self.label_microimage.setText(QCoreApplication.translate("MainWindowDesign", u"Type:", None))
        self.comboBox_fingerprint.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"Cumulative", None))
        self.comboBox_fingerprint.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"Last 10000 bins", None))
        self.comboBox_fingerprint.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"Last Full Frame", None))

        self.pushButton_4.setText(QCoreApplication.translate("MainWindowDesign", u"Sum", None))
        self.checkBox_autoscale_fingerprint.setText(QCoreApplication.translate("MainWindowDesign", u"Img. Autoscale", None))
        self.dockWidget_trace.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Trace", None))
        self.dockWidget_statistics.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Statistics", None))
        self.progressBar_repetition.setFormat(QCoreApplication.translate("MainWindowDesign", u"%v%", None))
        self.label_70.setText(QCoreApplication.translate("MainWindowDesign", u"Frame status", None))
        self.label_current_repetition_val.setText(QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.label_expected_dur.setText(QCoreApplication.translate("MainWindowDesign", u"Frame time [s]", None))
        self.label_71.setText(QCoreApplication.translate("MainWindowDesign", u"Repetition status", None))
        self.progressBar_saving.setFormat(QCoreApplication.translate("MainWindowDesign", u"%v", None))
        self.progressBar_fifo_digital.setFormat(QCoreApplication.translate("MainWindowDesign", u"%v", None))
        self.label_current_frame_val.setText(QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.progressBar_frame.setFormat(QCoreApplication.translate("MainWindowDesign", u"%v%", None))
        self.label_72.setText(QCoreApplication.translate("MainWindowDesign", u"Digital FIFO Queues", None))
        self.progressBar_fifo_analog.setFormat(QCoreApplication.translate("MainWindowDesign", u"%v", None))
        self.label_85.setText(QCoreApplication.translate("MainWindowDesign", u"Analog FIFO Queues", None))
        self.label_87.setText(QCoreApplication.translate("MainWindowDesign", u"Saving Queues", None))
        self.label_tot_num_dat_point.setText(QCoreApplication.translate("MainWindowDesign", u"Raw data", None))
        self.label_current_time.setText(QCoreApplication.translate("MainWindowDesign", u"Time [s]", None))
        self.label_current_time_val.setText(QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.label_frame_time_val.setText(QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.label_tot_num_dat_point_val.setText(QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.label_current_time_3.setText(QCoreApplication.translate("MainWindowDesign", u"Total time", None))
        self.label_preview_delay_label.setText(QCoreApplication.translate("MainWindowDesign", u"Preview delay [s]", None))
        self.label_preview_delay.setText(QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.label_expected_dur_val.setText(QCoreApplication.translate("MainWindowDesign", u"00:00:00", None))
        self.label_ETA.setText(QCoreApplication.translate("MainWindowDesign", u"--", None))
        self.label_ETA_2.setText(QCoreApplication.translate("MainWindowDesign", u"ETA", None))
        self.dockWidget_pos.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Scan Parameter", None))
        self.label_22.setText(QCoreApplication.translate("MainWindowDesign", u"Y [\u00b5m]", None))
        self.label_4.setText(QCoreApplication.translate("MainWindowDesign", u"Z [\u00b5m]", None))
        self.label_25.setText(QCoreApplication.translate("MainWindowDesign", u"Full Range", None))
#if QT_CONFIG(tooltip)
        self.spinBox_off_z_um.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Z position \u00b5m", None))
#endif // QT_CONFIG(tooltip)
        self.label_24.setText(QCoreApplication.translate("MainWindowDesign", u"Position", None))
#if QT_CONFIG(tooltip)
        self.spinBox_off_x_um.setToolTip(QCoreApplication.translate("MainWindowDesign", u"X position \u00b5m", None))
#endif // QT_CONFIG(tooltip)
        self.label_3.setText(QCoreApplication.translate("MainWindowDesign", u"Y [\u00b5m]", None))
#if QT_CONFIG(tooltip)
        self.spinBox_range_x.setToolTip(QCoreApplication.translate("MainWindowDesign", u"X range in \u00b5m (full range)", None))
#endif // QT_CONFIG(tooltip)
        self.label.setText(QCoreApplication.translate("MainWindowDesign", u"X [\u00b5m]", None))
#if QT_CONFIG(tooltip)
        self.spinBox_off_y_um.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Y position \u00b5m", None))
#endif // QT_CONFIG(tooltip)
        self.label_23.setText(QCoreApplication.translate("MainWindowDesign", u"Z [\u00b5m]", None))
#if QT_CONFIG(tooltip)
        self.spinBox_range_y.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Y range in \u00b5m (full range)", None))
#endif // QT_CONFIG(tooltip)
        self.label_21.setText(QCoreApplication.translate("MainWindowDesign", u"X [\u00b5m]", None))
#if QT_CONFIG(tooltip)
        self.spinBox_range_z.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Z range in \u00b5m (full range)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.checkBoxLockRatio.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Force the 1:1 aspect-ratio </p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.checkBoxLockRatio.setText(QCoreApplication.translate("MainWindowDesign", u"Lock XY ratio", None))
        self.pushButton_Panorama.setText(QCoreApplication.translate("MainWindowDesign", u"Move to Default FOV", None))
        self.groupBox.setTitle(QCoreApplication.translate("MainWindowDesign", u"Presets", None))
        self.pushButton_loadPreset.setText(QCoreApplication.translate("MainWindowDesign", u"Load", None))
        self.comboBox_preset.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.comboBox_preset.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"1", None))
        self.comboBox_preset.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"2", None))
        self.comboBox_preset.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"3", None))
        self.comboBox_preset.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"4", None))
        self.comboBox_preset.setItemText(5, QCoreApplication.translate("MainWindowDesign", u"5", None))
        self.comboBox_preset.setItemText(6, QCoreApplication.translate("MainWindowDesign", u"6", None))
        self.comboBox_preset.setItemText(7, QCoreApplication.translate("MainWindowDesign", u"7", None))
        self.comboBox_preset.setItemText(8, QCoreApplication.translate("MainWindowDesign", u"8", None))
        self.comboBox_preset.setItemText(9, QCoreApplication.translate("MainWindowDesign", u"9", None))

        self.pushButton_savePreset.setText(QCoreApplication.translate("MainWindowDesign", u"Save", None))
        self.dockWidget_activatefifo.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Adv.", None))
        self.groupBox_14.setTitle(QCoreApplication.translate("MainWindowDesign", u"Snake walk", None))
#if QT_CONFIG(tooltip)
        self.checkBox_snake.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Use for the scanning a &quot;snake-walk&quot; instead of a normal &quot;raster-scan&quot;</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_snake.setText(QCoreApplication.translate("MainWindowDesign", u"Enable", None))
        self.label_35.setText(QCoreApplication.translate("MainWindowDesign", u"Delay", None))
        self.label_125.setText(QCoreApplication.translate("MainWindowDesign", u"[px]", None))
        self.groupBox_2.setTitle(QCoreApplication.translate("MainWindowDesign", u"Circular Motion", None))
        self.label_lissajousPhase.setText(QCoreApplication.translate("MainWindowDesign", u"Phase", None))
        self.label_lissajousOmegaX.setText(QCoreApplication.translate("MainWindowDesign", u"\u03c9x", None))
#if QT_CONFIG(tooltip)
        self.checkBox_lissajous_opencurve.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Use an open, edge-to-edge Lissajous trajectory", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_lissajous_opencurve.setText(QCoreApplication.translate("MainWindowDesign", u"Open curve", None))
        self.spinBox_lissajous_firstposition.setSuffix("")
        self.label_lissajousPhase_2.setText(QCoreApplication.translate("MainWindowDesign", u"First", None))
        self.spinBox_lissajous_phase_deg.setSuffix(QCoreApplication.translate("MainWindowDesign", u"\u00b0", None))
        self.label_43.setText(QCoreApplication.translate("MainWindowDesign", u"Number of points", None))
#if QT_CONFIG(tooltip)
        self.checkBox_circular.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>This use instead of the scanning position the circular motion. This must be activated AFTER the circular motion is defined.</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_circular.setText(QCoreApplication.translate("MainWindowDesign", u"Activate", None))
        self.label_lissajousOmegaY.setText(QCoreApplication.translate("MainWindowDesign", u"\u03c9y", None))
#if QT_CONFIG(tooltip)
        self.checkBox_lissajous.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Use a Lissajous trajectory instead of a circle", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_lissajous.setText(QCoreApplication.translate("MainWindowDesign", u"Lissajous", None))
        self.label_110.setText(QCoreApplication.translate("MainWindowDesign", u"Repetition", None))
        self.label_108.setText(QCoreApplication.translate("MainWindowDesign", u"Radius [nm]", None))
#if QT_CONFIG(tooltip)
        self.spinBox_circular_radius_nm.setToolTip(QCoreApplication.translate("MainWindowDesign", u"X position \u00b5m", None))
#endif // QT_CONFIG(tooltip)
        self.dockWidget_laser.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Laser configuration", None))
        self.groupBox_3.setTitle(QCoreApplication.translate("MainWindowDesign", u"Activate", None))
        self.checkBox_laser0.setText(QCoreApplication.translate("MainWindowDesign", u"L1", None))
        self.checkBox_laser2.setText(QCoreApplication.translate("MainWindowDesign", u"L3", None))
        self.checkBox_laser1.setText(QCoreApplication.translate("MainWindowDesign", u"L2", None))
        self.checkBox_laser3.setText(QCoreApplication.translate("MainWindowDesign", u"L4", None))
        self.groupBox_17.setTitle(QCoreApplication.translate("MainWindowDesign", u"Adv.", None))
        self.checkBox_pulsing_forced.setText(QCoreApplication.translate("MainWindowDesign", u"Pulsing Forced", None))
        self.groupBox_7.setTitle(QCoreApplication.translate("MainWindowDesign", u"Laser Frequency", None))
        self.label_120.setText(QCoreApplication.translate("MainWindowDesign", u"Clock Base \u00d7", None))
        self.groupBox_6.setTitle(QCoreApplication.translate("MainWindowDesign", u"Sequence", None))
        self.comboLaserSeq_3.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.comboLaserSeq_3.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"1", None))
        self.comboLaserSeq_3.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"2", None))
        self.comboLaserSeq_3.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"3", None))
        self.comboLaserSeq_3.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"4", None))

        self.comboLaserSeq_11.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.comboLaserSeq_11.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"1", None))
        self.comboLaserSeq_11.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"2", None))
        self.comboLaserSeq_11.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"3", None))
        self.comboLaserSeq_11.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"4", None))

        self.comboLaserSeq_9.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.comboLaserSeq_9.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"1", None))
        self.comboLaserSeq_9.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"2", None))
        self.comboLaserSeq_9.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"3", None))
        self.comboLaserSeq_9.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"4", None))

        self.comboLaserSeq_8.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.comboLaserSeq_8.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"1", None))
        self.comboLaserSeq_8.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"2", None))
        self.comboLaserSeq_8.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"3", None))
        self.comboLaserSeq_8.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"4", None))

        self.comboLaserSeq_10.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.comboLaserSeq_10.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"1", None))
        self.comboLaserSeq_10.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"2", None))
        self.comboLaserSeq_10.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"3", None))
        self.comboLaserSeq_10.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"4", None))

        self.comboLaserSeq_1.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.comboLaserSeq_1.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"1", None))
        self.comboLaserSeq_1.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"2", None))
        self.comboLaserSeq_1.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"3", None))
        self.comboLaserSeq_1.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"4", None))

        self.comboLaserSeq_2.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.comboLaserSeq_2.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"1", None))
        self.comboLaserSeq_2.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"2", None))
        self.comboLaserSeq_2.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"3", None))
        self.comboLaserSeq_2.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"4", None))

        self.comboLaserSeq_6.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.comboLaserSeq_6.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"1", None))
        self.comboLaserSeq_6.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"2", None))
        self.comboLaserSeq_6.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"3", None))
        self.comboLaserSeq_6.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"4", None))

        self.comboLaserSeq_7.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.comboLaserSeq_7.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"1", None))
        self.comboLaserSeq_7.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"2", None))
        self.comboLaserSeq_7.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"3", None))
        self.comboLaserSeq_7.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"4", None))

        self.comboLaserSeq_5.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.comboLaserSeq_5.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"1", None))
        self.comboLaserSeq_5.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"2", None))
        self.comboLaserSeq_5.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"3", None))
        self.comboLaserSeq_5.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"4", None))

        self.comboLaserSeq_12.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.comboLaserSeq_12.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"1", None))
        self.comboLaserSeq_12.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"2", None))
        self.comboLaserSeq_12.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"3", None))
        self.comboLaserSeq_12.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"4", None))

        self.comboLaserSeq_4.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"0", None))
        self.comboLaserSeq_4.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"1", None))
        self.comboLaserSeq_4.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"2", None))
        self.comboLaserSeq_4.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"3", None))
        self.comboLaserSeq_4.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"4", None))

        self.dockWidget_debug.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Menu && Debug", None))
        self.checkBox_correlationMatrix.setText(QCoreApplication.translate("MainWindowDesign", u"Activate Corr. Matrix", None))
        self.label_dummy.setText(QCoreApplication.translate("MainWindowDesign", u"0t", None))
        self.pushButton_previewConfiguredRepetitions.setText(QCoreApplication.translate("MainWindowDesign", u"Preview (configured repetitions)", None))
#if QT_CONFIG(tooltip)
        self.pushButton_previewConfiguredRepetitions.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Start a preview without changing the configured repetition count to continuous mode.", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_8.setText(QCoreApplication.translate("MainWindowDesign", u"Test6", None))
        self.pushButton.setText(QCoreApplication.translate("MainWindowDesign", u"Test1", None))
        self.pushButton_6.setText(QCoreApplication.translate("MainWindowDesign", u"Test4", None))
        self.pushButton_2.setText(QCoreApplication.translate("MainWindowDesign", u"Test2", None))
        self.pushButton_11.setText(QCoreApplication.translate("MainWindowDesign", u"Test9", None))
#if QT_CONFIG(tooltip)
        self.pushButton_convertRawAcquisition.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Convert a preview-less RAW acquisition back into a standard BrightEyes H5 file.</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_convertRawAcquisition.setText(QCoreApplication.translate("MainWindowDesign", u"Convert RAW", None))
        self.pushButton_3.setText(QCoreApplication.translate("MainWindowDesign", u"Test3", None))
        self.pushButton_10.setText(QCoreApplication.translate("MainWindowDesign", u"Test8", None))
        self.pushButton_9.setText(QCoreApplication.translate("MainWindowDesign", u"Test7", None))
        self.pushButton_7.setText(QCoreApplication.translate("MainWindowDesign", u"Test5", None))
        self.pushButton_19.setText(QCoreApplication.translate("MainWindowDesign", u"Set Analog+Digital", None))
        self.checkBox_snake_z.setText(QCoreApplication.translate("MainWindowDesign", u"Snake on Z", None))
        self.dockWidget_panorama.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Panorama", None))
        self.pushButton_grabPanorama.setText(QCoreApplication.translate("MainWindowDesign", u"Use current image as panorama", None))
        self.dockWidget_filename.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"File", None))
#if QT_CONFIG(tooltip)
        self.lineEdit_filename.setToolTip(QCoreApplication.translate("MainWindowDesign", u"use %s for automatic filename", None))
#endif // QT_CONFIG(tooltip)
        self.lineEdit_filename.setText(QCoreApplication.translate("MainWindowDesign", u"DEFAULT.h5", None))
        self.label_61.setText(QCoreApplication.translate("MainWindowDesign", u"Destination Folder: ", None))
        self.label_77.setText(QCoreApplication.translate("MainWindowDesign", u"File name: ", None))
        self.toolButton_filename.setText(QCoreApplication.translate("MainWindowDesign", u"...", None))
        self.lineEdit_destinationfolder.setText(QCoreApplication.translate("MainWindowDesign", u"data/", None))
        self.toolButton_destinationfolder.setText(QCoreApplication.translate("MainWindowDesign", u"...", None))
        self.lineEdit_comment.setPlaceholderText(QCoreApplication.translate("MainWindowDesign", u"Add your comments here. They will be included in the H5 file as metadata.", None))
        self.dockWidget_listfile.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"List File", None))
        self.pushButton_openInExplorer.setText(QCoreApplication.translate("MainWindowDesign", u"Open in explorer", None))
        self.pushButton_17.setText(QCoreApplication.translate("MainWindowDesign", u"Delete", None))
#if QT_CONFIG(tooltip)
        self.listWidget.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>The list of the saved files</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.pushButton_copyListFile.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>This will do the &quot;Ctrl+X&quot; on the selected files, ready to be pasted in another folder.</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_copyListFile.setText(QCoreApplication.translate("MainWindowDesign", u"Copy to Clipboard", None))
        self.dockWidget_AnalogCfg.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Analog IN", None))
        self.groupBox_4.setTitle(QCoreApplication.translate("MainWindowDesign", u"Analog A", None))
        self.comboBox_analogSelect_A.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"AI 0", None))
        self.comboBox_analogSelect_A.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"AI 1", None))
        self.comboBox_analogSelect_A.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"AI 2", None))
        self.comboBox_analogSelect_A.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"AI 3", None))
        self.comboBox_analogSelect_A.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"AI 4", None))
        self.comboBox_analogSelect_A.setItemText(5, QCoreApplication.translate("MainWindowDesign", u"AI 5", None))
        self.comboBox_analogSelect_A.setItemText(6, QCoreApplication.translate("MainWindowDesign", u"AI 6", None))
        self.comboBox_analogSelect_A.setItemText(7, QCoreApplication.translate("MainWindowDesign", u"AI 7", None))
        self.comboBox_analogSelect_A.setItemText(8, QCoreApplication.translate("MainWindowDesign", u"AO 0", None))
        self.comboBox_analogSelect_A.setItemText(9, QCoreApplication.translate("MainWindowDesign", u"AO 1", None))
        self.comboBox_analogSelect_A.setItemText(10, QCoreApplication.translate("MainWindowDesign", u"AO 2", None))
        self.comboBox_analogSelect_A.setItemText(11, QCoreApplication.translate("MainWindowDesign", u"AO 3", None))
        self.comboBox_analogSelect_A.setItemText(12, QCoreApplication.translate("MainWindowDesign", u"AO 4", None))
        self.comboBox_analogSelect_A.setItemText(13, QCoreApplication.translate("MainWindowDesign", u"AO 5", None))
        self.comboBox_analogSelect_A.setItemText(14, QCoreApplication.translate("MainWindowDesign", u"AO 6", None))
        self.comboBox_analogSelect_A.setItemText(15, QCoreApplication.translate("MainWindowDesign", u"AO 7", None))
        self.comboBox_analogSelect_A.setItemText(16, QCoreApplication.translate("MainWindowDesign", u"OFF", None))

        self.checkBox_analog_in_differentiate_A.setText(QCoreApplication.translate("MainWindowDesign", u"Differentiate", None))
        self.checkBox_analog_in_invert_AI1.setText(QCoreApplication.translate("MainWindowDesign", u"Invert", None))
        self.label_83.setText(QCoreApplication.translate("MainWindowDesign", u"AI 2", None))
        self.checkBox_analog_in_integrate_AI0.setText(QCoreApplication.translate("MainWindowDesign", u"Integrate", None))
        self.label_82.setText(QCoreApplication.translate("MainWindowDesign", u"AI 1", None))
        self.checkBox_analog_in_invert_AI3.setText(QCoreApplication.translate("MainWindowDesign", u"Invert", None))
        self.checkBox_analog_in_invert_AI0.setText(QCoreApplication.translate("MainWindowDesign", u"Invert", None))
        self.checkBox_analog_in_invert_AI2.setText(QCoreApplication.translate("MainWindowDesign", u"Invert", None))
        self.label_80.setText(QCoreApplication.translate("MainWindowDesign", u"AI 0", None))
        self.label_84.setText(QCoreApplication.translate("MainWindowDesign", u"AI 3", None))
        self.checkBox_analog_in_integrate_AI1.setText(QCoreApplication.translate("MainWindowDesign", u"Integrate", None))
        self.checkBox_analog_in_integrate_AI2.setText(QCoreApplication.translate("MainWindowDesign", u"Integrate", None))
        self.checkBox_analog_in_integrate_AI3.setText(QCoreApplication.translate("MainWindowDesign", u"Integrate", None))
        self.groupBox_5.setTitle(QCoreApplication.translate("MainWindowDesign", u"Analog B", None))
        self.comboBox_analogSelect_B.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"AI 0", None))
        self.comboBox_analogSelect_B.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"AI 1", None))
        self.comboBox_analogSelect_B.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"AI 2", None))
        self.comboBox_analogSelect_B.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"AI 3", None))
        self.comboBox_analogSelect_B.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"AI 4", None))
        self.comboBox_analogSelect_B.setItemText(5, QCoreApplication.translate("MainWindowDesign", u"AI 5", None))
        self.comboBox_analogSelect_B.setItemText(6, QCoreApplication.translate("MainWindowDesign", u"AI 6", None))
        self.comboBox_analogSelect_B.setItemText(7, QCoreApplication.translate("MainWindowDesign", u"AI 7", None))
        self.comboBox_analogSelect_B.setItemText(8, QCoreApplication.translate("MainWindowDesign", u"AO 0", None))
        self.comboBox_analogSelect_B.setItemText(9, QCoreApplication.translate("MainWindowDesign", u"AO 1", None))
        self.comboBox_analogSelect_B.setItemText(10, QCoreApplication.translate("MainWindowDesign", u"AO 2", None))
        self.comboBox_analogSelect_B.setItemText(11, QCoreApplication.translate("MainWindowDesign", u"AO 3", None))
        self.comboBox_analogSelect_B.setItemText(12, QCoreApplication.translate("MainWindowDesign", u"AO 4", None))
        self.comboBox_analogSelect_B.setItemText(13, QCoreApplication.translate("MainWindowDesign", u"AO 5", None))
        self.comboBox_analogSelect_B.setItemText(14, QCoreApplication.translate("MainWindowDesign", u"AO 6", None))
        self.comboBox_analogSelect_B.setItemText(15, QCoreApplication.translate("MainWindowDesign", u"AO 7", None))
        self.comboBox_analogSelect_B.setItemText(16, QCoreApplication.translate("MainWindowDesign", u"OFF", None))

        self.checkBox_analog_in_differentiate_B.setText(QCoreApplication.translate("MainWindowDesign", u"Differentiate", None))
        self.dockWidget_plugins.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Plug-ins", None))
        self.pushButton_loadPlugin.setText(QCoreApplication.translate("MainWindowDesign", u"Load Plugin", None))
        self.pushButton_5.setText(QCoreApplication.translate("MainWindowDesign", u"Update List", None))
        self.pushButton_closePlugin.setText(QCoreApplication.translate("MainWindowDesign", u"Close Plugin", None))
        self.dockWidget_analogOut.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Analog OUT", None))
        self.label_AnalogOut_checkbox_titl.setText(QCoreApplication.translate("MainWindowDesign", u"Set to 0V on Stop", None))
        self.label_AnalogOut_title2.setText(QCoreApplication.translate("MainWindowDesign", u"Signal", None))
        self.comboBox_AnalogOut.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"X", None))
        self.comboBox_AnalogOut.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"Y", None))
        self.comboBox_AnalogOut.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"Z", None))
        self.comboBox_AnalogOut.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"Constant", None))

        self.label_AnalogOut.setText(QCoreApplication.translate("MainWindowDesign", u"AnalogOut 0", None))
        self.label_AnalogOut_title1.setText(QCoreApplication.translate("MainWindowDesign", u"Channel", None))
        self.label_AnalogOut_title3.setText(QCoreApplication.translate("MainWindowDesign", u"Constant Value (V)", None))
        self.checkBox_AnalogOut.setText("")
        self.dockWidget_traceConf.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Conf.", None))
        self.label_73.setText(QCoreApplication.translate("MainWindowDesign", u"Trace bin [ms]", None))
        self.checkBox_trace_on.setText(QCoreApplication.translate("MainWindowDesign", u"Trace Active", None))
        self.pushButton_trace.setText(QCoreApplication.translate("MainWindowDesign", u"Trace Reset", None))
        self.checkBox_trace_autorange.setText(QCoreApplication.translate("MainWindowDesign", u"Time-autorange", None))
        self.label_74.setText(QCoreApplication.translate("MainWindowDesign", u"Trace length [s]", None))
        self.label_trace_total_bins.setText(QCoreApplication.translate("MainWindowDesign", u"30000", None))
        self.label_76.setText(QCoreApplication.translate("MainWindowDesign", u"Trace tot. bins", None))
        self.label_plot_channel.setText(QCoreApplication.translate("MainWindowDesign", u"Selected Ch: X", None))
        self.checkBox_trace_dfd_time_axis.setText(QCoreApplication.translate("MainWindowDesign", u"DFD axis in us", None))
        self.checkBox_trace_dfd_align_peak.setText(QCoreApplication.translate("MainWindowDesign", u"Align DFD to peak", None))
        self.label_trace_dfd_fit_levels.setText(QCoreApplication.translate("MainWindowDesign", u"DFD fit [%]", None))
        self.doubleSpinBox_trace_dfd_start_percent.setSuffix(QCoreApplication.translate("MainWindowDesign", u" start", None))
        self.doubleSpinBox_trace_dfd_end_percent.setSuffix(QCoreApplication.translate("MainWindowDesign", u" end", None))
        self.groupBox_26.setTitle(QCoreApplication.translate("MainWindowDesign", u"GroupBox", None))
        self.dockWidget_pluginImage.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Image Script", None))
        self.dockWidget_adv2.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Adv2.", None))
        self.groupBox_15.setTitle(QCoreApplication.translate("MainWindowDesign", u"DFD", None))
#if QT_CONFIG(tooltip)
        self.checkBox_DFD_LaserDebug.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>The laser clock is internally to the FPGA send also to channel 26. This must be activated to perform a proper time reallignment of the DFD histogram.</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_DFD_LaserDebug.setText(QCoreApplication.translate("MainWindowDesign", u"Laser Ref. in CH26 (for DFD)", None))
        self.label_111.setText(QCoreApplication.translate("MainWindowDesign", u"DFD N. Bins", None))
        self.groupBox_8.setTitle(QCoreApplication.translate("MainWindowDesign", u"Slave Mode", None))
        self.groupBox_27.setTitle(QCoreApplication.translate("MainWindowDesign", u"Hardware", None))
        self.checkBox_slavemode_enable.setText(QCoreApplication.translate("MainWindowDesign", u"Activate", None))
        self.label_112.setText(QCoreApplication.translate("MainWindowDesign", u"Wait a trigger for:", None))
        self.comboBox_slavemode_type.setItemText(0, QCoreApplication.translate("MainWindowDesign", u"Circ. Pos.", None))
        self.comboBox_slavemode_type.setItemText(1, QCoreApplication.translate("MainWindowDesign", u"Circ. Rep.", None))
        self.comboBox_slavemode_type.setItemText(2, QCoreApplication.translate("MainWindowDesign", u"Pixel", None))
        self.comboBox_slavemode_type.setItemText(3, QCoreApplication.translate("MainWindowDesign", u"Line", None))
        self.comboBox_slavemode_type.setItemText(4, QCoreApplication.translate("MainWindowDesign", u"Frame", None))
        self.comboBox_slavemode_type.setItemText(5, QCoreApplication.translate("MainWindowDesign", u"Repetition", None))

        self.groupBox_28.setTitle(QCoreApplication.translate("MainWindowDesign", u"Software", None))
        self.checkBox_sw_trigger_enable.setText(QCoreApplication.translate("MainWindowDesign", u"Activate", None))
        self.pushButton_sw_trigger_cmd.setText(QCoreApplication.translate("MainWindowDesign", u"Trigger now", None))
        self.checkBox_sw_trigger_laser_off.setText(QCoreApplication.translate("MainWindowDesign", u"Switch off\n"
"laser inbetween", None))
        self.groupBox_25.setTitle(QCoreApplication.translate("MainWindowDesign", u"Special", None))
#if QT_CONFIG(tooltip)
        self.checkBox_noMcsSaveWithTtm.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Run the scan without saving MCS HDF5 or RAW data when TTM, automatic uTTM, or PI SPAD23R TTM recording is enabled.", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_noMcsSaveWithTtm.setText(QCoreApplication.translate("MainWindowDesign", u"Do not save MCS data\n"
"when TTM is active", None))
#if QT_CONFIG(tooltip)
        self.checkBox_rawStreamAcquisition.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Bypass preview, conversion, traces, autocorrelation, and H5 image datasets. FIFO payloads are streamed directly to raw files and metadata are saved in a small H5 file at the end.</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_rawStreamAcquisition.setText(QCoreApplication.translate("MainWindowDesign", u"RAW acquisition (No preview)", None))
#if QT_CONFIG(tooltip)
        self.checkBox_accumulate_preview_photons.setToolTip(QCoreApplication.translate("MainWindowDesign", u"Accumulate SPAD preview photon counts across frames instead of resetting pixels on each update.", None))
#endif // QT_CONFIG(tooltip)
        self.checkBox_accumulate_preview_photons.setText(QCoreApplication.translate("MainWindowDesign", u"Accumulate preview photons", None))
        self.dockWidget_pos_aux.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Aux. Position System", None))
        self.label_154.setText(QCoreApplication.translate("MainWindowDesign", u"Y", None))
#if QT_CONFIG(tooltip)
        self.spinBox_off_z2_um.setToolTip(QCoreApplication.translate("MainWindowDesign", u"X position \u00b5m", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.spinBox_off_x2_um.setToolTip(QCoreApplication.translate("MainWindowDesign", u"X position \u00b5m", None))
#endif // QT_CONFIG(tooltip)
        self.label_13.setText(QCoreApplication.translate("MainWindowDesign", u"[\u00b5m]", None))
        self.label_157.setText(QCoreApplication.translate("MainWindowDesign", u"[\u00b5m]", None))
#if QT_CONFIG(tooltip)
        self.spinBox_off_y2_um.setToolTip(QCoreApplication.translate("MainWindowDesign", u"X position \u00b5m", None))
#endif // QT_CONFIG(tooltip)
        self.label_153.setText(QCoreApplication.translate("MainWindowDesign", u"X", None))
        self.label_156.setText(QCoreApplication.translate("MainWindowDesign", u"[\u00b5m]", None))
        self.label_155.setText(QCoreApplication.translate("MainWindowDesign", u"Z", None))
        self.dockWidget_scan_preset.setWindowTitle(QCoreApplication.translate("MainWindowDesign", u"Scan Preset", None))
#if QT_CONFIG(tooltip)
        self.pushButton_15.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Move the offset to the position on the row selected on the table below </p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.pushButton_15.setText(QCoreApplication.translate("MainWindowDesign", u"Move to selected row", None))
        ___qtablewidgetitem6 = self.tableWidget_markers.horizontalHeaderItem(0)
        ___qtablewidgetitem6.setText(QCoreApplication.translate("MainWindowDesign", u"X", None))
        ___qtablewidgetitem7 = self.tableWidget_markers.horizontalHeaderItem(1)
        ___qtablewidgetitem7.setText(QCoreApplication.translate("MainWindowDesign", u"Y", None))
        ___qtablewidgetitem8 = self.tableWidget_markers.horizontalHeaderItem(2)
        ___qtablewidgetitem8.setText(QCoreApplication.translate("MainWindowDesign", u"Z", None))
        ___qtablewidgetitem9 = self.tableWidget_markers.horizontalHeaderItem(3)
        ___qtablewidgetitem9.setText(QCoreApplication.translate("MainWindowDesign", u"Comments", None))
#if QT_CONFIG(tooltip)
        self.tableWidget_markers.setToolTip(QCoreApplication.translate("MainWindowDesign", u"<html><head/><body><p>Table of position selected on the image. To add a point double-click on the image.</p></body></html>", None))
#endif // QT_CONFIG(tooltip)
    # retranslateUi


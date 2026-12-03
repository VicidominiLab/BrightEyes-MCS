"""RemoteControls: Qt workflow adapter for the main window.

The window owns widgets and signals; this adapter coordinates one capability.
Existing window entry points delegate here to preserve signal and plug-in calls.
"""

from brighteyes_mcs.logging_setup import logger
from PySide6.QtCore import QTimer
from PySide6.QtCore import QMutex
from ...hardware.ttm import TtmRemoteManager
from ...api import FastAPIServerThread as FastAPIServerThread
import numpy as np
import requests
import json
import pyqtgraph as pg


class RemoteControls:
    def __init__(self, *, ui, remote, view, actions, http_server_factory, parent=None):
        self.ui = ui
        self.remote = remote
        self.view = view
        self.actions = actions
        self.http_server_factory = http_server_factory
        self.parent = parent

    def httpApiServer_start(self):
        """
        Starts the FastAPI HTTP server
        """
        logger.debug("httpApiServer_start()")
        if self.remote.http_server_thread is None:
            self.remote.http_server_thread = self.http_server_factory(
                self.ui.lineEdit_httpAddr.text(), int(self.ui.lineEdit_httpPort.text())
            )
            logger.debug("HTTP Server FastAPIServerThread Start")
            self.remote.http_server_thread.start()
            self.ui.label_httpLink.setOpenExternalLinks(True)
            self.ui.label_httpLink.setText(
                '<a href="http://%s:%s/docs">http://%s:%s/docs</a>'
                % (
                    self.ui.lineEdit_httpAddr.text(),
                    self.ui.lineEdit_httpPort.text(),
                    self.ui.lineEdit_httpAddr.text(),
                    self.ui.lineEdit_httpPort.text(),
                )
            )
        else:
            logger.debug("HTTP Server FastAPIServerThread ALREADY RUNNING")

    def httpApiServer_stop(self):
        """
        Stops the FastAPI HTTP server
        """
        logger.debug("htttApiServer_stop()")
        self.remote.http_server_thread.stop()
        logger.debug("HTTP Server FastAPIServerThread Stop")
        self.remote.http_server_thread.join()
        logger.debug("HTTP Server FastAPIServerThread Join")
        self.remote.http_server_thread = None

    def ttm_activate_change_state(self):
        """
        activate or deactivate the TTM
        """
        if self.ui.checkBox_ttmActivate.isChecked():
            if self.remote.ttm_remote_manager is None:
                ip = self.ui.label_ttm_IP.text()
                port = int(self.ui.lineEdit_ttmPort.text())
                self.ui.radioButton_ttm_remote.setEnabled(False)
                self.ui.radioButton_ttm_local.setEnabled(False)
                self.ui.lineEdit_ttmPort.setEnabled(False)
                self.ui.label_ttm_IP.setEnabled(False)
                if self.ui.radioButton_ttm_remote.isChecked():
                    logger.debug("self.ui.radioButton_ttm_local.isChecked()==True")
                    local_executable = ""
                else:
                    local_executable = self.ui.lineEdit_ttm_executable_path.text()
                    ip = "127.0.0.1"
                self.remote.ttm_remote_manager = TtmRemoteManager(
                    ip, port, local_executable=local_executable
                )
        else:
            self.ui.radioButton_ttm_remote.setEnabled(True)
            self.ui.radioButton_ttm_local.setEnabled(True)
            self.ui.lineEdit_ttmPort.setEnabled(True)
            self.ui.label_ttm_IP.setEnabled(True)
            if self.remote.ttm_remote_manager is not None:
                self.remote.ttm_remote_manager.close()
                self.remote.ttm_remote_manager = None

    def ttm_remote_is_up(self):
        """
        check if the TTM is up
        """
        logger.debug("check if ttm_remote_is_up")
        if self.remote.ttm_remote_manager is not None:
            if self.remote.ttm_remote_manager.is_ready():
                return True
        return False

    def pushButton_uttm_start_clicked(self):
        logger.debug("pushButton_uttm_start")
        ip, port = self.ui.lineEdit_uttm_addr.text().split(":")
        self.ui.label_uttm_ip.setText(ip)
        url = "http://" + self.ui.lineEdit_uttm_addr.text()
        data = {}
        try:
            r = requests.post(url + "/start", data=data)
            self.ui.textEdit_uttm_status.setText(json.dumps(r.json(), indent=4))
            if not self.ui.checkBox_uttm_watchdog.isChecked():
                self.ui.checkBox_uttm_watchdog.setChecked(True)
                self.actions.checkBox_uttm_watchdog_clicked()
        except (requests.RequestException, ValueError):
            logger.debug("Could not start the uTTM recorder", exc_info=True)
            logger.debug("Impossible to connect: " + url + "/start")

    def pushButton_uttm_stop_clicked(self):
        logger.debug("pushButton_uttm_stop_clicked")
        ip, port = self.ui.lineEdit_uttm_addr.text().split(":")
        self.ui.label_uttm_ip.setText(ip)
        url = "http://" + self.ui.lineEdit_uttm_addr.text()
        data = {}
        try:
            r = requests.post(url + "/stop", data=data)
            self.ui.textEdit_uttm_status.setText(json.dumps(r.json(), indent=4))
        except (requests.RequestException, ValueError):
            logger.debug("Could not stop the uTTM recorder", exc_info=True)
            logger.debug("Impossible to connect: " + url + "/stop")

    def sizeof_fmt(self, num, suffix="B"):
        for unit in ["", "K", "M", "G", "T"]:
            if abs(num) < 1024.0:
                return "{0:3.1f} {1}{2}".format(num, unit, suffix)
            num /= 1024.0
        return "{0:.1f} P{1}".format(num, suffix)

    def pretty_html(self, data) -> str:
        uploader = data["uploader"]
        total = data["disk_usage"][0]
        used = data["disk_usage"][1]
        free = data["disk_usage"][2]
        free_percent = free / total * 100 if total > 0 else 0
        used_percent = used / total * 100 if total > 0 else 0
        html = '\n        <h2 style="color:#00aaff">📡 Acquisition Status</h2>\n        <p><b>Acquisition running:</b> {0}</p>\n        <p><b>Upload running:</b> {1}</p>\n        <p><b>PID:</b> {2}</p>\n        <p><b>Remote file:</b> {3}</p>\n        <p><b>Local file:</b> {4}</p>\n        <p><b>Free RAM:</b> {5}</p>\n        <p><b>File size:</b> {6}</p>\n\n        <h3 style="color:#ffaa00">💾 Disk usage</h3>\n        <p><b>Total:</b> {7} | <b>Used:</b> {8} | <b>Free:</b> {9}</p>\n        {10}\n        <p style="font-size:11px; color:#666;">Free space: {11:.1f}%</p>\n\n        <h3 style="color:#00cc66">🚀 Uploader</h3>\n        <p><b>Bytes sent:</b> {12} / {13}</p>\n        {14}\n        <p><b>Elapsed:</b> {15} s | <b>ETA:</b> {16} s</p>\n        <p><b>Speed:</b> {17}/s</p>\n        <p><b>Completed:</b> {18}</p>\n        '.format(
            data["acquisition_running"],
            data["upload_running"],
            data["pid"],
            data["remote_filename"],
            data["local_filename"],
            self.actions.sizeof_fmt(data["free_ram"]),
            self.actions.sizeof_fmt(data["file_size"]),
            self.actions.sizeof_fmt(total),
            self.actions.sizeof_fmt(used),
            self.actions.sizeof_fmt(free),
            self.actions.progress_bar_html(used_percent, "#ff5555"),
            free_percent,
            self.actions.sizeof_fmt(uploader["bytes_sent"]),
            self.actions.sizeof_fmt(uploader["total_bytes"]),
            self.actions.progress_bar_html(uploader["percent"], "#00cc66"),
            uploader["elapsed"],
            uploader["eta"],
            self.actions.sizeof_fmt(int(uploader["speed"])),
            "✅ Yes" if uploader["completed"] else "❌ No",
        )
        return html

    def progress_bar_html(self, percent: float, color="#00cc66") -> str:
        """Return a simple HTML progress bar"""
        return '\n        <div style="border:1px solid #ccc; width:100%; height:18px; border-radius:4px; background:#f0f0f0;">\n          <div style="width:{0:.1f}%; height:100%; background:{1}; border-radius:4px;"></div>\n        </div>\n        <p style="font-size:11px; color:#555;">{2:.1f}%</p>\n        '.format(
            percent, color, percent
        )

    def pushButton_uttm_status_clicked(self):
        logger.debug("pushButton_uttm_status")
        ip, port = self.ui.lineEdit_uttm_addr.text().split(":")
        self.ui.label_uttm_ip.setText(ip)
        url = "http://" + self.ui.lineEdit_uttm_addr.text()
        try:
            r = requests.get(url + "/status", timeout=0.5)
            data = r.json()
            try:
                self.ui.textEdit_uttm_status.setHtml(self.actions.pretty_html(data))
            except (KeyError, TypeError, ValueError):
                logger.debug("uTTM status layout is unavailable; displaying JSON", exc_info=True)
                self.ui.textEdit_uttm_status.setText(json.dumps(r.json(), indent=4))
        except (requests.RequestException, ValueError):
            logger.debug("Could not read uTTM status", exc_info=True)
            self.remote.timer_uttm_watch_dog = None
            logger.debug("%s %s", "Failed ", url + "/status")
            self.ui.checkBox_uttm_watchdog.setChecked(False)
        try:
            r = requests.get(url + "/log_last", timeout=0.5)
            self.ui.textEdit_uttm_log.setText(r.text)
        except requests.RequestException:
            logger.debug("Could not read the uTTM log", exc_info=True)
            self.remote.timer_uttm_watch_dog = None
            logger.debug("%s %s", "Failed ", url + "/log_last")
            self.ui.checkBox_uttm_watchdog.setChecked(False)

    def pushButton_uttm_test_clicked(self):
        logger.debug("pushButton_uttm_test_clicked")

    def pushButton_uttm_check_laser_clicked(self):
        logger.debug("pushButton_uttm_check_laser_clicked")
        ip, port = self.ui.lineEdit_uttm_addr.text().split(":")
        self.ui.label_uttm_ip.setText(ip)
        url = "http://" + self.ui.lineEdit_uttm_addr.text()
        self.remote.uttm_laser_widget = pg.PlotWidget(self.parent)
        self.remote.uttm_laser_widget.setLabel("left", "count", "")
        self.remote.uttm_laser_widget.setLabel("bottom", "Time", "s")
        self.ui.gridLayout_uttm_preview.addWidget(self.remote.uttm_laser_widget, 0, 0)
        self.remote.uttm_laser_widget.show()
        self.remote.uttm_laser_widget.setDownsampling(1, True, "mean")
        self.remote.uttm_laser_widget.setMinimumSize(100, 130)
        try:
            r = requests.get(url + "/show_preview", timeout=1.1)
            j = r.json()
        except (requests.RequestException, ValueError):
            logger.debug("Could not load the uTTM laser preview", exc_info=True)
            logger.debug("%s %s", "Failed ", url + "/show_preview")
            return
        self.ui.label_uttm_laser_freq.setText("Laser freq. found: %s MHz" % j["laser_frequency"])
        x = []
        y = []
        for i in j["histogram"]:
            x_pos = i["end"]
            if isinstance(x_pos, (int, float, complex)):
                x.append(x_pos)
            else:
                x.append(2 * x[-1] - x[-2])
            y.append(i["count"])
        self.remote.uttm_laser_widget.plot(np.asarray(x) * 1e-12, np.asarray(y), clear=True)

    def checkBox_uttm_watchdog_clicked(self):
        logger.debug("checkBox_uttm_watchdog_clicked")
        if self.ui.checkBox_uttm_watchdog.isChecked():
            self.remote.timer_uttm_watch_dog = QTimer(None)
            self.remote.timer_uttm_watch_dog_mutex = QMutex()
            self.remote.timer_uttm_watch_dog.timeout.connect(self.actions.uttm_watchdog_trigger)
            self.remote.timer_uttm_watch_dog.setInterval(1500)
            self.remote.timer_uttm_watch_dog.start()
        else:
            if self.remote.timer_uttm_watch_dog is not None:
                self.remote.timer_uttm_watch_dog.stop()
            self.remote.timer_uttm_watch_dog = None

    def uttm_watchdog_trigger(self):
        self.remote.timer_uttm_watch_dog_mutex.lock()
        self.actions.pushButton_uttm_status_clicked()
        self.remote.timer_uttm_watch_dog_mutex.unlock()

    def radioButton_ttm_type_ttm_toggle(self):
        self.ui.radioButton_ttm_type_uttm.setChecked(
            not self.ui.radioButton_ttm_type_ttm.isChecked()
        )

    def radioButton_ttm_type_uttm_toggle(self):
        self.ui.radioButton_ttm_type_ttm.setChecked(
            not self.ui.radioButton_ttm_type_uttm.isChecked()
        )

    def radio_ttm_local(self):
        """
        activate or disactivate the checkbox TTM in local mode
        """
        self.ui.radioButton_ttm_remote.setChecked(not self.ui.radioButton_ttm_local.isChecked())
        self.ui.lineEdit_ttm_filename.setEnabled(True)
        self.ui.toolButton_ttm_filename.setEnabled(True)

    def radio_ttm_remote(self):
        """
        activate or disactivate the checkbox TTM in remote mode
        """
        self.ui.radioButton_ttm_local.setChecked(not self.ui.radioButton_ttm_remote.isChecked())
        self.ui.lineEdit_ttm_filename.setEnabled(False)
        self.ui.toolButton_ttm_filename.setEnabled(False)

"""Qt controls for selecting the physical source of scan timing."""

from PySide6.QtCore import QEvent, QSignalBlocker
from PySide6.QtWidgets import QCheckBox, QComboBox, QGridLayout, QLabel, QWidget

from ...acquisition.detectors.models import detector_uses_flare
from ...acquisition.scan_routing import SCANNERS, ScanRouting


class ScanSelector(QWidget):
    def __init__(self, detector, on_change):
        super().__init__(detector.parentWidget())
        self.detector = detector
        self.on_change = on_change
        self.scanner = QComboBox(self)
        for key, label in SCANNERS.items():
            self.scanner.addItem(label, key)
        self.link = QCheckBox("Link scan to detector", self)
        self.link.setChecked(True)
        self.ni_isolated = QCheckBox("NI detector motion outputs are physically disconnected", self)
        layout = QGridLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(QLabel("Scan controller", self), 0, 0)
        layout.addWidget(self.scanner, 0, 1)
        layout.addWidget(self.link, 1, 0, 1, 2)
        layout.addWidget(self.ni_isolated, 2, 0, 1, 2)
        layout.setColumnStretch(1, 1)
        self.scanner.currentIndexChanged.connect(self._selection_changed)
        self.link.toggled.connect(self._selection_changed)
        detector.installEventFilter(self)
        self.sync()

    def eventFilter(self, watched, event):
        if watched is self.detector and event.type() == QEvent.Type.EnabledChange:
            self._update_enabled()
        return super().eventFilter(watched, event)

    def _update_enabled(self):
        self.link.setEnabled(self.detector.isEnabled())
        self.scanner.setEnabled(self.detector.isEnabled() and not self.link.isChecked())
        self.ni_isolated.setEnabled(self.detector.isEnabled())

    def _selection_changed(self):
        self.on_change(self.detector.currentText())

    def sync(self):
        route = self.route
        with QSignalBlocker(self.scanner):
            self.scanner.setCurrentIndex(self.scanner.findData(route.scanner))
        self._update_enabled()
        self.ni_isolated.setVisible(route.ni_pixel)
        if not route.ni_pixel:
            self.ni_isolated.setChecked(False)
        self.setToolTip(route.unavailable or (
            "Wire the external pixel, line and frame signals to the Flare sync inputs. "
            "Start the scanner after Flare reports that it is armed."
            if route.external_flare else ""
        ))

    @property
    def route(self):
        return ScanRouting.resolve(self.detector.currentText(), self.link.isChecked(), self.scanner.currentData())

    def profile(self):
        route = self.route
        # Old profiles and HDF5 configuration retain their existing fields
        # when the user is using the default linked route.
        return {} if route.linked else {"scan_linked": False, "scan_controller": route.scanner}

    def load_profile(self, values, detector):
        if not {"detector_model", "scan_linked", "scan_controller", "flare_mode"} & values.keys():
            return
        legacy_slave = detector_uses_flare(detector) and values.get("flare_mode") == "slave"
        route = ScanRouting.resolve(
            detector, values.get("scan_linked", not legacy_slave),
            values.get("scan_controller", "ni" if legacy_slave else self.scanner.currentData()),
        )
        with QSignalBlocker(self.scanner), QSignalBlocker(self.link):
            self.link.setChecked(route.linked)
            self.scanner.setCurrentIndex(self.scanner.findData(route.scanner))
        self.ni_isolated.setChecked(False)

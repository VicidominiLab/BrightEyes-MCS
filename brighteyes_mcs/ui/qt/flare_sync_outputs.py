"""Stopped-only Flare timing output settings for scan-only operation."""

from PySide6.QtWidgets import QCheckBox, QGridLayout, QGroupBox, QLabel, QSpinBox

from ...acquisition.detectors.flare.sync import SyncSettings


class FlareSyncOutputs(QGroupBox):
    def __init__(self, parent):
        super().__init__("Flare scan-only timing outputs", parent)
        grid = QGridLayout(self)
        for column, title in enumerate(("Signal", "Drive pin", "End edge", "Active low", "Width (PL cycles)")):
            grid.addWidget(QLabel(title, self), 0, column)
        self.axes = {}
        for row, axis in enumerate(("pixel", "line", "frame"), 1):
            drive, end, inverted = (QCheckBox(self) for _ in range(3))
            end.setChecked(True)
            width = QSpinBox(self)
            width.setRange(1, 2**31 - 1)
            self.axes[axis] = drive, end, inverted, width
            for column, widget in enumerate((QLabel(axis.capitalize(), self), drive, end, inverted, width)):
                grid.addWidget(widget, row, column)
        self.setToolTip("Verify the wiring and voltage levels before driving a pin.")

    def settings(self):
        drive = end = polarity = 0
        widths = {}
        for bit, (axis, controls) in enumerate(self.axes.items()):
            enable, boundary, inverted, width = controls
            drive |= int(enable.isChecked()) << bit
            end |= int(boundary.isChecked()) << bit
            polarity |= int(inverted.isChecked()) << bit
            widths[f"sync_{axis}_width_cycles"] = width.value()
        return SyncSettings(sync_output_enable=drive, sync_end_select=end, sync_polarity=polarity, **widths)

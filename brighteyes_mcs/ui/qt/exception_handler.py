"""Report Python callback failures without stopping the Qt event loop."""

import logging
import sys
import traceback

from PySide6.QtCore import QObject, Qt, Signal, Slot
from PySide6.QtWidgets import QMessageBox

from ...logging_setup import report_logging_failure, safe_log


class GuiExceptionHandler(QObject):
    _error_reported = Signal(object, object, object)

    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.dialog = None
        self._reporting = False
        self._previous_hook = sys.excepthook
        self._error_reported.connect(self._report_error)

    def __call__(self, kind, error, stack):
        # Keep explicit interpreter exits and interrupts separate from failed actions.
        if not issubclass(kind, Exception):
            self._previous_hook(kind, error, stack)
            return
        safe_log(logging.ERROR, "GUI callback failed; event loop will continue",
                 exc_info=(kind, error, stack))
        try:
            traceback.print_exception(kind, error, stack, file=sys.stderr)
        except Exception as reporting_error:
            report_logging_failure("GUI exception stderr", reporting_error)
        try:
            # A Qt worker can also invoke sys.excepthook. Create its notice on
            # the GUI thread; signals emitted here are queued across threads.
            self._error_reported.emit(kind, error, stack)
        except Exception as reporting_error:
            report_logging_failure("GUI error dispatch", reporting_error)

    @Slot(object, object, object)
    def _report_error(self, kind, error, stack):
        if self._reporting or self.app.closingDown():
            return
        self._reporting = True
        try:
            self._show_error(kind, error, stack)
        except Exception as reporting_error:
            report_logging_failure("GUI error notification", reporting_error)
        finally:
            self._reporting = False

    def _show_error(self, kind, error, stack):
        # Reuse one nonmodal notice when a timer repeatedly raises the same error.
        if self.dialog is None:
            self.dialog = QMessageBox(self.app.activeWindow())
            self.dialog.setWindowTitle("BrightEyes-MCS error")
            self.dialog.setIcon(QMessageBox.Icon.Warning)
            self.dialog.setWindowModality(Qt.WindowModality.NonModal)
            self.dialog.setTextFormat(Qt.TextFormat.PlainText)
            self.dialog.setText("An operation failed. The application is still running.")
            self.dialog.setStandardButtons(QMessageBox.StandardButton.Ok)
            self.dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            self.dialog.finished.connect(self._dialog_closed)
        self.dialog.setInformativeText(f"{kind.__name__}: {error}")
        self.dialog.setDetailedText("".join(traceback.format_exception(kind, error, stack)))
        self.dialog.show()

    def _dialog_closed(self, _result):
        self.dialog = None

    def restore(self):
        sys.excepthook = self._previous_hook
        if self.dialog is not None:
            self.dialog.close()


def install_gui_exception_handler(app):
    """Install before constructing widgets so startup signals are covered too."""
    handler = GuiExceptionHandler(app)
    sys.excepthook = handler
    return handler.restore

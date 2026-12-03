"""Join a scanner run and a detector capture started on independent devices."""


class ManagedScan:
    def __init__(self, start_scanner, cancel_scanner, complete, wait_for_drain=None, cancel_drain=None):
        self._start_scanner = start_scanner
        self._cancel_scanner = cancel_scanner
        self._complete = complete
        self._wait_for_drain = wait_for_drain
        self._cancel_drain = cancel_drain
        self.scanning = False
        self.scan_done = False
        self.detector_done = False
        self.cancelled = False
        self._finished = False

    def _finish(self, complete, error):
        if not self._finished:
            self._finished = True
            if self._cancel_drain is not None:
                self._cancel_drain()
            self._complete(complete, error)

    def detector_ready(self):
        if self.scanning or self.scan_done or self.detector_done or self.cancelled:
            return
        self.scanning = True
        try:
            self._start_scanner(self.scanner_finished)
        except Exception as error:
            self.scanner_finished(str(error))

    def scanner_finished(self, error):
        if not self.scanning:
            return
        self.scanning = False
        self.scan_done = True
        if self.cancelled:
            self._finish(False, None)
        elif error:
            self._finish(False, error)
        elif self.detector_done:
            self._finish(True, None)
        elif self._wait_for_drain is not None:
            self._wait_for_drain(self._drain_timed_out)

    def _drain_timed_out(self):
        if not self.detector_done and not self.cancelled:
            self._finish(False, "Flare finished but the detector did not finish draining.")

    def detector_finished(self):
        self.detector_done = True
        if self.cancelled:
            return
        if self.scan_done:
            self._finish(True, None)
        elif not self.scanning:
            self._finish(False, "Detector finished before the scanner started.")

    def cancel(self):
        """Return whether scanner cleanup must finish before detector stop."""
        self.cancelled = True
        if self._cancel_drain is not None:
            self._cancel_drain()
        if self.scanning:
            self._cancel_scanner()
            return True
        return False

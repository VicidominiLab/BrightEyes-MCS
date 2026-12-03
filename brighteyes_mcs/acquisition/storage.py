"""Lifecycle of the dedicated HDF5 writer process."""

from __future__ import annotations

from ..storage.process_transport import StorageService

from ..storage.h5 import H5ManagerProcess


class AcquisitionStorage:
    def __init__(self):
        self.service = None
        self.process = None

    def start(self):
        self.service = StorageService()
        self.process = H5ManagerProcess(self.service)
        self.process.daemon = True
        self.process.start()
        return self.service, self.process

    def disabled(self):
        self.process = None
        if self.service is not None:
            self.service.close()
            self.service = None
        return None, None

    def stop(self, timeout=2):
        process = self.process
        if process is not None:
            process.join(timeout=timeout)
            if process.is_alive():
                process.terminate()
                process.join(timeout=2)
        self.process = None
        if self.service is not None:
            self.service.close()
            self.service = None

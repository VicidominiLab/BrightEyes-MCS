"""Acquisition orchestration independent from Qt presentation."""

from importlib import import_module

_EXPORTS = {
    "AcquisitionCoordinator": "coordinator", "ProcessSupervisor": "process_supervisor",
    "PreviewArrays": "preview_arrays", "AcquisitionStorage": "storage",
    "PreviewRepository": "preview", "AcquisitionState": "state",
    **{name: "settings" for name in ("AcquisitionConfig", "DetectorConfig", "OutputConfig", "ScanGeometry")},
}


def __getattr__(name):
    if name not in _EXPORTS:
        raise AttributeError(name)
    value = getattr(import_module(f".{_EXPORTS[name]}", __name__), name)
    globals()[name] = value
    return value

__all__ = [
    "AcquisitionCoordinator", "AcquisitionStorage", "PreviewRepository",
    "ProcessSupervisor", "PreviewArrays", "AcquisitionConfig",
    "AcquisitionState", "DetectorConfig", "OutputConfig", "ScanGeometry",
]

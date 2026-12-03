"""Optional process tuning, isolated from portable scientific processing."""

import os


def tune_worker_priority(pid=None):
    """Best-effort Windows priority; Linux works at ordinary user priority."""
    if os.name != "nt":
        return False
    import psutil
    try:
        psutil.Process(pid).nice(psutil.HIGH_PRIORITY_CLASS)
    except (psutil.AccessDenied, psutil.NoSuchProcess):
        return False
    return True

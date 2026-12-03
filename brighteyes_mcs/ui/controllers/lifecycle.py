"""Runtime status projection shared by the Qt UI and HTTP adapter."""

from __future__ import annotations

from datetime import datetime


class LifecycleController:
    @staticmethod
    def timestamp():
        return datetime.now().astimezone().isoformat(timespec="seconds")

    def transition(self, runtime, state, reason=""):
        runtime.program_state = state
        runtime.program_state_reason = reason
        runtime.program_state_changed_at = self.timestamp()

    @staticmethod
    def state_payload(runtime):
        return {"program_state": runtime.program_state}

    @staticmethod
    def full_status_payload(runtime, *, allowed_states=None, http_server_running=None):
        # Optional arguments retain the historical structural adapter interface.
        if allowed_states is None:
            allowed_states = runtime.PROGRAM_STATES
        if http_server_running is None:
            http_server_running = runtime.http_server_thread is not None
        return {
            "program_state": runtime.program_state,
            "allowed_program_states": list(allowed_states),
            "program_state_reason": runtime.program_state_reason,
            "program_state_changed_at": runtime.program_state_changed_at,
            "acquisition_running": runtime.started_normal or runtime.started_preview,
            "started_normal": runtime.started_normal,
            "started_preview": runtime.started_preview,
            "do_not_save": getattr(runtime, "do_not_save", False),
            "last_requested_filename": runtime.last_requested_filename,
            "last_saved_filename": runtime.last_saved_filename,
            "last_completed_filename": runtime.last_completed_filename,
            "acquisition_run_id": runtime.acquisition_run_id,
            "preview_run_id": runtime.preview_run_id,
            "completed_acquisition_count": runtime.completed_acquisition_count,
            "last_acquisition_started_at": runtime.last_acquisition_started_at,
            "last_preview_started_at": runtime.last_preview_started_at,
            "last_acquisition_completed_at": runtime.last_acquisition_completed_at,
            "http_server_running": http_server_running,
        }

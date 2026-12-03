"""Run Flare motion using the multi-DMA API with no detector streams."""

import time


def run_scan_only(client, configuration, cancelled):
    if client.firmware.get("scan_only_supported") is not True:
        raise ValueError("Flare firmware does not advertise scan-only operation")
    client.require_idle()
    if cancelled():
        return {"result": "cancelled", "complete": False}
    request = dict(configuration, acquisition_mode="multi", dma1_stream_enable=0, dma2_stream_enable=0)
    accepted = client.configure(request)
    identity = accepted.get("configuration_id")
    if (not identity or accepted.get("active_stream_mask") != 0
            or accepted.get("streams") != {} or any(accepted.get(k) != v for k, v in request.items())):
        raise ValueError("Flare did not accept the requested zero-stream scan")
    result = {"configuration": accepted, "scan_only": True, "complete": False}
    if cancelled():
        release_sync_outputs(client, request)
        return dict(result, result="cancelled")
    try:
        started = client.command("start")
        run_id = started.get("run_id")
        if (run_id is None or not started.get("id") or started.get("streams") != {}
                or started.get("acquisition", {}).get("configuration_id") != identity):
            raise RuntimeError("Flare did not start the accepted scan-only configuration")
        duration = configuration["dwell"] / client.firmware["clock_hz"]
        for field in ("pixels", "lines", "frames", "repetitions", "bins_per_pixel",
                      "max_circular_point", "max_circular_repetition"):
            duration *= configuration[field]
        deadline = time.monotonic() + 10 + 2 * duration
        while not cancelled():
            status = client.status()
            run = status.get("stream") or {}
            if run.get("run_id") != run_id or run.get("id") != started.get("id"):
                raise RuntimeError("Flare scan-only run identity changed")
            if run.get("acquisition_error") or status.get("dma", {}).get("pl_error"):
                raise RuntimeError("Flare scan-only hardware fault")
            if run.get("complete") is True:
                # The last registered pulse can extend past scan completion.
                width = max((request[f"sync_{axis}_width_cycles"]
                             for bit, axis in enumerate(("pixel", "line", "frame"))
                             if request.get("sync_output_enable", 0) & (1 << bit)), default=0)
                release_at = time.monotonic() + (width + 1) / client.firmware["clock_hz"]
                while not cancelled() and time.monotonic() < release_at:
                    time.sleep(min(0.1, max(0, release_at - time.monotonic())))
                release_sync_outputs(client, request)
                return dict(result, result="complete", complete=True, final_status=status)
            if time.monotonic() >= deadline:
                raise TimeoutError("Flare scan-only completion timed out")
            time.sleep(0.1)
        client.command("stop")
        release_sync_outputs(client, request)
        return dict(result, result="cancelled")
    except Exception as error:
        # If START lost its reply, identify the configuration before stopping.
        try:
            run = client.status().get("stream") or {}
            if run.get("acquisition", {}).get("configuration_id") == identity:
                client.command("reset")
                result["outputs_reset"] = True
            else:
                result["recovery_required"] = True
        except Exception as recovery_error:
            result.update(recovery_required=True, recovery_error=str(recovery_error))
        return dict(result, result="partial", error=str(error))


def release_sync_outputs(client, configuration):
    if configuration.get("sync_output_enable"):
        if client.write_register("sync_output_enable", 0)["value"] != 0:
            raise RuntimeError("Flare did not release its timing outputs")

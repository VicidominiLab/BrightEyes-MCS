"""Scientific processing stages executed inside the acquisition worker.

The worker owns its arrays and transports. These functions preserve vectorized
block processing and explicit frame, preview and storage completion ordering.
"""

from dataclasses import dataclass
from typing import Any
import os
import time
import numpy as np
from numpy import sqrt
import psutil
from brighteyes_mcs.logging_setup import logger
from brighteyes_mcs_cylibs.fastconverter import (
    convertRawDataToCountsDirect,
    convertRawDataToCountsDirect49,
    convertDataFromAnalogFIFO,
)
from brighteyes_mcs_cylibs.autocorrelator import Autocorrelator
from brighteyes_mcs_cylibs.timeBinner import timeBinner
from ..worker_runtime import tune_worker_priority
from .scientific_coordinates import decode_pointer_list, accumulate_unordered_sum_4d
from .scientific_images import update_digital_preview
from .scientific_frames import initialize_storage, finalize_digital_frame, finalize_analog_frame


@dataclass
class ScientificRun:
    correlator: Any = None
    temporal_binner: Any = None
    frame_complete: Any = None
    internal_buffer_digital: Any = None
    internal_buffer_analog: Any = None
    spad_channels: Any = None
    spad_channels_x: Any = None
    spad_channels_y: Any = None
    converter: Any = None
    clk_multiplier: Any = None
    source_unset: Any = None
    previous_lifetime_source: Any = None
    previous_lifetime_estimator: Any = None
    options: Any = None
    selected_channel: Any = None
    analog_ch: Any = None


def initialize_science(worker):
    p = psutil.Process(os.getpid())
    tune_worker_priority()
    logger.debug("%s %s %s %s", worker.process_label, "RUN - PID:", os.getpid(), p.nice())
    worker.current_pointer_in_sample_digital = 0
    worker.current_pointer_in_sample_analog = 0
    worker.current_frame_digital = 0
    worker.current_frame_analog = 0
    logger.debug(worker.state.request.cancel_scientific)
    worker.preview_arrays = worker.preview_channel.allocate()
    for key, value in worker.preview_arrays.items():
        setattr(worker, key.removeprefix("shared_"), value)
    worker.fingerprint_mask = np.ones(worker.spad_channels, dtype=np.uint8)
    options = worker.processing_requests.snapshot()
    worker.activate_show_preview = options["show_preview"]
    worker.active_autocorrelation = options["autocorrelation"]
    worker.activate_trace = options["trace"]
    worker.accumulate_preview_photons = options["accumulate"]
    correlator = Autocorrelator(maxx=worker.autocorrelation_maxx, log_step=2)
    temporal_binner = timeBinner(
        bins=worker.trace_bins, sample_per_bins=worker.trace_sample_per_bins
    )
    initialize_storage(worker)
    worker.total_photon = 0
    worker.progress.publish(**{"current_z_digital": 0, "current_rep_digital": 0, "total_photon": 0})
    worker.fingerprint[0, :, :] = 0
    worker.fingerprint[1, :, :] = 0
    worker.fingerprint[2, :, :] = 0
    worker.fingerprint[4, :, :] = 0
    worker.autocorrelation[0, :] = correlator.get_delays() * worker.time_resolution
    logger.debug("%s %s %s", "correlator:", correlator.get_delays(), worker.time_resolution)
    worker.autocorrelation[1, :] = 0
    worker.trace[0, :] = temporal_binner.get_x()
    worker.trace[1, :] = 0
    worker.trace_dfd[0, :] = np.arange(worker.DFD_nbins, dtype=np.int64)
    worker.trace_dfd[1, :] = 0
    worker.trace_dfd[2, :] = 0
    return (correlator, temporal_binner)


def finish_science(worker):
    worker.finish_progress_publication()
    for name in worker.shm_activated_fifos_list:
        worker.data_streams[name].finish_consumption()
    worker.progress.publish(draining=True)
    if not worker.do_not_save:
        worker.h5mgr.close()
        worker.h5mgr.shutdown()
    worker.preview_channel.finish()
    worker.progress.publish(done=True)
    logger.debug("Acquisition done")
    logger.debug("%s %s", worker.process_label, "stopped")


def process_digital_input(worker, runtime):
    if "stream_out_main" in worker.shm_activated_fifos_list:
        max_gap_frame_digital_in_words = worker.expected_words_data_per_frame_digital * (
            worker.current_frame_digital + 1
        )
        if (
            runtime.internal_buffer_digital is not None
            and runtime.internal_buffer_digital.size
            or worker.data_streams["stream_out_main"].has_data()
        ):
            remaining_digital_in_words = (
                max_gap_frame_digital_in_words
                - worker.current_pointer_in_sample_digital * worker.DATA_WORDS_PER_SAMPLE_DIGITAL
            )
            if (
                runtime.internal_buffer_digital is not None
                and runtime.internal_buffer_digital.size != 0
            ):
                logger.debug(
                    "%s %s %s %s",
                    len(runtime.internal_buffer_digital),
                    remaining_digital_in_words,
                    max_gap_frame_digital_in_words,
                    worker.current_pointer_in_sample_digital * worker.DATA_WORDS_PER_SAMPLE_DIGITAL,
                )
                if remaining_digital_in_words < 0:
                    logger.debug(
                        "%s %s",
                        "THIS IS DEEPLY WRONG!! remaining_digital_in_words < 0, ",
                        remaining_digital_in_words,
                    )
                elif remaining_digital_in_words == 0:
                    runtime.frame_complete["stream_out_main"] = True
                    worker.current_frame_digital += 1
                    max_gap_frame_digital_in_words = (
                        worker.expected_words_data_per_frame_digital
                        * (worker.current_frame_digital + 1)
                    )
                    remaining_digital_in_words = (
                        max_gap_frame_digital_in_words
                        - worker.current_pointer_in_sample_digital
                        * worker.DATA_WORDS_PER_SAMPLE_DIGITAL
                    )
                    data_from_queue_digital = runtime.internal_buffer_digital[
                        :remaining_digital_in_words
                    ]
                    worker.gap_digital_in_sample = (
                        len(data_from_queue_digital) // worker.DATA_WORDS_PER_SAMPLE_DIGITAL
                    )
                    runtime.internal_buffer_digital = runtime.internal_buffer_digital[
                        remaining_digital_in_words:
                    ]
                elif remaining_digital_in_words > 0:
                    data_from_queue_digital = runtime.internal_buffer_digital[
                        :remaining_digital_in_words
                    ]
                    worker.gap_digital_in_sample = (
                        data_from_queue_digital.shape[0] // worker.DATA_WORDS_PER_SAMPLE_DIGITAL
                    )
                    runtime.internal_buffer_digital = runtime.internal_buffer_digital[
                        remaining_digital_in_words:
                    ]
                else:
                    data_from_queue_digital = None
                    worker.gap_digital_in_sample = 0
                    runtime.internal_buffer_digital = None
            if runtime.internal_buffer_digital is None:
                data_from_queue_digital = worker.normalize_digital_payload(
                    worker._receive_words("stream_out_main")
                )
                worker.gap_digital_in_sample = (
                    data_from_queue_digital.shape[0] // worker.DATA_WORDS_PER_SAMPLE_DIGITAL
                )
                remaining_digital_in_words = (
                    max_gap_frame_digital_in_words
                    - worker.current_pointer_in_sample_digital
                    * worker.DATA_WORDS_PER_SAMPLE_DIGITAL
                )
                if remaining_digital_in_words == 0:
                    runtime.frame_complete["stream_out_main"] = True
                    worker.current_frame_digital += 1
                    runtime.internal_buffer_digital = data_from_queue_digital
                    worker.current_pointer_in_sample_digital = (
                        max_gap_frame_digital_in_words // worker.DATA_WORDS_PER_SAMPLE_DIGITAL
                    )
                    worker.gap_digital_in_sample = 0
                    finalize_digital_frame(worker, runtime.frame_complete)
                    data_from_queue_digital = None
                elif (
                    worker.current_pointer_in_sample_digital + worker.gap_digital_in_sample
                ) * worker.DATA_WORDS_PER_SAMPLE_DIGITAL >= max_gap_frame_digital_in_words:
                    logger.debug(
                        f"(self.current_pointer_in_sample_digital + self.gap_digital_in_sample) * self.DATA_WORDS_PER_SAMPLE_DIGITAL = {(worker.current_pointer_in_sample_digital + worker.gap_digital_in_sample) * worker.DATA_WORDS_PER_SAMPLE_DIGITAL}, self.gap_digital_in_sample = {worker.gap_digital_in_sample}, max_gap_frame_digital_in_words = {max_gap_frame_digital_in_words}"
                    )
                    logger.debug(
                        f"data_from_queue_digital.shape = {data_from_queue_digital.shape}, remaining_digital_in_words = {remaining_digital_in_words}, (self.current_pointer_in_sample_digital * self.DATA_WORDS_PER_SAMPLE_DIGITAL) = {worker.current_pointer_in_sample_digital * worker.DATA_WORDS_PER_SAMPLE_DIGITAL}"
                    )
                    runtime.internal_buffer_digital = data_from_queue_digital[
                        remaining_digital_in_words:
                    ]
                    data_from_queue_digital = data_from_queue_digital[:remaining_digital_in_words]
                    worker.gap_digital_in_sample = (
                        data_from_queue_digital.shape[0] // worker.DATA_WORDS_PER_SAMPLE_DIGITAL
                    )
                    runtime.frame_complete["stream_out_main"] = True
                    worker.current_frame_digital += 1
            if (
                runtime.internal_buffer_digital is not None
                and runtime.internal_buffer_digital.size == 0
            ):
                runtime.internal_buffer_digital = None
            if (
                worker.expected_words_data_digital
                < (worker.current_pointer_in_sample_digital + worker.gap_digital_in_sample)
                * worker.DATA_WORDS_PER_SAMPLE_DIGITAL
            ):
                worker.gap_digital_in_sample = (
                    max_gap_frame_digital_in_words // worker.DATA_WORDS_PER_SAMPLE_DIGITAL
                    - worker.current_pointer_in_sample_digital
                )
                logger.debug("MISTERY!!!")
                logger.debug("%s %s", "New GAP", worker.gap_digital_in_sample)
            decode_digital_block(worker, runtime, data_from_queue_digital)


def process_analog_input(worker, runtime):
    if "stream_out_aux" in worker.shm_activated_fifos_list:
        max_gap_frame_analog_in_words = worker.expected_words_data_per_frame_analog * (
            worker.current_frame_analog + 1
        )
        if (
            runtime.internal_buffer_analog is not None
            and runtime.internal_buffer_analog.size
            or worker.data_streams["stream_out_aux"].has_data()
        ):
            remaining_analog_in_words = (
                max_gap_frame_analog_in_words
                - worker.current_pointer_in_sample_analog * worker.DATA_WORDS_PER_SAMPLE_ANALOG
            )
            if (
                runtime.internal_buffer_analog is not None
                and runtime.internal_buffer_analog.size != 0
            ):
                if remaining_analog_in_words < 0:
                    logger.debug(
                        "%s %s",
                        "THIS IS DEEPLY WRONG!! remaining_analog_in_words < 0, ",
                        remaining_analog_in_words,
                    )
                elif remaining_analog_in_words == 0:
                    runtime.frame_complete["stream_out_aux"] = True
                    worker.current_frame_analog += 1
                    max_gap_frame_analog_in_words = worker.expected_words_data_per_frame_analog * (
                        worker.current_frame_analog + 1
                    )
                    remaining_analog_in_words = (
                        max_gap_frame_analog_in_words
                        - worker.current_pointer_in_sample_analog
                        * worker.DATA_WORDS_PER_SAMPLE_ANALOG
                    )
                    data_from_queue_analog = runtime.internal_buffer_analog[
                        :remaining_analog_in_words
                    ]
                    worker.gap_analog_in_sample = (
                        len(data_from_queue_analog) // worker.DATA_WORDS_PER_SAMPLE_ANALOG
                    )
                    runtime.internal_buffer_analog = runtime.internal_buffer_analog[
                        remaining_analog_in_words:
                    ]
                elif remaining_analog_in_words > 0:
                    data_from_queue_analog = runtime.internal_buffer_analog[
                        :remaining_analog_in_words
                    ]
                    worker.gap_analog_in_sample = (
                        data_from_queue_analog.shape[0] // worker.DATA_WORDS_PER_SAMPLE_ANALOG
                    )
                    runtime.internal_buffer_analog = runtime.internal_buffer_analog[
                        remaining_analog_in_words:
                    ]
                else:
                    data_from_queue_analog = None
                    worker.gap_analog_in_sample = 0
                    runtime.internal_buffer_analog = None
            if runtime.internal_buffer_analog is None:
                data_from_queue_analog = worker._receive_words("stream_out_aux")
                worker.gap_analog_in_sample = (
                    data_from_queue_analog.shape[0] // worker.DATA_WORDS_PER_SAMPLE_ANALOG
                )
                remaining_analog_in_words = (
                    max_gap_frame_analog_in_words
                    - worker.current_pointer_in_sample_analog * worker.DATA_WORDS_PER_SAMPLE_ANALOG
                )
                if remaining_analog_in_words == 0:
                    runtime.frame_complete["stream_out_aux"] = True
                    worker.current_frame_analog += 1
                    runtime.internal_buffer_analog = data_from_queue_analog
                    worker.current_pointer_in_sample_analog = (
                        max_gap_frame_analog_in_words // worker.DATA_WORDS_PER_SAMPLE_ANALOG
                    )
                    worker.gap_analog_in_sample = 0
                    finalize_analog_frame(worker, runtime.frame_complete)
                    data_from_queue_analog = None
                elif (
                    worker.current_pointer_in_sample_analog + worker.gap_analog_in_sample
                ) * worker.DATA_WORDS_PER_SAMPLE_ANALOG >= max_gap_frame_analog_in_words:
                    logger.debug(
                        f"(self.current_pointer_in_sample_analog + self.gap_analog_in_sample) * self.DATA_WORDS_PER_SAMPLE_ANALOG = {(worker.current_pointer_in_sample_analog + worker.gap_analog_in_sample) * worker.DATA_WORDS_PER_SAMPLE_ANALOG}, self.gap_analog_in_sample = {worker.gap_analog_in_sample}, max_gap_frame_analog_in_words = {max_gap_frame_analog_in_words}"
                    )
                    logger.debug(
                        f"data_from_queue_analog.shape = {data_from_queue_analog.shape}, remaining_analog_in_words = {remaining_analog_in_words}, (self.current_pointer_in_sample_analog * self.DATA_WORDS_PER_SAMPLE_ANALOG) = {worker.current_pointer_in_sample_analog * worker.DATA_WORDS_PER_SAMPLE_ANALOG}"
                    )
                    runtime.internal_buffer_analog = data_from_queue_analog[
                        remaining_analog_in_words:
                    ]
                    data_from_queue_analog = data_from_queue_analog[:remaining_analog_in_words]
                    worker.gap_analog_in_sample = (
                        data_from_queue_analog.shape[0] // worker.DATA_WORDS_PER_SAMPLE_ANALOG
                    )
                    runtime.frame_complete["stream_out_aux"] = True
                    worker.current_frame_analog += 1
            if (
                runtime.internal_buffer_analog is not None
                and runtime.internal_buffer_analog.size == 0
            ):
                runtime.internal_buffer_analog = None
            if (
                worker.expected_words_data_analog
                < (worker.current_pointer_in_sample_analog + worker.gap_analog_in_sample)
                * worker.DATA_WORDS_PER_SAMPLE_ANALOG
            ):
                worker.gap_analog_in_sample = (
                    max_gap_frame_analog_in_words // worker.DATA_WORDS_PER_SAMPLE_ANALOG
                    - worker.current_pointer_in_sample_analog
                )
                logger.debug("MISTERY")
                logger.debug("%s %s", "New GAP", worker.gap_analog_in_sample)
            decode_analog_block(worker, runtime, data_from_queue_analog)


def apply_processing_requests(worker, runtime):
    runtime.options = worker.processing_requests.snapshot()
    worker.fingerprint_mask[:] = runtime.options["fingerprint_mask"][: worker.spad_channels]
    channel = runtime.options["channel_text"]
    runtime.selected_channel = int(channel) if channel.isnumeric() else channel
    lifetime_channel = (
        None if runtime.options["lifetime_channel"] == -1 else runtime.options["lifetime_channel"]
    )
    lifetime_estimator = runtime.options["estimator"]
    worker.activate_show_preview = runtime.options["show_preview"]
    worker.active_autocorrelation = runtime.options["autocorrelation"]
    worker.activate_trace = runtime.options["trace"]
    worker.accumulate_preview_photons = runtime.options["accumulate"]
    lifetime_view = isinstance(
        runtime.selected_channel, str
    ) and runtime.selected_channel.startswith(("LIFETIME", "COLOR_LIFETIME", "QUALITY", "RGBDFD"))
    if worker.dfd_enable and lifetime_view:
        source = lifetime_channel
        if lifetime_estimator != runtime.previous_lifetime_estimator:
            worker.image_xy_rgb.fill(0)
            worker.image_xy_hcl.fill(0)
            runtime.previous_lifetime_estimator = lifetime_estimator
        if source != runtime.previous_lifetime_source:
            worker.image_xy_rgb.fill(0)
            worker.image_xy_hcl.fill(0)
            worker.trace_dfd[1:, :] = 0
            runtime.temporal_binner.reset()
            runtime.correlator.reset()
            runtime.previous_lifetime_source = source
    else:
        runtime.previous_lifetime_source = runtime.source_unset


def observe_completion_and_resets(worker, runtime):
    cond_digital = (
        worker.current_pointer_in_sample_digital * worker.DATA_WORDS_PER_SAMPLE_DIGITAL
        >= worker.expected_words_data_digital
    )
    cond_analog = (
        worker.current_pointer_in_sample_analog * worker.DATA_WORDS_PER_SAMPLE_ANALOG
        >= worker.expected_words_data_analog
    )
    if not worker.software_trigger_preview and (
        not (
            "stream_out_main" in worker.shm_activated_fifos_list
            and (not cond_digital)
            or ("stream_out_aux" in worker.shm_activated_fifos_list and (not cond_analog))
        )
    ):
        worker.finished_locally = True
    if runtime.options["trace_reset"] != worker.trace_generation:
        logger.debug("Applying trace reset generation %s", runtime.options["trace_reset"])
        runtime.temporal_binner.reset()
        if worker.dfd_enable:
            worker.trace_dfd[1, :] = 0
            worker.trace_dfd[2, :] = 0
        worker.trace_generation = runtime.options["trace_reset"]
    if runtime.options["fcs_reset"] != worker.fcs_generation:
        runtime.correlator.reset()
        worker.fcs_generation = runtime.options["fcs_reset"]


def run_scientific_processing(worker):
    runtime = ScientificRun()
    runtime.correlator, runtime.temporal_binner = initialize_science(worker)
    worker.gap_digital_in_sample = 0
    worker.gap_analog_in_sample = 0
    runtime.frame_complete = dict(((name, False) for name in worker.shm_activated_fifos_list))
    runtime.internal_buffer_digital = None
    runtime.internal_buffer_analog = None
    logger.debug(
        "%s %s %s %s %s %s %s %s %s",
        "expected_words_data_digital",
        worker.expected_words_data_digital,
        "\nexpected_words_data_per_frame_digital",
        worker.expected_words_data_per_frame_digital,
        "\nexpected_words_data_analog",
        worker.expected_words_data_analog,
        "\nexpected_words_data_per_frame_analog",
        worker.expected_words_data_per_frame_analog,
        "\n",
    )
    logger.debug("%s %s", "shm_activated_fifos_list", worker.shm_activated_fifos_list)
    logger.debug("%s %s", "self.activate_show_preview", worker.activate_show_preview)
    worker.progress_values = {}
    worker.start_progress_publication()
    runtime.spad_channels = worker.spad_channels
    runtime.spad_channels_y = int(sqrt(worker.spad_channels))
    runtime.spad_channels_x = runtime.spad_channels_y
    logger.debug(
        "%s %s %s %s",
        "SPAD channels",
        runtime.spad_channels,
        runtime.spad_channels_x,
        runtime.spad_channels_y,
    )
    if runtime.spad_channels == 25:
        runtime.converter = convertRawDataToCountsDirect
    if runtime.spad_channels == 49:
        runtime.converter = convertRawDataToCountsDirect49
    runtime.clk_multiplier = worker.clk_multiplier
    logger.debug("%s %s", "SHAPE before while", worker.shape)
    worker.selected_channel = worker.processing_requests.selection()[0]
    if worker.software_trigger_enabled:
        worker.progress.publish(software_trigger_worker_ready=True)
    runtime.source_unset = object()
    runtime.previous_lifetime_source = runtime.source_unset
    runtime.previous_lifetime_estimator = None
    while not (worker.finished_locally or worker.state.request.cancel_scientific):
        apply_processing_requests(worker, runtime)
        worker.progress_values["stream_out_main_status"] = worker.data_streams[
            "stream_out_main"
        ].pending_blocks()
        worker.progress_values["stream_out_aux_status"] = worker.data_streams[
            "stream_out_aux"
        ].pending_blocks()
        process_digital_input(worker, runtime)
        process_analog_input(worker, runtime)
        observe_completion_and_resets(worker, runtime)
        worker.publish_progress()
        time.sleep(1e-06)
    finish_science(worker)


def decode_digital_block(worker, runtime, data_from_queue_digital):
    if worker.gap_digital_in_sample > 0 and data_from_queue_digital is not None:
        list_b_digital, list_x_digital, list_y_digital, list_z_digital, list_rep_digital = (
            decode_pointer_list(
                worker.current_pointer_in_sample_digital,
                worker.gap_digital_in_sample,
                worker.timebinsPerPixel,
                worker.shape,
                snake_walk_xy=worker.snake_walk_xy,
                snake_walk_z=worker.snake_walk_z,
                clk_multiplier=runtime.clk_multiplier,
                delay=runtime.options["snake_delay"],
            )
        )
        worker.progress_values["last_packet_size"] = worker.gap_digital_in_sample
        if worker.gap_digital_in_sample == 0:
            logger.debug("self.gap_digital_in_sample = 0")
        if (
            worker.gap_digital_in_sample * worker.DATA_WORDS_PER_SAMPLE_DIGITAL
            > worker.buffer_size_in_words_digital
        ):
            logger.debug(
                "%s %s %s %s",
                "ERROR: Too many data larger than the buffer. GAP",
                worker.gap_digital_in_sample,
                "buffer_size_in_words_digital",
                worker.buffer_size_in_words_digital,
            )
        worker.saturation[:] = 0
        if worker.gap_digital_in_sample > worker.buffer_digital.shape[0]:
            rows = max(worker.gap_digital_in_sample, worker.buffer_digital.shape[0] * 2)
            worker.buffer_digital = np.zeros((rows, worker.spad_channels + 2), dtype=np.uint64)
            worker.spad_channel_sum_buffer = np.zeros(rows, dtype=np.uint64)
        if (
            runtime.converter(
                data=data_from_queue_digital,
                start=0,
                stop=worker.gap_digital_in_sample * worker.DATA_WORDS_PER_SAMPLE_DIGITAL,
                buffer_out=worker.buffer_digital,
                buffer_sum=worker.spad_channel_sum_buffer,
                fingerprint_saturation=worker.saturation,
                mask=worker.fingerprint_mask,
            )
            == -1
        ):
            logger.debug("==============DISASTER IN THE PREVIEW=====================")
        buffer_up_to_gap_digital = worker.buffer_digital[: worker.gap_digital_in_sample]
        if buffer_up_to_gap_digital.size != 0:
            update_digital_preview(
                worker,
                buffer_up_to_gap_digital,
                (list_b_digital, list_x_digital, list_y_digital, list_z_digital),
                runtime.selected_channel,
                runtime.options,
                runtime.correlator,
                runtime.temporal_binner,
            )
            if not worker.do_not_save:
                accumulate_unordered_sum_4d(
                    worker.buffer_for_save_digital,
                    list_y_digital,
                    list_x_digital,
                    list_b_digital,
                    buffer_up_to_gap_digital[:, : runtime.spad_channels],
                )
                accumulate_unordered_sum_4d(
                    worker.buffer_for_save_digital_extra_ch,
                    list_y_digital,
                    list_x_digital,
                    list_b_digital,
                    buffer_up_to_gap_digital[:, runtime.spad_channels :],
                )
            sum_tmp = (
                buffer_up_to_gap_digital[:, : runtime.spad_channels]
                .sum(axis=0)
                .reshape(runtime.spad_channels_x, runtime.spad_channels_y)
            )
            worker.total_photon = np.sum(sum_tmp)
            worker.fingerprint[0, :, :] += sum_tmp
            try:
                worker.fingerprint[1, :, :] = buffer_up_to_gap_digital[
                    -1, : runtime.spad_channels
                ].reshape(runtime.spad_channels_x, runtime.spad_channels_y)
            except Exception:
                logger.debug("%s %s", "buffer_up_to_gap_digital", buffer_up_to_gap_digital)
                worker.fingerprint[1, :, :] = 0
            if worker.gap_digital_in_sample > 10000:
                worker.fingerprint[2, :, :] = (
                    worker.buffer_digital[:10000, : runtime.spad_channels]
                    .sum(axis=0)
                    .reshape(runtime.spad_channels_x, runtime.spad_channels_y)
                )
            worker.fingerprint[4, :, :] += worker.saturation[: runtime.spad_channels].reshape(
                runtime.spad_channels_x, runtime.spad_channels_y
            )
            worker.current_pointer_in_sample_digital += worker.gap_digital_in_sample
            worker.progress_values["main_samples"] = worker.current_pointer_in_sample_digital
            if runtime.frame_complete["stream_out_main"]:
                finalize_digital_frame(worker, runtime.frame_complete)


def decode_analog_block(worker, runtime, data_from_queue_analog):
    if worker.gap_analog_in_sample > 0 and data_from_queue_analog is not None:
        list_b_analog, list_x_analog, list_y_analog, list_z_analog, list_rep_analog = (
            decode_pointer_list(
                worker.current_pointer_in_sample_analog,
                worker.gap_analog_in_sample,
                worker.timebinsPerPixel,
                worker.shape,
                snake_walk_xy=worker.snake_walk_xy,
                snake_walk_z=worker.snake_walk_z,
                delay=runtime.options["snake_delay"],
            )
        )
        worker.progress_values["last_packet_size"] = worker.gap_analog_in_sample
        if worker.gap_analog_in_sample == 0:
            logger.debug("self.gap_analog_in_sample = 0")
        if worker.gap_analog_in_sample > worker.buffer_analog.shape[0]:
            rows = max(worker.gap_analog_in_sample, worker.buffer_analog.shape[0] * 2)
            worker.buffer_analog = np.zeros((rows, 2), dtype=np.int32)
        if (
            worker.gap_analog_in_sample * worker.DATA_WORDS_PER_SAMPLE_ANALOG
            > worker.buffer_size_in_words_analog
        ):
            logger.debug(
                "%s %s %s %s",
                "Too many data larger than the buffer. GAP",
                worker.gap_analog_in_sample,
                "buffer_size_in_words_analog",
                worker.buffer_size_in_words_analog,
            )
        if (
            convertDataFromAnalogFIFO(
                data=data_from_queue_analog,
                start=0,
                stop=worker.gap_analog_in_sample * worker.DATA_WORDS_PER_SAMPLE_ANALOG,
                buffer_out=worker.buffer_analog,
                force_positive=0,
            )
            == -1
        ):
            logger.debug("==============DISASTER IN THE PREVIEW=====================")
        buffer_up_to_gap_analog = worker.buffer_analog[: worker.gap_analog_in_sample]
        if buffer_up_to_gap_analog.size != 0:
            if "Analog" in runtime.selected_channel:
                if worker.activate_show_preview:
                    if runtime.selected_channel[-1:] == "A":
                        runtime.analog_ch = 0
                    else:
                        runtime.analog_ch = 1
                    worker.image_xy[list_y_analog, list_x_analog] = 0
                    np.add.at(
                        worker.image_xy,
                        (list_y_analog, list_x_analog),
                        buffer_up_to_gap_analog[:, runtime.analog_ch],
                    )
                    cond_x_central = list_x_analog == worker.shape[0] // 2
                    worker.image_zy[
                        list_y_analog[cond_x_central], list_z_analog[cond_x_central]
                    ] = 0
                    np.add.at(
                        worker.image_zy,
                        (list_y_analog[cond_x_central], list_z_analog[cond_x_central]),
                        buffer_up_to_gap_analog[:, runtime.analog_ch][cond_x_central],
                    )
                    cond_y_central = list_y_analog == worker.shape[0] // 2
                    worker.image_xz[
                        list_z_analog[cond_y_central], list_x_analog[cond_y_central]
                    ] = 0
                    np.add.at(
                        worker.image_xz,
                        (list_z_analog[cond_y_central], list_x_analog[cond_y_central]),
                        buffer_up_to_gap_analog[:, runtime.analog_ch][cond_y_central],
                    )
                if worker.active_autocorrelation:
                    runtime.correlator.add(buffer_up_to_gap_analog[:, runtime.analog_ch])
                    worker.autocorrelation[1, :] = runtime.correlator.get_correlation_normalized()
                if worker.activate_trace:
                    runtime.temporal_binner.add(buffer_up_to_gap_analog[:, runtime.analog_ch])
                    worker.progress_values["trace_position"] = (
                        runtime.temporal_binner.get_current_position_bins()
                    )
                    worker.trace[1, :] = runtime.temporal_binner.get_bins()
            if not worker.do_not_save:
                worker.buffer_analog_for_save[list_y_analog, list_x_analog, list_b_analog, :] = (
                    buffer_up_to_gap_analog
                )
            worker.current_pointer_in_sample_analog += worker.gap_analog_in_sample
            worker.progress_values["aux_samples"] = worker.current_pointer_in_sample_analog
            worker.progress_values.update({"total_photon": worker.total_photon})
            if runtime.frame_complete["stream_out_aux"]:
                finalize_analog_frame(worker, runtime.frame_complete)

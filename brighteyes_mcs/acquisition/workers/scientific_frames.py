"""Frame persistence and trace updates for worker-owned scientific arrays."""

import numpy as np

from brighteyes_mcs.logging_setup import logger
from ...storage.h5 import H5ManagerProcessClient


def initialize_storage(worker):
    if not worker.do_not_save:
        worker.h5mgr = H5ManagerProcessClient(
            worker.shared_objects["storage_service"],
            role="processor",
        )
        worker.h5mgr.init(
            worker.filenameh5,
            new_file=True,
        )
        logger.debug("%s %s", "Filename:", worker.filenameh5)

        if "stream_out_main" in worker.shm_activated_fifos_list:
            worker.h5mgr.init_dataset(
                "data",
                worker.shape,
                worker.timebinsPerPixel // worker.clk_multiplier,
                worker.spad_channels,
                np.uint16,
            )
            worker.h5mgr.init_dataset(
                "data_channels_extra",
                worker.shape,
                worker.timebinsPerPixel
                // worker.clk_multiplier,  # clk_multiplier can be != 1 only when DFD is active
                worker.channels_extra,
                np.uint8,
            )
        if "stream_out_aux" in worker.shm_activated_fifos_list:
            worker.h5mgr.init_dataset(
                "data_analog",
                worker.shape,
                worker.timebinsPerPixel,  # Do not make sense clk multiplier in analog situation
                worker.channels_analog,
                np.int32,
            )

        # Save buffers hold one full frame before it is committed to HDF5.
        worker.buffer_for_save_digital = np.zeros(
            (
                worker.shape[1],
                worker.shape[0],
                worker.timebinsPerPixel
                // worker.clk_multiplier,  # clk_multiplier can be != 1 only when DFD is active
                worker.spad_channels,
            ),
            dtype="uint16",
        )

        worker.buffer_for_save_digital_extra_ch = np.zeros(
            (
                worker.shape[1],
                worker.shape[0],
                worker.timebinsPerPixel
                // worker.clk_multiplier,  # clk_multiplier can be != 1 only when DFD is active
                worker.channels_extra,
            ),
            dtype="uint8",
        )

        worker.buffer_analog_for_save = np.zeros(
            (
                worker.shape[1],
                worker.shape[0],
                worker.timebinsPerPixel,  # Do not make sense clk multiplier in analog situation
                worker.channels_analog,
            ),
            dtype="int32",
        )
        logger.debug("BUFFER SIZE")
        logger.debug(
            "buffer_for_save size = %.3f GB"
            % (
                worker.buffer_for_save_digital.size
                * worker.buffer_for_save_digital.itemsize
                / 1024
                / 1024
                / 1024
            )
        )
        logger.debug(
            "buffer_for_save_channels_extra size = %.3f GB"
            % (
                worker.buffer_for_save_digital_extra_ch.size
                * worker.buffer_for_save_digital_extra_ch.itemsize
                / 1024
                / 1024
                / 1024
            )
        )
        logger.debug(
            "buffer_analog_for_save size = %.3f GB"
            % (
                worker.buffer_analog_for_save.size
                * worker.buffer_analog_for_save.itemsize
                / 1024
                / 1024
                / 1024
            )
        )


def update_trace(worker, temporal_binner, trace_values, time_bins=None):
    temporal_binner.add(trace_values)
    worker.progress_values["trace_position"] = temporal_binner.get_current_position_bins()
    worker.trace[1, :] = temporal_binner.get_bins()

    if worker.dfd_enable and time_bins is not None:
        valid = (time_bins >= 0) & (time_bins < worker.trace_dfd.shape[1])
        worker.trace_dfd[1, :] = 0
        if np.any(valid):
            np.add.at(worker.trace_dfd[1, :], time_bins[valid], trace_values[valid])
            np.add.at(worker.trace_dfd[2, :], time_bins[valid], trace_values[valid])


def finalize_digital_frame(worker, frame_complete):
    logger.debug("finalize_frame_fifo()")
    try:
        if worker.activate_trace and worker.dfd_enable:
            worker.trace_dfd[2, :] = 0

        # reset and finalize fingerprints (same block as original)
        frame_complete["stream_out_main"] = False
        worker.fingerprint[3, :, :] = worker.fingerprint[0, :, :]
        worker.fingerprint[0, :, :] = 0
        worker.fingerprint[1, :, :] = 0
        worker.fingerprint[2, :, :] = 0
        worker.fingerprint[4, :, :] = 0

        current_z_digital = (worker.current_frame_digital - 1) % worker.shape[2]
        current_rep_digital = (worker.current_frame_digital - 1) // worker.shape[2]
        logger.debug(
            "%s %s %s %s",
            "FRAME [stream_out_main] ",
            current_z_digital,
            current_rep_digital,
            " DONE",
        )

        worker.progress_values.update(
            {
                "current_z_digital": current_z_digital,
                "current_rep_digital": current_rep_digital,
                "total_photon": worker.total_photon,
                "last_packet_size": worker.gap_digital_in_sample,
            }
        )

        if not worker.do_not_save:
            worker.h5mgr.add_to_dataset(
                "data",
                np.copy(worker.buffer_for_save_digital),
                current_rep_digital,
                current_z_digital,
            )
            worker.h5mgr.add_to_dataset(
                "data_channels_extra",
                np.copy(worker.buffer_for_save_digital_extra_ch),
                current_rep_digital,
                current_z_digital,
            )
            worker.buffer_for_save_digital[:] = 0
            worker.buffer_for_save_digital_extra_ch[:] = 0
            logger.debug("done digital add_to_dataset")
            logger.debug(
                worker.current_pointer_in_sample_digital * worker.DATA_WORDS_PER_SAMPLE_DIGITAL
            )
        if worker.software_trigger_enabled:
            # This acknowledgement must reach the GUI even when the
            # worker exits before its periodic status publication.
            worker.preview_channel.publish(
                worker.preview_arrays, trace_position=worker.progress_values.get("trace_position", 0),
            )
            worker.progress.publish(
                software_trigger_frames_stream_out_main=worker.current_frame_digital
            )
    except Exception:
        logger.exception("Failed to persist digital frame")
        raise


def finalize_analog_frame(worker, frame_complete):
    logger.debug("finalize_frame_fifo_analog()")
    try:
        frame_complete["stream_out_aux"] = False

        current_z_analog = (worker.current_frame_analog - 1) % worker.shape[2]
        current_rep_analog = (worker.current_frame_analog - 1) // worker.shape[2]
        logger.debug(
            "%s %s %s %s", "FRAME [stream_out_aux] ", current_z_analog, current_rep_analog, " DONE"
        )

        worker.progress_values.update(
            {
                "current_z_analog": current_z_analog,
                "current_rep_analog": current_rep_analog,
                "last_packet_size": worker.gap_analog_in_sample,
            }
        )
        if not worker.do_not_save:
            worker.h5mgr.add_to_dataset(
                "data_analog",
                np.copy(worker.buffer_analog_for_save),
                current_rep_analog,
                current_z_analog,
            )
            worker.buffer_analog_for_save[:] = 0
            logger.debug("done analog add_to_dataset")
            logger.debug(
                "%s %s",
                worker.current_pointer_in_sample_analog * worker.DATA_WORDS_PER_SAMPLE_ANALOG,
                worker.expected_words_data_analog,
            )
        if worker.software_trigger_enabled:
            worker.preview_channel.publish(
                worker.preview_arrays, trace_position=worker.progress_values.get("trace_position", 0),
            )
            worker.progress.publish(
                software_trigger_frames_stream_out_aux=worker.current_frame_analog
            )
    except Exception:
        logger.exception("Failed to persist analog frame")
        raise

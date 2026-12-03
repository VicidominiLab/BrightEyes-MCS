"""Acquisition process startup, cancellation and progress publication."""

import multiprocessing as mp
import time

import numpy as np

from brighteyes_mcs.logging_setup import logger, logged_worker, set_debug


class BaseAcquisitionLoopProcess(mp.Process):
    def __init__(
            self,
            spad_channels,
            shared_objects,
            do_not_save,
            data_streams,
            configuration,
            debug=False,
            process_label="SPAD acquisition loop",
    ):
        super().__init__()
        from ..configuration_stream import ConfigurationStream
        self.daemon = True
        self.shared_objects = shared_objects
        self.state = shared_objects["scientific_state"]
        self.progress = self.state.progress
        self.configuration_stream = ConfigurationStream()
        options = dict(configuration, spad_channels=spad_channels, do_not_save=do_not_save,
                       debug=debug, process_label=process_label)
        self.configuration_stream.publish(options)
        self.data_streams = data_streams

    def _initialize(self, spad_channels, shared_objects, do_not_save, data_streams,
                    configuration, debug, process_label):
        self.process_label = process_label
        self.gap_analog_in_sample = 0
        self.gap_digital_in_sample = 0
        self.daemon = True
        set_debug(debug)
        logger.debug("%s %s", self.process_label, "INIT")
        from ..scientific_state import ScientificState
        self.state = shared_objects.get("scientific_state") or ScientificState()
        self.progress = self.state.progress
        self.finished_locally = False
        self.shared_objects = shared_objects
        self.processing_requests = shared_objects["processing_requests"]
        self.preview_channel = shared_objects.get("preview_channel")

        self.DATA_WORDS_PER_SAMPLE_ANALOG = 1

        if spad_channels == 25:
            logger.debug("%s %s", self.process_label, "using 25-channel normalized preview words -> DATA_WORDS_PER_SAMPLE_DIGITAL = 2")
            self.spad_channels = 25
            self.DATA_WORDS_PER_SAMPLE_DIGITAL = 2
        elif spad_channels == 49:
            logger.debug("%s %s", self.process_label, "using 49-channel normalized preview words -> DATA_WORDS_PER_SAMPLE_DIGITAL = 8")
            self.spad_channels = 49
            self.DATA_WORDS_PER_SAMPLE_DIGITAL = 8
        else:
            logger.debug("%s %s", self.process_label, "found non-standard channel count; falling back to 25-channel normalized preview words")
            self.spad_channels = 25
            self.DATA_WORDS_PER_SAMPLE_DIGITAL = 2

        self.shm_activated_fifos_list = shared_objects["activated_fifos_list"]

        self.current_frame_digital = 0
        self.current_frame_analog = 0




        self.autocorrelation_maxx = shared_objects["autocorrelation_maxx"]
        self.trace_bins = shared_objects["trace_bins"]
        self.trace_sample_per_bins = shared_objects["trace_sample_per_bins"]


        self.timebinsPerPixel = configuration["timebins_per_pixel"] * \
                                configuration["circ_repetition"] * \
                                configuration["circ_points"]

        self.time_resolution = configuration["time_resolution"]
        self.expected_words_data_digital = configuration["expected_words_data_digital"]
        self.expected_words_data_analog = configuration["expected_words_data_analog"]
        self.software_trigger_enabled = configuration.get("software_trigger_enabled", False)
        self.software_trigger_preview = configuration.get("software_trigger_preview", False)
        self.expected_words_data_per_frame_digital = configuration["expected_words_data_per_frame_digital"]
        self.expected_words_data_per_frame_analog = configuration["expected_words_data_per_frame_analog"]

        self.dfd_enable = configuration["dfd_enable"]
        self.DFD_nbins = configuration["DFD_nbins"]

        self.snake_walk_xy = configuration["snake_walk_xy"]
        self.snake_walk_z = configuration["snake_walk_z"]

        self.clk_multiplier = configuration["clk_multiplier"]
        self.dfd_cycle_mhz = configuration["dfd_cycle_mhz"]
        self.dfd_shift = configuration["dfd_shift"]

        self.filenameh5 = configuration["filenameh5"]



        self.configuration = dict(configuration)

        self.shape = configuration["shape"]
        self.spad_channels = configuration["spad_channels"]
        self.channels_extra = 2

        self.current_pointer_in_sample_digital = 0
        self.current_pointer_in_sample_analog = 0

        self.finished_locally = False

        self.trace_generation = self.fcs_generation = 0

        self.preview_buffer_capacity_samples_digital = configuration["preview_buffer_capacity_samples"]  # 15000
        self.preview_buffer_capacity_samples_analog = self.preview_buffer_capacity_samples_digital

        # Buffer sizes grow with both preview depth and timebins-per-pixel, so
        # large DFD/high-sample-rate scans can multiply memory pressure quickly.
        self.buffer_size_in_words_digital = self.timebinsPerPixel * self.preview_buffer_capacity_samples_digital * self.DATA_WORDS_PER_SAMPLE_DIGITAL
        self.buffer_size_in_words_analog = self.timebinsPerPixel * self.preview_buffer_capacity_samples_analog * self.DATA_WORDS_PER_SAMPLE_ANALOG

        if self.spad_channels == 25:
            self.buffer_digital = np.zeros((self.buffer_size_in_words_digital, 25 + 2), dtype=np.uint64)
            self.saturation = np.zeros(25 + 2, dtype=np.uint64)
            self.spad_channel_sum_buffer = np.zeros(self.buffer_size_in_words_digital, dtype=np.uint64)

        if self.spad_channels == 49:
            self.buffer_digital = np.zeros((self.buffer_size_in_words_digital, 49 + 2), dtype=np.uint64)
            self.saturation = np.zeros(49 + 2, dtype=np.uint64)
            self.spad_channel_sum_buffer = np.zeros(self.buffer_size_in_words_digital, dtype=np.uint64)

        self.buffer_analog = np.zeros((self.buffer_size_in_words_analog, 2), dtype=np.int32)

        self.last_packet_size = configuration["last_packet_size"]

        self.total_photon = 0

        self.data_streams = data_streams

        self.do_not_save = do_not_save

        self.buffer_for_save_digital = None
        self.buffer_for_save_digital_extra_ch = None
        self.buffer_analog_for_save = None

        self.channels_analog = 2

        logger.debug("%s %s", self.process_label, "INIT DONE")

    def normalize_digital_payload(self, payload):
        """Return detector payload in the normalized FIFO word representation."""

        return payload

    def _receive_words(self, name):
        import queue
        while not (self.finished_locally or self.state.request.cancel_scientific):
            try:
                return self.data_streams[name].receive_block(timeout=0.1)
            except queue.Empty:
                continue
        return np.empty(0, dtype=np.uint64)

    @logged_worker
    def run(self):
        try:
            options = self.configuration_stream.receive(timeout=10)
            self._initialize(options["spad_channels"], self.shared_objects,
                options["do_not_save"], self.data_streams, options, options["debug"], options["process_label"])
            self._run_science()
        except Exception as error:
            self.progress.publish(error=str(error)[:4096], done=False, draining=True)
            raise
        finally:
            channel = self.shared_objects.get("preview_channel")
            if channel is not None:
                channel.finish()
            self.configuration_stream.close()

    def _run_science(self):
        from .scientific_processing import run_scientific_processing

        return run_scientific_processing(self)

    def stop(self):
        self.state.request.cancel(scientific=True)

    def publish_progress(self, force=False):
        now = time.monotonic()
        if force or now - self.last_progress_publish >= 0.05:
            self.preview_channel.publish(
                self.preview_arrays, trace_position=self.progress_values.get("trace_position", 0),
            )
            self.progress.publish(**self.progress_values)
            self.last_progress_publish = now

    def start_progress_publication(self):
        self.last_progress_publish = 0
        self.progress.publish(ready=True)

    def finish_progress_publication(self):
        self.publish_progress(force=True)

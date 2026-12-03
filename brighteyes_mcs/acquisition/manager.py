"""Detector resources and acquisition pipeline assembly."""

import numpy as np
from .scientific_state import ScientificState
import threading
from .word_stream import WordStream
from .raw_recording import RawRecording, prefix as raw_prefix
from .processing_requests import ProcessingState
import re
import time

from brighteyes_mcs.logging_setup import data_debug_enabled, logger
from ..hardware.tag_clock import MCSV2_1_TAG_DEFAULTS, normalize_tag_registers
from ..acquisition.detectors.models import (
    DETECTOR_DISABLED,
    detector_uses_flare,
    detector_uses_pispad23_timestamp,
    detector_uses_pispad23,
    DETECTOR_SPAD_ARRAY,
    detector_uses_nifpga_fifo,
    detector_uses_pispad23_pipeline,
    normalize_detector_model,
)
from ..acquisition.detectors import create_detector_pipeline

from ..acquisition import (
    AcquisitionCoordinator,
    AcquisitionStorage,
    PreviewRepository,
    ProcessSupervisor,
    PreviewArrays,
)


PISPAD23_NIFPGA_DIMENSION_OFFSETS = {
    "max_pixel": 1,
    "max_line": 1,
    "max_frame": 1,
}



def FpgaHandle(*args, **kwargs):
    """Load NI bindings only when a connection requests a handle."""
    from ..hardware.fpga import FpgaHandle as NiFpgaHandle
    return NiFpgaHandle(*args, **kwargs)


def _pispad23_nifpga_dimension_registers(registers, detector_model, direction=1):
    registers = dict(registers)
    if not (detector_uses_pispad23_pipeline(detector_model) or detector_uses_pispad23_timestamp(detector_model)):
        return registers

    for register, offset in PISPAD23_NIFPGA_DIMENSION_OFFSETS.items():
        if register in registers and registers[register] is not None:
            registers[register] = max(1, int(registers[register]) + (direction * offset))
    return registers


class McsManager():
    """Own detector resources and assemble acquisition workers.

    The coordinator owns lifecycle transitions, ProcessSupervisor owns process
    handles, AcquisitionStorage owns the writer service, and PreviewRepository
    owns GUI caches. Scientific arrays and progress belong to the worker.
    Startup settings are a local configuration builder, not shared live state.
    """
    def __init__(self, filename="bitfiles/MyBitfileUSB.lvbitx", address="RIO0", spad_channels=25, clock_base=40):
        """
        Constructor of the class of McsManager
        """
        super().__init__()
        self.spad_channels = spad_channels
        self.spad_detector_dim = int(np.sqrt(self.spad_channels))

        self.niAddr = address
        self.bitfile = filename
        self.niAddr2 = ""
        self.bitfile2 = ""
        self.clock_base = clock_base
        self.timeout_fifos = 0.5e6
        self.fpga_handle = None
        self.shared_arrays_ready = False

        self.startup_settings = {}  # Coordinator-local startup configuration only.
        self.scientific_state = ScientificState()
        self.processing_state = ProcessingState()

        self.default_configuration = {
            "shutter_enable": None,
            # 'wait time': 5000000,
            # 'wait time': 1,
            "debug_line_counter": None,
            "debug_t": None,
            "debug_z_index": None,
            "debug_y_index": None,
            "debug_x_index": None,
            "debug_frame_tag": None,
            "debug_line_tag": None,
            "debug_pixel_tag": None,
            "axis_calibration_volts_per_step": [0.00219727, 0.00219727, 0],
            "axis_start_offset_volts": [-0.561798, -1.1236, 0],
            "spad_configuration_message_length": 29,
            "spad_configuration_message": 0,  # 33554431, #535822335,
            "wait_initialization_time_in_us": 0,
            "detector_fpga_holdoff_cycles": 11,
            "time_bin_dwell_cycles": 40,
            "tag_clock_duration_cycles": 20000,
            **MCSV2_1_TAG_DEFAULTS,
            "tag_turnoff_frame_counter": None,
            "tag_turnoff_line_counter": None,
            "tag_turnoff_pixel_counter": None,
            "debug_z_index_2": None,
            "debug_y_index_2": None,
            "debug_x_index_2": None,
            "max_time_bins_per_pixel": 10,
            "max_circular_point": 1,
            'max_circular_repetition': 1,
            "max_pixel": 512,
            "max_line": 512,
            "max_frame": 1,
            "stop_command": False,
            "start_command": False,
            # 'laser_off_after_measurement_enable' : False,
        }
        self.requested_fifo_depth = 100000
        self.actual_fifo_depth = 0

        self.timebins_per_pixel = 0
        self.time_resolution = 0
        self.circ_repetition = 0
        self.circ_points = 0

        self.dim_x = 0
        self.dim_y = 0
        self.dim_z = 0
        self.dim_rep = 0
        self.software_trigger_session = None
        self.previewProcess = None  # mp.Process()
        self.dataProcess = None
        self.expected_words_data_digital = 0
        self.expected_words_data_analog = 0
        self.expected_words_data_per_frame_digital = 0
        self.expected_words_data_per_frame_analog = 0
        self.registers_configuration = {}

        self.shared_memory_buffer = None
        self.shared_image_xy = None
        self.shared_image_xy_hcl = None
        self.shared_fingerprint = None
        self.shared_fingerprint_mask = None
        self.shared_trace_dfd = None


        self.is_connected = False

        self.fifo_chuck_size_digital = 10
        self.fifo_chuck_size_analog = 10

        self.acquisition_done_event = threading.Event()
        self.acquisition_almost_done_event = threading.Event()
        self.acquisition_run_event = threading.Event()
        self.acquisition_stop_event = threading.Event()
        self.do_not_save_event = threading.Event()

        self.autocorrelation_maxx = 20

        self.trace_bins = 30000
        self.trace_sample_per_bins = 10000
        self.pi_trace_timing = None

        self.preview_buffer_capacity_samples = 15000
        self.fifo_prebuffer_length = 0
        self.activated_fifos_list = []
        self.activate_show_preview = False

        self.dfd_enable = False
        self.DFD_nbins = 0
        self.dfd_cycle_mhz = 40

        self.snake_walk_xy = False
        self.snake_walk_z = False

        self.clk_multiplier = 1
        self.dfd_shift = 0
        self.compensation_delay_for_snake = 0

        self.use_rust_fifo = True
        self.detector_model = DETECTOR_SPAD_ARRAY
        self.pispad23_host = "127.0.0.1"
        self.pispad23_port = 9997

        self.debug = data_debug_enabled()
        self.h5_manager_process = None
        self.h5_service = None
        self.raw_stream_mode = False
        self.raw_output_files = {}
        self.raw_writer_process = None
        self.raw_recording = None
        self.raw_writer_exitcode = None
        self.detector_pipeline = create_detector_pipeline(self.detector_model)
        self.detector_receiver_queue = None
        self.detector_receiver_process = None
        self.detector_receiver_start_event = None
        self.filenameh5 = ""
        self.preview_arrays = PreviewArrays()
        self.preview_repository = PreviewRepository()
        self.process_supervisor = ProcessSupervisor()
        self.acquisition_storage = AcquisitionStorage()
        self.acquisition_coordinator = AcquisitionCoordinator(self)



    def __del__(self):
        """
        Destructor of the class
        """
        logger.debug("Destructor called.")

    def set_DFD_nbins(self, DFD_nbins):
        """
        Set the number of DFD_nbins
        """
        logger.debug("%s %s", "DFD_nbins", DFD_nbins)
        self.DFD_nbins = DFD_nbins

    @staticmethod
    def parse_dfd_metadata_from_bitfile_name(bitfile="", default_cycle_mhz=40):
        """
        Infer DFD metadata from a bitfile name token like ``40M91``.

        Accept any ``xxxxxMyyyyyyy`` token found in the basename, provided:
        - 3 < xxxxx < 100
        - 3 < yyyyyyy < 1000
        """
        filename = str(bitfile).replace("\\", "/").split("/")[-1]
        match = re.search(r"(?P<cycle>\d+)M(?P<bins>\d+)", filename, re.IGNORECASE)
        if not match:
            return default_cycle_mhz, None

        parsed_cycle_mhz = int(match.group("cycle"))
        parsed_bins = int(match.group("bins"))
        if not (3 < parsed_cycle_mhz < 100 and 3 < parsed_bins < 1000):
            return default_cycle_mhz, None

        return parsed_cycle_mhz, parsed_bins

    def set_spad_channels(self, ch):
        """
        Set the number of SPAD channels
        """
        logger.debug("%s %s", "SPAD channels", ch)
        self.spad_channels = ch
        self.spad_detector_dim = int(np.sqrt(self.spad_channels))

        mydict = {}

        if ch == 49:
            mydict.update(
                {
                    "detector_49_channel_mode_enable": True
                }
            )
        else:
            mydict.update(
                {
                    "detector_49_channel_mode_enable": False
                }
            )

        self.default_configuration.update(mydict)

    def activateShowPreview(self, enable):
        """
        Activate the preview flag
        """
        logger.debug("%s %s", "activate_show_preview", enable)
        self.activate_show_preview = enable
        self.processing_state.requested.configure(show_preview=bool(enable))

    def setActivatedFifo(self, fifos_list):
        """
        Set the activated FIFOs
        """
        logger.debug("%s %s", "self.activated_fifos_list", fifos_list)
        self.activated_fifos_list = fifos_list

    def acquisition_stop(self):
        """
        Stop the acquisition
        """
        self.acquisition_stop_event.set()
        self.acquisition_run_event.clear()

    def acquisition_run(self):
        """
        Run the acquisition
        """
        self.acquisition_stop_event.clear()
        self.acquisition_run_event.set()

    def acquisition_done_reset(self):
        """
        Reset the acquisition done event
        """
        self.acquisition_done_event.clear()
        self._done_observed_revision = self.scientific_state.progress.revision

    def acquisition_almost_done_reset(self):
        """
        Reset the acquisition almost done event
        """
        self.acquisition_almost_done_event.clear()
        self._draining_observed_revision = self.scientific_state.progress.revision

    def acquisition_is_done(self):
        """
        Check if the acquisition is done
        """
        if self.raw_stream_mode and self.raw_recording is not None:
            return self.raw_recording.progress.done
        return (self.scientific_state.progress.done and self.scientific_state.progress.revision >
                getattr(self, "_done_observed_revision", -1))

    def acquisition_is_almost_done(self):
        """
        Check if the acquisition is almost done
        """
        if self.raw_stream_mode and self.raw_recording is not None:
            return self.raw_recording.progress.done
        return (self.scientific_state.progress.draining and self.scientific_state.progress.revision >
                getattr(self, "_draining_observed_revision", -1))


    def set_do_not_save(self, active=True):
        """
        Activate the preview
        """
        if active:
            self.do_not_save_event.set()
            logger.debug("self.do_not_save_event.set()")
        else:
            self.do_not_save_event.clear()
            logger.debug("self.do_not_save_event.clear()")

    def set_dfd_enable(self, activate=True):
        """
        Activate the DFD mode
        """
        logger.debug("%s %s", "set_dfd_enable() set to ", activate)
        self.dfd_enable = activate

    def set_activate_snake_walk_xy(self, activate=True):
        """
        Set the snake walk (bidirectional scanning)
        """
        logger.debug("%s %s", "set_activate_snake_walk_xy() set to ", activate)
        self.snake_walk_xy = activate

    def set_activate_snake_walk_z(self, activate=True):
        """
        Set the snake walk (bidirectional scanning)
        """
        logger.debug("%s %s", "set_activate_snake_walk_z() set to ", activate)
        self.snake_walk_z = activate

    def set_bit_file(self, bitfile=""):
        """
        Set the bit file for the 1st FPGA
        """
        logger.debug("%s %s", "set_bit_file", bitfile)
        self.bitfile = bitfile
        self.dfd_cycle_mhz, inferred_dfd_nbins = self.parse_dfd_metadata_from_bitfile_name(
            bitfile,
            default_cycle_mhz=self.dfd_cycle_mhz,
        )
        if inferred_dfd_nbins is not None:
            self.DFD_nbins = inferred_dfd_nbins

    def set_ni_addr(self, niAddr=""):
        """
        Set the NI address for the 1st FPGA
        """
        logger.debug("%s %s", "set_ni_addr", niAddr)
        self.niAddr = niAddr

    def set_bit_file_second_fpga(self, bitfile=""):
        """
        Set the bit file for the 2nd FPGA
        """
        logger.debug("%s %s", "set_bit_file 2nd FPGA", bitfile)
        self.bitfile2 = bitfile

    def set_ni_addr_second_fpga(self, niAddr=""):
        """
        Set the NI address for the 2nd FPGA
        """
        logger.debug("%s %s", "set_ni_addr 2nd FPGA", niAddr)
        self.niAddr2 = niAddr


    def set_requested_fifo_depth(self, requested_fifo_depth):
        logger.debug("%s %s", "requested_fifo_depth", requested_fifo_depth)
        self.requested_fifo_depth = requested_fifo_depth


    def set_preview_buffer_capacity_samples(self, preview_buffer_capacity_samples):
        """
        Set the preview buffer capacity in samples.
        """
        logger.debug("%s %s", "preview_buffer_capacity_samples", preview_buffer_capacity_samples)
        self.preview_buffer_capacity_samples = preview_buffer_capacity_samples

    def set_fifo_prebuffer_length(self, fifo_prebuffer_length):
        """
        Set the FIFO prebuffer length.
        """
        self.fifo_prebuffer_length = fifo_prebuffer_length



    def set_timeout_fifos(self, timeout):
        """
        Set the timeout for the FIFOs
        """
        logger.debug("%s %s", "set_timeout_fifos", timeout)
        self.timeout_fifos = timeout

    def connect(self, initial_registers=None, list_fifos=None):
        if detector_uses_flare(self.detector_model):
            raise RuntimeError("Flare control uses FlareAcquisition; NI initialization is disabled for this detector")
        if initial_registers is None:
            initial_registers = {}
        if list_fifos is None:
            list_fifos = []
        """
        Connect to the FPGA using FPGA handle class
        """
        logger.debug("FPGA connect()")
        initial_registers_for_detector = dict(initial_registers)
        if not detector_uses_nifpga_fifo(self.detector_model):
            initial_registers_for_detector = {
                **self.default_configuration,
                **initial_registers_for_detector,
                "max_repetition": initial_registers_for_detector.get("max_repetition", 2),
                "stream_out_aux_enable": False,
                "stream_out_main_enable": False,
                "dfd_enable": False,
            }
        nifpga_initial_registers = _pispad23_nifpga_dimension_registers(
            initial_registers_for_detector,
            self.detector_model,
        )
        nifpga_fifos = list_fifos if detector_uses_nifpga_fifo(self.detector_model) else []
        try:
            self.fpga_handle = FpgaHandle(
                bitfile=self.bitfile,
                ni_address=self.niAddr,
                requested_fifo_depth=self.requested_fifo_depth,
                list_fifos=nifpga_fifos,
                debug=self.debug,
                use_rust_fifo=self.use_rust_fifo,
                timeout_fifos=self.timeout_fifos,
                bitfile2=self.bitfile2,
                ni_address2=self.niAddr2,
                detector_model=self.detector_model,
            )
            self.update_chuck()

            self.fpga_handle.run(nifpga_initial_registers)
            logger.debug("self.fpga_handle.run()")
            # Confirm that the FPGA VI is running before any acquisition can
            # issue the short scan-FSM start pulse.
            self.fpga_handle.runfpga()
            logger.debug("self.fpga_handle.runfpga()")
            self.is_connected = True
            # Firmware initialization can reset controls written before run().
            # Reapply requested settings once the VI is actually running.
            self.setRegistersDict(initial_registers_for_detector)
            logger.debug("%s %s", "is_connected", self.is_connected)
        except Exception as e:
            self.is_connected = False
            logger.exception("FPGA connection failed")
            if self.fpga_handle is not None:
                try:
                    self.fpga_handle.stop()
                except Exception:
                    logger.exception(
                        "Could not fully clean up the failed FPGA session"
                    )
            self.fpga_handle = None
            raise RuntimeError(str(e) or "FPGA initialization failed.") from e


    def set_filename_h5(self, filename):
        """
        Set the filename for the HDF5 file
        """
        self.filenameh5 = filename

    def set_fingerprint_mask(self, fingerprint_mask):
        """
        Set the fingerprint mask
        """
        self.processing_state.requested.configure_mask(fingerprint_mask)

    def set_use_rust_fifo(self, value=True):
        """
        Set the use of rust FIFO
        """
        self.use_rust_fifo = value

    def set_detector_model(self, detector_model=DETECTOR_SPAD_ARRAY):
        """
        Select which detector provides raw acquisition data.
        """
        self.detector_model = normalize_detector_model(detector_model)
        self.startup_settings["detector_model"] = self.detector_model
        self.detector_pipeline = create_detector_pipeline(self.detector_model)
        if self.fpga_handle is not None:
            self.fpga_handle.set_detector_model(self.detector_model)


    def set_raw_stream_mode(self, enabled=False):
        """
        Enable direct FIFO-to-disk streaming without preview/conversion.
        """
        self.raw_stream_mode = enabled

    def set_raw_output_files(self, raw_output_files=None):
        """
        Set the per-FIFO destination files used by raw streaming mode.
        """
        self.raw_output_files = dict(raw_output_files or {})

    def run(self):
        """Start acquisition through the application coordinator."""
        return self.acquisition_coordinator.run()

    def _run_pipeline(self):
        """
        Run the FPGA, start the data process, the preview process and run the FPGA handle class
        """
        for role, process in (("RAW writer", self.raw_writer_process),
                              ("scientific worker", self.previewProcess),
                              ("preprocessing worker", self.dataProcess)):
            if process is not None and process.is_alive():
                raise RuntimeError(f"Stop the {role} before starting a new acquisition")
        if detector_uses_flare(self.detector_model):
            raise RuntimeError("Flare acquisition uses FlareAcquisition, not NI workers")
        if self.fpga_handle is None and not detector_uses_pispad23(self.detector_model):
            raise RuntimeError("The selected acquisition requires an FPGA session")
        if self.raw_stream_mode and detector_uses_pispad23(self.detector_model):
            raise ValueError("PI acquisition uses its RAW/HDF5 recording controls, not SPAD raw-stream mode")
        do_not_save = self.do_not_save_event.is_set()
        self.process_supervisor.clear()

        logger.debug("mcs_manager.run()")

        logger.debug("%s %s", "do_not_save", do_not_save)
        logger.debug("fpga_process.runed from run")
        self.readRegistersDict(preserve_requested=True)
        logger.debug("mcs_manager.registers_configuration")
        logger.debug("%s %s", "mcs_manager.expected_words_data_digital", self.expected_words_data_digital)

        self._prepare_pipeline_transport()
        self._prepare_pipeline_storage(do_not_save)
        self._create_preprocessor()
        self._bind_scientific_worker()
        self._configure_scientific_startup()
        self._create_scientific_worker(do_not_save)
        self._start_pipeline_workers()

    def _prepare_pipeline_transport(self):
        self.detector_pipeline = create_detector_pipeline(self.detector_model)
        nifpga_fifos = (
            self.activated_fifos_list
            if detector_uses_nifpga_fifo(self.detector_model)
            else []
        )
        if self.fpga_handle is not None:
            self.fpga_handle.set_list_fifos_to_read_continously(nifpga_fifos)
        if nifpga_fifos:
            self.fpga_handle.configuration["fifo_session"].begin_epoch(nifpga_fifos)

        if not self.raw_stream_mode:
            pi_trace = getattr(self, "pi_trace_timing", None) if detector_uses_pispad23(self.detector_model) else None
            trace_options = {}
            if pi_trace is not None:
                bin_seconds, history_seconds = pi_trace
                trace_options["trace_dtype"] = np.float64
                trace_options["trace_bins"] = min(100000, max(1, int(np.ceil(history_seconds / bin_seconds)) + 1))
            else:
                trace_options["trace_bins"] = self.trace_bins
            preview_arrays = self.preview_arrays.allocate_preview(
                dim_x=self.dim_x,
                dim_y=self.dim_y,
                dim_z=self.dim_z,
                detector_dim=self.spad_detector_dim,
                autocorrelation_maxx=self.autocorrelation_maxx,
                dfd_bins=self.DFD_nbins,
                **trace_options,
            )
        else:
            preview_arrays = self.preview_arrays.disabled_preview()
        for name, value in preview_arrays.items():
            setattr(self, name, value)
        self.preview_repository.bind(preview_arrays)
        if not self.raw_stream_mode:
            from .scientific_preview import ScientificPreview
            previous_preview = getattr(self, "scientific_preview", None)
            if previous_preview is not None:
                previous_preview.close()
            self.scientific_preview = ScientificPreview(preview_arrays)
            self.preview_repository.channel = self.scientific_preview
        self.data_streams = {} if self.raw_stream_mode else {"stream_out_main": WordStream(),
                           "stream_out_aux": WordStream()}


        previous_state = self.scientific_state
        self.scientific_state = ScientificState()
        previous_state.close()
        self._done_observed_revision = self._draining_observed_revision = -1
        self.detector_receiver_start_event = None
        self.detector_receiver_queue = self.detector_pipeline.make_receiver_queue(self)

    def _prepare_pipeline_storage(self, do_not_save):
        if not do_not_save and not self.raw_stream_mode and self.detector_model != DETECTOR_DISABLED:
            (
                self.h5_service,
                self.h5_manager_process,
            ) = self.acquisition_storage.start()
        else:
            (
                self.h5_service,
                self.h5_manager_process,
            ) = self.acquisition_storage.disabled()

    def _create_preprocessor(self):



        if not self.raw_stream_mode:
            self.dataProcess = self.detector_pipeline.make_data_preprocess(
                self,
                self.detector_receiver_queue,
            )

            if self.dataProcess is not None:
                self.dataProcess.daemon = True
                self.process_supervisor.register("preprocess", self.dataProcess)
        else:
            self.dataProcess = None

    def _bind_scientific_worker(self):
        self.shared_objects = {
            "preview_channel": None if self.raw_stream_mode else self.scientific_preview,
            "scientific_state": self.scientific_state,
            "processing_requests": self.processing_state.requested,
            "activated_fifos_list": self.activated_fifos_list,
            "autocorrelation_maxx": self.autocorrelation_maxx,
            "trace_bins": self.trace_bins,
            "trace_sample_per_bins": self.trace_sample_per_bins,
            "storage_service": self.h5_service,
        }
        if detector_uses_pispad23(self.detector_model):
            self.shared_objects["pi_trace_timing"] = getattr(self, "pi_trace_timing", None)

    def _configure_scientific_startup(self):
        if not self.raw_stream_mode:
            self.startup_settings["shape"] = [self.dim_x, self.dim_y, self.dim_z]
            self.startup_settings["spad_channels"] = self.spad_channels
            self.startup_settings["timebins_per_pixel"] = self.timebins_per_pixel
            self.startup_settings["circ_repetition"] = self.circ_repetition
            self.startup_settings["circ_points"] = self.circ_points
            self.startup_settings["time_resolution"] = self.time_resolution
            self.startup_settings["expected_words_data_digital"] = self.expected_words_data_digital
            self.startup_settings["expected_words_data_analog"] = self.expected_words_data_analog
            self.startup_settings["expected_words_data_per_frame_digital"] = self.expected_words_data_per_frame_digital
            self.startup_settings["expected_words_data_per_frame_analog"] = self.expected_words_data_per_frame_analog
            self.startup_settings["filenameh5"] = self.filenameh5
            self.startup_settings["DFD_nbins"] = self.DFD_nbins
            self.startup_settings["dfd_cycle_mhz"] = self.dfd_cycle_mhz
            self.startup_settings["raw_output_files"] = dict(self.raw_output_files)
            self.startup_settings["detector_model"] = self.detector_model
            trigger = self.software_trigger_session
            self.startup_settings["software_trigger_enabled"] = trigger is not None
            self.startup_settings["software_trigger_preview"] = bool(trigger and trigger.preview)
            if trigger is not None:
                self.startup_settings["software_trigger_receiver_ready"] = 0
                self.startup_settings["software_trigger_worker_ready"] = False
                for fifo in self.activated_fifos_list:
                    self.startup_settings[f"software_trigger_frames_{fifo}"] = 0

            logger.debug("%s %s", "self.activate_show_preview", self.activate_show_preview)
            self.startup_settings.update(
                {
                    "current_z_analog": 0,
                    "current_rep_analog": 0,
                    "current_z_digital": 0,
                    "current_rep_digital": 0,
                    "total_photon": 0,
                    "stream_out_main_status": 0,
                    "stream_out_aux_status": 0,
                    "preview_buffer_capacity_samples": self.preview_buffer_capacity_samples,
                    "last_packet_size": 0,
                    "dfd_enable": self.dfd_enable,
                    "DFD_nBins": self.DFD_nbins,
                    "snake_walk_xy": self.snake_walk_xy,
                    "snake_walk_z": self.snake_walk_z,
                    "clk_multiplier": self.clk_multiplier,
                    "dfd_cycle_mhz": self.dfd_cycle_mhz,
                    "dfd_shift": self.dfd_shift,
                    "raw_stream_mode": self.raw_stream_mode,
                }
            )

    def _create_scientific_worker(self, do_not_save):
        if self.raw_stream_mode:
            logger.debug("self.raw_writer_process()")
            previous = self.raw_recording
            if self.detector_model == DETECTOR_DISABLED:
                self.raw_recording = None
            else:
                self.raw_recording = RawRecording(active_fifos=self.activated_fifos_list,
                    paths=self.raw_output_files,
                    expected_words={name: int(self.getExpectedFifoElements(name)) for name in self.activated_fifos_list},
                    frame_words={name: int(self.getExpectedFifoElementsPerFrame(name)) for name in self.activated_fifos_list},
                    z_frames=int(self.dim_z))
            self.raw_writer_exitcode = None
            if previous is not None:
                previous.close()
            self.raw_writer_process = self.detector_pipeline.make_raw_stream_writer(
                self,
                self.detector_receiver_queue,
            )
            if self.raw_writer_process is not None:
                self.raw_writer_process.daemon = True
                self.process_supervisor.register("raw_writer", self.raw_writer_process)
            self.previewProcess = None
        else:
            logger.debug("self.previewProcess()")
            self.previewProcess = self.detector_pipeline.make_acquisition_loop(
                self,
                do_not_save,
            )
            if self.previewProcess is not None:
                self.previewProcess.daemon = True
                self.process_supervisor.register("preview", self.previewProcess)

        self.detector_receiver_process = self.detector_pipeline.make_receiver_process(
            self,
            self.detector_receiver_queue,
            self.detector_receiver_start_event,
        )
        if self.detector_receiver_process is not None:
            self.detector_receiver_process.daemon = True
            self.process_supervisor.register("receiver", self.detector_receiver_process)

    def _start_pipeline_workers(self):
        self.shared_arrays_ready = not self.raw_stream_mode
        if self.detector_receiver_process is not None:
            logger.debug("self.detector_receiver_process.start()")
            self.process_supervisor.start("receiver")
        if self.dataProcess is not None:
            logger.debug("self.dataProcess.start()")
            self.process_supervisor.start("preprocess")
        if self.raw_stream_mode:
            self.process_supervisor.start("raw_writer")
        else:
            self.process_supervisor.start("preview")
        if self.fpga_handle is not None:
            self.fpga_handle.runfpga()

    def previewProcess_isAlive(self):
        """
        Preview process is alive
        """
        try:
            return self.process_supervisor.is_alive("preview")
        except:
            return False

    def dataProcess_isAlive(self):
        """
        dataProcess is alive
        """
        try:
            return self.process_supervisor.is_alive("preprocess")
        except:
            return False

    def freeMemory(self):
        """
        Free the memory
        """
        self.shared_image_xy = None

    def setRegistersDict(self, myconf):
        """
        Set the registers dictionary
        """
        myconf = normalize_tag_registers(myconf)
        if not detector_uses_nifpga_fifo(self.detector_model):
            for register in ("stream_out_aux_enable", "stream_out_main_enable", "dfd_enable"):
                if register in myconf:
                    myconf[register] = False
        nifpga_conf = _pispad23_nifpga_dimension_registers(myconf, self.detector_model)
        # debug("setRegistersDict")
        register_set = "setRegistersDict: "
        temp_dict = {}
        for i in myconf:
            if myconf[i] is not None:
                # debug(i, myconf[i])
                register_set += "%s %s " % (i, myconf[i])
                if self.is_connected:
                    self.fpga_handle.register_write_checked(i, nifpga_conf[i])
                temp_dict[i] = myconf[i]
            else:
                logger.debug("myconf is None")
        logger.debug(register_set)
        self.registers_configuration.update(temp_dict)

    def readRegistersDict(self, *, preserve_requested=False):
        """
        Read the registers dictionary
        """
        logger.debug("readRegistersDict()")
        if self.is_connected:
            self.last_register_readback = dict(self.fpga_handle.register_read_all())
            readback = _pispad23_nifpga_dimension_registers(
                self.last_register_readback, self.detector_model, direction=-1)
            readback = normalize_tag_registers(readback)
            if preserve_requested:
                # Startup indicators/defaults must not replace the requested
                # scan and laser settings used to allocate this acquisition.
                readback = {key: value for key, value in readback.items()
                            if key not in self.registers_configuration}
            self.registers_configuration.update(readback)
            logger.debug("%s %s", "readRegistersDict self.registers_configuration:", self.registers_configuration)
        else:
            logger.debug("register_read_all() not called due to FPGAhandle not connected")

        self.timebins_per_pixel = self.registers_configuration["max_time_bins_per_pixel"]
        self.circ_repetition = self.registers_configuration["max_circular_repetition"]
        self.circ_points = self.registers_configuration["max_circular_point"]

        self.time_resolution = self.registers_configuration["time_bin_dwell_cycles"] / self.clock_base

        self.dim_x = self.registers_configuration["max_pixel"]
        self.dim_y = self.registers_configuration["max_line"]
        self.dim_z = self.registers_configuration["max_frame"]
        self.dim_rep = self.registers_configuration["max_repetition"] - 1
        trigger = getattr(self, "software_trigger_session", None)
        if trigger is not None:
            self.dim_z = trigger.frames
            self.dim_rep = trigger.repetitions

        self.expected_words_data_per_frame_analog = (
                self.timebins_per_pixel * self.dim_x * self.dim_y * self.circ_repetition * self.circ_points
        )
        logger.debug("%s %s", "self.expected_words_data_per_frame_analog calculated ", self.expected_words_data_per_frame_analog)

        if self.spad_channels == 25:
            self.expected_words_data_per_frame_digital = (
                2 * self.timebins_per_pixel * self.dim_x * self.dim_y * self.circ_repetition * self.circ_points
            )
            logger.debug("%s %s", "self.expected_words_data_per_frame_digital calculated for 25 SPAD channels ", self.expected_words_data_per_frame_digital)
            logger.debug("%s %s %s %s %s %s %s %s %s %s %s %s %s %s", "timebins", self.timebins_per_pixel, "x", self.dim_x, "y", self.dim_y, "z", self.dim_z, "rep", self.dim_rep, "circular_repetition", self.circ_repetition, "circular_points", self.circ_points)
        elif self.spad_channels == 49:
            self.expected_words_data_per_frame_digital = (
                    8 * self.timebins_per_pixel * self.dim_x * self.dim_y * self.circ_repetition * self.circ_points
            )
            logger.debug("%s %s", "self.expected_words_data_per_frame_digital calculated for 49 SPAD channels", self.expected_words_data_per_frame_digital)

        else:
            logger.debug("self.expected_words_data_per_frame_digital DISASTER")

        self.expected_words_data_digital = (
            self.expected_words_data_per_frame_digital * self.dim_z * self.dim_rep
        )

        self.expected_words_data_analog = (
                self.expected_words_data_per_frame_analog * self.dim_z * self.dim_rep
        )

        if trigger is not None and trigger.preview:
            # Preserve signed 64-bit counters without a practical preview limit.
            self.expected_words_data_digital = (1 << 63) - 1
            self.expected_words_data_analog = (1 << 63) - 1
        self.update_chuck()

    def update_chuck(self):
        """
        Update the chuck size
        """
        try:
            self.timebins_per_pixel = self.registers_configuration["max_time_bins_per_pixel"]
            self.circ_repetition = self.registers_configuration["max_circular_repetition"]
            self.circ_points = self.registers_configuration["max_circular_point"]
        except:
            self.timebins_per_pixel = self.default_configuration["max_time_bins_per_pixel"]
            self.circ_repetition = self.default_configuration["max_circular_repetition"]
            self.circ_points = self.default_configuration["max_circular_point"]


        self.fifo_chuck_size_analog = self.timebins_per_pixel * self.circ_repetition * self.circ_points
        if self.spad_channels==25:
            self.fifo_chuck_size_digital = 2 * self.timebins_per_pixel * self.circ_repetition * self.circ_points
            logger.debug("update_chuck self.spad_channels == 25")
        elif self.spad_channels == 49:
            self.fifo_chuck_size_digital = 8 * self.timebins_per_pixel * self.circ_repetition * self.circ_points
            logger.debug("update_chuck self.spad_channels == 49")


        if self.fpga_handle is not None:
            self.fpga_handle.set_fifo_chuck_size_digital(self.fifo_chuck_size_digital)
            self.fpga_handle.set_fifo_chuck_size_analog(self.fifo_chuck_size_analog)


        logger.debug("%s %s %s", "Updated expected_words_data_digital and fifo_chuck_size_digital", self.expected_words_data_digital, self.fifo_chuck_size_digital)

        logger.debug("%s %s %s", "Updated expected_words_data_analog and fifo_chuck_size_analog", self.expected_words_data_analog, self.fifo_chuck_size_analog)


    def getCurrentPreviewElement(self, fifo_name=None):
        """
        Get the current preview element
        """
        if fifo_name==None:
            logger.debug("BUG: getCurrentPreviewElement(None)")
        if self.raw_stream_mode and self.raw_recording is not None:
            return getattr(self.raw_recording.progress, raw_prefix(fifo_name)+"_words")
        return getattr(self.scientific_state.progress, raw_prefix(fifo_name)+"_samples") * (8 if self.spad_channels == 49 and fifo_name == "stream_out_main" else 2 if fifo_name == "stream_out_main" else 1)

    def getCurrentAcquistionElement(self, fifo_name=None):
        """
        Get the current acquisition element
        """
        if fifo_name==None:
            logger.debug("BUG: getCurrentAcquistionElement(None)")
        if self.raw_stream_mode and self.raw_recording is not None:
            return getattr(self.raw_recording.progress, raw_prefix(fifo_name)+"_words")
        return getattr(self.scientific_state.preprocessing, raw_prefix(fifo_name)+"_words")

    def getLastPreprocessedLen(self, fifo_name=None):
        """
        Get the last preprocessed length
        """
        if fifo_name==None:
            logger.debug("BUG: getLastPreprocessedLen(None)")
        if self.raw_stream_mode and self.raw_recording is not None:
            return getattr(self.raw_recording.progress, raw_prefix(fifo_name)+"_last_words")
        return getattr(self.scientific_state.preprocessing, raw_prefix(fifo_name)+"_last_words")

    def getExpectedFifoElements(self, fifo_name=None):
        """
        Get the expected FIFO elements
        """
        if fifo_name=="stream_out_main":
            return self.expected_words_data_digital
        elif fifo_name=="stream_out_aux":
            return self.expected_words_data_analog
        else:
            logger.debug("BUG: getExpectedFifoElements WRONG CALL")
            return 0

    def getExpectedFifoElementsPerFrame(self, fifo_name=None):
        """
        Get the expected FIFO elements per frame
        """
        if fifo_name=="stream_out_main":
            return self.expected_words_data_per_frame_digital
        elif fifo_name=="stream_out_aux":
            return self.expected_words_data_per_frame_analog
        else:
            logger.debug("BUG: getExpectedFifoElements WRONG CALL")
            return 0

    def stopFPGA(self):
        """
        stop the FPGA
        """
        logger.debug("stopAcquisition.stop()")
        if self.fpga_handle is not None:
            self.fpga_handle.stop()

    def wait_for_fpga_idle(self, timeout=5.0, poll_interval=0.01):
        """Wait until the scan state machine reports its idle state."""
        if not self.is_connected or self.fpga_handle is None:
            raise RuntimeError("The FPGA is not connected.")

        deadline = time.monotonic() + float(timeout)
        last_status = None
        while time.monotonic() < deadline:
            registers = self.fpga_handle.register_read(("debug_scan_fsm_status",))
            last_status = registers.get("debug_scan_fsm_status")
            self.registers_configuration["debug_scan_fsm_status"] = last_status
            if last_status == 0:
                return
            time.sleep(float(poll_interval))

        raise TimeoutError(
            "FPGA FSM did not reach idle state 0 within "
            f"{float(timeout):g} seconds (last status: {last_status!r})."
        )

    def check_fpga_alive(self):
        """Read a lightweight status register to verify FPGA responsiveness."""
        if not self.is_connected or self.fpga_handle is None:
            raise RuntimeError("The FPGA is not connected.")

        process = getattr(self.fpga_handle, "fpga_handle_process", None)
        if process is not None and not process.is_alive():
            raise RuntimeError("The NI control process exited; acquisition must be restarted")

        registers = self.fpga_handle.register_read(("debug_scan_fsm_status",))
        if "debug_scan_fsm_status" not in registers:
            raise RuntimeError("The FPGA watchdog register did not return a value.")
        status = registers["debug_scan_fsm_status"]
        self.registers_configuration["debug_scan_fsm_status"] = status
        return status

    def quick_reset_fpga(self, timeout=5.0, poll_interval=0.01):
        """Hold Stop until acknowledged; clear Run before releasing Stop."""
        if not self.is_connected or self.fpga_handle is None:
            raise RuntimeError("The FPGA is not connected.")

        self.fpga_handle.register_write_checked("start_command", False)
        self.registers_configuration["start_command"] = False
        self.fpga_handle.register_write_checked("stop_command", True)
        self.registers_configuration["stop_command"] = True
        self.wait_for_fpga_idle(timeout=timeout, poll_interval=poll_interval)
        self.fpga_handle.register_write_checked("stop_command", False)
        self.registers_configuration["stop_command"] = False

    def _stop_detector_receiver(self):
        if self.detector_receiver_process is None:
            return
        if self.process_supervisor.get("receiver") is None:
            self.process_supervisor.register("receiver", self.detector_receiver_process)
        self.process_supervisor.stop("receiver", timeout=5)
        self.detector_receiver_process = None

    def stopAcquisition(self, keep_fpga_loaded=False):
        """
        Stop the acquisition
        """
        logger.debug("stopAcquisition.stop()")
        self._stop_detector_receiver()
        if self.dataProcess is not None:
            self.dataProcess.stop()
        if not keep_fpga_loaded:
            self.is_connected = False

    def stopPreview(self):
        """Stop acquisition through the application coordinator."""
        return self.acquisition_coordinator.stop()

    def _stop_pipeline(self):
        """
        Stop the preview
        """
        logger.debug("myfpga.stopPreview()")
        if self.fpga_handle is not None:
            session = self.fpga_handle.configuration.get("fifo_session")
            if session is not None:
                session.pause()
        for stream in getattr(self, "data_streams", {}).values():
            stream.cancel()
        if self.raw_stream_mode:
            if self.raw_writer_process is not None:
                if self.process_supervisor.get("raw_writer") is None:
                    self.process_supervisor.register("raw_writer", self.raw_writer_process)
                self.process_supervisor.stop("raw_writer", timeout=5)
                self.raw_writer_exitcode = self.raw_writer_process.exitcode
                self.raw_writer_process = None
        elif self.previewProcess is not None:
            if self.process_supervisor.get("preview") is None:
                self.process_supervisor.register("preview", self.previewProcess)
            self.process_supervisor.stop("preview", timeout=5)
        self._stop_detector_receiver()
        self.acquisition_storage.stop(timeout=2)
        self.h5_manager_process = None
        self.h5_service = None
        logger.debug("self.previewThread.join() done")

    def get_current_z(self, fifo="stream_out_main"):
        """
        Get the current z
        """
        if self.raw_stream_mode and self.raw_recording is not None:
            return getattr(self.raw_recording.progress, raw_prefix(fifo)+"_z")
        if fifo=="stream_out_main":
            return self.scientific_state.progress.current_z_digital
        if fifo=="stream_out_aux":
            return self.scientific_state.progress.current_z_analog

    def get_current_rep(self, fifo="stream_out_main"):
        """
        Get the current repetition
        """
        if self.raw_stream_mode and self.raw_recording is not None:
            return getattr(self.raw_recording.progress, raw_prefix(fifo)+"_rep")
        if fifo=="stream_out_main":
            return self.scientific_state.progress.current_rep_digital
        if fifo=="stream_out_aux":
            return self.scientific_state.progress.current_rep_analog


    def get_total_photon(self):
        """
        Get the number of total photon
        """
        return self.scientific_state.progress.total_photon

    def get_number_of_threads_h5(self):
        """
        Get the number of threads
        """
        return (-1 if self.raw_stream_mode or self.do_not_save_event.is_set() else
                self.h5_service.pending_fragments() if self.h5_service is not None else 0)

    def reset(self):
        """
        Reset the FPGA
        """
        self.fpga_handle.reset()

    def getFingerprint(self):
        """
        Get the fingerprint
        """
        return self.preview_repository.get_fingerprint(1)

    def getFingerprintCumulative(self):
        """
        Get the fingerprint cumulative
        """
        return self.preview_repository.get_fingerprint(0)

    def getFingerprintCumulativeLast10000(self):
        """
        Get the fingerprint cumulative last 10000 data packets
        """
        return self.preview_repository.get_fingerprint(2)

    def getFingerprintCumulativeLastFrame(self):
        """
        Get the fingerprint cumulative last frame
        """
        return self.preview_repository.get_fingerprint(3)

    def getFingerprintSaturation(self):
        """
        Get the fingerprint saturation
        """
        return self.preview_repository.get_fingerprint(4)

    def setSelectedChannel(self, ch):
        """
        Set the selected channel
        """
        self.processing_state.requested.configure(channel=ch)

    def set_autocorrelation_maxx(self, value=20):
        """
        Set the autocorrelation maxx
        """
        logger.debug("%s %s", "set_autocorrelation_maxx", value)
        self.autocorrelation_maxx = value

    def set_clk_multiplier(self, multiplier=1):
        logger.debug("%s %s", "set_clk_multiplier", multiplier)
        self.clk_multiplier = multiplier


    def set_compensation_delay_for_snake(self, delay=0):
        delay = int(delay)
        self.compensation_delay_for_snake = delay
        self.processing_state.requested.configure(snake_delay=delay)

    def set_trace_bins(self, trace_bins=30000):
        """
        Set the trace bins
        """
        self.trace_bins = trace_bins

    def set_trace_sample_per_bins(self, trace_sample_per_bins=10000):
        """
        Set the trace sample per bins
        """
        self.trace_sample_per_bins = trace_sample_per_bins

    def getAutocorrelation(self):
        """
        Get the autocorrelation
        """

        self.preview_repository.refresh()
        return self.shared_autocorrelation

    def getTrace(self):
        """
        Get the time trace
        """

        self.preview_repository.refresh()
        a = self.shared_trace * 1.0
        if detector_uses_pispad23(getattr(self, "detector_model", None)):
            # PI publishes seconds and counts per second using its own dwell.
            return a, self.preview_repository.trace_position
        a[1, :] = a[1, :] / (
            self.trace_sample_per_bins * self.time_resolution * 1e-6
        )
        a[0, :] = a[0, :] * self.time_resolution * 1e-6 * self.trace_sample_per_bins
        # Progress can advance while a preview is skipped or awaiting reception.
        # Never expose bins beyond the cursor in this exact array snapshot.
        return a, self.preview_repository.trace_position

    def getDfdTrace(self):
        """
        Get the DFD trace curves.
        """

        self.preview_repository.refresh()
        a = self.shared_trace_dfd * 1.0
        dfd_bin_width_s = (
            self.time_resolution * 1e-6 * max(self.clk_multiplier, 1)
        )
        if dfd_bin_width_s > 0:
            a[1, :] = a[1, :] / dfd_bin_width_s

            bins_per_cycle = max(
                int(self.timebins_per_pixel // max(self.clk_multiplier, 1)),
                1,
            )
            samples_processed = self.scientific_state.progress.main_samples
            data_words_per_sample_digital = 8 if self.spad_channels == 49 else 2
            if self.expected_words_data_per_frame_digital > 0:
                samples_per_frame = max(
                    int(
                        self.expected_words_data_per_frame_digital
                        // data_words_per_sample_digital
                    ),
                    1,
                )
                samples_processed = samples_processed % samples_per_frame
            completed_cycles, partial_cycle_bins = divmod(
                samples_processed, bins_per_cycle
            )
            exposure_cycles = np.full(a.shape[1], completed_cycles, dtype=np.float64)
            exposure_cycles[: min(partial_cycle_bins, a.shape[1])] += 1.0
            exposure_time_s = exposure_cycles * dfd_bin_width_s
            np.divide(
                a[2, :],
                exposure_time_s,
                out=a[2, :],
                where=exposure_time_s > 0,
            )
            a[2, exposure_time_s <= 0] = 0
        return a

    def getPreviewImage(self, projection="xy", rgb=False):
        """
        Get the preview image with at selected projection
        """
        self.preview_repository.bind(
            {
                "shared_image_xy": self.shared_image_xy,
                "shared_image_xz": getattr(self, "shared_image_xz", None),
                "shared_image_zy": getattr(self, "shared_image_zy", None),
                "shared_image_xy_rgb": getattr(self, "shared_image_xy_rgb", None),
                "shared_image_xy_hcl": self.shared_image_xy_hcl,
                "shared_fingerprint": self.shared_fingerprint,
            }
        )
        return self.preview_repository.get_preview_image(projection, rgb)

    def getPreviewHclImage(self):
        """
        Get the HCL preview image used by COLOR_LIFETIME rendering.
        """
        return self.preview_repository.get_hcl_image()

    def getPreviewFlatData(self, frame=0, channel=10):
        """
        Get the preview flat data
        """
        self.preview_repository.refresh()
        return self.shared_image_xy[:, :].flatten()

    def get_registers_configuration(self):
        """
        Get the registers configuration
        """
        return self.registers_configuration

    def configure_processing(self, **options):
        """Publish an atomic update to the typed processing-request contract."""
        self.processing_state.requested.configure(**options)

    def worker_ready(self):
        if self.raw_stream_mode:
            return self.raw_recording is not None and self.raw_recording.progress.ready
        return self.scientific_state.progress.software_trigger_worker_ready

    def get_last_packet_size(self):
        if self.raw_stream_mode and self.raw_recording is not None:
            return self.raw_recording.progress.last_packet_words
        return self.scientific_state.progress.last_packet_size

    def get_acquisition_error(self):
        """Read terminal failures from the owners of each acquisition stage."""
        for record in (self.scientific_state.preprocessing, self.scientific_state.progress):
            if record.error:
                return record.error
        if self.fpga_handle is not None:
            bindings = self.fpga_handle.configuration
            ni_state = bindings.get("ni_state") if isinstance(bindings, dict) else None
            if ni_state is not None and ni_state.status.error:
                return ni_state.status.error
        if self.h5_service is not None and self.h5_service.state.failed:
            return self.h5_service.state.error
        for name in ("preprocess", "preview"):
            process = self.process_supervisor.get(name)
            if process is not None and process.exitcode not in (None, 0):
                return f"{name} worker exited with code {process.exitcode}"
        return ""

    def get_raw_error(self):
        if not self.raw_stream_mode or self.raw_recording is None:
            return ""
        progress = self.raw_recording.progress.snapshot()
        if progress["error"]:
            return progress["error"]
        process = self.raw_writer_process
        code = process.exitcode if process is not None else self.raw_writer_exitcode
        if code not in (None, 0):
            return f"RAW writer failed ({code})"
        if code is not None and not progress["done"]:
            return f"RAW writer exited without finalizing its recording ({code})"
        return ""

    def get_detector_status(self):
        """Read PI-owned progress directly instead of a copied Manager dictionary."""
        worker = getattr(self, "previewProcess", None)
        if detector_uses_pispad23(self.detector_model) and worker is not None:
            return worker.statistics()
        return {}

    def get_stream_status(self):
        """
        Get the status of the FIFO
        """
        if self.raw_stream_mode and self.raw_recording is not None:
            status = self.raw_recording.progress.snapshot()
            return status["main_backlog"], status["aux_backlog"]
        return (
            self.scientific_state.progress.stream_out_main_status,
            self.scientific_state.progress.stream_out_aux_status,
        )

    def trace_reset(self):
        """
        Reset the trace process
        """
        self.processing_state.requested.reset(trace=True)

    def FCS_reset(self):
        """
        Reset the FCS process
        """
        self.processing_state.requested.reset(fcs=True)

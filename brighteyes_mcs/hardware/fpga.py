"""Thin process/controller wrapper around the NI FPGA reader backends."""

from ..acquisition.fifo_session import FifoSession
from ..acquisition.ni_state import NiSessionState
from ..acquisition.configuration_stream import ConfigurationStream
from ..acquisition.ni_registers import NiRegisterService

import psutil
import os
from datetime import datetime
from brighteyes_mcs.logging_setup import logger, set_debug
from ..acquisition.workers.fpga import NiFpgaControlProcess
from .tag_clock import normalize_tag_registers
from .register_names import REGISTER_ALIASES
from ..acquisition.detectors.models import (
    DETECTOR_SPAD_ARRAY,
    detector_uses_nifpga_control,
    normalize_detector_model,
)

class FpgaHandle(object):
    def __init__(
        self,
        bitfile,
        ni_address,
        timeout_fifos=10e6,
        requested_fifo_depth=10000,
        list_fifos=None,
        debug=True,
        use_rust_fifo=True,
        bitfile2="",
        ni_address2="",
        detector_model=DETECTOR_SPAD_ARRAY,
    ):
        set_debug(debug)

        p = psutil.Process(os.getpid())
        # p.nice(psutil.REALTIME_PRIORITY_CLASS)
        logger.debug("%s %s %s", "FpgaHandle RUN - PID:", os.getpid(), p.nice())

        self.fpga_handle_process = None

        if list_fifos is None:
            list_fifos = []

        self.configuration = {
            "timeout_fifos": timeout_fifos,
            "bitfile": bitfile,
            "ni_address": ni_address,
            "bitfile2": bitfile2,
            "ni_address2": ni_address2,
            "requested_fifo_depth": requested_fifo_depth,
            "native_streams": bool(use_rust_fifo),
            "ni_state": NiSessionState(list_fifos),
            "fifo_session": FifoSession(),
            "initial_registers": {},  # Coordinator-local cache; worker receives a configuration stream.
            "detector_model": normalize_detector_model(detector_model),
        }

        self.use_rust_fifo = use_rust_fifo

    def run(self, initial_registers=None):
        if self.fpga_handle_process is not None and self.fpga_handle_process.is_alive():
            raise RuntimeError("Stop the existing NI controller before launching another")
        if initial_registers is None:
            initial_registers = {}
        initial_registers = normalize_tag_registers(initial_registers)
        self.configuration["initial_registers"].clear()
        self.configuration["initial_registers"].update(initial_registers)
        state = self.configuration["ni_state"]
        if state.status.writer_pid or state.request.stop_requested:
            replacement = NiSessionState(state.request.selected_fifos(),
                                         state.request.digital_chunk, state.request.analog_chunk)
            self.configuration["ni_state"] = replacement
            state.close()
            state = replacement
        if not detector_uses_nifpga_control(self.configuration["detector_model"]):
            logger.debug("Detector selected without NI FPGA control; skipping NI FPGA session startup")
            state.status.publish(connected=True, ready=True)
            self.fpga_handle_process = None
            return

        previous_service = self.configuration.get("register_service")
        self.configuration["register_service"] = NiRegisterService()
        if previous_service is not None:
            previous_service.close()
        previous_configuration = self.configuration.get("register_configuration")
        registers = ConfigurationStream()
        try:
            registers.publish(initial_registers)
        except BaseException:
            registers.close()
            raise
        self.configuration["register_configuration"] = registers
        if previous_configuration is not None:
            previous_configuration.close()
        logger.debug("self.fpga_handle_process.start()")
        logger.debug("initial_registers")
        logger.debug(initial_registers)
        self.fpga_handle_process = NiFpgaControlProcess(
            self.configuration, use_rust_fifo=self.use_rust_fifo
        )

        self.fpga_handle_process.daemon = True

        self.fpga_handle_process.start()
        logger.debug("Waiting for the ready to run")
        tstart = datetime.now()
        flag = state.wait_status("ready", timeout=5., process=self.fpga_handle_process)
        if flag is not True:
            raise TimeoutError(
                "Timed out while loading and validating the FPGA firmware."
            )
        if not state.status.connected:
            raise RuntimeError("The FPGA session did not reach the connected state.")
        tstop = datetime.now()
        logger.debug("%s %s %s", "NI ready after ", (tstop - tstart).microseconds * 1e-6, "s")
        logger.debug("self.fpga_handle_process.start() done")

    def fpga_handle_process_isAlive(self):
        try:
            return self.fpga_handle_process.is_alive()
        except (AttributeError, ValueError):
            return False

    def runfpga(self, timeout=5.0):
        """Start the FPGA VI and wait for confirmation from its process."""
        logger.debug("nifpga_session.run()")
        state = self.configuration["ni_state"]
        if state.status.started:
            return
        if not detector_uses_nifpga_control(self.configuration["detector_model"]):
            state.status.publish(started=True)
            return
        state.request.configure(run=True)
        if not state.wait_status("started", timeout=float(timeout), process=self.fpga_handle_process):
            raise TimeoutError(
                "The FPGA VI did not enter the running state within "
                f"{float(timeout):g} seconds."
            )

    def stop(self):
        """Stop the control process and close every NI FPGA session."""
        errors = []
        fifo_session = self.configuration.get("fifo_session")
        if fifo_session is not None:
            fifo_session.pause()

        try:
            self.configuration["ni_state"].request.configure(stop=True)
        except Exception as error:
            errors.append(error)
            logger.exception("Could not signal the FPGA control process to stop")

        process = self.fpga_handle_process
        self.fpga_handle_process = None
        if process is not None:
            try:
                process.join(timeout=5.0)
                if process.is_alive():
                    process.terminate()
                    process.join(timeout=2.0)
                if process.is_alive():
                    self.fpga_handle_process = process
                    raise RuntimeError("NI owner remains alive; retaining its IPC resources for shutdown retry")
            except Exception as error:
                errors.append(error)
                logger.exception("Could not stop the FPGA control process cleanly")
                if self.fpga_handle_process is process:
                    raise RuntimeError("Could not stop the NI owner safely") from error

        state = self.configuration["ni_state"]
        if state.status.error:
            errors.append(RuntimeError(state.status.error))
        for key in ("register_service", "register_configuration"):
            transport = self.configuration.pop(key, None)
            if transport is not None:
                transport.close()
        logger.debug("FPGA process and NI sessions stopped")
        if errors:
            raise RuntimeError(
                f"FPGA shutdown completed with {len(errors)} error(s)."
            ) from errors[0]

    def register_read(self, register, timeout=1000):
        if not detector_uses_nifpga_control(self.configuration["detector_model"]):
            initial_registers = self.configuration["initial_registers"]
            return {name: initial_registers.get(REGISTER_ALIASES.get(name, name))
                    for name in list(register)}

        return self.configuration["register_service"].request("read", list(register), timeout=timeout / 1000)

    def register_read_all(self, timeout=5000):
        """Read actual names through the NI owner; preserve historical timeout units (ms)."""
        if not detector_uses_nifpga_control(self.configuration["detector_model"]):
            return dict(self.configuration["initial_registers"])
        return self.configuration["register_service"].request("read_all", timeout=timeout / 1000)

    def register_write(self, register, data):
        try:
            self.register_write_checked(register, data)
        except Exception as e:
            print("ERROR:", register, data, e)

    def register_write_checked(self, register, data):
        """Write a register and propagate hardware failures to the caller."""
        if not detector_uses_nifpga_control(self.configuration["detector_model"]):
            self.configuration["initial_registers"].update(normalize_tag_registers({register: data}))
            return
        self.configuration["register_service"].request("write", [register, data])

    def set_fifo_chuck_size_digital(self, fifo_chuck_size_digital):
        logger.debug("%s %s", "set_fifo_chuck_size_digital", fifo_chuck_size_digital)
        self.configuration["ni_state"].request.configure(digital_chunk=int(fifo_chuck_size_digital))

    def set_fifo_chuck_size_analog(self, fifo_chuck_size_analog):
        logger.debug("%s %s", "set_fifo_chuck_size_analog", fifo_chuck_size_analog)
        self.configuration["ni_state"].request.configure(analog_chunk=int(fifo_chuck_size_analog))

    def set_list_fifos_to_read_continously(self, fifos=("stream_out_main",)):
        self.configuration["ni_state"].request.configure(fifos=fifos)

    def set_detector_model(self, detector_model=DETECTOR_SPAD_ARRAY):
        self.configuration["detector_model"] = normalize_detector_model(detector_model)

    def get_actual_fifo_depth(self):
        return self.configuration["ni_state"].status.actual_fifo_depth

    def get_actual_depth(self):
        return self.get_actual_fifo_depth()

import multiprocessing as mp
import queue
from ..worker_runtime import tune_worker_priority
from threading import Thread
import nifpga
from ...hardware.tag_clock import compatible_tag_registers
from brighteyes_mcs.logging_setup import logged_worker, logger
from time import sleep
from ..detectors.models import (
    DETECTOR_SPAD_ARRAY,
    detector_uses_nifpga_fifo,
    normalize_detector_model,
)

import os
import psutil

REQUIRED_FPGA_CONTROL_REGISTERS = frozenset(
    ("stop_command", "start_command", "debug_scan_fsm_status")
)


def validate_fpga_interface(available_registers, available_fifos, required_fifos):
    """Reject a bitfile that does not expose the interface used by the app."""
    missing_registers = sorted(
        REQUIRED_FPGA_CONTROL_REGISTERS.difference(available_registers)
    )
    missing_fifos = sorted(set(required_fifos).difference(available_fifos))
    if not missing_registers and not missing_fifos:
        return

    details = []
    if missing_registers:
        details.append("missing registers: " + ", ".join(missing_registers))
    if missing_fifos:
        details.append("missing DMA FIFOs: " + ", ".join(missing_fifos))
    raise RuntimeError(
        "The selected FPGA firmware is incompatible with BrightEyes-MCS ("
        + "; ".join(details)
        + ")."
    )



class FpgaHandleProcess(mp.Process):
    def __init__(self, configuration, debug=True, use_rust_fifo=True):
        super().__init__()

        logger.debug("NI FPGA control/FIFO process INIT")
        # debug("=> configuration", configuration)
        # for i in configuration:
        #     print("==", i, "==")
        #     print(configuration[i])
        self.configuration = {key: value for key, value in configuration.items() if key != "initial_registers"}
        self.timeout_fifos = self.configuration["timeout_fifos"]
        self.bitfile = self.configuration["bitfile"]
        self.ni_address = self.configuration["ni_address"]
        self.requested_fifo_depth = self.configuration["requested_fifo_depth"]
        self.state = self.configuration["ni_state"]
        self.fifo_session = self.configuration["fifo_session"]
        self.register_configuration = self.configuration["register_configuration"]
        self.register_service = self.configuration["register_service"]
        self.secondary_session = None
        self.detector_model = normalize_detector_model(
            self.configuration.get("detector_model", DETECTOR_SPAD_ARRAY)
        )
        if self._uses_nifpga_fifo():
            self.process_label = f"NI FPGA control + FIFO reader ({self.detector_model})"
        else:
            self.process_label = f"NI FPGA control only ({self.detector_model})"
        logger.debug(self.configuration)

        self.list_fifos = []
        self.fifo_element_remaining = {}

        self.nifpga_session = None
        self.use_rust_fifo = use_rust_fifo
        self.native_fifo_reader = None
        self.native_fifo_epoch = -1

        self.fpgarunning_internal = False
        logger.debug("%s %s", self.process_label, "INIT done")

        # self.rust_subprocess = None

    def loop_run_check(self):
        while not self._stopping():
            if self.state.request.run_requested and not self.fpgarunning_internal:
                self.nifpga_session.run()
                self.fpgarunning_internal = True
                self.state.status.publish(started=True)
                logger.debug("%s %s", self.process_label, "nifpga_session.run()")

            if self._uses_rust_fifo_reader() and self.fpgarunning_internal:
                self._update_native_streams()
            try:
                self.register_service.serve_once(self.nifpga_session, timeout=0.001)
            except queue.Empty:
                pass
        logger.debug("NI stop requested")

    def loop_fifoReadContinously(self):
        while not self._stopping():
            temp_list = self.state.request.selected_fifos()
            if self.fpgarunning_internal and len(temp_list) != 0 and self.fifo_session.publication_enabled():
                out_dict = {}
                for current_fifo in temp_list:
                    # with self.semaphore:
                    #     with self.queueFifoRead._rlock:
                    #         read_data = self.nifpga_session.fifos[current_fifo].read(0, 0)
                    #         if read_data.elements_remaining > 0:
                    # print("E ", read_data.elements_remaining)
                    if current_fifo == "stream_out_main":
                        chunk = self.state.request.digital_chunk
                    elif current_fifo == "stream_out_aux":
                        chunk = self.state.request.analog_chunk
                    else:
                        logger.debug("BUG")
                        chunk = self.state.request.digital_chunk
                    elements_to_be_read = (
                        self.fifo_element_remaining[current_fifo] // chunk
                    ) * chunk
                    # if elements_to_be_read > 0:
                    try:
                        read_data = self.nifpga_session.fifos[current_fifo].read(
                            elements_to_be_read, self.timeout_fifos
                        )
                        length = len(read_data.data)
                        self.fifo_element_remaining[
                            current_fifo
                        ] = read_data.elements_remaining

                        if length > 0:
                            out_dict[current_fifo] = [read_data.data, length]
                            self._publish_fifo_packet(out_dict)


                    except nifpga.FifoTimeoutError:
                        pass
            else:
                sleep(0.001)





    def _update_native_streams(self):
        from ..fifo import NativeStreamFifoReader
        manifest = self.fifo_session.manifest.snapshot()
        epoch = manifest["epoch"]
        wanted = manifest["publish_requested"]
        readers = wanted and self.fifo_session.readers_ready()
        if self.native_fifo_reader is not None and (
                epoch != self.native_fifo_epoch or not wanted or not readers):
            unexpected_disconnect = (wanted and epoch == self.native_fifo_epoch and not readers
                                     and not self.fifo_session.consumption_finished())
            self.native_fifo_reader.close()
            self.native_fifo_reader = None
            self.state.status.publish(fifo_epoch=-1)
            if unexpected_disconnect:
                raise RuntimeError("NI lossless stream consumer disconnected without completion")
        if self.native_fifo_reader is None:
            if not readers or epoch == self.native_fifo_epoch:
                return
            self.native_fifo_reader = NativeStreamFifoReader(
                self.bitfile, self.fifo_session.producer_channels(), self.state.request.digital_chunk,
                self.state.request.analog_chunk, self.requested_fifo_depth, self.ni_address)
            self.native_fifo_epoch = epoch
        if self.native_fifo_reader.readiness() and self.state.status.fifo_epoch != epoch:
            self.state.status.publish(fifo_epoch=epoch,
                                      actual_fifo_depth=self.native_fifo_reader.actual_depth())

    def _uses_nifpga_fifo(self):
        return detector_uses_nifpga_fifo(self.detector_model)

    def _publish_fifo_packet(self, packets):
        for fifo, (data, length) in packets.items():
            if length:
                try:
                    self.fifo_session.publish_packet(fifo, data[:length])
                except RuntimeError:
                    if self.fifo_session.manifest.publish_requested:
                        raise

    def _uses_rust_fifo_reader(self):
        return self._uses_nifpga_fifo() and self.use_rust_fifo

    def _worker_thread(self, function, *args):
        try:
            function(*args)
        except Exception as error:
            self.state.status.publish(error=f"NI worker transport failed: {error!r}", connected=False)
            logger.exception("NI acquisition thread failed")

    @logged_worker
    def run(self):
        try:
            self.initial_registers = self.register_configuration.receive(timeout=5.0)
            self._run_device()
        except Exception as error:
            self.state.status.publish(error=str(error) or repr(error), connected=False, ready=True)
            logger.exception("NI controller failed")
        finally:
            reader = self.native_fifo_reader
            if reader is not None:
                try:
                    reader.close()
                except Exception as error:
                    self.state.status.publish(error=f"NI shutdown failed: {error}")
                    logger.exception("Could not close NI FIFO reader")
            for session in (self.nifpga_session, self.secondary_session):
                if session is None:
                    continue
                for action in ("abort", "reset", "close"):
                    try:
                        getattr(session, action)()
                    except Exception as error:
                        self.state.status.publish(error=f"NI shutdown failed during {action}: {error}")
                        logger.exception("Could not %s NI session", action)
            self.state.status.publish(connected=False, started=False, stopped=True)
            self.register_configuration.close()
            self.register_service.close()

    def _run_device(self):
        # self.thread_check_parent = CheckParentAlive(self, self.stop_event, note="FpgaHandleProcess")

        p = psutil.Process(os.getpid())
        tune_worker_priority()
        logger.debug("%s %s %s %s", self.process_label, "RUN - PID:", os.getpid(), p.nice())

        if self._uses_rust_fifo_reader():
            from ..fifo import require_native_stream_support
            require_native_stream_support()
        logger.debug("nifpga.Session(self.bitfile, self.ni_address, no_run=True)")
        # print(self.configuration)
        try:
            if self.configuration.get("bitfile2") and self.configuration.get("ni_address2"):
                self.secondary_session = nifpga.Session(
                    bitfile=self.configuration["bitfile2"], resource=self.configuration["ni_address2"],
                    no_run=False, reset_if_last_session_on_exit=False)
                if self.secondary_session.fpga_vi_state != nifpga.FpgaViState.Running:
                    raise RuntimeError("FPGA2 NOT STARTED")
            self.nifpga_session = nifpga.Session(self.bitfile, self.ni_address, no_run=True)
            logger.debug("nifpga.Session(self.bitfile, self.ni_address, no_run=True) DONE!")
            available_registers = set(self.nifpga_session.registers.keys())
            available_fifos = set(self.nifpga_session.fifos.keys())
            required_fifos = (
                self.state.request.selected_fifos()
                if self._uses_nifpga_fifo()
                else []
            )
            validate_fpga_interface(
                available_registers,
                available_fifos,
                required_fifos,
            )
            initial_registers = compatible_tag_registers(
                dict(self.initial_registers), available_registers
            )
            self.state.status.publish(connected=True)

        except Exception as e:
            message = str(e) or repr(e)
            self.state.status.publish(error=message, connected=False, ready=True)
            logger.exception("FPGA initialization failed: %s", message)
            # Wake the parent handshake immediately so the GUI can report the
            # real error instead of waiting for an opaque timeout.

        if self.state.status.connected:



            if self._uses_nifpga_fifo():
                self.list_fifos[:] = list(self.nifpga_session.fifos.keys())
            else:
                self.list_fifos[:] = []
            self.list_registers = list(self.nifpga_session.registers.keys())

            if self._uses_nifpga_fifo():
                logger.debug("%s %s", "NI FPGA FIFOs available: ", self.list_fifos)
            else:
                logger.debug("%s %s", self.process_label, "FIFOs disabled")
            logger.debug("%s %s", "Registers: ", self.list_registers)

            # self.nifpga_session = nifpga.Session(self.bitfile, self.ni_address, no_run=True)

            self.nifpga_session.reset()

            if self._uses_nifpga_fifo():
                for fifo in self.list_fifos:
                    if not self.use_rust_fifo:
                        self.state.status.publish(actual_fifo_depth=self.nifpga_session.fifos[fifo].configure(
                            self.requested_fifo_depth
                        ))
                        self.nifpga_session.fifos[fifo].configure(self.requested_fifo_depth)
                        self.nifpga_session.fifos[fifo].start()
                    logger.debug("%s %s %s %s %s %s", "stream_out_main", fifo, "req:", self.requested_fifo_depth, "actual:", self.state.status.actual_fifo_depth)
                    self.fifo_element_remaining[fifo] = 0
            else:
                self.state.status.publish(actual_fifo_depth=0)
                self.fifo_element_remaining.clear()
                for register in ("stream_out_aux_enable", "stream_out_main_enable", "dfd_enable"):
                    if register in self.initial_registers:
                        self.initial_registers[register] = False
                        initial_registers[register] = False

            # debug(self.fifo_element_remaining)
            # Here we assume the configured depth is the same for all FIFOs.

            logger.debug("%s %s", self.process_label, "started")
            for register, value in initial_registers.items():
                try:
                    if value is not None:
                        self.nifpga_session.registers[register].write(value)
                    logger.debug("%s %s %s", "initial_registers: ", register, value)
                except Exception as e:
                    raise RuntimeError(f"Could not initialize FPGA register {register}: {e}") from e
            logger.debug("initial_registers done")

            # Output readers attach only in the preprocessing/RAW process.


            self.register_service.open_worker()
            self.state.status.publish(ready=True)
            logger.debug("ready to run")

            threads = [(Thread(target=self._worker_thread, args=(self.loop_run_check,)), "NI control and native stream lifecycle")]
            if self._uses_nifpga_fifo() and not self.use_rust_fifo:
                threads.append((Thread(target=self._worker_thread, args=(self.loop_fifoReadContinously,)), "Python FIFO reader"))

            for th, name in threads:
                th.start()
                logger.debug("%s %s", self.process_label, name + ".start()")

            while not self._stopping():
                sleep(0.01)

            logger.debug("NI stop requested; joining worker threads")

            for th, name in threads:
                th.join()
                logger.debug("%s %s", self.process_label, name + ".join()")

            logger.debug("NI stop requested; joining worker threads")


        self.fpgarunning_internal = False
        logger.debug("%s stopped", self.process_label)

    def _stopping(self):
        return self.state.request.stop_requested or bool(self.state.status.error)

    def stop(self):
        self.state.request.configure(stop=True)

    def terminate(self):
        self.stop()
        super().terminate()


class NiFpgaControlProcess(FpgaHandleProcess):
    """NI-FPGA register/control process, with FIFO reading enabled for SPAD data."""

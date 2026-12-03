"""Forward or batch numerical FIFO blocks without materializing Python integers."""

from brighteyes_mcs.logging_setup import logged_worker
import multiprocessing as mp
import queue
import numpy as np
from brighteyes_mcs.logging_setup import logger, set_debug

# from ...is_parent_alive import CheckParentAlive
import os
import time

class DataPreProcess(mp.Process):
    def __init__(
        self,
        receiver,
        output_streams,
        len_buffer=0,
        debug=False,
        use_rust_fifo=True,
        state=None,
        expected_words=None,
    ):
        super().__init__()
        self.daemon = True
        set_debug(debug)
        logger.debug("DataPreProcess INIT")
        self.receiver = receiver
        # self.shm_data = buffer

        self.index = 0
        # print("I",id(self.databuffer))
        from ....scientific_state import ScientificState
        self.state = state if state is not None else ScientificState()
        self.expected_words = dict(expected_words or {})

        self.output_streams = output_streams

        self.len_buffer = len_buffer
        self.timeout = 0 #0.1

    @logged_worker
    def run(self):
        try:
            self._forward()
        except Exception as error:
            self.state.preprocessing.publish(error=str(error)[:4096])
            raise
        finally:
            self.state.preprocessing.publish(done=True)

    def _forward(self):
        logger.debug("%s %s", "DataPreProcess RUN - PID:", os.getpid())
        # Capture must wait for the full lossless path, including scientific
        # initialization, rather than filling the input ring while it starts.
        deadline = time.monotonic() + 30
        while not all(self.output_streams[name].lifecycle.reader_pid and
                      self.output_streams[name].stream.statistics().readers
                      for name in self.receiver.active_fifos()):
            if self.state.request.cancel_preprocessing:
                return
            if time.monotonic() >= deadline:
                raise TimeoutError("Scientific stream consumers did not become ready before NI capture")
            time.sleep(0.005)
        self.receiver.open_readers()
        self.state.preprocessing.publish(ready=True)

        len_buffer = self.len_buffer
        timeout = self.timeout

        batch_blocks = {}
        pre_buffer_len = {}

        delta_time = {}
        time_stop = {}
        time_start = {}

        counter_total_len = {}

        # fifo_lists = []
        while not self.state.request.cancel_preprocessing:
            # databuffer = self.shm_data.get_numpy_handle()
            try:
                packet = self.receiver.receive_packet(timeout=0.01)
            except queue.Empty:
                packet = None
            if packet is not None:
                # debug(packet.keys())
                #fifo_name = list(packet.keys())[0]
                for fifo_name in packet.keys():
                    data, len_values = packet[fifo_name]
                    if fifo_name not in batch_blocks:
                        batch_blocks[fifo_name] = []
                        pre_buffer_len[fifo_name] = 0
                        counter_total_len[fifo_name] = 0
                        time_start[fifo_name] = time.time()
                        # fifo_lists.append(fifo_name)
                    # Keep owned numerical blocks. The usual no-buffer case can
                    # forward the received array directly into the output stream.
                    batch_blocks[fifo_name].append(data)
                    pre_buffer_len[fifo_name] += len_values
                    counter_total_len[fifo_name] += len_values

            # debug("fifo_lists", fifo_lists)
            # debug("batch_blocks", batch_blocks.keys())
            for fifo_name in batch_blocks.keys():
                time_stop[fifo_name] = time.time()
                delta_time[fifo_name] = time_stop[fifo_name] - time_start[fifo_name]
                # print(delta_time[fifo_name])
                if (
                    pre_buffer_len[fifo_name] > len_buffer
                    or delta_time[fifo_name] > timeout
                ) and (pre_buffer_len[fifo_name] > 0):
                    time_start[fifo_name] = time.time()
                    blocks = batch_blocks[fifo_name]
                    data_as_array = blocks[0] if len(blocks) == 1 else np.concatenate(blocks)

                    if not self.output_streams[fifo_name].send_block(data_as_array):
                        return
                    prefix = "main" if fifo_name == "stream_out_main" else "aux"
                    self.state.preprocessing.publish(**{
                        prefix+"_words": counter_total_len[fifo_name],
                        prefix+"_last_words": pre_buffer_len[fifo_name]})
                    batch_blocks[fifo_name] = []
                    pre_buffer_len[fifo_name] = 0
            if self.expected_words and all(counter_total_len.get(name, 0) >= count
                                           for name, count in self.expected_words.items()):
                self.receiver.finish_consumption()
                return

        logger.debug("%s %s", "counter_total_len ", counter_total_len)
        self.state.preprocessing.publish(done=True)
        logger.debug("%s %s", "DataPreProcess self.stop_event.clear() PID: ", os.getpid())
        return

    def stop(self):
        # databuffer = self.shm_data.get_numpy_handle()
        logger.debug("DataPreProcess STOP")
        self.state.request.cancel(preprocessing=True)
        for channel in self.output_streams.values():
            channel.cancel()
        # Worker failure can bypass the done notification. Bound process exit,
        # rather than waiting thousands of seconds on an acknowledgement.
        self.join(timeout=5)
        if self.is_alive():
            self.terminate()
            self.join(timeout=2)

    def terminate(self) -> None:
        logger.debug("DataPreProcess.terminate()")
        time.sleep(0.1)
        super().terminate()


class SpadDataPreProcess(DataPreProcess):
    """SPAD-named FIFO preprocessing worker."""


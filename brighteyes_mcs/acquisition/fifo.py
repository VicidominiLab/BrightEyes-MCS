import nifpga
import nifpga_fast_fifo_recv



def require_native_stream_support():
    if not hasattr(nifpga_fast_fifo_recv, "NifpgaFastFifoRecvStreamBox"):
        raise RuntimeError(
            "The Rust FIFO backend requires nifpga-fast-fifo-recv[streambox]>=0.103.0,<0.104 "
            "with SharedStream support and SharedBox 0.12.x. Install the published "
            "Windows wheel for Python 3.11-3.14, or build with --features streambox."
        )


class NativeStreamFifoReader:
    """One native sender per active FIFO and acquisition epoch; no Python relay."""

    def __init__(self, bitfile, channels, digital_chunk, analog_chunk, requested_depth,
                 ni_address, stream_timeout_ms=1000):
        require_native_stream_support()
        self.readers = {}
        self.closed = False
        metadata = nifpga.Bitfile(bitfile)
        try:
            for name, channel in channels.items():
                packet = digital_chunk if name == "stream_out_main" else analog_chunk
                block = min(requested_depth, channel.block_words)
                block = (block // packet) * packet
                if block < packet:
                    raise ValueError(f"NI FIFO {name} packet exceeds the available stream block capacity")
                reader = nifpga_fast_fifo_recv.NifpgaFastFifoRecvStreamBox(
                    bitfile, signature=metadata.signature, ni_address=ni_address,
                    run=False, close_on_reset=True, fifo=metadata.fifos[name].number,
                    dma_buffer_size=(50*requested_depth//8)*8,
                    fifo_reading_buffer=block, min_packet=packet,
                    delay_us=1 if name == "stream_out_main" else 20,
                    stream=channel.stream, stream_timeout_ms=stream_timeout_ms,
                )
                self.readers[name] = reader
                reader.thread_start()
        except BaseException:
            self.close()
            raise

    def readiness(self):
        states = [reader.get_status() for reader in self.readers.values()]
        for state in states:
            if state["last_error"]:
                raise RuntimeError(state["last_error"])
            if state["ended"]:
                raise RuntimeError("Native NI stream producer exited before acquisition stop")
        return bool(states) and all(state["fifo_ready"] for state in states)

    def actual_depth(self):
        return min((reader.get_status()["actual_fifo_depth"] for reader in self.readers.values()), default=0)

    def close(self):
        if self.closed:
            return
        errors = []
        for reader in self.readers.values():
            try:
                reader.thread_stop()
            except Exception as error:
                errors.append(error)
        self.closed = True
        if errors:
            raise RuntimeError("Could not close native NI stream producers") from errors[0]

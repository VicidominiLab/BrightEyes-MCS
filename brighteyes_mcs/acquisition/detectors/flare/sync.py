"""Flare 1.11 SYN1 configuration and capability negotiation."""

from dataclasses import asdict, dataclass

from . import v19


@dataclass(frozen=True)
class SyncSettings:
    sync_output_enable: int = 0
    sync_external_enable: int = 0
    scan_enable: int = 1
    sync_end_select: int = 7
    sync_polarity: int = 0
    sync_pixel_width_cycles: int = 1
    sync_line_width_cycles: int = 1
    sync_frame_width_cycles: int = 1

    def configuration(self, client):
        values = asdict(self)
        if (not v19.supported(client.firmware)
                or client.firmware.get("sync_io_supported") is not True
                or not set(values).union({"sync_capabilities"}).issubset(client.catalog)
                or client.read_register("sync_capabilities")["value"] != 0x53594E31):
            raise ValueError("Flare sync I/O requires firmware advertising the SYN1 capability")
        for key, value in values.items():
            low, high = (1, 0xffffffff) if key.endswith("_cycles") else (
                (0, 1) if key in ("scan_enable", "sync_external_enable") else (0, 7)
            )
            if type(value) is not int or not low <= value <= high:
                raise ValueError(f"Invalid Flare sync setting: {key}")
        if self.sync_external_enable:
            if self.scan_enable or self.sync_output_enable:
                raise ValueError("External capture requires disabled scanning and released sync pins")
        elif not self.scan_enable:
            raise ValueError("Flare needs internal or external timing")
        return values

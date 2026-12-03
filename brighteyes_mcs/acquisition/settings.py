"""Typed settings that describe a BrightEyes acquisition run."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping

from .detectors.flare.config import FlareSettings


@dataclass(frozen=True)
class ScanGeometry:
    pixels: int = 1
    lines: int = 1
    frames: int = 1
    repetitions: int = 1
    timebins_per_pixel: int = 1


@dataclass(frozen=True)
class DetectorConfig:
    model: str = "SPAD Array"
    channels: int = 25
    address: str = "RIO0"
    bitfile: str = ""
    pispad23_host: str = "127.0.0.1"
    pispad23_port: int = 9997
    flare: FlareSettings = field(default_factory=FlareSettings)


@dataclass(frozen=True)
class OutputConfig:
    filename: Path = Path("DEFAULT.h5")
    raw_stream: bool = False
    raw_files: Mapping[str, Path] = field(default_factory=dict)


@dataclass(frozen=True)
class AcquisitionConfig:
    geometry: ScanGeometry = field(default_factory=ScanGeometry)
    detector: DetectorConfig = field(default_factory=DetectorConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    legacy: Mapping[str, Any] = field(default_factory=dict, compare=False, repr=False)


@dataclass(frozen=True)
class ScanParameters:
    """Immutable runtime scan settings, independent from widgets and .cfg keys."""

    time_resolution_us: float
    clock_base_mhz: float
    timebins_per_pixel: int
    shape: tuple[int, int, int]
    repetitions: int
    span_um: tuple[float, float, float]
    calibration_um_per_volt: tuple[float, float, float]
    center_volts: tuple[float, float, float]
    extra_offset_volts: tuple[float, float, float]
    circular: bool
    circular_points: int
    circular_repetitions: int
    dummy_data: bool
    laser_sequence: tuple[int, ...]
    lasers_enabled: tuple[bool, bool, bool, bool]
    wait_laser_seconds: float
    wait_frame_seconds: float
    wait_first_only: bool
    slave_mode: bool
    slave_source: int
    spad_vr0: bool
    spad_vr1: bool
    snake_xy: bool
    snake_z: bool
    laser_debug: bool
    tag_registers: Mapping[str, Any]

    def registers(self):
        """Build the original register values and NumPy types without Qt."""
        import numpy as np

        steps = (
            np.asarray(self.span_um)
            / np.asarray(self.calibration_um_per_volt)
            / np.asarray(self.shape)
        )
        offsets = np.asarray(
            [
                center - (0.5 * span / calibration) + extra
                for center, span, calibration, extra in zip(
                    self.center_volts,
                    self.span_um,
                    self.calibration_um_per_volt,
                    self.extra_offset_volts,
                    strict=True,
                )
            ]
        )
        return {
            "time_bin_dwell_cycles": int(self.time_resolution_us * self.clock_base_mhz),
            "max_time_bins_per_pixel": int(self.timebins_per_pixel),
            **self.tag_registers,
            "wait_laser_startup_cycles": int(self.wait_laser_seconds * 40e6),
            "wait_post_frame_cycles": int(self.wait_frame_seconds * 40e6),
            "wait_laser_first_time_only_enable": self.wait_first_only,
            "max_circular_point": self.circular_points,
            "max_circular_repetition": self.circular_repetitions,
            "circular_scan_enable": self.circular,
            "dummy_data_enable": self.dummy_data,
            "laser_excitation_sequence": list(self.laser_sequence) + [0] * 12,
            "slave_mode_external_source_selector": self.slave_source,
            "slave_mode_enable": self.slave_mode,
            "spad_vr0_enable": self.spad_vr0,
            "spad_vr1_enable": self.spad_vr1,
            "xy_snake_scan_enable": self.snake_xy,
            "z_snake_scan_enable": self.snake_z,
            "dfd_laser_sync_debug_enable": self.laser_debug,
            "axis_calibration_volts_per_step": steps,
            "axis_start_offset_volts": offsets,
            "max_pixel": self.shape[0],
            "max_line": self.shape[1],
            "max_frame": self.shape[2],
            "max_repetition": self.repetitions + 1,
            **{
                f"laser_{index}_enable": enabled
                for index, enabled in enumerate(self.lasers_enabled, 1)
            },
            "dfd_trigger_selector": 5,
        }

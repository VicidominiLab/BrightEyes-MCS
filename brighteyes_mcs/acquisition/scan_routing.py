"""Resolve the selected scan and acquisition roles without touching hardware."""

from dataclasses import dataclass

from .detectors.models import (
    DETECTOR_DISABLED, detector_uses_flare, detector_uses_pispad23,
    detector_uses_spad_pipeline, normalize_detector_model,
)

SCANNERS = {"ni": "NI FPGA", "flare": "Kria Flare", "external": "External scanner"}
NI_PIXEL_SOURCE = 2


@dataclass(frozen=True)
class ScanRouting:
    scanner: str
    detector: str
    linked: bool

    @classmethod
    def resolve(cls, detector, linked=True, scanner=None):
        detector = normalize_detector_model(detector)
        default = "flare" if detector_uses_flare(detector) else "ni"
        scanner = default if linked else scanner
        if scanner not in SCANNERS:
            raise ValueError(f"Unknown scan controller: {scanner}")
        return cls(scanner, detector, linked)

    @property
    def scan_only_flare(self):
        return self.scanner == "flare" and self.detector == DETECTOR_DISABLED

    @property
    def external_flare(self):
        return self.scanner == "external" and detector_uses_flare(self.detector)

    @property
    def external_pi(self):
        return self.scanner == "external" and detector_uses_pispad23(self.detector)

    @property
    def flare_pi(self):
        return self.scanner == "flare" and detector_uses_pispad23(self.detector)

    @property
    def external_ni(self):
        return self.scanner == "external" and detector_uses_spad_pipeline(self.detector)

    @property
    def flare_ni(self):
        return self.scanner == "flare" and detector_uses_spad_pipeline(self.detector)

    @property
    def ni_pixel(self):
        return self.external_ni or self.flare_ni

    @property
    def unavailable(self):
        flare_detector = detector_uses_flare(self.detector)
        if self.scan_only_flare or self.external_flare or self.external_pi or self.ni_pixel or self.flare_pi:
            return ""
        if self.scanner == "external" and self.detector == DETECTOR_DISABLED:
            return "The external scanner runs independently. No detector capture is selected."
        if (self.scanner == "flare" and flare_detector) or (self.scanner == "ni" and not flare_detector):
            return ""
        if self.scanner == "ni" and flare_detector:
            return (
                "MCS cannot yet start NI and arm Flare in one run. "
                "If you control the wired NI scanner separately, select External scanner and arm Flare first."
            )
        return (
            "MCS cannot yet coordinate this scanner and detector in one run. "
            "If you control the wired scanner separately, select External scanner and arm the detector first."
        )

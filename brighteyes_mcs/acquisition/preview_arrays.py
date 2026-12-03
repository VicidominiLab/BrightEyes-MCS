"""Allocate local scientific accumulators and GUI preview caches."""

from __future__ import annotations

import numpy as np


class PreviewArrays:
    def __init__(self):
        self.arrays = {}

    def allocate_preview(
        self, *, dim_x, dim_y, dim_z, detector_dim, autocorrelation_maxx, trace_bins, dfd_bins,
        trace_dtype=np.int64,
    ):
        self.arrays = {
            "shared_autocorrelation": np.zeros([2, autocorrelation_maxx], dtype=float),
            "shared_trace": np.zeros([2, trace_bins], dtype=trace_dtype),
            "shared_trace_dfd": np.zeros([3, dfd_bins], dtype=np.int64),
            "shared_image_xy_rgb": np.zeros([dim_y, dim_x, 3], dtype=np.int64),
            "shared_image_xy_hcl": np.zeros([dim_y, dim_x, 3], dtype=np.float64),
            "shared_image_xy": np.zeros([dim_y, dim_x], dtype=np.int64),
            "shared_image_xz": np.zeros([dim_z, dim_x], dtype=np.int64),
            "shared_image_zy": np.zeros([dim_y, dim_z], dtype=np.int64),
            "shared_fingerprint": np.zeros([6, detector_dim, detector_dim], dtype=np.uint64),
            "shared_fingerprint_mask": np.zeros([detector_dim * detector_dim], dtype=np.uint8),
        }
        self.arrays["shared_fingerprint_mask"][:] = np.ones(
            detector_dim * detector_dim, dtype=np.uint8
        )
        return dict(self.arrays)

    def disabled_preview(self):
        self.arrays = {
            name: None
            for name in (
                "shared_autocorrelation",
                "shared_trace",
                "shared_trace_dfd",
                "shared_image_xy_rgb",
                "shared_image_xy_hcl",
                "shared_image_xy",
                "shared_image_xz",
                "shared_image_zy",
                "shared_fingerprint",
                "shared_fingerprint_mask",
            )
        }
        return dict(self.arrays)

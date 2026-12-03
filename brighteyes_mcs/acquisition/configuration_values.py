"""Normalize low-frequency configuration values for bounded CBOR documents."""

import os

import numpy as np


def configuration_value(value):
    """NI array registers accept native sequences; keep integers exact.

    This is for configuration/register metadata. Acquisition arrays retain their
    numerical SharedStream payloads and do not pass through this conversion.
    """
    if isinstance(value, os.PathLike):
        return os.fspath(value)
    if isinstance(value, np.ndarray):
        if value.dtype.kind not in "biuf":
            raise TypeError("Configuration arrays must contain real numerical or boolean values")
        return configuration_value(value.tolist())
    if isinstance(value, np.generic):
        native = value.item()
        if isinstance(native, np.generic):
            raise TypeError(f"Unsupported configuration scalar dtype: {value.dtype}")
        return configuration_value(native)
    if isinstance(value, dict):
        return {configuration_value(key): configuration_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [configuration_value(item) for item in value]
    return value

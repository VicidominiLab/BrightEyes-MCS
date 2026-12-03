"""Block previews retain exact sums and projection selection after extraction."""

from types import SimpleNamespace

import numpy as np
import pytest

from brighteyes_mcs.acquisition.workers.scientific_images import update_digital_preview


@pytest.mark.parametrize("selection", [0, "Sum"])
@pytest.mark.parametrize("accumulate", [False, True])
def test_scalar_preview_retains_repeated_pixels_and_orthogonal_slices(selection, accumulate):
    # Two samples revisit one pixel; the third belongs to a different Z slice.
    coordinates = tuple(np.array(values) for values in (
        [0, 1, 0], [1, 1, 2], [1, 1, 0], [0, 0, 1],
    ))
    counts = np.zeros((3, 27), dtype=np.uint64)
    counts[:, 0] = [11, 13, 17]
    worker = SimpleNamespace(
        spad_channels=25, gap_digital_in_sample=3, shape=(3, 2, 2),
        spad_channel_sum_buffer=np.array([23, 29, 31], dtype=np.uint64),
        accumulate_preview_photons=accumulate, clk_multiplier=1,
        activate_show_preview=True, active_autocorrelation=False, activate_trace=False,
        image_xy=np.full((2, 3), 7, dtype=np.int64),
        image_zy=np.full((2, 2), 7, dtype=np.int64),
        image_xz=np.full((2, 3), 7, dtype=np.int64),
    )
    update_digital_preview(
        worker, counts, coordinates, selection,
        {"lifetime_channel": -1, "estimator": "phasor"}, None, None,
    )
    prior = 7 if accumulate else 0
    first, second = (24, 17) if selection == 0 else (52, 31)
    assert worker.image_xy[1, 1] == prior + first
    assert worker.image_xy[0, 2] == prior + second
    assert worker.image_zy[1, 0] == prior + first
    assert worker.image_xz[0, 1] == prior + first
    # Samples outside the central orthogonal slice leave those pixels intact.
    assert worker.image_zy[0, 1] == 7
    assert worker.image_xz[1, 2] == 7

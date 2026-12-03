"""Vectorized coordinate decoding, aggregation and lifetime color conversion."""

import numpy as np

from ..lifetime import flim_map_to_hcl


def decode_pointer_list(
    pointer_start,
    gap,
    timebinsPerPixel,
    shape,
    snake_walk_xy=False,
    snake_walk_z=False,
    clk_multiplier=1,
    delay=0,
):
    """
    Decode pointer indices into list_b_digital, list_x_digital, list_y_digital, list_z_digital, list_rep_digital.

    Parameters
    ----------
    pointer_start : int
        Starting pointer index.
    gap : int
        Number of elements to decode.
    timebinsPerPixel : int
        Number of time bins per pixel.
    shape : tuple
        (X, Y, Z) dimensions.
    snake_walk_xy : bool
        Whether to apply XY snake walk.
    snake_walk_z : bool
        Whether to apply Z snake walk.

    Returns
    -------
    tuple of np.ndarray
        (list_b_digital, list_x_digital, list_y_digital, list_z_digital, list_rep_digital)
    """

    # Pointer decoding expands each FIFO packet into per-sample coordinates; this
    # scales linearly with timebins and is one of the dominant vectorized costs.
    list_pointer = np.arange(pointer_start, pointer_start + gap)
    list_pointer_shifted = list_pointer + (delay * timebinsPerPixel)
    list_pixel = list_pointer_shifted // timebinsPerPixel
    list_b_digital = list_pointer_shifted % timebinsPerPixel
    if clk_multiplier != 1:
        list_b_digital = list_b_digital % (timebinsPerPixel // clk_multiplier)
    list_x_digital = list_pixel % shape[0]
    list_y_digital = (list_pixel // shape[0]) % shape[1]

    if snake_walk_xy:
        list_x_digital = list_x_digital + (list_y_digital % 2) * (
            -2 * list_x_digital + shape[0] - 1
        )

    list_z_digital = list_pixel // (shape[0] * shape[1])
    list_rep_digital = list_z_digital // shape[2]

    if snake_walk_z:
        list_z_digital = (
            list_z_digital + (list_rep_digital % 2) * (-2 * list_z_digital + shape[2] - 1)
        ) % shape[2]
    else:
        list_z_digital = list_z_digital % shape[2]

    return list_b_digital, list_x_digital, list_y_digital, list_z_digital, list_rep_digital


def build_pointer_frame_lookup(
    timebinsPerPixel, shape, snake_walk_xy=False, snake_walk_z=False, clk_multiplier=1
):
    """
    Precompute one frame worth of decoded pointer coordinates.
    """
    samples_per_frame = int(timebinsPerPixel) * int(shape[0]) * int(shape[1]) * int(shape[2])
    return decode_pointer_list(
        0,
        samples_per_frame,
        timebinsPerPixel,
        shape,
        snake_walk_xy=snake_walk_xy,
        snake_walk_z=snake_walk_z,
        clk_multiplier=clk_multiplier,
    )


def aggregate_samples_by_pixel(
    pointer_start,
    gap,
    timebinsPerPixel,
    shape,
    values,
    frame_lookup=None,
    snake_walk_xy=False,
    snake_walk_z=False,
    clk_multiplier=1,
    delay=0,
    need_z=True,
):
    """
    Collapse consecutive time-bin samples into per-pixel sums.
    """
    values = np.asarray(values)
    if gap <= 0 or values.shape[0] == 0:
        empty = np.empty(0, dtype=np.int32)
        grouped_shape = (0,) + values.shape[1:]
        return empty, empty, empty, empty, np.empty(grouped_shape, dtype=values.dtype)

    list_b, list_x, list_y, list_z, list_rep = decode_pointer_list(
        pointer_start,
        gap,
        timebinsPerPixel,
        shape,
        snake_walk_xy=snake_walk_xy,
        snake_walk_z=snake_walk_z,
        clk_multiplier=clk_multiplier,
        delay=delay,
    )

    coordinates = np.stack((list_rep, list_z, list_y, list_x), axis=1)
    group_start_mask = np.empty(gap, dtype=bool)
    group_start_mask[0] = True
    group_start_mask[1:] = np.any(coordinates[1:] != coordinates[:-1], axis=1)
    group_starts = np.nonzero(group_start_mask)[0]

    grouped = np.add.reduceat(values, group_starts, axis=0).astype(values.dtype, copy=False)
    grouped_z = list_z[group_starts] if need_z else np.zeros(group_starts.shape[0], dtype=np.int32)

    return (
        list_x[group_starts].astype(np.int32, copy=False),
        list_y[group_starts].astype(np.int32, copy=False),
        grouped_z.astype(np.int32, copy=False),
        list_rep[group_starts].astype(np.int32, copy=False),
        grouped,
    )


def circular_mean_std(weights):
    """
    Compute circular mean and two circular std estimates for histogram weights.
    """
    w = np.asarray(weights, dtype=float)
    n = w.shape[-1]

    total = np.sum(w, axis=-1)
    k = np.arange(n, dtype=float)
    theta = 2.0 * np.pi * k / n

    C = np.sum(w * np.cos(theta), axis=-1)
    S = np.sum(w * np.sin(theta), axis=-1)

    theta_mean = np.arctan2(S, C)
    theta_mean = np.where(theta_mean < 0, theta_mean + 2.0 * np.pi, theta_mean)
    mean_bin = n * theta_mean / (2.0 * np.pi)

    R = np.zeros_like(total, dtype=float)
    positive = total > 0
    R[positive] = np.hypot(C[positive], S[positive]) / total[positive]
    R = np.clip(R, 1e-15, 1.0)

    std_circ = (n / (2.0 * np.pi)) * np.sqrt(-2.0 * np.log(R))

    d = (k - mean_bin[..., None] + n / 2.0) % n - n / 2.0
    var_wrap = np.zeros_like(total, dtype=float)
    var_wrap[positive] = np.sum(w[positive] * d[positive] ** 2, axis=-1) / total[positive]
    std_wrap = np.sqrt(var_wrap)

    return mean_bin, std_circ, std_wrap, R


def _lab_f_inv(t):
    delta = 6.0 / 29.0
    return np.where(
        t > delta,
        t**3,
        3.0 * (delta**2) * (t - 4.0 / 29.0),
    )


def lch_to_srgb(lightness, c, h):
    """
    Convert CIE LCh(ab) values to sRGB.
    """
    angle = 2.0 * np.pi * h
    a = c * np.cos(angle)
    b = c * np.sin(angle)

    fy = (lightness + 16.0) / 116.0
    fx = fy + a / 500.0
    fz = fy - b / 200.0

    # D65 reference white
    Xn = 95.047
    Yn = 100.0
    Zn = 108.883

    X = Xn * _lab_f_inv(fx) / 100.0
    Y = Yn * _lab_f_inv(fy) / 100.0
    Z = Zn * _lab_f_inv(fz) / 100.0

    r_lin = 3.2406 * X - 1.5372 * Y - 0.4986 * Z
    g_lin = -0.9689 * X + 1.8758 * Y + 0.0415 * Z
    b_lin = 0.0557 * X - 0.2040 * Y + 1.0570 * Z

    rgb_lin = np.stack([r_lin, g_lin, b_lin], axis=-1)

    threshold = 0.0031308
    rgb = np.where(
        rgb_lin <= threshold,
        12.92 * rgb_lin,
        1.055 * np.power(np.clip(rgb_lin, 0.0, None), 1.0 / 2.4) - 0.055,
    )
    return np.clip(rgb, 0.0, 1.0)


def flim_render_hcl(
    tau, brightness, quality, valid, tau_min, tau_max, log_brightness=True, alpha=1.0
):
    """
    Convert lifetime parameters into RGB visualization using HCL/LCh.
    """
    h, c, lightness = flim_map_to_hcl(
        tau, brightness, quality, valid, tau_min, tau_max, log_brightness, alpha
    )
    return lch_to_srgb(lightness, c, h)


def accumulate_unordered_sum_4d(dst, list_y, list_x, list_b, values):
    """
    Faster replacement for np.add.at(dst, (y, x, b), values) with integer-safe accumulation.
    Works with unordered indices and repeated coordinates by grouping equal (y,x,b).
    """
    if values.size == 0:
        return

    # Group equal coordinates once and perform a single indexed accumulation per
    # unique voxel; this is much cheaper than repeated np.add.at on dense data.
    shape_x = dst.shape[1]
    shape_b = dst.shape[2]

    lin = (list_y.astype(np.int64) * shape_x + list_x.astype(np.int64)) * shape_b + list_b.astype(
        np.int64
    )

    order = np.argsort(lin, kind="mergesort")
    lin_sorted = lin[order]
    values_sorted = values[order]

    group_start_mask = np.empty(lin_sorted.shape[0], dtype=bool)
    group_start_mask[0] = True
    group_start_mask[1:] = lin_sorted[1:] != lin_sorted[:-1]
    group_starts = np.nonzero(group_start_mask)[0]

    grouped_values = np.add.reduceat(values_sorted, group_starts, axis=0)
    lin_unique = lin_sorted[group_starts]

    flat = dst.reshape(-1, dst.shape[-1])
    flat[lin_unique] += grouped_values

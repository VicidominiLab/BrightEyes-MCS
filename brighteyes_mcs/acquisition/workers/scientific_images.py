"""Block-level preview accumulation with worker-owned NumPy arrays."""

import numpy as np

from ..lifetime import flim_parameters_from_3samples, flim_map_to_hcl
from .scientific_frames import update_trace


def update_digital_preview(
    worker, counts, coordinates, selected_channel, options, correlator, temporal_binner
):
    """Accumulate one decoded block without copying its numerical payload."""
    buffer_up_to_gap_digital = counts
    list_b_digital, list_x_digital, list_y_digital, list_z_digital = coordinates
    spad_channels = worker.spad_channels
    accumulate_preview_photons = worker.accumulate_preview_photons
    clk_multiplier = worker.clk_multiplier
    lifetime_channel = None if options["lifetime_channel"] == -1 else options["lifetime_channel"]
    lifetime_estimator = options["estimator"]
    lifetime_view = isinstance(selected_channel, str) and selected_channel.startswith(
        ("LIFETIME", "COLOR_LIFETIME", "QUALITY", "RGBDFD")
    )
    if isinstance(selected_channel, int):
        if selected_channel < spad_channels + 2:
            update_scalar_products(
                worker, counts[:, selected_channel], coordinates, correlator, temporal_binner
            )
        return
    if selected_channel.startswith("Sum"):
        update_scalar_products(
            worker,
            worker.spad_channel_sum_buffer[: worker.gap_digital_in_sample],
            coordinates,
            correlator,
            temporal_binner,
        )
        return
    if selected_channel.startswith("RGB") or selected_channel.startswith(
        (
            "COLOR_LIFETIME",
            "LIFETIME_HCL",
            "LIFETIME_HSV",
            "LIFETIME_HSL",
            "LIFETIME",
            "QUALITY",
        )
    ):
        preview_counts = worker.spad_channel_sum_buffer[: worker.gap_digital_in_sample]
        if lifetime_view and lifetime_channel is not None:
            preview_counts = buffer_up_to_gap_digital[:, lifetime_channel]
        if selected_channel.startswith("RGB "):
            if worker.activate_show_preview:
                channelA = int(selected_channel.split(" ")[1])
                channelB = int(selected_channel.split(" ")[2])
                channelC = int(selected_channel.split(" ")[3])

                if not accumulate_preview_photons:
                    worker.image_xy_rgb[list_y_digital, list_x_digital, 0] = 0
                if not accumulate_preview_photons:
                    worker.image_xy_rgb[list_y_digital, list_x_digital, 1] = 0
                if not accumulate_preview_photons:
                    worker.image_xy_rgb[list_y_digital, list_x_digital, 2] = 0

                np.add.at(
                    worker.image_xy_rgb[:, :, 0],
                    (list_y_digital, list_x_digital),
                    buffer_up_to_gap_digital[:, channelA],
                )
                np.add.at(
                    worker.image_xy_rgb[:, :, 1],
                    (list_y_digital, list_x_digital),
                    buffer_up_to_gap_digital[:, channelB],
                )
                np.add.at(
                    worker.image_xy_rgb[:, :, 2],
                    (list_y_digital, list_x_digital),
                    buffer_up_to_gap_digital[:, channelC],
                )

        if selected_channel.startswith("RGB2"):
            if worker.activate_show_preview:
                if not accumulate_preview_photons:
                    worker.image_xy_rgb[list_y_digital, list_x_digital, 0] = 0
                if not accumulate_preview_photons:
                    worker.image_xy_rgb[list_y_digital, list_x_digital, 1] = 0
                if not accumulate_preview_photons:
                    worker.image_xy_rgb[list_y_digital, list_x_digital, 2] = 0

                if worker.spad_channel_sum_buffer.shape[0] > 2:
                    np.add.at(
                        worker.image_xy_rgb[:, :, 0],
                        (list_y_digital[::3], list_x_digital[::3]),
                        worker.spad_channel_sum_buffer[: worker.gap_digital_in_sample : 3],
                    )

                    np.add.at(
                        worker.image_xy_rgb[:, :, 1],
                        (list_y_digital[1::3], list_x_digital[1::3]),
                        worker.spad_channel_sum_buffer[1 : worker.gap_digital_in_sample : 3],
                    )

                    np.add.at(
                        worker.image_xy_rgb[:, :, 2],
                        (list_y_digital[2::3], list_x_digital[2::3]),
                        worker.spad_channel_sum_buffer[2 : worker.gap_digital_in_sample : 3],
                    )

        if selected_channel.startswith("RGB3"):
            if not accumulate_preview_photons:
                worker.image_xy_rgb[list_y_digital, list_x_digital, 0] = 0
            if not accumulate_preview_photons:
                worker.image_xy_rgb[list_y_digital, list_x_digital, 1] = 0
            if not accumulate_preview_photons:
                worker.image_xy_rgb[list_y_digital, list_x_digital, 2] = 0
            if worker.spad_channel_sum_buffer.shape[0] > 2:
                np.add.at(
                    worker.image_xy_rgb[:, :, 0],
                    (list_y_digital[::3], list_x_digital[::3]),
                    worker.spad_channel_sum_buffer[: worker.gap_digital_in_sample : 3],
                )

                np.add.at(
                    worker.image_xy_rgb[:, :, 1],
                    (list_y_digital[1::3], list_x_digital[1::3]),
                    worker.spad_channel_sum_buffer[1 : worker.gap_digital_in_sample : 3],
                )

                np.add.at(
                    worker.image_xy_rgb[:, :, 2],
                    (list_y_digital[2::3], list_x_digital[2::3]),
                    worker.spad_channel_sum_buffer[2 : worker.gap_digital_in_sample : 3],
                )

        if selected_channel.startswith("RGBDFD"):
            if not accumulate_preview_photons:
                worker.image_xy_rgb[list_y_digital, list_x_digital, 0] = 0
            if not accumulate_preview_photons:
                worker.image_xy_rgb[list_y_digital, list_x_digital, 1] = 0
            if not accumulate_preview_photons:
                worker.image_xy_rgb[list_y_digital, list_x_digital, 2] = 0

            tparts = 3
            tbins = worker.timebinsPerPixel
            gbins = tbins // tparts

            if worker.spad_channel_sum_buffer.shape[0] > 2:
                cond0 = list_b_digital < gbins

                np.add.at(
                    worker.image_xy_rgb[:, :, 0],
                    (list_y_digital[::][cond0], list_x_digital[::][cond0]),
                    preview_counts[cond0],
                )

                cond0 = (list_b_digital >= gbins) & (list_b_digital < 2 * gbins)

                np.add.at(
                    worker.image_xy_rgb[:, :, 1],
                    (list_y_digital[::][cond0], list_x_digital[::][cond0]),
                    preview_counts[cond0],
                )

                cond0 = list_b_digital >= 2 * gbins

                np.add.at(
                    worker.image_xy_rgb[:, :, 2],
                    (list_y_digital[::][cond0], list_x_digital[::][cond0]),
                    preview_counts[cond0],
                )

        if selected_channel.startswith(
            (
                "COLOR_LIFETIME",
                "LIFETIME_HCL",
                "LIFETIME_HSV",
                "LIFETIME_HSL",
                "LIFETIME",
                "QUALITY",
            )
        ):
            tparts = 3
            tbins = max(worker.timebinsPerPixel // max(clk_multiplier, 1), 1)
            gbins = max(tbins // tparts, 1)

            if not accumulate_preview_photons:
                worker.image_xy_rgb[list_y_digital, list_x_digital, 0] = 0
            if not accumulate_preview_photons:
                worker.image_xy_rgb[list_y_digital, list_x_digital, 1] = 0
            if not accumulate_preview_photons:
                worker.image_xy_rgb[list_y_digital, list_x_digital, 2] = 0

            cond0 = list_b_digital < gbins
            np.add.at(
                worker.image_xy_rgb[:, :, 0],
                (list_y_digital[cond0], list_x_digital[cond0]),
                preview_counts[cond0],
            )

            cond0 = (list_b_digital >= gbins) & (list_b_digital < 2 * gbins)
            np.add.at(
                worker.image_xy_rgb[:, :, 1],
                (list_y_digital[cond0], list_x_digital[cond0]),
                preview_counts[cond0],
            )

            cond0 = list_b_digital >= 2 * gbins
            np.add.at(
                worker.image_xy_rgb[:, :, 2],
                (list_y_digital[cond0], list_x_digital[cond0]),
                preview_counts[cond0],
            )

            touched_pixels = np.unique(
                np.stack([list_y_digital, list_x_digital], axis=1),
                axis=0,
            )
            yy = touched_pixels[:, 0]
            xx = touched_pixels[:, 1]

            d1 = worker.image_xy_rgb[:, :, 0][yy, xx].astype(np.float64)
            d2 = worker.image_xy_rgb[:, :, 1][yy, xx].astype(np.float64)
            d3 = worker.image_xy_rgb[:, :, 2][yy, xx].astype(np.float64)
            chunk_lengths = np.array(
                [gbins, gbins, max(tbins - 2 * gbins, 1)],
                dtype=float,
            )
            chunk_starts = np.array([0.0, float(gbins), float(2 * gbins)], dtype=float)
            sample_idx = chunk_starts + 0.5 * np.maximum(chunk_lengths - 1.0, 0.0)

            T_cycle = 1.0 / (max(float(worker.dfd_cycle_mhz), 1e-12) * max(clk_multiplier, 1))
            peak_idx = options["peak_index"]
            if peak_idx is not None and peak_idx < 0:
                peak_idx = None
            tau, brightness, quality, valid = flim_parameters_from_3samples(
                d1,
                d2,
                d3,
                T_cycle=T_cycle,
                sample_idx=sample_idx,
                peak_idx=peak_idx,
                total_bins=worker.DFD_nbins,
                method=lifetime_estimator,
                window_lengths=chunk_lengths,
            )
            h, c, lightness = flim_map_to_hcl(
                tau,
                brightness,
                quality,
                valid,
                tau_min=0.0,
                tau_max=1.0,
            )
            worker.image_xy_rgb[yy, xx, 0] = 0
            worker.image_xy_rgb[yy, xx, 1] = 0
            worker.image_xy_rgb[yy, xx, 2] = 0

            worker.image_xy_hcl[yy, xx, 0] = h
            worker.image_xy_hcl[yy, xx, 1] = c
            worker.image_xy_hcl[yy, xx, 2] = lightness

        if worker.active_autocorrelation:
            correlator.add(preview_counts)
            worker.autocorrelation[1, :] = correlator.get_correlation_normalized()
        if worker.activate_trace:
            update_trace(
                worker,
                temporal_binner,
                preview_counts,
                list_b_digital,
            )


def update_scalar_products(worker, values, coordinates, correlator, temporal_binner):
    """Update scalar projections, correlation and trace for one selected source."""
    list_b_digital, list_x_digital, list_y_digital, list_z_digital = coordinates
    accumulate_preview_photons = worker.accumulate_preview_photons
    if worker.activate_show_preview:
        if not accumulate_preview_photons:
            worker.image_xy[list_y_digital, list_x_digital] = 0
        np.add.at(
            worker.image_xy,
            (list_y_digital, list_x_digital),
            values,
        )

        cond_x_central = list_x_digital == (worker.shape[0] // 2)

        if not accumulate_preview_photons:
            worker.image_zy[list_y_digital[cond_x_central], list_z_digital[cond_x_central]] = 0
        np.add.at(
            worker.image_zy,
            (list_y_digital[cond_x_central], list_z_digital[cond_x_central]),
            values[cond_x_central],
        )

        cond_y_central = list_y_digital == (worker.shape[1] // 2)

        if not accumulate_preview_photons:
            worker.image_xz[list_z_digital[cond_y_central], list_x_digital[cond_y_central]] = 0
        np.add.at(
            worker.image_xz,
            (list_z_digital[cond_y_central], list_x_digital[cond_y_central]),
            values[cond_y_central],
        )

    if worker.active_autocorrelation:
        correlator.add(values)
        worker.autocorrelation[1, :] = correlator.get_correlation_normalized()
    if worker.activate_trace:
        update_trace(
            worker,
            temporal_binner,
            values,
            list_b_digital,
        )


"""Evaluate sensitivity of emission peaks to profile geometry."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from compare_registered import load_registered

from inspect_profile_geometry import (
    profile_coordinates,
    bilinear_sample,
    PROFILE_LENGTH_ARCSEC,
    POSITION_ANGLE_DEG,
)

from extract_profiles import normalize_profile

from measure_profile_peaks import (
    measure_peaks,
    DEFAULT_SIGMA,
)


ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data" / "refined"
OUTPUT_DIR = ROOT / "data" / "profiles"

ANGLE_OFFSETS = (-2.0, 0.0, 2.0)

PERPENDICULAR_STEPS = (-2, -1, 0, 1, 2)

FILTERS = ("Halpha", "OIII")


def main():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    images = {}

    for name in FILTERS:

        path = DATA_DIR / f"{name}_refined.fits"

        images[name] = load_registered(path)

    reference_wcs = images["Halpha"][3]

    nominal_distance, _, _ = profile_coordinates(
        reference_wcs
    )

    spacing = float(
        np.median(np.diff(nominal_distance))
    )

    rows = []

    print("Profile geometry sensitivity validation")
    print("=" * 75)

    print(f"Nominal PA: {POSITION_ANGLE_DEG:.4f} deg")
    print(f"Profile length: {PROFILE_LENGTH_ARCSEC:.3f} arcsec")
    print(f"Sample spacing: {spacing:.6f} arcsec")
    print(f"Smoothing sigma: {DEFAULT_SIGMA:.1f} samples")

    print()

    for angle_offset in ANGLE_OFFSETS:

        for step in PERPENDICULAR_STEPS:

            angle = POSITION_ANGLE_DEG + angle_offset

            displacement = step * spacing

            distance, x, y = profile_coordinates(
                reference_wcs,
                length_arcsec=PROFILE_LENGTH_ARCSEC,
                position_angle_deg=angle,
                perpendicular_offset_arcsec=displacement,
                samples=nominal_distance.size,
            )

            measurements = {}

            for name in FILTERS:

                data, footprint, _, _ = images[name]

                raw = bilinear_sample(
                    data,
                    footprint,
                    x,
                    y,
                )

                coverage = (
                    100 * np.count_nonzero(np.isfinite(raw))
                    / raw.size
                )

                background, _, normalized = normalize_profile(
                    raw
                )

                first, second, _ = measure_peaks(
                    distance,
                    normalized,
                    sigma=DEFAULT_SIGMA,
                )

                first_position = float(distance[first])

                second_position = float(distance[second])

                measurements[name] = {
                    "coverage": coverage,
                    "background": background,
                    "first": first_position,
                    "second": second_position,
                    "separation": (
                        second_position - first_position
                    ),
                }

            halpha = measurements["Halpha"]
            oiii = measurements["OIII"]

            difference = (
                halpha["separation"]
                - oiii["separation"]
            )

            first_offset = (
                oiii["first"]
                - halpha["first"]
            )

            second_offset = (
                oiii["second"]
                - halpha["second"]
            )

            rows.append({
                "angle_offset_deg": angle_offset,
                "position_angle_deg": f"{angle:.4f}",
                "perpendicular_steps": step,
                "perpendicular_offset_arcsec": f"{displacement:.6f}",
                "profile_length_arcsec": f"{distance[-1]:.6f}",
                "smoothing_sigma_samples": DEFAULT_SIGMA,
                "halpha_coverage_percent": f"{halpha['coverage']:.6f}",
                "oiii_coverage_percent": f"{oiii['coverage']:.6f}",
                "halpha_first_peak_arcsec": f"{halpha['first']:.6f}",
                "halpha_second_peak_arcsec": f"{halpha['second']:.6f}",
                "halpha_separation_arcsec": f"{halpha['separation']:.6f}",
                "oiii_first_peak_arcsec": f"{oiii['first']:.6f}",
                "oiii_second_peak_arcsec": f"{oiii['second']:.6f}",
                "oiii_separation_arcsec": f"{oiii['separation']:.6f}",
                "first_peak_offset_arcsec": f"{first_offset:.6f}",
                "second_peak_offset_arcsec": f"{second_offset:.6f}",
                "separation_difference_arcsec": f"{difference:.6f}",
            })

            print(
                f"PA offset={angle_offset:+4.1f} deg | "
                f"Shift={step:+2d} | "
                f"Halpha={halpha['separation']:7.3f} | "
                f"OIII={oiii['separation']:7.3f} | "
                f"Difference={difference:+7.3f} arcsec"
            )

    halpha_values = np.array([
        float(row["halpha_separation_arcsec"])
        for row in rows
    ])

    oiii_values = np.array([
        float(row["oiii_separation_arcsec"])
        for row in rows
    ])

    differences = np.array([
        float(row["separation_difference_arcsec"])
        for row in rows
    ])

    print("\nGeometry sensitivity summary")
    print("=" * 75)

    print(f"Configurations evaluated: {len(rows)}")

    print(
        f"Halpha separation range: "
        f"{halpha_values.min():.3f} to "
        f"{halpha_values.max():.3f} arcsec"
    )

    print(
        f"OIII separation range: "
        f"{oiii_values.min():.3f} to "
        f"{oiii_values.max():.3f} arcsec"
    )

    print(
        f"Separation difference range: "
        f"{differences.min():.3f} to "
        f"{differences.max():.3f} arcsec"
    )

    print(
        f"Median separation difference: "
        f"{np.median(differences):.3f} arcsec"
    )

    positive = int(
        np.count_nonzero(differences > 0)
    )

    print(
        f"Halpha separation greater than OIII: "
        f"{positive}/{len(rows)} configurations"
    )

    # Save numerical geometry measurements.

    csv_path = OUTPUT_DIR / "profile_geometry_validation.csv"

    with csv_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys()),
            lineterminator="\n",
        )

        writer.writeheader()
        writer.writerows(rows)

    # Visualize geometry sensitivity.

    fig, axes = plt.subplots(
        2,
        1,
        figsize=(10, 8),
        sharex=True,
        constrained_layout=True,
    )

    colors = {
        -2.0: "royalblue",
        0.0: "black",
        2.0: "darkorange",
    }

    for angle_offset in ANGLE_OFFSETS:

        subset = [
            row for row in rows
            if row["angle_offset_deg"] == angle_offset
        ]

        offsets = [
            float(row["perpendicular_offset_arcsec"])
            for row in subset
        ]

        halpha_separations = [
            float(row["halpha_separation_arcsec"])
            for row in subset
        ]

        oiii_separations = [
            float(row["oiii_separation_arcsec"])
            for row in subset
        ]

        delta = [
            float(row["separation_difference_arcsec"])
            for row in subset
        ]

        color = colors[angle_offset]

        axes[0].plot(
            offsets,
            halpha_separations,
            marker="o",
            color=color,
            label=f"Halpha, PA {angle_offset:+.0f} deg",
        )

        axes[0].plot(
            offsets,
            oiii_separations,
            marker="s",
            linestyle="--",
            color=color,
            label=f"OIII, PA {angle_offset:+.0f} deg",
        )

        axes[1].plot(
            offsets,
            delta,
            marker="o",
            color=color,
            label=f"PA offset {angle_offset:+.0f} deg",
        )

    axes[0].set_title("Emission peak separations")

    axes[0].set_ylabel("Peak separation (arcsec)")

    axes[1].set_title("Inter-filter separation difference")

    axes[1].set_ylabel(
        "Halpha - OIII (arcsec)"
    )

    axes[1].set_xlabel(
        "Perpendicular profile displacement (arcsec)"
    )

    axes[1].axhline(
        0,
        color="gray",
        linestyle=":",
        linewidth=1,
    )

    for ax in axes:

        ax.axvline(
            0,
            color="gray",
            linestyle=":",
            linewidth=1,
        )

        ax.grid(alpha=0.2)
        ax.legend(fontsize=8)

    fig.suptitle(
        "Messier 76: Profile Geometry Sensitivity",
        fontsize=15,
    )

    figure_path = OUTPUT_DIR / "profile_geometry_validation.png"

    fig.savefig(
        figure_path,
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    print(f"\nCreated: {csv_path.name}")
    print(f"Created: {figure_path.name}")
    print("Profile geometry sensitivity validation complete.")


if __name__ == "__main__":
    main()

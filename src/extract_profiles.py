
"""Extract common long-axis narrowband intensity profiles."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from analyze_observations import LABELS
from compare_registered import load_registered
from inspect_profile_geometry import (
    profile_coordinates,
    bilinear_sample,
)


ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data" / "refined"
OUTPUT_DIR = ROOT / "data" / "profiles"

FILTERS = ("Halpha", "OIII")

COLORS = {
    "Halpha": "firebrick",
    "OIII": "teal",
}

BACKGROUND_FRACTION = 0.15


def normalize_profile(
    values,
    background_fraction=BACKGROUND_FRACTION,
):
    """Estimate background and normalize a spatial profile."""

    values = np.asarray(values, dtype=float)

    if values.ndim != 1 or values.size < 10:
        raise ValueError(
            "Profile must be one-dimensional with at least 10 samples."
        )

    if not np.all(np.isfinite(values)):
        raise ValueError("Profile contains invalid samples.")

    if not 0 < background_fraction < 0.5:
        raise ValueError("Invalid background fraction.")

    n = max(1, int(values.size * background_fraction))

    background_samples = np.concatenate(
        (values[:n], values[-n:])
    )

    background = float(np.median(background_samples))

    corrected = values - background

    maximum = float(np.max(corrected))

    if maximum <= 0:
        raise ValueError(
            "Profile has no positive background-subtracted peak."
        )

    normalized = corrected / maximum

    return background, corrected, normalized


def main():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    images = {}

    for name in FILTERS:

        path = DATA_DIR / f"{name}_refined.fits"

        images[name] = load_registered(path)

    reference_wcs = images["Halpha"][3]

    distance, x, y = profile_coordinates(reference_wcs)

    profiles = {}

    print("Long-axis intensity profile extraction")
    print("=" * 55)

    print(f"Profile length: {distance[-1]:.3f} arcsec")
    print(f"Number of samples: {distance.size}")
    print(
        f"Background fraction per end: "
        f"{BACKGROUND_FRACTION:.0%}"
    )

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

        background, corrected, normalized = normalize_profile(raw)

        profiles[name] = {
            "raw": raw,
            "corrected": corrected,
            "normalized": normalized,
            "background": background,
        }

        print(f"\nFilter: {name}")
        print(f"Coverage: {coverage:.2f}%")
        print(f"Estimated background: {background:.6f}")
        print(f"Raw maximum: {np.max(raw):.6f}")
        print(f"Corrected maximum: {np.max(corrected):.6f}")
        print(f"Normalized maximum: {np.max(normalized):.6f}")

    # Save numerical profiles.

    csv_path = OUTPUT_DIR / "long_axis_profiles.csv"

    with csv_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.writer(file, lineterminator="\n")

        writer.writerow([
            "distance_arcsec",
            "x_pixels",
            "y_pixels",
            "halpha_raw",
            "halpha_corrected",
            "halpha_normalized",
            "oiii_raw",
            "oiii_corrected",
            "oiii_normalized",
        ])

        for i in range(distance.size):

            writer.writerow([
                f"{distance[i]:.10f}",
                f"{x[i]:.10f}",
                f"{y[i]:.10f}",
                f"{profiles['Halpha']['raw'][i]:.10f}",
                f"{profiles['Halpha']['corrected'][i]:.10f}",
                f"{profiles['Halpha']['normalized'][i]:.10f}",
                f"{profiles['OIII']['raw'][i]:.10f}",
                f"{profiles['OIII']['corrected'][i]:.10f}",
                f"{profiles['OIII']['normalized'][i]:.10f}",
            ])

    # Generate scientific comparison figure.

    fig, axes = plt.subplots(
        3,
        1,
        figsize=(11, 10),
        sharex=True,
        constrained_layout=True,
    )

    panels = [
        ("raw", "Original pixel values", "Pixel value"),
        (
            "corrected",
            "Background-subtracted profiles",
            "Corrected pixel value",
        ),
        (
            "normalized",
            "Independently normalized profiles",
            "Normalized intensity",
        ),
    ]

    center = distance[-1] / 2

    n = max(1, int(distance.size * BACKGROUND_FRACTION))

    for ax, (key, title, ylabel) in zip(axes, panels):

        for name in FILTERS:

            ax.plot(
                distance,
                profiles[name][key],
                color=COLORS[name],
                linewidth=1.4,
                label=LABELS[name],
            )

        ax.axvline(
            center,
            color="gray",
            linestyle="--",
            linewidth=1,
            label="Profile midpoint",
        )

        ax.axvspan(
            distance[0],
            distance[n - 1],
            color="gray",
            alpha=0.12,
        )

        ax.axvspan(
            distance[-n],
            distance[-1],
            color="gray",
            alpha=0.12,
        )

        ax.set_title(title)
        ax.set_ylabel(ylabel)
        ax.grid(alpha=0.2)
        ax.legend(loc="upper right")

    axes[1].axhline(0, color="gray", linewidth=0.8)
    axes[2].axhline(0, color="gray", linewidth=0.8)

    axes[-1].set_xlabel(
        "Distance along common long axis (arcsec)"
    )

    fig.suptitle(
        "Messier 76: Narrowband Long-Axis Intensity Profiles",
        fontsize=15,
    )

    figure_path = OUTPUT_DIR / "long_axis_profiles.png"

    fig.savefig(
        figure_path,
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    print(f"\nCreated: {csv_path.name}")
    print(f"Created: {figure_path.name}")
    print("Long-axis intensity profile extraction complete.")


if __name__ == "__main__":
    main()

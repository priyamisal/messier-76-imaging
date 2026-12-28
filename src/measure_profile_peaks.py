
"""Measure narrowband emission peak positions and separations."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks

from analyze_observations import LABELS
from extract_profiles import BACKGROUND_FRACTION


ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data" / "profiles"

FILTERS = ("Halpha", "OIII")

COLORS = {
    "Halpha": "firebrick",
    "OIII": "teal",
}

DEFAULT_SIGMA = 1.5

SMOOTHING_SIGMAS = (0.0, 1.0, 1.5, 2.0)

MIN_PROMINENCE = 0.05


def measure_peaks(
    distance,
    profile,
    sigma=DEFAULT_SIGMA,
):
    """Identify the dominant peak in each profile half."""

    distance = np.asarray(distance, dtype=float)
    profile = np.asarray(profile, dtype=float)

    if distance.ndim != 1 or profile.ndim != 1:
        raise ValueError("Inputs must be one-dimensional.")

    if distance.size != profile.size or distance.size < 10:
        raise ValueError("Invalid profile dimensions.")

    if not np.all(np.isfinite(distance)):
        raise ValueError("Invalid distance coordinates.")

    if not np.all(np.isfinite(profile)):
        raise ValueError("Invalid profile values.")

    if not np.all(np.diff(distance) > 0):
        raise ValueError("Distance must increase monotonically.")

    if not np.isfinite(sigma) or sigma < 0:
        raise ValueError("Invalid smoothing sigma.")

    if sigma == 0:

        smoothed = profile.copy()

    else:

        smoothed = gaussian_filter1d(
            profile,
            sigma=sigma,
            mode="nearest",
        )

    candidates, _ = find_peaks(
        smoothed,
        prominence=MIN_PROMINENCE,
    )

    midpoint = (
        distance[0] + distance[-1]
    ) / 2

    n = max(
        1,
        int(profile.size * BACKGROUND_FRACTION),
    )

    candidates = candidates[
        (candidates >= n)
        & (candidates < profile.size - n)
    ]

    first_candidates = candidates[
        distance[candidates] < midpoint
    ]

    second_candidates = candidates[
        distance[candidates] > midpoint
    ]

    if first_candidates.size == 0:
        raise ValueError("No first-half peak detected.")

    if second_candidates.size == 0:
        raise ValueError("No second-half peak detected.")

    first_index = first_candidates[
        np.argmax(smoothed[first_candidates])
    ]

    second_index = second_candidates[
        np.argmax(smoothed[second_candidates])
    ]

    return first_index, second_index, smoothed


def main():

    input_path = DATA_DIR / "long_axis_profiles.csv"

    data = np.genfromtxt(
        input_path,
        delimiter=",",
        names=True,
    )

    distance = data["distance_arcsec"]

    profiles = {
        "Halpha": data["halpha_normalized"],
        "OIII": data["oiii_normalized"],
    }

    spacing = float(np.median(np.diff(distance)))

    rows = []
    nominal = {}

    print("Narrowband emission peak measurements")
    print("=" * 55)

    print(f"Sample spacing: {spacing:.3f} arcsec")

    print(
        f"Nominal smoothing sigma: "
        f"{DEFAULT_SIGMA:.1f} samples"
    )

    print(
        f"Nominal angular sigma: "
        f"{DEFAULT_SIGMA * spacing:.3f} arcsec"
    )

    print(f"Minimum peak prominence: {MIN_PROMINENCE:.2f}")

    for name in FILTERS:

        profile = profiles[name]

        print(f"\nFilter: {name}")
        print("-" * 45)

        separations = []

        for sigma in SMOOTHING_SIGMAS:

            first, second, smoothed = measure_peaks(
                distance,
                profile,
                sigma=sigma,
            )

            first_position = float(distance[first])
            second_position = float(distance[second])

            separation = second_position - first_position

            separations.append(separation)

            rows.append({
                "filter": name,
                "smoothing_sigma_samples": f"{sigma:.1f}",
                "smoothing_sigma_arcsec": f"{sigma * spacing:.6f}",
                "first_peak_arcsec": f"{first_position:.6f}",
                "second_peak_arcsec": f"{second_position:.6f}",
                "peak_separation_arcsec": f"{separation:.6f}",
                "first_peak_normalized": f"{smoothed[first]:.6f}",
                "second_peak_normalized": f"{smoothed[second]:.6f}",
            })

            print(
                f"Sigma={sigma:3.1f} | "
                f"First={first_position:7.3f} | "
                f"Second={second_position:7.3f} | "
                f"Separation={separation:7.3f} arcsec"
            )

            if sigma == DEFAULT_SIGMA:

                nominal[name] = {
                    "first": first_position,
                    "second": second_position,
                    "separation": separation,
                    "first_index": first,
                    "second_index": second,
                    "smoothed": smoothed,
                }

        print(
            f"Separation range across smoothing choices: "
            f"{min(separations):.3f} to "
            f"{max(separations):.3f} arcsec"
        )

    # Compare nominal measurements between filters.

    first_offset = (
        nominal["OIII"]["first"]
        - nominal["Halpha"]["first"]
    )

    second_offset = (
        nominal["OIII"]["second"]
        - nominal["Halpha"]["second"]
    )

    separation_difference = (
        nominal["Halpha"]["separation"]
        - nominal["OIII"]["separation"]
    )

    print("\nNominal inter-filter comparison")
    print("=" * 55)

    print(
        f"First peak offset ([O III] - Halpha): "
        f"{first_offset:+.3f} arcsec"
    )

    print(
        f"Second peak offset ([O III] - Halpha): "
        f"{second_offset:+.3f} arcsec"
    )

    print(
        f"Separation difference (Halpha - [O III]): "
        f"{separation_difference:+.3f} arcsec"
    )

    # Save peak measurements.

    csv_path = DATA_DIR / "profile_peak_measurements.csv"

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

    # Plot nominal peak measurements.

    fig, axes = plt.subplots(
        2,
        1,
        figsize=(11, 8),
        sharex=True,
        sharey=True,
        constrained_layout=True,
    )

    midpoint = (
        distance[0] + distance[-1]
    ) / 2

    for ax, name in zip(axes, FILTERS):

        result = nominal[name]

        smoothed = result["smoothed"]

        first = result["first_index"]
        second = result["second_index"]

        ax.plot(
            distance,
            profiles[name],
            color=COLORS[name],
            alpha=0.35,
            linewidth=1,
            label="Original normalized profile",
        )

        ax.plot(
            distance,
            smoothed,
            color=COLORS[name],
            linewidth=2,
            label="Gaussian-smoothed profile",
        )

        ax.scatter(
            distance[[first, second]],
            smoothed[[first, second]],
            color="black",
            s=45,
            zorder=5,
            label="Detected emission peaks",
        )

        for index in (first, second):

            ax.axvline(
                distance[index],
                color="gray",
                linestyle=":",
                linewidth=1,
            )

        ax.axvline(
            midpoint,
            color="gray",
            linestyle="--",
            linewidth=1,
        )

        ax.set_title(
            f"{LABELS[name]} | "
            f"Peak separation = "
            f"{result['separation']:.3f} arcsec"
        )

        ax.set_ylabel("Normalized intensity")
        ax.grid(alpha=0.2)
        ax.legend(loc="upper right")

    axes[-1].set_xlabel(
        "Distance along common long axis (arcsec)"
    )

    fig.suptitle(
        "Messier 76: Narrowband Emission Peak Measurements\n"
        f"Gaussian smoothing sigma = {DEFAULT_SIGMA} samples",
        fontsize=14,
    )

    figure_path = DATA_DIR / "profile_peak_measurements.png"

    fig.savefig(
        figure_path,
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    print(f"\nCreated: {csv_path.name}")
    print(f"Created: {figure_path.name}")
    print("Emission peak measurements complete.")


if __name__ == "__main__":
    main()


"""Create narrowband bicolor composites of Messier 76."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from compare_registered import (
    load_registered,
    crop_bounds,
)


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "refined"
OUTPUT_DIR = ROOT / "data" / "composites"

FILTERS = ("Halpha", "OIII")
STRETCHES = ("linear", "log", "asinh")


def stretch_channel(data, lower, upper, method):
    """Normalize an image channel and apply a display stretch."""

    if not np.isfinite(lower) or not np.isfinite(upper):
        raise ValueError("Invalid display limits.")

    if upper <= lower:
        raise ValueError("Upper limit must exceed lower limit.")

    normalized = np.clip(
        (data - lower) / (upper - lower),
        0.0,
        1.0,
    )

    if method == "linear":
        stretched = normalized

    elif method == "log":
        stretched = (
            np.log1p(100.0 * normalized)
            / np.log1p(100.0)
        )

    elif method == "asinh":
        stretched = (
            np.arcsinh(10.0 * normalized)
            / np.arcsinh(10.0)
        )

    else:
        raise ValueError(f"Unknown stretch method: {method}")

    return np.clip(stretched, 0.0, 1.0)


def make_bicolor(halpha, oiii, valid):
    """Assign H-alpha to red and [O III] to cyan."""

    if (
        halpha.shape != oiii.shape
        or halpha.shape != valid.shape
    ):
        raise ValueError("Composite input shapes do not match.")

    rgb = np.stack([
        halpha,
        oiii,
        oiii,
    ], axis=-1)

    rgb = np.where(
        valid[..., None],
        rgb,
        0.0,
    )

    if not np.all(np.isfinite(rgb)):
        raise ValueError("Nonfinite RGB values detected.")

    return np.clip(rgb, 0.0, 1.0)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    frames = {
        name: load_registered(
            DATA_DIR / f"{name}_refined.fits"
        )
        for name in FILTERS
    }

    reference_data, _, _, reference_wcs = frames["Halpha"]

    x0, x1, y0, y1 = crop_bounds(
        reference_data.shape,
        reference_wcs,
    )

    crops = {}
    common_valid = np.ones(
        (y1 - y0, x1 - x0),
        dtype=bool,
    )

    for name in FILTERS:
        data, footprint, _, _ = frames[name]

        if data.shape != reference_data.shape:
            raise ValueError(f"Image shape mismatch: {name}")

        crop = data[y0:y1, x0:x1]

        crop_footprint = footprint[y0:y1, x0:x1]

        common_valid &= (
            (crop_footprint > 0)
            & np.isfinite(crop)
        )

        crops[name] = crop

    if not np.any(common_valid):
        raise ValueError("No common valid target pixels.")

    coverage = 100.0 * np.mean(common_valid)

    print(f"Common target coverage: {coverage:.2f}%")

    limits = {}
    rows = []

    for name in FILTERS:
        lower, upper = np.percentile(
            crops[name][common_valid],
            [50, 99.8],
        )

        limits[name] = (
            float(lower),
            float(upper),
        )

        rows.append({
            "filter": name,
            "lower_percentile": 50.0,
            "upper_percentile": 99.8,
            "lower_limit": float(lower),
            "upper_limit": float(upper),
        })

        print(
            f"{name:8s} | "
            f"Lower: {lower:.3f} | "
            f"Upper: {upper:.3f}"
        )

    composites = {}

    for method in STRETCHES:
        channels = {}

        for name in FILTERS:
            lower, upper = limits[name]

            channels[name] = stretch_channel(
                crops[name],
                lower,
                upper,
                method,
            )

        composites[method] = make_bicolor(
            channels["Halpha"],
            channels["OIII"],
            common_valid,
        )

    fig, axes = plt.subplots(
        1,
        3,
        figsize=(12, 4),
        layout="constrained",
    )

    for ax, method in zip(axes, STRETCHES):
        ax.imshow(
            composites[method],
            origin="lower",
            interpolation="nearest",
        )

        ax.set_title(method.capitalize())
        ax.set_axis_off()

    fig.suptitle(
        "Messier 76: Narrowband Bicolor Composition\n"
        "Independent P50-P99.8 channel scaling",
        fontsize=13,
    )

    comparison_path = (
        OUTPUT_DIR / "color_stretch_comparison.png"
    )

    fig.savefig(
        comparison_path,
        dpi=300,
    )

    plt.close(fig)

    composite_path = (
        OUTPUT_DIR / "m76_narrowband_bicolor.png"
    )

    plt.imsave(
        composite_path,
        composites["asinh"],
        origin="lower",
    )

    csv_path = (
        OUTPUT_DIR / "composite_display_limits.csv"
    )

    with csv_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0]),
            lineterminator="\n",
        )

        writer.writeheader()
        writer.writerows(rows)

    print(f"\nCreated: {comparison_path.name}")
    print(f"Created: {composite_path.name}")
    print(f"Created: {csv_path.name}")
    print("Narrowband color composition complete.")


if __name__ == "__main__":
    main()

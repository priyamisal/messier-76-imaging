
"""Analyze native narrowband observations of Messier 76."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from astropy.io import fits

from build_inventory import EXPECTED_FILES


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "observations"
OUTPUT_DIR = ROOT / "data" / "diagnostics"

LABELS = {
    "Halpha": r"H$\alpha$",
    "OIII": "[O III]",
}


def calculate_statistics(data):
    """Calculate statistics for finite image pixels."""

    valid = data[np.isfinite(data)]

    if valid.size == 0:
        raise ValueError("Image contains no finite pixels.")

    median = np.median(valid)

    return {
        "width_pixels": data.shape[1],
        "height_pixels": data.shape[0],
        "finite_pixels": valid.size,
        "finite_fraction": valid.size / data.size,
        "minimum": float(np.min(valid)),
        "maximum": float(np.max(valid)),
        "mean": float(np.mean(valid)),
        "median": float(median),
        "standard_deviation": float(np.std(valid)),
        "median_absolute_deviation": float(
            np.median(np.abs(valid - median))
        ),
        "p01": float(np.percentile(valid, 1)),
        "p50": float(np.percentile(valid, 50)),
        "p99": float(np.percentile(valid, 99)),
        "p99_8": float(np.percentile(valid, 99.8)),
    }


def stretch_image(data, lower, upper):
    """Apply an asinh stretch for visualization only."""

    if not np.isfinite(lower) or not np.isfinite(upper):
        raise ValueError("Invalid display limits.")

    if upper <= lower:
        raise ValueError("Upper display limit must exceed lower limit.")

    normalized = np.clip(
        (data - lower) / (upper - lower),
        0.0,
        1.0,
    )

    stretched = np.arcsinh(10.0 * normalized) / np.arcsinh(10.0)

    return np.where(
        np.isfinite(data),
        np.clip(stretched, 0.0, 1.0),
        np.nan,
    )


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    rows = []

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(12, 6),
        layout="constrained",
    )

    for ax, (filename, name) in zip(axes, EXPECTED_FILES.items()):
        path = DATA_DIR / filename

        data = np.asarray(
            fits.getdata(path),
            dtype=np.float64,
        )

        if data.ndim != 2:
            raise ValueError(f"Expected a 2D image: {filename}")

        stats = calculate_statistics(data)

        rows.append({
            "filter": name,
            "filename": filename,
            **stats,
        })

        display = stretch_image(
            data,
            stats["p50"],
            stats["p99_8"],
        )

        ax.imshow(
            display,
            origin="lower",
            cmap="gray",
            vmin=0,
            vmax=1,
            interpolation="nearest",
        )

        ax.set_title(LABELS[name])
        ax.set_xlabel("Native X (pixels)")
        ax.set_ylabel("Native Y (pixels)")

        print(f"\nFilter: {name}")
        print(f"Shape: {data.shape}")
        print(f"Finite coverage: {100 * stats['finite_fraction']:.2f}%")
        print(f"Minimum: {stats['minimum']:.3f}")
        print(f"Maximum: {stats['maximum']:.3f}")
        print(f"Median: {stats['median']:.3f}")
        print(f"Standard deviation: {stats['standard_deviation']:.3f}")
        print(f"Display lower limit: {stats['p50']:.3f}")
        print(f"Display upper limit: {stats['p99_8']:.3f}")

    fig.suptitle(
        "Messier 76: Native Narrowband Observations\n"
        "Independent P50-P99.8 asinh display scaling",
        fontsize=14,
    )

    figure_path = OUTPUT_DIR / "native_filter_comparison.png"

    fig.savefig(figure_path, dpi=200)
    plt.close(fig)

    csv_path = OUTPUT_DIR / "image_statistics.csv"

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

    print(f"\nCreated: {csv_path.name}")
    print(f"Created: {figure_path.name}")
    print("Native observation analysis complete.")


if __name__ == "__main__":
    main()

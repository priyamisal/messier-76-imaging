
"""Quantitatively validate narrowband stellar alignment."""

import csv
from pathlib import Path

import numpy as np
from astropy.stats import sigma_clipped_stats
from astropy.wcs.utils import proj_plane_pixel_scales
from photutils.detection import DAOStarFinder
from scipy.spatial import cKDTree

from compare_registered import (
    load_registered,
    TARGET_CENTER,
)


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "registered"
OUTPUT_DIR = ROOT / "data" / "diagnostics"

FWHM = 3.5
DETECTION_SIGMA = 5.0
MATCH_RADIUS = 4.0
EDGE_MARGIN = 20
NEBULA_EXCLUSION_RADIUS = 160.0
MIN_MATCHES = 15


def detect_sources(data, valid):
    """Detect stellar sources in valid image regions."""

    if not np.any(valid):
        raise ValueError("No valid pixels available.")

    _, median, std = sigma_clipped_stats(
        data[valid],
        sigma=3.0,
        maxiters=5,
    )

    if not np.isfinite(std) or std <= 0:
        raise ValueError("Invalid background noise estimate.")

    work = np.where(
        valid,
        data - median,
        0.0,
    )

    finder = DAOStarFinder(
        fwhm=FWHM,
        threshold=DETECTION_SIGMA * std,
        exclude_border=True,
    )

    sources = finder(work, mask=~valid)

    if sources is None or len(sources) == 0:
        raise RuntimeError("No stellar sources detected.")

    # Support centroid column naming across Photutils versions.
    x_key = (
        "x_centroid"
        if "x_centroid" in sources.colnames
        else "xcentroid"
    )

    y_key = (
        "y_centroid"
        if "y_centroid" in sources.colnames
        else "ycentroid"
    )

    positions = np.column_stack([
        np.asarray(sources[x_key], dtype=float),
        np.asarray(sources[y_key], dtype=float),
    ])

    positions = positions[
        np.all(np.isfinite(positions), axis=1)
    ]

    order = np.lexsort(
        (positions[:, 0], positions[:, 1])
    )

    return positions[order]


def match_sources(reference, moving):
    """Match mutual nearest-neighbor stellar positions."""

    if len(reference) == 0 or len(moving) == 0:
        raise ValueError("Cannot match empty source catalogs.")

    moving_tree = cKDTree(moving)
    reference_tree = cKDTree(reference)

    distances, moving_indices = moving_tree.query(reference)

    _, reference_indices = reference_tree.query(moving)

    matches = []

    for index, moving_index in enumerate(moving_indices):
        if (
            distances[index] <= MATCH_RADIUS
            and reference_indices[moving_index] == index
        ):
            matches.append((index, moving_index))

    return np.asarray(matches, dtype=int).reshape(-1, 2)


def rms_residual(offsets):
    """Calculate the radial RMS positional residual."""

    if len(offsets) == 0:
        raise ValueError("No positional offsets supplied.")

    return float(
        np.sqrt(
            np.mean(
                np.sum(offsets**2, axis=1)
            )
        )
    )


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    reference_data, reference_footprint, _, wcs = load_registered(
        DATA_DIR / "Halpha_registered.fits"
    )

    moving_data, moving_footprint, _, _ = load_registered(
        DATA_DIR / "OIII_registered.fits"
    )

    if moving_data.shape != reference_data.shape:
        raise ValueError("Registered image shapes do not match.")

    valid = (
        (reference_footprint > 0)
        & (moving_footprint > 0)
        & np.isfinite(reference_data)
        & np.isfinite(moving_data)
    )

    height, width = reference_data.shape

    yy, xx = np.ogrid[:height, :width]

    target_x, target_y = wcs.world_to_pixel(TARGET_CENTER)

    valid &= (
        (xx - target_x)**2 + (yy - target_y)**2
        > NEBULA_EXCLUSION_RADIUS**2
    )

    valid[:EDGE_MARGIN, :] = False
    valid[-EDGE_MARGIN:, :] = False
    valid[:, :EDGE_MARGIN] = False
    valid[:, -EDGE_MARGIN:] = False

    reference_sources = detect_sources(
        reference_data,
        valid,
    )

    moving_sources = detect_sources(
        moving_data,
        valid,
    )

    print(f"Halpha: {len(reference_sources)} detected sources")
    print(f"OIII:   {len(moving_sources)} detected sources")

    matches = match_sources(
        reference_sources,
        moving_sources,
    )

    if len(matches) < MIN_MATCHES:
        raise RuntimeError(
            f"Insufficient stellar matches: {len(matches)}"
        )

    reference_positions = reference_sources[matches[:, 0]]
    moving_positions = moving_sources[matches[:, 1]]

    offsets = moving_positions - reference_positions

    residuals = np.linalg.norm(
        offsets,
        axis=1,
    )

    pixel_scale = float(
        np.mean(proj_plane_pixel_scales(wcs)) * 3600
    )

    rms = rms_residual(offsets)

    summary = {
        "filter": "OIII",
        "reference_sources": len(reference_sources),
        "detected_sources": len(moving_sources),
        "matched_stars": len(matches),
        "median_dx_pixels": float(np.median(offsets[:, 0])),
        "median_dy_pixels": float(np.median(offsets[:, 1])),
        "median_residual_pixels": float(np.median(residuals)),
        "rms_residual_pixels": rms,
        "pixel_scale_arcsec": pixel_scale,
        "rms_residual_arcsec": rms * pixel_scale,
        "p95_residual_pixels": float(
            np.percentile(residuals, 95)
        ),
    }

    print("\nAlignment residuals relative to Halpha:")
    print(f"Matched stars: {len(matches)}")
    print(f"Median dx: {summary['median_dx_pixels']:+.3f} px")
    print(f"Median dy: {summary['median_dy_pixels']:+.3f} px")
    print(f"Pixel scale: {pixel_scale:.3f} arcsec/pixel")
    print(f"RMS residual: {rms:.3f} px")
    print(f"RMS residual: {rms * pixel_scale:.3f} arcsec")

    summary_path = OUTPUT_DIR / "alignment_statistics.csv"

    with summary_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(summary),
            lineterminator="\n",
        )

        writer.writeheader()
        writer.writerow(summary)

    matches_path = OUTPUT_DIR / "matched_stars.csv"

    with matches_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.writer(file, lineterminator="\n")

        writer.writerow([
            "reference_x",
            "reference_y",
            "oiii_x",
            "oiii_y",
            "dx_pixels",
            "dy_pixels",
            "residual_pixels",
        ])

        for ref, mov, offset, residual in zip(
            reference_positions,
            moving_positions,
            offsets,
            residuals,
        ):
            writer.writerow([
                ref[0],
                ref[1],
                mov[0],
                mov[1],
                offset[0],
                offset[1],
                residual,
            ])

    print(f"\nCreated: {summary_path.name}")
    print(f"Created: {matches_path.name}")
    print("Stellar alignment validation complete.")


if __name__ == "__main__":
    main()

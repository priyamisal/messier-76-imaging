
"""Validate actual refined alignment using held-out stars."""

import csv
from pathlib import Path

import numpy as np
from astropy.wcs.utils import proj_plane_pixel_scales
from scipy.spatial import cKDTree

from compare_registered import (
    load_registered,
    TARGET_CENTER,
)

from validate_alignment import (
    detect_sources,
    rms_residual,
    EDGE_MARGIN,
    NEBULA_EXCLUSION_RADIUS,
)

from refine_registration import load_correction


ROOT = Path(__file__).resolve().parents[1]

REGISTERED_DIR = ROOT / "data" / "registered"
REFINED_DIR = ROOT / "data" / "refined"
OUTPUT_DIR = ROOT / "data" / "diagnostics"

REDETECTION_RADIUS = 1.5


def main():
    reference, reference_footprint, _, wcs = load_registered(
        REGISTERED_DIR / "Halpha_registered.fits"
    )

    original, original_footprint, _, _ = load_registered(
        REGISTERED_DIR / "OIII_registered.fits"
    )

    refined_reference, _, _, _ = load_registered(
        REFINED_DIR / "Halpha_refined.fits"
    )

    refined, refined_footprint, refined_header, _ = load_registered(
        REFINED_DIR / "OIII_refined.fits"
    )

    if not np.array_equal(
        reference,
        refined_reference,
        equal_nan=True,
    ):
        raise ValueError("Reference image changed during refinement.")

    print("Reference image unchanged: verified")

    correction = load_correction()

    stored_correction = np.array([
        refined_header["REGDX"],
        refined_header["REGDY"],
    ])

    if not np.allclose(
        correction,
        stored_correction,
        atol=1e-9,
        rtol=0,
    ):
        raise ValueError("Stored translation correction differs.")

    valid = (
        (reference_footprint > 0)
        & (original_footprint > 0)
        & (refined_footprint > 0)
        & np.isfinite(reference)
        & np.isfinite(original)
        & np.isfinite(refined)
    )

    height, width = reference.shape

    yy, xx = np.ogrid[:height, :width]

    target_x, target_y = wcs.world_to_pixel(
        TARGET_CENTER
    )

    valid &= (
        (xx - target_x)**2 + (yy - target_y)**2
        > NEBULA_EXCLUSION_RADIUS**2
    )

    valid[:EDGE_MARGIN, :] = False
    valid[-EDGE_MARGIN:, :] = False
    valid[:, :EDGE_MARGIN] = False
    valid[:, -EDGE_MARGIN:] = False

    refined_sources = detect_sources(
        refined,
        valid,
    )

    print(f"Refined OIII sources: {len(refined_sources)}")

    split_path = OUTPUT_DIR / "translation_split.csv"

    with split_path.open(
        encoding="utf-8",
        newline="",
    ) as file:
        rows = list(csv.DictReader(file))

    reference_positions = np.array([
        [
            float(row["reference_x"]),
            float(row["reference_y"]),
        ]
        for row in rows
    ])

    original_positions = np.array([
        [
            float(row["oiii_x"]),
            float(row["oiii_y"]),
        ]
        for row in rows
    ])

    predicted_positions = (
        original_positions + correction
    )

    refined_tree = cKDTree(refined_sources)

    predicted_tree = cKDTree(
        predicted_positions
    )

    distances, refined_indices = refined_tree.query(
        predicted_positions
    )

    _, reverse_indices = predicted_tree.query(
        refined_sources
    )

    held_out_count = sum(
        row["split"] == "held_out"
        for row in rows
    )

    before_offsets = []
    after_offsets = []
    detailed_rows = []

    for index, row in enumerate(rows):
        if row["split"] != "held_out":
            continue

        refined_index = refined_indices[index]

        if distances[index] > REDETECTION_RADIUS:
            continue

        if reverse_indices[refined_index] != index:
            continue

        ref_position = reference_positions[index]
        old_position = original_positions[index]

        new_position = refined_sources[
            refined_index
        ]

        before = old_position - ref_position
        after = new_position - ref_position

        before_offsets.append(before)
        after_offsets.append(after)

        detailed_rows.append({
            "reference_x": ref_position[0],
            "reference_y": ref_position[1],
            "original_x": old_position[0],
            "original_y": old_position[1],
            "refined_x": new_position[0],
            "refined_y": new_position[1],
            "before_residual_pixels": float(
                np.linalg.norm(before)
            ),
            "after_residual_pixels": float(
                np.linalg.norm(after)
            ),
        })

    retained = len(before_offsets)

    if retained < 3:
        raise RuntimeError(
            "Insufficient retained held-out stars."
        )

    before_offsets = np.asarray(before_offsets)
    after_offsets = np.asarray(after_offsets)

    rms_before = rms_residual(before_offsets)
    rms_after = rms_residual(after_offsets)

    improvement = (
        100.0 * (rms_before - rms_after) / rms_before
        if rms_before > 0
        else 0.0
    )

    pixel_scale = float(
        np.mean(proj_plane_pixel_scales(wcs)) * 3600
    )

    summary = {
        "filter": "OIII",
        "held_out_stars": held_out_count,
        "retained_stars": retained,
        "retention_fraction": retained / held_out_count,
        "rms_before_pixels": rms_before,
        "rms_after_pixels": rms_after,
        "rms_before_arcsec": rms_before * pixel_scale,
        "rms_after_arcsec": rms_after * pixel_scale,
        "improvement_percent": improvement,
    }

    print("\nActual held-out refinement validation")
    print("=" * 50)
    print(f"Retained stars: {retained}/{held_out_count}")
    print(f"RMS before: {rms_before:.3f} px")
    print(f"RMS after: {rms_after:.3f} px")
    print(f"Angular RMS before: {rms_before * pixel_scale:.3f} arcsec")
    print(f"Angular RMS after: {rms_after * pixel_scale:.3f} arcsec")
    print(f"Actual improvement: {improvement:.1f}%")

    summary_path = (
        OUTPUT_DIR / "refined_alignment_statistics.csv"
    )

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

    detailed_path = OUTPUT_DIR / "refined_held_out_stars.csv"

    with detailed_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(detailed_rows[0]),
            lineterminator="\n",
        )

        writer.writeheader()
        writer.writerows(detailed_rows)

    print(f"\nCreated: {summary_path.name}")
    print(f"Created: {detailed_path.name}")
    print("Refined alignment validation complete.")


if __name__ == "__main__":
    main()

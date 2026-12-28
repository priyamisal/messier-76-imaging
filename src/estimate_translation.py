
"""Estimate a translation using held-out stellar validation."""

import csv
from pathlib import Path

import numpy as np

from validate_alignment import rms_residual


ROOT = Path(__file__).resolve().parents[1]
INPUT_DIR = ROOT / "data" / "diagnostics"
OUTPUT_DIR = INPUT_DIR

RANDOM_SEED = 42
TEST_FRACTION = 0.30


def split_matches(count):
    """Create a deterministic training and validation split."""

    if count < 15:
        raise ValueError("Insufficient stellar matches.")

    rng = np.random.default_rng(RANDOM_SEED)

    indices = rng.permutation(count)

    test_count = int(np.ceil(TEST_FRACTION * count))

    test_indices = indices[:test_count]
    train_indices = indices[test_count:]

    return train_indices, test_indices


def estimate_correction(offsets):
    """Estimate the translation required to remove median offsets."""

    return -np.median(offsets, axis=0)


def main():
    input_path = INPUT_DIR / "matched_stars.csv"

    with input_path.open(
        encoding="utf-8",
        newline="",
    ) as file:
        rows = list(csv.DictReader(file))

    offsets = np.array([
        [
            float(row["dx_pixels"]),
            float(row["dy_pixels"]),
        ]
        for row in rows
    ])

    if not np.all(np.isfinite(offsets)):
        raise ValueError("Nonfinite stellar offsets detected.")

    train_indices, test_indices = split_matches(
        len(offsets)
    )

    training_offsets = offsets[train_indices]
    test_offsets = offsets[test_indices]

    correction = estimate_correction(
        training_offsets
    )

    corrected_test_offsets = (
        test_offsets + correction
    )

    rms_before = rms_residual(test_offsets)
    rms_after = rms_residual(corrected_test_offsets)

    improvement = (
        100.0 * (rms_before - rms_after) / rms_before
        if rms_before > 0
        else 0.0
    )

    summary = {
        "filter": "OIII",
        "total_matches": len(offsets),
        "training_matches": len(train_indices),
        "held_out_matches": len(test_indices),
        "random_seed": RANDOM_SEED,
        "correction_dx_pixels": float(correction[0]),
        "correction_dy_pixels": float(correction[1]),
        "held_out_rms_before_pixels": rms_before,
        "held_out_rms_after_pixels": rms_after,
        "improvement_percent": improvement,
    }

    print("Held-out translation validation")
    print("=" * 50)
    print(f"Total matched stars: {len(offsets)}")
    print(f"Training stars: {len(train_indices)}")
    print(f"Held-out stars: {len(test_indices)}")
    print(f"Correction dx: {correction[0]:+.3f} px")
    print(f"Correction dy: {correction[1]:+.3f} px")
    print(f"RMS before: {rms_before:.3f} px")
    print(f"Predicted RMS after: {rms_after:.3f} px")
    print(f"Improvement: {improvement:.1f}%")

    output = OUTPUT_DIR / "translation_validation.csv"

    with output.open(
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

    split_path = OUTPUT_DIR / "translation_split.csv"

    test_set = set(test_indices.tolist())

    with split_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0]) + ["split"],
            lineterminator="\n",
        )

        writer.writeheader()

        for index, row in enumerate(rows):
            writer.writerow({
                **row,
                "split": (
                    "held_out"
                    if index in test_set
                    else "training"
                ),
            })

    print(f"\nCreated: {output.name}")
    print(f"Created: {split_path.name}")
    print("Translation estimation complete.")


if __name__ == "__main__":
    main()

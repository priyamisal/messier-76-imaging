
"""Refine narrowband registration using stellar translation."""

import csv
from pathlib import Path

import numpy as np
from astropy.io import fits
from reproject import reproject_interp

from register_observations import (
    FILES,
    REFERENCE_FILTER,
    read_observation,
    build_output_header,
)


ROOT = Path(__file__).resolve().parents[1]
DIAGNOSTICS_DIR = ROOT / "data" / "diagnostics"
OUTPUT_DIR = ROOT / "data" / "refined"


def load_correction():
    """Load the empirically validated translation."""

    path = DIAGNOSTICS_DIR / "translation_validation.csv"

    with path.open(
        encoding="utf-8",
        newline="",
    ) as file:
        rows = list(csv.DictReader(file))

    if len(rows) != 1 or rows[0]["filter"] != "OIII":
        raise ValueError("Unexpected translation validation data.")

    row = rows[0]

    if (
        float(row["held_out_rms_after_pixels"])
        >= float(row["held_out_rms_before_pixels"])
    ):
        raise ValueError(
            "Translation did not improve held-out alignment."
        )

    correction = np.array([
        float(row["correction_dx_pixels"]),
        float(row["correction_dy_pixels"]),
    ])

    if not np.all(np.isfinite(correction)):
        raise ValueError("Invalid translation correction.")

    return correction


def shifted_reference_wcs(reference_wcs, correction):
    """Create a sampling WCS implementing a pixel translation."""

    if reference_wcs.has_distortion:
        raise ValueError(
            "Simple CRPIX translation requires an undistorted WCS."
        )

    shifted = reference_wcs.deepcopy()

    shifted.wcs.crpix = (
        shifted.wcs.crpix + correction
    )

    shifted.wcs.set()

    # Confirm the translation direction.
    x, y = 1000.0, 1000.0

    original_sky = reference_wcs.pixel_to_world(x, y)

    shifted_sky = shifted.pixel_to_world(
        x + correction[0],
        y + correction[1],
    )

    if original_sky.separation(shifted_sky).arcsec > 1e-6:
        raise RuntimeError("WCS translation validation failed.")

    return shifted


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    reference_data, _, reference_wcs = read_observation(
        FILES[REFERENCE_FILTER]
    )

    reference_shape = reference_data.shape

    oiii_correction = load_correction()

    corrections = {
        "Halpha": np.array([0.0, 0.0]),
        "OIII": oiii_correction,
    }

    for name, source_path in FILES.items():
        data, source_header, source_wcs = read_observation(
            source_path
        )

        correction = corrections[name]

        if name == REFERENCE_FILTER:
            aligned = data.copy()

            footprint = np.isfinite(data).astype(np.float32)

            method = "Reference image retained without interpolation."

        else:
            sampling_wcs = shifted_reference_wcs(
                reference_wcs,
                correction,
            )

            aligned, footprint = reproject_interp(
                (data, source_wcs),
                sampling_wcs,
                shape_out=reference_shape,
                order="bilinear",
            )

            method = (
                "Single-pass WCS reprojection with "
                "stellar translation correction."
            )

        valid = (footprint > 0) & np.isfinite(aligned)

        aligned = np.where(valid, aligned, np.nan)
        footprint = np.where(valid, footprint, 0.0)

        output_header = build_output_header(
            reference_wcs,
            source_header,
            source_path,
        )

        output_header["REGDX"] = (
            float(correction[0]),
            "Applied X translation in pixels",
        )

        output_header["REGDY"] = (
            float(correction[1]),
            "Applied Y translation in pixels",
        )

        output_header.add_history(method)

        image_hdu = fits.PrimaryHDU(
            data=aligned.astype(np.float32),
            header=output_header,
        )

        footprint_header = output_header.copy()

        footprint_header["BUNIT"] = (
            "1",
            "Dimensionless coverage",
        )

        footprint_hdu = fits.ImageHDU(
            data=footprint.astype(np.float32),
            header=footprint_header,
            name="FOOTPRINT",
        )

        output = OUTPUT_DIR / f"{name}_refined.fits"

        fits.HDUList([
            image_hdu,
            footprint_hdu,
        ]).writeto(output, overwrite=True)

        coverage = 100 * np.count_nonzero(
            footprint > 0
        ) / footprint.size

        print(
            f"{name:8s} | "
            f"dx={correction[0]:+.3f} | "
            f"dy={correction[1]:+.3f} | "
            f"Coverage: {coverage:.2f}%"
        )

    print("\nRefined registration complete.")


if __name__ == "__main__":
    main()

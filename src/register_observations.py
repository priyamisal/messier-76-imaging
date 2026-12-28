
"""Register narrowband observations onto a common WCS grid."""

from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
from reproject import reproject_interp

from build_inventory import EXPECTED_FILES


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "observations"
OUTPUT_DIR = ROOT / "data" / "registered"

REFERENCE_FILTER = "Halpha"

FILES = {
    name: DATA_DIR / filename
    for filename, name in EXPECTED_FILES.items()
}

SOURCE_METADATA = (
    "OBJECT",
    "FILTER",
    "DATE-OBS",
    "TIMESYS",
    "EXPTIME",
    "TELESCOP",
    "INSTRUME",
    "XBINNING",
    "YBINNING",
    "BUNIT",
)


def read_observation(path):
    """Load a two-dimensional FITS observation and celestial WCS."""

    data, header = fits.getdata(path, header=True)
    data = np.asarray(data, dtype=np.float64)

    if data.ndim != 2:
        raise ValueError(f"Expected a 2D image: {path.name}")

    wcs = WCS(header).celestial

    if not wcs.has_celestial:
        raise ValueError(f"Missing celestial WCS: {path.name}")

    return data, header, wcs


def build_output_header(reference_wcs, source_header, source_path):
    """Combine the common spatial WCS with source-specific metadata."""

    header = reference_wcs.to_header(relax=True)

    # Remove observation times inherited from the reference image.
    for key in (
        "DATE-OBS",
        "MJD-OBS",
        "DATE-AVG",
        "MJD-AVG",
        "TIMESYS",
    ):
        if key in header:
            del header[key]

    for key in SOURCE_METADATA:
        if key in source_header:
            header[key] = (
                source_header[key],
                source_header.comments[key],
            )

    if "DATE-OBS" in source_header:
        scale = str(
            source_header.get("TIMESYS", "UTC")
        ).strip().lower()

        observation_time = Time(
            source_header["DATE-OBS"],
            scale=scale,
        )

        header["TIMESYS"] = scale.upper()

        header["MJD-OBS"] = (
            float(observation_time.mjd),
            "Derived from source DATE-OBS",
        )

    header["ORIGFILE"] = source_path.name
    header["REFFILT"] = REFERENCE_FILTER

    return header


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    reference_data, _, reference_wcs = read_observation(
        FILES[REFERENCE_FILTER]
    )

    reference_shape = reference_data.shape

    print(f"Reference filter: {REFERENCE_FILTER}")
    print(f"Reference shape: {reference_shape}")

    for name, source_path in FILES.items():
        data, source_header, source_wcs = read_observation(
            source_path
        )

        if name == REFERENCE_FILTER:
            aligned = data.copy()

            footprint = np.isfinite(data).astype(np.float32)

            method = "Reference image retained without interpolation."

        else:
            aligned, footprint = reproject_interp(
                (data, source_wcs),
                reference_wcs,
                shape_out=reference_shape,
                order="bilinear",
            )

            method = "WCS reprojection using bilinear interpolation."

        valid = (footprint > 0) & np.isfinite(aligned)

        aligned = np.where(valid, aligned, np.nan)
        footprint = np.where(valid, footprint, 0.0)

        output_header = build_output_header(
            reference_wcs,
            source_header,
            source_path,
        )

        output_header.add_history(method)

        image_hdu = fits.PrimaryHDU(
            data=aligned.astype(np.float32),
            header=output_header,
        )

        footprint_header = reference_wcs.to_header(relax=True)

        footprint_header["BUNIT"] = (
            "1",
            "Dimensionless coverage",
        )

        footprint_hdu = fits.ImageHDU(
            data=footprint.astype(np.float32),
            header=footprint_header,
            name="FOOTPRINT",
        )

        output = OUTPUT_DIR / f"{name}_registered.fits"

        fits.HDUList([
            image_hdu,
            footprint_hdu,
        ]).writeto(output, overwrite=True)

        coverage = 100 * np.count_nonzero(
            footprint > 0
        ) / footprint.size

        print(
            f"{name:8s} | "
            f"Coverage: {coverage:6.2f}% | "
            f"{output.name}"
        )

        print(f"  DATE-OBS: {output_header.get('DATE-OBS')}")
        print(f"  MJD-OBS:  {output_header.get('MJD-OBS')}")

    print("\nImage registration complete.")


if __name__ == "__main__":
    main()

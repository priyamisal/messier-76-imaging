
"""Compare registered narrowband images of Messier 76."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS

from analyze_observations import stretch_image, LABELS
from register_observations import FILES


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "registered"
OUTPUT_DIR = ROOT / "data" / "diagnostics"

FILTERS = ("Halpha", "OIII")
CROP_SIZE = 320

TARGET_CENTER = SkyCoord(
    "01h42m19.6s",
    "+51d34m31.347s",
    frame="icrs",
)


def load_registered(path):
    """Load a registered image, footprint, header, and celestial WCS."""

    with fits.open(path) as hdul:
        data = np.asarray(hdul[0].data, dtype=np.float64)
        footprint = np.asarray(
            hdul["FOOTPRINT"].data,
            dtype=np.float64,
        )
        header = hdul[0].header.copy()

    if data.shape != footprint.shape:
        raise ValueError(f"Footprint shape mismatch: {path.name}")

    return data, footprint, header, WCS(header).celestial


def crop_bounds(shape, wcs):
    """Determine a common target-centered crop."""

    x, y = wcs.world_to_pixel(TARGET_CENTER)

    half = CROP_SIZE // 2

    x0 = int(round(float(x))) - half
    y0 = int(round(float(y))) - half

    x1 = x0 + CROP_SIZE
    y1 = y0 + CROP_SIZE

    if (
        x0 < 0
        or y0 < 0
        or x1 > shape[1]
        or y1 > shape[0]
    ):
        raise ValueError("Target crop extends outside the image.")

    return x0, x1, y0, y1


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    observations = {
        name: load_registered(
            DATA_DIR / f"{name}_registered.fits"
        )
        for name in FILTERS
    }

    reference_data, _, _, reference_wcs = observations["Halpha"]

    height, width = reference_data.shape

    x_test = np.array([
        0.0,
        width / 2,
        width - 1.0,
    ])

    y_test = np.array([
        0.0,
        height / 2,
        height - 1.0,
    ])

    reference_sky = reference_wcs.pixel_to_world(
        x_test, y_test
    )

    common_valid = np.ones(
        reference_data.shape,
        dtype=bool,
    )

    for name in FILTERS:
        data, footprint, header, wcs = observations[name]

        if data.shape != reference_data.shape:
            raise ValueError(f"Image shape mismatch: {name}")

        sky = wcs.pixel_to_world(x_test, y_test)

        difference = np.max(
            reference_sky.separation(sky).arcsec
        )

        if difference > 1e-6:
            raise ValueError(f"WCS grid mismatch: {name}")

        source_header = fits.getheader(FILES[name])

        if header["DATE-OBS"] != source_header["DATE-OBS"]:
            raise ValueError(f"Observation date changed: {name}")

        expected_mjd = Time(
            header["DATE-OBS"],
            scale=header.get("TIMESYS", "UTC").lower(),
        ).mjd

        time_error = abs(
            header["MJD-OBS"] - expected_mjd
        ) * 86400

        if time_error > 1e-5:
            raise ValueError(f"MJD inconsistency: {name}")

        common_valid &= (
            (footprint > 0) & np.isfinite(data)
        )

        print(f"\nFilter: {name}")
        print(f"WCS difference: {difference:.8f} arcsec")
        print(f"Timestamp difference: {time_error:.8f} seconds")

    x0, x1, y0, y1 = crop_bounds(
        reference_data.shape,
        reference_wcs,
    )

    crop_valid = common_valid[y0:y1, x0:x1]

    if not np.any(crop_valid):
        raise ValueError("No valid target pixels.")

    common_coverage = 100 * np.mean(common_valid)
    crop_coverage = 100 * np.mean(crop_valid)

    x, y = reference_wcs.world_to_pixel(TARGET_CENTER)

    print(f"\nTarget position: X={float(x):.2f}, Y={float(y):.2f}")
    print(f"Crop dimensions: {CROP_SIZE} x {CROP_SIZE}")
    print(f"Common full-field coverage: {common_coverage:.2f}%")
    print(f"Common target-crop coverage: {crop_coverage:.2f}%")

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(12, 6),
        layout="constrained",
    )

    for ax, name in zip(axes, FILTERS):
        data = observations[name][0]

        crop = data[y0:y1, x0:x1]

        valid_values = crop[crop_valid]

        lower, upper = np.percentile(
            valid_values,
            [50, 99.8],
        )

        display = stretch_image(
            crop,
            lower,
            upper,
        )

        display = np.where(
            crop_valid,
            display,
            np.nan,
        )

        ax.imshow(
            display,
            origin="lower",
            cmap="gray",
            vmin=0,
            vmax=1,
            extent=(
                x0 - 0.5,
                x1 - 0.5,
                y0 - 0.5,
                y1 - 0.5,
            ),
        )

        ax.set_title(LABELS[name])
        ax.set_xlabel("Reference X (pixels)")
        ax.set_ylabel("Reference Y (pixels)")

    fig.suptitle(
        "Messier 76: Registered Target Comparison\n"
        "Independent P50-P99.8 asinh display scaling",
        fontsize=14,
    )

    output = OUTPUT_DIR / "registered_target_comparison.png"

    fig.savefig(output, dpi=300)
    plt.close(fig)

    print(f"\nCreated: {output.name}")
    print("Registered image comparison complete.")


if __name__ == "__main__":
    main()

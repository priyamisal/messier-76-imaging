
"""Define and inspect a common long-axis profile geometry."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import astropy.units as u

from astropy.wcs.utils import proj_plane_pixel_scales

from analyze_observations import stretch_image, LABELS

from compare_registered import (
    load_registered,
    crop_bounds,
    TARGET_CENTER,
)


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "refined"
OUTPUT_DIR = ROOT / "data" / "diagnostics"

FILTERS = ("Halpha", "OIII")

PROFILE_LENGTH_ARCSEC = 205.775
POSITION_ANGLE_DEG = 227.2845


def profile_coordinates(
    wcs,
    length_arcsec=PROFILE_LENGTH_ARCSEC,
    position_angle_deg=POSITION_ANGLE_DEG,
    perpendicular_offset_arcsec=0.0,
    samples=None,
):
    """Generate a common sky-coordinate profile."""

    if length_arcsec <= 0:
        raise ValueError("Profile length must be positive.")

    pixel_scale = float(
        np.mean(proj_plane_pixel_scales(wcs)) * 3600
    )

    if samples is None:
        samples = int(
            np.rint(length_arcsec / pixel_scale)
        ) + 1

    if samples < 2:
        raise ValueError("At least two samples are required.")

    center = TARGET_CENTER

    if perpendicular_offset_arcsec != 0:
        direction = position_angle_deg + 90.0

        if perpendicular_offset_arcsec < 0:
            direction += 180.0

        center = center.directional_offset_by(
            direction * u.deg,
            abs(perpendicular_offset_arcsec) * u.arcsec,
        )

    start = center.directional_offset_by(
        (position_angle_deg + 180.0) * u.deg,
        (length_arcsec / 2) * u.arcsec,
    )

    end = center.directional_offset_by(
        position_angle_deg * u.deg,
        (length_arcsec / 2) * u.arcsec,
    )

    distance = np.linspace(
        0.0,
        start.separation(end).arcsec,
        samples,
    )

    coordinates = start.directional_offset_by(
        start.position_angle(end),
        distance * u.arcsec,
    )

    x, y = wcs.world_to_pixel(coordinates)

    return distance, np.asarray(x), np.asarray(y)


def bilinear_sample(data, footprint, x, y):
    """Sample image values while respecting valid coverage."""

    if data.ndim != 2 or data.shape != footprint.shape:
        raise ValueError("Invalid image or footprint dimensions.")

    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)

    if x.shape != y.shape:
        raise ValueError("Coordinate shapes do not match.")

    height, width = data.shape

    inside = (
        np.isfinite(x)
        & np.isfinite(y)
        & (x >= 0)
        & (x <= width - 1)
        & (y >= 0)
        & (y <= height - 1)
    )

    safe_x = np.where(inside, x, 0.0)
    safe_y = np.where(inside, y, 0.0)

    x0 = np.floor(safe_x).astype(int)
    y0 = np.floor(safe_y).astype(int)

    x1 = np.minimum(x0 + 1, width - 1)
    y1 = np.minimum(y0 + 1, height - 1)

    dx = safe_x - x0
    dy = safe_y - y0

    neighbors = (
        (x0, y0, (1 - dx) * (1 - dy)),
        (x1, y0, dx * (1 - dy)),
        (x0, y1, (1 - dx) * dy),
        (x1, y1, dx * dy),
    )

    valid = inside.copy()
    result = np.zeros_like(safe_x)

    for xi, yi, weight in neighbors:
        pixels = data[yi, xi]

        good = (
            np.isfinite(pixels)
            & (footprint[yi, xi] > 0)
        )

        valid &= (weight == 0) | good

        result += weight * np.where(
            good,
            pixels,
            0.0,
        )

    return np.where(
        valid,
        result,
        np.nan,
    )


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    frames = {
        name: load_registered(
            DATA_DIR / f"{name}_refined.fits"
        )
        for name in FILTERS
    }

    reference, _, _, wcs = frames["Halpha"]

    distance, x, y = profile_coordinates(wcs)

    x0, x1, y0, y1 = crop_bounds(
        reference.shape,
        wcs,
    )

    center_x, center_y = wcs.world_to_pixel(
        TARGET_CENTER
    )

    print(f"Profile length: {distance[-1]:.3f} arcsec")
    print(f"Position angle: {POSITION_ANGLE_DEG:.4f} deg")
    print(f"Profile samples: {len(distance)}")

    print(
        f"Sample spacing: "
        f"{np.mean(np.diff(distance)):.3f} arcsec"
    )

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(12, 6),
        layout="constrained",
    )

    for ax, name in zip(axes, FILTERS):
        data, footprint, _, _ = frames[name]

        values = bilinear_sample(
            data,
            footprint,
            x,
            y,
        )

        coverage = 100 * np.mean(
            np.isfinite(values)
        )

        print(f"\n{name}: profile coverage = {coverage:.2f}%")
        print(f"Start: ({x[0]:.3f}, {y[0]:.3f})")
        print(f"End:   ({x[-1]:.3f}, {y[-1]:.3f})")

        crop = data[y0:y1, x0:x1]

        valid = (
            np.isfinite(crop)
            & (footprint[y0:y1, x0:x1] > 0)
        )

        lower, upper = np.percentile(
            crop[valid],
            [50, 99.8],
        )

        display = stretch_image(
            crop,
            lower,
            upper,
        )

        ax.imshow(
            np.where(valid, display, np.nan),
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

        ax.plot(
            x,
            y,
            color="yellow",
            linewidth=1,
            label="Profile path",
        )

        ax.scatter(
            x[0],
            y[0],
            color="lime",
            s=25,
            label="Start",
        )

        ax.scatter(
            x[-1],
            y[-1],
            color="red",
            s=25,
            label="End",
        )

        ax.scatter(
            center_x,
            center_y,
            color="cyan",
            marker="+",
            s=70,
            label="Target center",
        )

        ax.set_title(LABELS[name])
        ax.set_xlabel("Reference X (pixels)")
        ax.set_ylabel("Reference Y (pixels)")
        ax.legend(loc="upper right", fontsize=8)

    fig.suptitle(
        "Messier 76: Common Long-Axis Profile Geometry\n"
        f"Length = {distance[-1]:.3f} arcsec | "
        f"PA = {POSITION_ANGLE_DEG:.4f} degrees",
        fontsize=13,
    )

    output = OUTPUT_DIR / "profile_geometry.png"

    fig.savefig(output, dpi=300)
    plt.close(fig)

    print(f"\nCreated: {output.name}")


if __name__ == "__main__":
    main()

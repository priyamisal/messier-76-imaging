
"""Tests for astrometric registration and observation integrity."""

from pathlib import Path

import numpy as np
import pytest

from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS

from build_inventory import (
    EXPECTED_FILES,
    sha256_checksum,
)

from register_observations import build_output_header

from validate_alignment import rms_residual

from estimate_translation import (
    estimate_correction,
    split_matches,
)

from refine_registration import shifted_reference_wcs


ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data" / "observations"

MANIFEST_PATH = ROOT / "docs" / "observations.sha256"


def make_test_wcs():
    """Construct a synthetic celestial coordinate system."""

    wcs = WCS(naxis=2)

    wcs.wcs.crpix = [50.0, 50.0]

    wcs.wcs.cdelt = [
        -0.00021,
        0.00021,
    ]

    wcs.wcs.crval = [
        25.5817,
        51.5754,
    ]

    wcs.wcs.ctype = [
        "RA---TAN",
        "DEC--TAN",
    ]

    return wcs


def test_registration_header_preserves_metadata():

    reference_wcs = make_test_wcs()

    source_header = reference_wcs.to_header()

    source_header["CRPIX1"] = 75.0

    source_header["FILTER"] = "OIII"
    source_header["EXPTIME"] = 65.79
    source_header["DATE-OBS"] = "2026-10-09T09:11:07.30"

    output_header = build_output_header(
        reference_wcs,
        source_header,
        Path("synthetic.fits"),
    )

    assert output_header["FILTER"] == "OIII"

    assert output_header["EXPTIME"] == pytest.approx(
        65.79
    )

    original_time = Time(
        source_header["DATE-OBS"],
        scale="utc",
    )

    output_time = Time(
        output_header["DATE-OBS"],
        scale="utc",
    )

    assert (
        output_time - original_time
    ).sec == pytest.approx(0.0, abs=1e-6)

    assert output_header["MJD-OBS"] == pytest.approx(
        original_time.mjd,
        rel=0,
        abs=1e-9,
    )

    output_wcs = WCS(
        output_header
    ).celestial

    coordinates = reference_wcs.pixel_to_world(
        30.0,
        40.0,
    )

    output_coordinates = output_wcs.pixel_to_world(
        30.0,
        40.0,
    )

    separation = coordinates.separation(
        output_coordinates
    ).arcsec

    assert separation == pytest.approx(
        0.0,
        abs=1e-6,
    )


def test_reference_wcs_translation():

    reference = make_test_wcs()

    original_crpix = reference.wcs.crpix.copy()

    correction = np.array([
        -1.25,
        0.50,
    ])

    shifted = shifted_reference_wcs(
        reference,
        correction,
    )

    np.testing.assert_allclose(
        shifted.wcs.crpix,
        original_crpix + correction,
    )

    np.testing.assert_allclose(
        reference.wcs.crpix,
        original_crpix,
    )

    original_coordinate = reference.pixel_to_world(
        25.0,
        35.0,
    )

    shifted_coordinate = shifted.pixel_to_world(
        25.0 + correction[0],
        35.0 + correction[1],
    )

    separation = original_coordinate.separation(
        shifted_coordinate
    ).arcsec

    assert separation == pytest.approx(
        0.0,
        abs=1e-6,
    )


def test_radial_rms_residual():

    offsets = np.array([
        [3.0, 4.0],
        [0.0, 0.0],
    ])

    expected = np.sqrt(
        (25.0 + 0.0) / 2.0
    )

    assert rms_residual(offsets) == pytest.approx(
        expected
    )


def test_translation_correction_estimation():

    offsets = np.array([
        [2.0, -1.0],
        [2.0, -1.0],
        [2.0, -1.0],
        [20.0, 15.0],
    ])

    correction = estimate_correction(
        offsets
    )

    expected = np.array([
        -2.0,
        1.0,
    ])

    np.testing.assert_allclose(
        correction,
        expected,
    )


def test_deterministic_training_validation_split():

    count = 100

    training_a, validation_a = split_matches(
        count
    )

    training_b, validation_b = split_matches(
        count
    )

    np.testing.assert_array_equal(
        training_a,
        training_b,
    )

    np.testing.assert_array_equal(
        validation_a,
        validation_b,
    )

    training_set = set(training_a)

    validation_set = set(validation_a)

    assert len(training_set) == 70

    assert len(validation_set) == 30

    assert training_set.isdisjoint(
        validation_set
    )

    assert training_set | validation_set == set(
        range(count)
    )


def test_known_sha256_checksum(tmp_path):

    path = tmp_path / "checksum_test.txt"

    path.write_bytes(b"abc")

    expected = (
        "ba7816bf8f01cfea414140de5dae2223"
        "b00361a396177a9cb410ff61f20015ad"
    )

    assert sha256_checksum(path) == expected


def read_manifest():
    """Read the archived observation checksum manifest."""

    entries = {}

    for line in MANIFEST_PATH.read_text(
        encoding="utf-8"
    ).splitlines():

        if not line.strip():

            continue

        checksum, relative_path = line.split(
            maxsplit=1
        )

        relative_path = Path(
            relative_path
        ).as_posix()

        assert relative_path not in entries

        assert len(checksum) == 64

        assert all(
            character in "0123456789abcdef"
            for character in checksum
        )

        entries[relative_path] = checksum

    return entries


def test_observation_manifest():

    assert MANIFEST_PATH.is_file()

    entries = read_manifest()

    expected_paths = {
        f"data/observations/{filename}"
        for filename in EXPECTED_FILES
    }

    assert len(entries) == 2

    assert set(entries) == expected_paths


@pytest.fixture
def original_observations():
    """Require a complete local dataset or skip data tests."""

    files = {
        path.name: path
        for path in DATA_DIR.glob("*.fits")
    }

    if not files:

        pytest.skip(
            "Original observational FITS files are not available."
        )

    assert set(files) == set(EXPECTED_FILES), (
        "Local observation dataset is incomplete or unexpected."
    )

    return files


def test_original_observation_checksums(
    original_observations,
):

    manifest = read_manifest()

    for filename, path in original_observations.items():

        relative_path = (
            path.relative_to(ROOT).as_posix()
        )

        assert sha256_checksum(path) == (
            manifest[relative_path]
        ), f"Checksum mismatch: {filename}"


def test_original_observation_metadata(
    original_observations,
):

    for filename, path in original_observations.items():

        header = fits.getheader(path)

        assert header["NAXIS"] == 2

        assert header["NAXIS1"] == 2048

        assert header["NAXIS2"] == 2048

        assert header["XBINNING"] == 2

        assert header["YBINNING"] == 2

        assert header["EXPTIME"] == pytest.approx(
            65.79
        )

        assert header["TELESCOP"] == "RRRT"

        assert header["FILTER"] == EXPECTED_FILES[
            filename
        ]

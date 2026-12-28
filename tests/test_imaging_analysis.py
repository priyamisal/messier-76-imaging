
"""Unit tests for scientific imaging and morphological analysis."""

import numpy as np
import pytest

from analyze_observations import stretch_image

from create_composites import (
    stretch_channel,
    make_bicolor,
)

from inspect_profile_geometry import bilinear_sample

from extract_profiles import normalize_profile

from measure_profile_peaks import measure_peaks


def test_asinh_display_stretch():

    data = np.array(
        [0.0, 0.25, 0.5, 0.75, 1.0]
    )

    result = stretch_image(data, 0.0, 1.0)

    expected = (
        np.arcsinh(10.0 * data)
        / np.arcsinh(10.0)
    )

    np.testing.assert_allclose(
        result,
        expected,
    )


@pytest.mark.parametrize(
    "method",
    ["linear", "log", "asinh"],
)
def test_channel_stretch_bounds(method):

    data = np.array(
        [-1.0, 0.0, 0.5, 1.0, 2.0]
    )

    result = stretch_channel(
        data,
        0.0,
        1.0,
        method,
    )

    assert np.all(np.isfinite(result))

    assert np.all(result >= 0)

    assert np.all(result <= 1)

    assert result[0] == pytest.approx(0.0)

    assert result[-1] == pytest.approx(1.0)

    assert np.all(np.diff(result) >= 0)


def test_bicolor_channel_assignment():

    halpha = np.array([
        [1.0, 0.0],
    ])

    oiii = np.array([
        [0.0, 1.0],
    ])

    valid = np.ones(
        halpha.shape,
        dtype=bool,
    )

    result = make_bicolor(
        halpha,
        oiii,
        valid,
    )

    expected = np.array([
        [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 1.0],
        ]
    ])

    np.testing.assert_allclose(
        result,
        expected,
    )


def test_bilinear_interpolation_linear_plane():

    y_grid, x_grid = np.indices((5, 5))

    data = (
        2.0 * x_grid
        + 3.0 * y_grid
        + 10.0
    )

    footprint = np.ones_like(
        data,
        dtype=float,
    )

    x = np.array([0.5, 1.25, 2.75])
    y = np.array([0.5, 2.50, 1.25])

    result = bilinear_sample(
        data,
        footprint,
        x,
        y,
    )

    expected = 2.0 * x + 3.0 * y + 10.0

    np.testing.assert_allclose(
        result,
        expected,
    )


def test_bilinear_interpolation_invalid_coverage():

    data = np.ones((3, 3))

    footprint = np.ones((3, 3))

    footprint[1, 1] = 0.0

    result = bilinear_sample(
        data,
        footprint,
        np.array([0.5]),
        np.array([0.5]),
    )

    assert np.isnan(result[0])


def test_bilinear_interpolation_outside_image():

    data = np.ones((3, 3))

    footprint = np.ones((3, 3))

    result = bilinear_sample(
        data,
        footprint,
        np.array([-1.0, 3.0]),
        np.array([1.0, 1.0]),
    )

    assert np.all(np.isnan(result))


def test_bilinear_interpolation_image_boundary():

    data = np.arange(
        9,
        dtype=float,
    ).reshape(3, 3)

    footprint = np.ones((3, 3))

    result = bilinear_sample(
        data,
        footprint,
        np.array([2.0]),
        np.array([2.0]),
    )

    assert result[0] == pytest.approx(8.0)


def test_background_subtraction_and_normalization():

    profile = np.full(
        20,
        10.0,
    )

    profile[8] = 15.0
    profile[12] = 20.0

    background, corrected, normalized = normalize_profile(
        profile
    )

    assert background == pytest.approx(10.0)

    assert corrected[8] == pytest.approx(5.0)

    assert corrected[12] == pytest.approx(10.0)

    assert normalized[8] == pytest.approx(0.5)

    assert normalized[12] == pytest.approx(1.0)

    assert normalized.max() == pytest.approx(1.0)


def test_flat_profile_rejected():

    profile = np.full(
        20,
        10.0,
    )

    with pytest.raises(ValueError):

        normalize_profile(profile)


def test_invalid_profile_rejected():

    profile = np.ones(20)

    profile[10] = np.nan

    with pytest.raises(ValueError):

        normalize_profile(profile)


def test_known_emission_peak_positions():

    distance = np.arange(
        201,
        dtype=float,
    )

    profile = (
        0.6 * np.exp(
            -0.5 * ((distance - 60.0) / 5.0) ** 2
        )
        + np.exp(
            -0.5 * ((distance - 140.0) / 5.0) ** 2
        )
    )

    first, second, smoothed = measure_peaks(
        distance,
        profile,
        sigma=1.5,
    )

    assert distance[first] == pytest.approx(60.0)

    assert distance[second] == pytest.approx(140.0)

    separation = (
        distance[second] - distance[first]
    )

    assert separation == pytest.approx(80.0)

    assert smoothed.shape == profile.shape


def test_missing_emission_peak_rejected():

    distance = np.arange(
        201,
        dtype=float,
    )

    profile = np.exp(
        -0.5 * ((distance - 60.0) / 5.0) ** 2
    )

    with pytest.raises(ValueError):

        measure_peaks(
            distance,
            profile,
            sigma=1.5,
        )

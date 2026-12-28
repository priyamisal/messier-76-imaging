
# Narrowband Color Composition and Morphological Analysis

## Objective

Investigate the spatial morphology of Messier 76 using
registered H-alpha and [O III] astronomical observations
obtained through the Skynet Robotic Telescope Network.

The analysis examines differences in the spatial distribution
and separation of prominent narrowband emission peaks.

## Input Observations

The analysis uses two RRRT observations acquired on
October 9, 2026:

- H-alpha
- [O III]

Both observations have exposure times of 65.79 seconds,
2048 x 2048 image dimensions, and 2 x 2 detector binning.

The observations were acquired during the SPS 3020 Methods
and Instrumentation observing project at Florida Institute
of Technology.

## Image Registration

Both observations were registered to the H-alpha reference
coordinate system.

Stellar-source alignment measurements were used to estimate
and validate a residual translational correction.

The refined held-out stellar alignment RMS was approximately
1.011 pixels, corresponding to 0.765 arcseconds.

See [Astrometric Registration and Validation](astrometric_registration.md)
for the registration methodology and validation results.

## Narrowband Color Composition

A common 320 x 320 pixel target region was extracted from
the refined observations.

The bicolor composition uses the following channel assignments:

| RGB channel | Observation |
|-------------|-------------|
| Red | H-alpha |
| Green | [O III] |
| Blue | [O III] |

Each observation was independently scaled using its 50th
and 99.8th intensity percentiles within the target region.

Three display transformations were evaluated:

- Linear
- Logarithmic
- Inverse hyperbolic sine (asinh)

The asinh transformation was selected for the final
bicolor visualization.

### Display Scaling

| Filter | Lower limit | Upper limit |
|--------|------------:|------------:|
| H-alpha | 7.403 | 171.171 |
| [O III] | 6.178 | 166.912 |

These values represent visualization parameters rather than
photometrically calibrated emission-line fluxes.

The bicolor composition is a representative-color image,
not a natural-color image or quantitative line-ratio map.

## Common Long-Axis Profile Geometry

A common angular sampling path was constructed through
the adopted target center using the celestial coordinate
system of the reference image.

The nominal geometry was established from the original
observing-project profile geometry.

| Parameter | Value |
|-----------|------:|
| Profile length | 205.775 arcsec |
| Position angle | 227.2845 degrees |
| Number of samples | 273 |
| Sample spacing | Approximately 0.757 arcsec |
| H-alpha coverage | 100 percent |
| [O III] coverage | 100 percent |

Both observations were sampled along identical spatial
coordinates using bilinear interpolation.

Samples with invalid image values or insufficient
interpolation coverage are rejected.

## Intensity Profile Extraction

For each observation:

1. Pixel values were sampled along the common profile.
2. The outer 15 percent of samples at each end were
   combined to estimate a background level.
3. The median of these samples was subtracted.
4. The corrected profile was independently normalized
   by its maximum value.

The background estimate is a local profile-based estimate,
not an independently measured sky background.

Negative background-subtracted values were retained.

### Profile Statistics

| Measurement | H-alpha | [O III] |
|-------------|--------:|--------:|
| Estimated background | 5.447390 | 3.626233 |
| Original maximum | 279.032581 | 207.783655 |
| Corrected maximum | 273.585191 | 204.157422 |
| Normalized maximum | 1.000000 | 1.000000 |

Independent normalization allows comparison of relative
profile morphology without establishing calibrated
cross-filter emission intensities.

## Emission Peak Measurements

Gaussian smoothing was applied to the normalized profiles.

The nominal Gaussian sigma was 1.5 samples, corresponding
to approximately 1.135 arcseconds.

Local maxima were identified using a minimum prominence
of 0.05 in normalized profile units.

The dominant local maximum within each half of the
profile was selected, excluding the outer background
estimation regions.

### Nominal Measurements

| Measurement | H-alpha | [O III] |
|-------------|--------:|--------:|
| First peak position (arcsec) | 65.061 | 68.844 |
| Second peak position (arcsec) | 134.662 | 130.879 |
| Peak separation (arcsec) | 69.600 | 62.035 |

Peak positions are measured relative to the beginning
of the common sampling path.

All reported quantities are rounded independently.

### Inter-Filter Comparison

| Measurement | Value |
|-------------|------:|
| First peak offset, OIII - Halpha | +3.783 arcsec |
| Second peak offset, OIII - Halpha | -3.783 arcsec |
| Separation difference, Halpha - OIII | +7.565 arcsec |

The nominal [O III] peak separation is approximately
10.87 percent smaller than the H-alpha peak separation.

Both selected [O III] peaks lie inward of their
corresponding H-alpha peaks along the nominal profile.

## Smoothing Sensitivity

Four Gaussian smoothing parameters were evaluated.

| Sigma (samples) | H-alpha separation (arcsec) | [O III] separation (arcsec) |
|----------------:|----------------------------:|----------------------------:|
| 0.0 | 68.844 | 62.792 |
| 1.0 | 69.600 | 62.035 |
| 1.5 | 69.600 | 62.035 |
| 2.0 | 69.600 | 61.279 |

The H-alpha peak separation remained greater than the
[O III] peak separation for all tested smoothing values.

## Profile Geometry Sensitivity

To evaluate sensitivity to the adopted sampling path,
15 profile configurations were examined.

The tested geometry variations included:

- Position angle adjustments of -2, 0, and +2 degrees.
- Perpendicular displacements of -2, -1, 0, +1, and +2
  nominal sample-spacing increments.
- Constant nominal profile length.
- Constant Gaussian smoothing sigma of 1.5 samples.

### Geometry Validation Results

| Measurement | Minimum (arcsec) | Maximum (arcsec) |
|-------------|-----------------:|-----------------:|
| H-alpha peak separation | 66.574 | 71.870 |
| [O III] peak separation | 52.200 | 62.792 |
| Separation difference | 5.296 | 18.913 |

The median separation difference was 7.565 arcseconds.

The H-alpha peak separation exceeded the [O III] peak
separation in all 15 tested configurations.

The direction of the morphological difference is robust
within the tested parameter space. However, the magnitude
of the difference depends on the adopted sampling geometry.

Changes in the dominant detected peak may also affect
measurements across different sampling paths.

## Scientific Interpretation

The results indicate differences between the observed
H-alpha and [O III] narrowband emission morphologies
along the sampled long axis of Messier 76.

The selected [O III] emission peaks exhibit a smaller
angular separation than the selected H-alpha peaks.

This finding is consistent across the tested smoothing
parameters and profile geometries.

These observations alone do not establish a unique
physical explanation for the measured differences.

## Scientific Limitations

- The observations lack established absolute and relative
  photometric calibration across filters.
- Independent normalization prevents quantitative
  cross-filter flux comparisons.
- Peak positions depend on the sampling resolution,
  smoothing parameters, and adopted geometry.
- Residual image registration errors may influence
  measured spatial offsets.
- Differences in image point-spread functions and
  narrowband filter transmission have not been modeled.
- A one-dimensional profile does not characterize the
  complete two-dimensional nebular morphology.
- Sensitivity ranges are not statistical confidence
  intervals or formal measurement uncertainties.

## Reproducibility

After completing image registration and refinement,
run the following scripts from the repository root:

```bash
python src/create_composites.py
python src/inspect_profile_geometry.py
python src/extract_profiles.py
python src/measure_profile_peaks.py
python src/validate_profile_geometry.py
```

Selected numerical results are archived in `results/`.

Generated scientific images, detailed profiles, and
FITS files remain excluded from version control.

Public distribution remains subject to applicable
Skynet data-use and attribution requirements.


# Astrometric Registration and Validation

## Objective

The H-alpha and [O III] observations of Messier 76 are
registered onto a common celestial coordinate grid to
support spatial morphology and intensity profile analysis.

## Initial WCS Registration

The H-alpha observation defines the reference coordinate
system and image dimensions of 2048 x 2048 pixels.

The [O III] observation is reprojected onto this grid using
bilinear interpolation.

The original H-alpha reference image is retained without
interpolation.

Each registered image contains a footprint extension
identifying valid spatial coverage.

## Initial Validation

| Measurement | Result |
|---|---:|
| H-alpha coverage | 100.00% |
| [O III] coverage | 99.97% |
| Common full-field coverage | 99.97% |
| Common target-crop coverage | 100.00% |
| Target crop | 320 x 320 pixels |
| Reference pixel scale | 0.757 arcsec/pixel |

The registered WCS coordinates agree at the tested positions.

Individual observation timestamps are preserved.
MJD-OBS is calculated from the source DATE-OBS value,
assuming UTC when TIMESYS is absent.

## Stellar Source Detection

Photutils DAOStarFinder is used to detect stellar sources
with an adopted FWHM of 3.5 pixels and a detection threshold
of five times the sigma-clipped background standard deviation.

A central exclusion radius of 160 pixels prevents the
nebular emission from influencing stellar source detection.

A 20-pixel image boundary is also excluded.

Mutual nearest-neighbor matching is performed with a
maximum matching radius of four pixels.

| Measurement | Result |
|---|---:|
| H-alpha detected sources | 141 |
| [O III] detected sources | 295 |
| Matched stars | 59 |
| Median X offset | +1.264 pixels |
| Median Y offset | -0.014 pixels |
| Initial full-sample RMS | 1.598 pixels |
| Initial angular RMS | 1.209 arcsec |

## Translation Model

The matched stellar sample is divided into 41 training
stars and 18 held-out validation stars using a fixed
random seed of 42.

The translation correction is estimated from the negative
median positional offsets of the training sample.

The adopted correction is:

- X translation: -1.150 pixels
- Y translation: +0.161 pixels

The translation is applied during reprojection of the
original [O III] observation, avoiding a second
interpolation of the previously registered image.

## Held-Out Validation

| Measurement | Result |
|---|---:|
| Held-out stars | 18 |
| Retained stars | 18 |
| Initial held-out RMS | 1.589 pixels |
| Predicted corrected RMS | 0.997 pixels |
| Actual corrected RMS | 1.011 pixels |
| Predicted improvement | 37.2% |
| Actual improvement | 36.4% |
| Initial angular RMS | 1.202 arcsec |
| Refined angular RMS | 0.765 arcsec |

The refined stellar sources are independently redetected.

Mutual nearest-neighbor matching against predicted
stellar positions uses a maximum radius of 1.5 pixels.

The same held-out stellar sample is used to calculate
the before-and-after residuals.

The H-alpha reference image is verified to remain unchanged.

## Limitations

- The correction accounts for translation rather than
  rotation, scale changes, or higher-order distortions.
- The measured residuals characterize relative alignment
  between the two observations, not absolute astrometric
  accuracy against an external stellar catalog.
- Different point-spread functions may contribute to
  residual centroid differences.
- Bilinear interpolation introduces correlations between
  neighboring pixels and is not inherently flux-conserving.
- Held-out validation uses stars from the same observational
  dataset and does not establish performance on other datasets.

## Reproducibility

Run the following scripts from the repository root:

```bash
python src/analyze_observations.py
python src/register_observations.py
python src/compare_registered.py
python src/validate_alignment.py
python src/estimate_translation.py
python src/refine_registration.py
python src/validate_refinement.py
```

Selected numerical summaries are archived in `results/`.

Original and generated FITS files, detailed stellar
catalogs, and diagnostic images remain excluded from
version control.

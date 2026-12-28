
# Automated Scientific Testing

## Overview

This project uses pytest to validate selected scientific
computations, coordinate transformations, numerical
analysis methods, and original observational data integrity.

The tests include synthetic inputs with known expected
outcomes and verification of the original FITS observations.

## Running the Tests

Activate the project Conda environment:

```bash
conda activate m76-imaging
```

From the repository root, execute:

```bash
python -m pytest -v
```

The pytest configuration defines the test directory
and makes the source modules available for import.

## Test Organization

| File | Purpose | Tests |
|------|---------|------:|
| `test_imaging_analysis.py` | Imaging and morphological analysis | 14 |
| `test_registration_and_integrity.py` | Astrometric registration and observational integrity | 9 |
| **Total** | | **23** |

## Imaging and Morphological Analysis

The imaging tests validate:

- Inverse hyperbolic sine display scaling.
- Linear, logarithmic, and asinh channel stretching.
- Normalized channel intensity bounds.
- Narrowband RGB channel assignments.
- Bilinear interpolation of a known linear plane.
- Rejection of insufficient interpolation coverage.
- Rejection of coordinates outside the image.
- Sampling at valid image boundaries.
- Background subtraction and profile normalization.
- Rejection of flat or invalid intensity profiles.
- Detection of synthetic emission peaks with known positions.
- Rejection of profiles without two identifiable peaks.

These tests do not require the original astronomical
observations.

## Astrometric Registration and Data Integrity

The registration and integrity tests validate:

- Preservation of source observational metadata.
- Consistency between output and reference celestial coordinates.
- Correct direction of coordinate-system translations.
- Preservation of the original reference coordinate system.
- Radial root-mean-square residual calculations.
- Median-based translation estimation.
- Deterministic training and held-out validation splits.
- SHA-256 checksum calculations against a known reference.
- Completeness of the archived observation checksum manifest.
- Integrity of the original FITS observations.
- Consistency of original observational metadata.

Synthetic tests verify selected mathematical and
computational behavior independently of the astronomical
observations.

## Observational Data Requirements

The original FITS files are not distributed with this
repository.

When both original observations are available locally,
all 23 tests can be executed.

When neither original observation is available, the two
data-dependent tests are designed to skip.

If only part of the expected dataset is present,
the data-dependent tests fail.

A checksum mismatch also causes a test failure.

The archived checksum manifest is stored in:

```text
docs/observations.sha256
```

## Verified Test Results

Testing performed on December 27, 2026:

| Parameter | Result |
|-----------|--------|
| Operating system | Windows |
| Python version | 3.12.16 |
| pytest version | 9.2.0 |
| Tests collected | 23 |
| Tests passed | 23 |
| Tests failed | 0 |
| Tests skipped | 0 |
| Recorded runtime | 3.35 seconds |

Both original narrowband observations passed checksum
and metadata verification.

The recorded runtime is specific to the tested system
and environment.

## Scientific Validation Limitations

Passing automated tests establishes that selected
computational functions behave according to their
specified expectations.

It does not establish:

- Complete software correctness.
- Absolute astrometric accuracy.
- Photometric calibration.
- Statistical significance of measured morphological differences.
- A unique physical interpretation of the observations.

Scientific interpretation must also consider observational
limitations, methodological assumptions, and sensitivity
analysis.

See the accompanying scientific documentation:

- [Astrometric Registration and Validation](astrometric_registration.md)
- [Narrowband Color Composition and Morphological Analysis](color_composites_and_profiles.md)

## Clean-Clone Reproducibility Audit

A clean-clone reproducibility audit was conducted on
December 27, 2026, using Windows and the existing
`m76-imaging` Conda environment.

The initial audit identified a byte-level reproducibility
issue caused by inconsistent LF and CRLF line endings
in CSV files.

This issue was resolved by explicitly standardizing CSV
writer line terminators and introducing a `.gitattributes`
rule for archived numerical summaries.

No scientific measurements or archived numerical values
were changed.

### Verification Results

| Validation | Result |
| --- | --- |
| Audited commit | `8e7fe1b` |
| Tests without observational data | 21 passed, 2 skipped |
| Tests with observational data | 23 passed |
| Original FITS integrity checks | 2/2 verified |
| Byte-for-byte identical archived summaries | 7/7 |
| Complete pipeline runtime | 56.86 seconds |
| Final Git working tree | Clean |

The original observational FITS files were supplied locally
and remained excluded from version control.

The successful audit demonstrates reproducibility from a
fresh repository checkout under the tested software
environment. Reproducibility across different operating
systems or newly created environments has not been
independently established.
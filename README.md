
# Messier 76: Narrowband Astronomical Imaging and Analysis

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Astropy](https://img.shields.io/badge/Astropy-Astronomical%20Analysis-orange)
![Tests](https://img.shields.io/badge/Tests-23%20passed-brightgreen)
![Reproducibility](https://img.shields.io/badge/Reproducibility-7%2F7%20summaries-brightgreen)

A reproducible scientific Python project investigating the
narrowband emission morphology of Messier 76
(the Little Dumbbell Nebula) using H-alpha and [O III]
astronomical observations.

## Project Background

This project originated from the Fall 2026 SPS 3020
Methods and Instrumentation observing project at
Florida Institute of Technology.

The original observing project was conducted by:

- Priya Misal
- Dani Nizio
- Piper Hoon

Observations were obtained through the Skynet Robotic
Telescope Network using the RRRT telescope.

The subsequent computational project extends the original
coursework through a reproducible scientific Python workflow
incorporating astrometric registration, stellar-source
alignment validation, narrowband color composition,
intensity profile analysis, and automated testing.

## Scientific Objectives

- Inspect and document astronomical FITS observations.
- Establish observational data provenance and integrity.
- Register narrowband observations to a common celestial
  coordinate system.
- Quantify and refine residual stellar-source alignment.
- Construct a representative-color narrowband composite.
- Compare the spatial morphology of H-alpha and [O III]
  emission along a common long axis.
- Measure emission peak positions and angular separations.
- Evaluate sensitivity to smoothing and profile geometry.
- Establish computational reproducibility through
  automated tests and archived numerical results.

## Observational Data

| Parameter | H-alpha | [O III] |
|-----------|---------|---------|
| Observation date | October 9, 2026 | October 9, 2026 |
| Exposure time | 65.79 s | 65.79 s |
| Telescope | RRRT | RRRT |
| Image dimensions | 2048 x 2048 | 2048 x 2048 |
| Detector binning | 2 x 2 | 2 x 2 |

Both observations belong to Skynet observation ID 14537824.

The original FITS files are not distributed with this
repository.

See [Observational Data and Provenance](data/README.md)
for additional information.

## Scientific Workflow

The computational pipeline includes:

1. FITS metadata inspection.
2. Native image statistics and display scaling.
3. WCS-based astrometric registration.
4. Registered target comparison.
5. Stellar-source detection and alignment validation.
6. Held-out translation estimation.
7. Refined registration.
8. Independent held-out refinement validation.
9. Narrowband bicolor composition.
10. Common long-axis profile geometry.
11. Intensity profile extraction and normalization.
12. Emission peak measurements.
13. Profile geometry sensitivity validation.

The pipeline additionally verifies the original observation
checksums, executes automated scientific tests, and compares
generated numerical summaries against archived results.

## Scientific Results

### Astrometric Registration

The refined registration was evaluated using 18 held-out
stellar sources.

| Measurement | Before refinement | After refinement |
|-------------|------------------:|-----------------:|
| RMS residual (pixels) | 1.589 | 1.011 |
| RMS residual (arcsec) | 1.202 | 0.765 |

The measured held-out RMS residual decreased by
approximately 36.4 percent.

This represents relative cross-filter alignment validation,
not an assessment of absolute astrometric accuracy.

### Narrowband Color Composition

The representative-color composite assigns H-alpha
to red and [O III] to both green and blue.

Linear, logarithmic, and inverse hyperbolic sine display
transformations were evaluated.

The final composite uses independently scaled
asinh-transformed observations.

### Long-Axis Intensity Profiles

Both observations were sampled along a common
205.775-arcsecond profile containing 273 samples.

The profiles were background-subtracted and independently
normalized for morphological comparison.

### Emission Peak Measurements

| Measurement | H-alpha | [O III] |
|-------------|--------:|--------:|
| First peak position (arcsec) | 65.061 | 68.844 |
| Second peak position (arcsec) | 134.662 | 130.879 |
| Peak separation (arcsec) | 69.600 | 62.035 |

The nominal H-alpha peak separation exceeds the
[O III] peak separation by 7.565 arcseconds.

The nominal [O III] separation is approximately
10.87 percent smaller than the H-alpha separation.

### Geometry Sensitivity Validation

Fifteen sampling geometries were evaluated using
small angular rotations and perpendicular displacements.

| Measurement | Result |
|-------------|--------|
| Configurations evaluated | 15 |
| H-alpha separation range | 66.574–71.870 arcsec |
| [O III] separation range | 52.200–62.792 arcsec |
| Separation difference range | 5.296–18.913 arcsec |
| Median separation difference | 7.565 arcsec |
| H-alpha separation greater than [O III] | 15/15 configurations |

The direction of the measured morphological difference
remained consistent across all tested configurations.

The magnitude of the difference is sensitive to the
selected sampling geometry.

These sensitivity ranges do not constitute statistical
confidence intervals.

## Computational Environment

The project uses:

- Python
- NumPy
- SciPy
- Astropy
- Photutils
- Reproject
- Matplotlib
- pytest
- Conda

The required package versions are documented in
[`environment.yml`](environment.yml).

## Installation

For authorized users with repository access, clone
the repository:

```bash
git clone https://github.com/priyamisal/messier-76-imaging.git
cd messier-76-imaging
```

Create and activate the specified Conda environment:

```bash
conda env create -f environment.yml
conda activate m76-imaging
```

### Required Observations

The complete scientific workflow requires the following
authorized original FITS observations:

```text
data/observations/
├── Methods_Hoon_Misal_Nizio_M76_14537824_Halpha_000.fits
└── Methods_Hoon_Misal_Nizio_M76_14537824_OIII_001.fits
```

The observations must match the archived SHA-256 checksums.

Access to this repository does not grant permission to
obtain, redistribute, or publish the original observational
data.

## Reproducing the Analysis

From the repository root, with the original observations
available and the project environment activated, execute:

```bash
python src/run_pipeline.py
```

This command runs the complete scientific workflow,
generates local analysis products, executes the automated
tests, and compares regenerated numerical summaries
against the archived reproducibility baselines.

Original observations and archived reproducibility
baselines are not overwritten by the execution pipeline.

## Automated Testing

To execute the testing suite independently:

```bash
python -m pytest -v
```

The project includes 23 automated tests covering scientific
imaging functions, mathematical operations, astrometric
coordinate transformations, alignment calculations,
and observational data integrity.

The two tests requiring original observations are
designed to skip when neither observation is available.
The remaining 21 tests can run without the original
FITS files.

An incomplete or modified observational dataset causes
the relevant integrity tests to fail.

## Verified Reproducibility

The complete pipeline was successfully executed on
December 27, 2026, and subsequently reproduced from a
fresh GitHub checkout using the same configured Windows
scientific Python environment.

| Validation | Result |
| --- | --- |
| Automated tests with observations | 23/23 passed |
| Automated tests without observations | 21 passed, 2 skipped |
| Original observation checksums | 2/2 verified |
| Archived numerical summary comparisons | 7/7 identical |
| Clean-clone pipeline runtime | 56.86 seconds |
| Final Git working tree | Clean |

All seven archived numerical summaries were reproduced
byte-for-byte without modifying the original observations
or archived results.

Detailed audit procedures, CSV line-ending corrections,
and verification limitations are documented in
[Automated Scientific Testing](docs/testing.md#clean-clone-reproducibility-audit).

Identical results across different operating systems
or dependency configurations have not been established.

## Repository Structure

```text
messier-76-imaging/
├── data/
│   └── README.md
├── docs/
│   ├── astrometric_registration.md
│   ├── color_composites_and_profiles.md
│   ├── observation_inventory.csv
│   ├── observations.sha256
│   └── testing.md
├── figures/
├── notebooks/
├── results/
├── src/
├── tests/
├── .gitignore
├── environment.yml
├── pytest.ini
└── README.md
```

Generated FITS files, scientific images, detailed profiles,
and other intermediate products are stored locally in
the excluded data directory.

## Archived Numerical Results

| File | Description |
|------|-------------|
| [image_statistics.csv](results/image_statistics.csv) | Native image statistics |
| [alignment_statistics.csv](results/alignment_statistics.csv) | Initial stellar-source alignment |
| [translation_validation.csv](results/translation_validation.csv) | Held-out translation estimation |
| [refined_alignment_statistics.csv](results/refined_alignment_statistics.csv) | Refined alignment validation |
| [composite_display_limits.csv](results/composite_display_limits.csv) | Narrowband display scaling |
| [profile_peak_measurements.csv](results/profile_peak_measurements.csv) | Emission peak measurements |
| [profile_geometry_validation.csv](results/profile_geometry_validation.csv) | Geometry sensitivity measurements |

## Documentation

- [Observational Data and Provenance](data/README.md)
- [Observation Inventory](docs/observation_inventory.csv)
- [Astrometric Registration and Validation](docs/astrometric_registration.md)
- [Narrowband Color Composition and Morphological Analysis](docs/color_composites_and_profiles.md)
- [Automated Scientific Testing](docs/testing.md)
- [Academic References](docs/references.md)
- [Contributor Acknowledgments](docs/contributors.md)
- [Software Changelog](CHANGELOG.md)

## Citation

Software citation metadata is provided in
[`CITATION.cff`](CITATION.cff).

Original observational contributors and scientific
software references are documented separately.

## Scientific Limitations

The available observations lack established absolute
and relative photometric calibration across filters.

The analysis characterizes observed narrowband morphology,
rather than calibrated emission-line fluxes or physical
abundances.

Additional limitations include:

- Residual cross-filter registration errors.
- Finite sampling resolution.
- Sensitivity to the adopted profile geometry.
- Unmodeled differences in image point-spread functions.
- Unmodeled filter transmission effects.
- Limited characterization of the complete
  two-dimensional nebular morphology.

Automated tests and computational reproducibility do not
establish statistical significance or a unique physical
interpretation of the measured differences.

## Acknowledgments and Data Availability

The original observations were obtained through the
Skynet Robotic Telescope Network as part of the
SPS 3020 Methods and Instrumentation course at
Florida Institute of Technology.

The original observing-project contributions of
Priya Misal, Dani Nizio, and Piper Hoon are acknowledged.

Public distribution of derived scientific products
remains subject to applicable Skynet data-use,
attribution, and authorship requirements.

Publication clarification has been requested.

## Project Status

The scientific imaging and analysis pipeline has been implemented,
tested, and validated on the configured Windows scientific
Python environment.

A successful clean-clone reproducibility audit confirmed that
all seven archived numerical summaries could be reproduced
byte-for-byte while preserving the original observational files.

Version 1.0.0 is being prepared as the initial software release,
restricted to H-alpha and [O III] narrowband imaging and analysis.

Broadband B, V, and R observations are outside the scope of
this release and may be considered in future development,
subject to applicable data-use and attribution requirements.

## License

The scientific software, source code, automated tests, and original
software documentation are licensed under the [MIT License](LICENSE).

Copyright (c) 2026 Priya Misal.

The MIT License applies to the software and associated documentation
and does not extend to the original observational FITS files or
observationally derived scientific products.

Observational data-use, distribution, and attribution considerations
are documented in [Observational Data and Provenance](data/README.md).

Third-party software dependencies remain subject to their respective
licenses.
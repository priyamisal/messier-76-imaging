
# Changelog

All notable changes to the Messier 76 scientific imaging
software are documented in this file.

## [Unreleased]

### Added

- Reproducible Conda scientific Python environment.
- Observational metadata inspection and provenance inventory.
- SHA-256 verification of two original narrowband observations.
- Native astronomical image statistics and display scaling.
- WCS-based astrometric registration.
- Stellar-source alignment validation.
- Deterministic held-out translation estimation.
- Refined astrometric registration.
- Narrowband representative-color composition.
- Common long-axis intensity profile extraction.
- Automated emission peak measurements.
- Smoothing and profile geometry sensitivity analysis.
- Archived numerical summaries.
- Automated scientific testing with pytest.
- Single-command scientific execution pipeline.
- Scientific methodology documentation.
- Academic references and contributor acknowledgments.
- Machine-readable software citation metadata.
- MIT software license with explicit observational data exclusions.
- Version 1.0.0 software citation metadata.

### Fixed

- Standardized CSV output to LF line endings.
- Added `.gitattributes` to preserve canonical line endings
  in archived numerical summaries.
- Resolved byte-level reproducibility mismatches in fresh
  Git checkouts without altering scientific values.

### Validated

- 23 of 23 automated tests passed.
- Both original observation checksums verified.
- Seven of seven archived numerical summaries
  reproduced byte-for-byte on the tested system.
- Morphological comparison evaluated across 15
  profile geometries.
- Successful clean-clone reproducibility audit.
- 21 automated tests passed without observational data,
  with two observation-dependent tests intentionally skipped.
- All 23 tests passed with original observations supplied.
- All seven archived numerical summaries reproduced
  byte-for-byte from a fresh checkout.
- Clean working tree maintained after pipeline execution.

### Publication Status

The scientific pipeline, automated validation, clean-clone
reproducibility audit, and software licensing review have been
completed successfully.

Version 1.0.0 is being prepared as the initial release of the
H-alpha and [O III] narrowband scientific imaging software.

Original observational FITS files remain excluded from repository
distribution.

Broadband B, V, and R observations are not included in this release.
Their potential inclusion in future versions remains subject to
applicable data-use, attribution, and authorship requirements.

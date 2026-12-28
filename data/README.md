
# Observational Data and Provenance

## Target

- Object: Messier 76 (Little Dumbbell Nebula)
- Object type: Planetary nebula
- Observing facility: Skynet Robotic Telescope Network
- Telescope: RRRT
- Instrument: SBIG STX-16803 CCD camera
- Observation ID: 14537824

## Observational Dataset

The project uses two narrowband FITS observations acquired on
October 9, 2026.

| Filter | Exposure | Dimensions | Binning |
|---|---:|---:|---:|
| H-alpha | 65.79 s | 2048 x 2048 | 2 x 2 |
| [O III] | 65.79 s | 2048 x 2048 | 2 x 2 |

The observations originate from the Fall 2026 SPS 3020 Methods
and Instrumentation observing project at Florida Institute
of Technology.

The original observing group consisted of Priya Misal,
Dani Nizio, and Piper Hoon.

## Original Observation Files

```text
data/observations/
├── Methods_Hoon_Misal_Nizio_M76_14537824_Halpha_000.fits
└── Methods_Hoon_Misal_Nizio_M76_14537824_OIII_001.fits
```

The original observation filenames are preserved.

## Data Integrity

The local FITS copies were verified against the original
downloaded observations using SHA-256 checksums.

The observation inventory and checksum manifest are
maintained in:

- [Observation inventory](../docs/observation_inventory.csv)
- [SHA-256 manifest](../docs/observations.sha256)

The original observations must remain unchanged throughout
the computational workflow.

## Data Availability and Attribution

The original FITS files are excluded from version control
and are not distributed through this repository.

Public distribution of derived scientific products is
subject to the applicable Skynet data-use, attribution,
and authorship requirements.

Publication clarification has been requested from Skynet.

The repository's [MIT License](../LICENSE) applies to the
scientific software and associated software documentation.
It does not grant redistribution rights for the original
observational FITS files or observationally derived
scientific products.

The present project is restricted to the original H-alpha
and [O III] narrowband observations. Broadband B, V, and R
observations are not included or used in this software release.

## Scientific Limitations

The available observations do not establish absolute or
relative photometric calibration across filters.

Consequently, intensity comparisons are restricted to
uncalibrated pixel values and normalized spatial morphology.

The analysis does not determine absolute emission-line
fluxes, calibrated line ratios, or elemental abundances.

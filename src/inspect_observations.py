
"""Inspect astronomical FITS observation metadata."""

from pathlib import Path

from astropy.io import fits


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "observations"

HEADER_KEYS = (
    "OBJECT",
    "FILTER",
    "DATE-OBS",
    "MJD-OBS",
    "EXPTIME",
    "TELESCOP",
    "INSTRUME",
    "XBINNING",
    "YBINNING",
    "NAXIS",
    "NAXIS1",
    "NAXIS2",
    "BITPIX",
    "BUNIT",
    "CTYPE1",
    "CTYPE2",
    "CRVAL1",
    "CRVAL2",
    "CRPIX1",
    "CRPIX2",
    "RADESYS",
    "EQUINOX",
)


def main():
    files = sorted(DATA_DIR.glob("*.fits"))

    if len(files) != 2:
        raise RuntimeError(
            f"Expected 2 narrowband observations, found {len(files)}."
        )

    print("Messier 76: Narrowband Observation Inventory")
    print("=" * 65)
    print(f"Observations found: {len(files)}")

    for path in files:
        header = fits.getheader(path)

        print("\n" + "=" * 65)
        print(f"Filename: {path.name}")
        print(f"File size: {path.stat().st_size:,} bytes")
        print("-" * 65)

        for key in HEADER_KEYS:
            value = header.get(key, "Not recorded")
            print(f"{key:12s}: {value}")

    print("\nObservation metadata inspection complete.")


if __name__ == "__main__":
    main()

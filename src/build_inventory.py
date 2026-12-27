
"""Create a scientific observation inventory and SHA-256 manifest."""

import csv
import hashlib
from pathlib import Path

from astropy.io import fits


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "observations"
DOCS_DIR = ROOT / "docs"

EXPECTED_FILES = {
    "Methods_Hoon_Misal_Nizio_M76_14537824_Halpha_000.fits": "Halpha",
    "Methods_Hoon_Misal_Nizio_M76_14537824_OIII_001.fits": "OIII",
}


def sha256_checksum(path):
    """Return the SHA-256 checksum of a file."""

    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def main():
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    files = sorted(DATA_DIR.glob("*.fits"))

    if {path.name for path in files} != set(EXPECTED_FILES):
        raise RuntimeError(
            "The observational dataset does not match the expected files."
        )

    rows = []
    manifest_lines = []

    for path in files:
        header = fits.getheader(path)

        name = EXPECTED_FILES[path.name]
        relative_path = path.relative_to(ROOT).as_posix()
        checksum = sha256_checksum(path)

        row = {
            "filename": path.name,
            "relative_path": relative_path,
            "target": "Messier 76",
            "observation_id": "14537824",
            "filter": name,
            "header_filter": header.get("FILTER", ""),
            "date_obs": header.get("DATE-OBS", ""),
            "exposure_seconds": header.get("EXPTIME", ""),
            "telescope": header.get("TELESCOP", ""),
            "instrument": header.get("INSTRUME", ""),
            "width_pixels": header.get("NAXIS1", ""),
            "height_pixels": header.get("NAXIS2", ""),
            "x_binning": header.get("XBINNING", ""),
            "y_binning": header.get("YBINNING", ""),
            "bitpix": header.get("BITPIX", ""),
            "bunit": header.get("BUNIT", ""),
            "file_size_bytes": path.stat().st_size,
            "sha256": checksum,
        }

        rows.append(row)
        manifest_lines.append(f"{checksum}  {relative_path}\n")

        print(f"Inventory entry: {name}")
        print(f"SHA-256: {checksum}\n")

    manifest_path = DOCS_DIR / "observations.sha256"
    manifest_content = "".join(manifest_lines)

    if manifest_path.exists():
        existing = manifest_path.read_text(encoding="utf-8")

        if existing != manifest_content:
            raise RuntimeError(
                "Existing observation checksums do not match. "
                "The original manifest will not be overwritten."
            )

    manifest_path.write_text(
        manifest_content,
        encoding="utf-8",
        newline="\n",
    )

    inventory_path = DOCS_DIR / "observation_inventory.csv"

    with inventory_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0]),
            lineterminator="\n",
        )

        writer.writeheader()
        writer.writerows(rows)

    print(f"Created: {inventory_path.name}")
    print(f"Created: {manifest_path.name}")
    print(f"Observations documented: {len(rows)}")
    print("Observation inventory complete.")


if __name__ == "__main__":
    main()

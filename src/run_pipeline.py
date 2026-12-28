
"""Execute and verify the complete M76 scientific imaging pipeline."""

import os
import subprocess
import sys
import time

from pathlib import Path

from build_inventory import (
    EXPECTED_FILES,
    sha256_checksum,
)


ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data" / "observations"

MANIFEST_PATH = ROOT / "docs" / "observations.sha256"


PIPELINE_STAGES = (
    "inspect_observations.py",
    "analyze_observations.py",
    "register_observations.py",
    "compare_registered.py",
    "validate_alignment.py",
    "estimate_translation.py",
    "refine_registration.py",
    "validate_refinement.py",
    "create_composites.py",
    "inspect_profile_geometry.py",
    "extract_profiles.py",
    "measure_profile_peaks.py",
    "validate_profile_geometry.py",
)


SUMMARY_FILES = {
    "image_statistics.csv":
        ROOT / "data" / "diagnostics" / "image_statistics.csv",

    "alignment_statistics.csv":
        ROOT / "data" / "diagnostics" / "alignment_statistics.csv",

    "translation_validation.csv":
        ROOT / "data" / "diagnostics" / "translation_validation.csv",

    "refined_alignment_statistics.csv":
        ROOT / "data" / "diagnostics" / "refined_alignment_statistics.csv",

    "composite_display_limits.csv":
        ROOT / "data" / "composites" / "composite_display_limits.csv",

    "profile_peak_measurements.csv":
        ROOT / "data" / "profiles" / "profile_peak_measurements.csv",

    "profile_geometry_validation.csv":
        ROOT / "data" / "profiles" / "profile_geometry_validation.csv",
}


def verify_observations():
    """Verify all expected observations against archived checksums."""

    if not MANIFEST_PATH.is_file():

        raise FileNotFoundError(
            "Archived observation checksum manifest is missing."
        )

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

        if relative_path in entries:

            raise ValueError(
                f"Duplicate checksum entry: {relative_path}"
            )

        entries[relative_path] = checksum

    expected_paths = {
        f"data/observations/{filename}"
        for filename in EXPECTED_FILES
    }

    if set(entries) != expected_paths:

        raise RuntimeError(
            "Observation checksum manifest does not match "
            "the expected dataset."
        )

    actual_files = {
        path.name
        for path in DATA_DIR.glob("*.fits")
    }

    if actual_files != set(EXPECTED_FILES):

        raise RuntimeError(
            "The original observation dataset is missing, "
            "incomplete, or unexpected."
        )

    for relative_path, expected_checksum in entries.items():

        path = ROOT / relative_path

        actual_checksum = sha256_checksum(path)

        if actual_checksum != expected_checksum:

            raise RuntimeError(
                f"Observation checksum mismatch: {path.name}"
            )

        print(
            f"Verified: {path.name}",
            flush=True,
        )

    print(
        "Both original observations verified.",
        flush=True,
    )


def run_stage(script):
    """Execute a scientific processing stage."""

    path = ROOT / "src" / script

    if not path.is_file():

        raise FileNotFoundError(
            f"Pipeline script missing: {script}"
        )

    env = os.environ.copy()

    env["MPLBACKEND"] = "Agg"

    subprocess.run(
        [
            sys.executable,
            str(path),
        ],
        cwd=ROOT,
        env=env,
        check=True,
    )


def load_archived_results():
    """Read the numerical reproducibility baselines."""

    archived = {}

    for filename in SUMMARY_FILES:

        path = ROOT / "results" / filename

        if not path.is_file():

            raise FileNotFoundError(
                f"Archived result missing: {filename}"
            )

        archived[filename] = path.read_bytes()

    return archived


def compare_archived_results(archived):
    """Compare regenerated summaries with the archived baselines."""

    mismatches = []

    print(
        "\nReproducibility comparison",
        flush=True,
    )

    print("=" * 65, flush=True)

    for filename, generated_path in SUMMARY_FILES.items():

        if not generated_path.is_file():

            raise FileNotFoundError(
                f"Generated result missing: {filename}"
            )

        archive_path = ROOT / "results" / filename

        if archive_path.read_bytes() != archived[filename]:

            raise RuntimeError(
                f"Archived baseline was modified: {filename}"
            )

        generated = generated_path.read_bytes()

        if generated == archived[filename]:

            print(
                f"IDENTICAL: {filename}",
                flush=True,
            )

        else:

            print(
                f"DIFFERENT: {filename}",
                flush=True,
            )

            mismatches.append(filename)

    identical = len(SUMMARY_FILES) - len(mismatches)

    print(
        f"\nIdentical archived summaries: "
        f"{identical}/{len(SUMMARY_FILES)}",
        flush=True,
    )

    if mismatches:

        raise RuntimeError(
            "Byte-for-byte reproducibility comparison failed: "
            + ", ".join(mismatches)
        )


def main():

    start_time = time.perf_counter()

    print(
        "Messier 76 Scientific Imaging Pipeline",
        flush=True,
    )

    print("=" * 65, flush=True)

    print(
        "\nVerifying original observations...",
        flush=True,
    )

    verify_observations()

    original_manifest = MANIFEST_PATH.read_bytes()

    archived = load_archived_results()

    for index, script in enumerate(
        PIPELINE_STAGES,
        start=1,
    ):

        print(
            f"\n[{index}/{len(PIPELINE_STAGES)}] {script}",
            flush=True,
        )

        print("-" * 65, flush=True)

        run_stage(script)

    print(
        "\nRunning automated tests...",
        flush=True,
    )

    subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
        ],
        cwd=ROOT,
        check=True,
    )

    print(
        "\nVerifying original observations again...",
        flush=True,
    )

    if MANIFEST_PATH.read_bytes() != original_manifest:

        raise RuntimeError(
            "Original checksum manifest was modified."
        )

    verify_observations()

    compare_archived_results(archived)

    elapsed = time.perf_counter() - start_time

    print(
        f"\nTotal runtime: {elapsed:.2f} seconds",
        flush=True,
    )

    print(
        "Scientific imaging pipeline complete.",
        flush=True,
    )


if __name__ == "__main__":

    main()

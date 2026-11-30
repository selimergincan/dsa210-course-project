"""Verify Dataverse archive files and the frozen fixture ledger."""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_REGIONS = {
    "Turkey",
    "Adana",
    "Ankara",
    "Antalya",
    "Bursa",
    "Diyarbakır",
    "Eskişehir",
    "Gaziantep",
    "Istanbul",
    "Izmir",
    "Kayseri",
    "Konya",
    "Mersin",
}
EXPECTED_MONTHS = {f"2023-{month:02d}" for month in range(1, 7)}


def verify_archives(manifest_path: Path, raw_dir: Path) -> dict:
    with manifest_path.open(encoding="utf-8-sig", newline="") as stream:
        manifest = list(csv.DictReader(stream))
    required = {
        "region",
        "month",
        "file_name",
        "file_id",
        "bytes",
        "checksum_type",
        "checksum",
        "dataverse_version",
    }
    if not manifest or not required.issubset(manifest[0]):
        raise ValueError(f"Manifest must contain columns: {sorted(required)}")
    if len(manifest) != 78:
        raise ValueError(f"Expected 78 manifest records, found {len(manifest)}")
    if len({row["file_name"] for row in manifest}) != 78:
        raise ValueError("Manifest contains duplicate archive filenames")
    if {row["region"] for row in manifest} != EXPECTED_REGIONS:
        raise ValueError("Manifest region set differs from the expected 13 regions")
    if {row["month"] for row in manifest} != EXPECTED_MONTHS:
        raise ValueError("Manifest does not cover all six months of 2023")
    if any(row["dataverse_version"] != "8.0" for row in manifest):
        raise ValueError("Manifest contains a Dataverse version other than 8.0")

    expected = {row["file_name"] for row in manifest}
    actual = {path.name for path in raw_dir.glob("*.jsons.gz")}
    if actual != expected:
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        raise ValueError(f"Raw file set mismatch; missing={missing}, extra={extra}")

    for row in manifest:
        path = raw_dir / row["file_name"]
        if path.stat().st_size != int(row["bytes"]):
            raise ValueError(f"Size mismatch: {path.name}")
        algorithm = row["checksum_type"].lower()
        digest = hashlib.new(algorithm)
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest().lower() != row["checksum"].lower():
            raise ValueError(f"{algorithm} checksum mismatch: {path.name}")
        with gzip.open(path, "rb") as compressed:
            while compressed.read(1024 * 1024):
                pass

    return {
        "files": len(manifest),
        "regions": len(EXPECTED_REGIONS),
        "months": len(EXPECTED_MONTHS),
        "dataverse_version": "8.0",
        "checksums_and_gzip": "passed",
    }


def verify_fixtures(path: Path) -> dict:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        fixtures = list(csv.DictReader(stream))
    if len(fixtures) != 28:
        raise ValueError(f"Expected 28 fixture rows, found {len(fixtures)}")
    ids = [row["fixture_id"] for row in fixtures]
    if len(set(ids)) != len(ids):
        raise ValueError("Fixture ledger contains duplicate IDs")
    counts = Counter(row["status"] for row in fixtures)
    if counts != Counter({"played": 26, "not_played_awarded": 2}):
        raise ValueError(f"Unexpected fixture status counts: {dict(counts)}")
    for row in fixtures:
        required = (
            row["fixture_id"],
            row["competition"],
            row["home"],
            row["away"],
            row["status"],
            row["source"],
        )
        if any(not value or value != value.strip() for value in required):
            raise ValueError("Fixture ledger has a blank or padded required field")
        if not row["source"].startswith("https://"):
            raise ValueError("Fixture source is not HTTPS")
        if row["status"] == "played" and not row["kickoff_tsi"]:
            raise ValueError("Played fixture is missing its kickoff")
        if row["status"] == "not_played_awarded" and row["kickoff_tsi"]:
            raise ValueError("Unplayed awarded fixture must not have an analysis kickoff")
    main = [
        row for row in fixtures
        if row["status"] == "played" and not row["kickoff_tsi"].startswith("2023-05")
    ]
    development = [
        row for row in fixtures
        if row["status"] == "played" and row["kickoff_tsi"].startswith("2023-05")
    ]
    if len(main) != 21 or len(development) != 5:
        raise ValueError("Expected 21 held-out and five May development fixtures")
    return {
        "fixture_rows": len(fixtures),
        "played": 26,
        "not_played_awarded": 2,
        "held_out_main": len(main),
        "may_development": len(development),
    }


def main() -> None:
    report = {
        "archives": verify_archives(
            PROJECT_ROOT / "data/dataverse_manifest.csv",
            PROJECT_ROOT / "data/raw",
        ),
        "fixtures": verify_fixtures(PROJECT_ROOT / "data/fixtures_2023_h1.csv"),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

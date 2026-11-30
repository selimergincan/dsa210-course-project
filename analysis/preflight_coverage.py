"""Metadata-only coverage audit; never reads trend names or labels."""

from __future__ import annotations

import argparse
import csv
import gzip
import json
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable, Mapping, Sequence


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CITY_REGIONS = (
    "Adana", "Ankara", "Antalya", "Bursa", "Diyarbakır", "Eskişehir",
    "Gaziantep", "Istanbul", "Izmir", "Kayseri", "Konya", "Mersin",
)
REGIONS = ("Turkey", *CITY_REGIONS)
HALF_HOUR = timedelta(minutes=30)
PHASE_LENGTH = timedelta(hours=3)


def parse_aware(value: str) -> datetime:
    timestamp = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    if timestamp.tzinfo is None:
        raise ValueError(f"Timestamp has no timezone: {value!r}")
    return timestamp.astimezone(timezone.utc)


def phase_intervals(kickoff: datetime, phase: str) -> list[tuple[datetime, datetime]]:
    kickoff = kickoff.astimezone(timezone.utc)
    start = kickoff - PHASE_LENGTH if phase == "pre" else kickoff
    if phase not in {"pre", "post"}:
        raise ValueError(f"Unknown phase: {phase}")
    return [
        (start + i * HALF_HOUR, start + (i + 1) * HALF_HOUR)
        for i in range(6)
    ]


def read_metadata_snapshots(
    path: Path,
    active_windows: Sequence[tuple[datetime, datetime]],
) -> tuple[list[dict], dict[str, int]]:
    """Read timestamps and trend-list lengths only, for availability screening."""
    snapshots: dict[datetime, int] = {}
    conflicts: set[datetime] = set()
    identical_metadata_duplicates = 0
    conflicting_length_timestamps = 0
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            try:
                record = json.loads(line)
                timestamp = parse_aware(record["as_of"])
            except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"Invalid record at {path.name}:{line_number}: {exc}") from exc
            if not any(start <= timestamp < end for start, end in active_windows):
                continue
            trend_items = record.get("trends")
            if not isinstance(trend_items, list):
                raise ValueError(f"Missing trends list at {path.name}:{line_number}")
            trend_count = len(trend_items)
            if timestamp in conflicts:
                continue
            prior = snapshots.get(timestamp)
            if prior is None:
                snapshots[timestamp] = trend_count
            elif prior == trend_count:
                identical_metadata_duplicates += 1
            else:
                conflicts.add(timestamp)
                snapshots.pop(timestamp, None)
                conflicting_length_timestamps += 1
    return (
        [{"time": time, "list_length": size} for time, size in sorted(snapshots.items())],
        {
            "identical_metadata_duplicates": identical_metadata_duplicates,
            "conflicting_length_timestamps": conflicting_length_timestamps,
        },
    )


def select_nearest_metadata(
    records: Iterable[Mapping],
    start: datetime,
    end: datetime,
    target: datetime,
) -> Mapping | None:
    candidates = [row for row in records if start <= row["time"] < end]
    return min(
        candidates,
        key=lambda row: (abs(row["time"] - target), row["time"]),
        default=None,
    )


def load_main_fixtures(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    main = [
        row for row in rows
        if row["status"] == "played" and not row["kickoff_tsi"].startswith("2023-05")
    ]
    if len(main) != 21:
        raise ValueError(f"Expected 21 held-out played fixtures; found {len(main)}")
    return main


def audit_coverage(
    fixtures: Sequence[Mapping],
    data_dir: Path,
    regions: Sequence[str] = REGIONS,
) -> dict:
    by_month: dict[str, list[Mapping]] = defaultdict(list)
    for fixture in fixtures:
        by_month[fixture["kickoff_tsi"][:7]].append(fixture)

    snapshots_by_month: dict[str, dict[str, list[dict]]] = {}
    duplicate_totals = {
        "identical_metadata_duplicates": 0,
        "conflicting_length_timestamps": 0,
    }
    for month, month_fixtures in sorted(by_month.items()):
        windows = []
        for fixture in month_fixtures:
            kickoff = parse_aware(fixture["kickoff_tsi"])
            windows.append((kickoff - PHASE_LENGTH, kickoff + PHASE_LENGTH))
        snapshots_by_month[month] = {}
        for region in regions:
            path = data_dir / f"{region}_{month}.jsons.gz"
            rows, duplicates = read_metadata_snapshots(path, windows)
            snapshots_by_month[month][region] = rows
            for key, value in duplicates.items():
                duplicate_totals[key] += value

    counts: dict[tuple[str, str, str], int] = defaultdict(int)
    for fixture in fixtures:
        kickoff = parse_aware(fixture["kickoff_tsi"])
        month = fixture["kickoff_tsi"][:7]
        records = snapshots_by_month[month]
        for phase in ("pre", "post"):
            for start, end in phase_intervals(kickoff, phase):
                midpoint = start + HALF_HOUR / 2
                country = select_nearest_metadata(records["Turkey"], start, end, midpoint)
                for city in regions:
                    if city == "Turkey":
                        continue
                    local = (
                        select_nearest_metadata(records[city], start, end, country["time"])
                        if country is not None else None
                    )
                    if country is None or local is None:
                        continue
                    gap = abs((local["time"] - country["time"]).total_seconds()) / 60
                    if gap <= 10 and min(country["list_length"], local["list_length"]) >= 10:
                        counts[(fixture["fixture_id"], phase, city)] += 1

    per_fixture = []
    for fixture in fixtures:
        row = {"fixture_id": fixture["fixture_id"]}
        both_phase_cities = 0
        for phase in ("pre", "post"):
            city_counts = [
                counts[(fixture["fixture_id"], phase, city)]
                for city in regions if city != "Turkey"
            ]
            row[f"{phase}_valid_city_bins"] = sum(city_counts)
            row[f"{phase}_cities_with_at_least_4_of_6"] = sum(n >= 4 for n in city_counts)
        for city in regions:
            if city == "Turkey":
                continue
            if all(counts[(fixture["fixture_id"], phase, city)] >= 4 for phase in ("pre", "post")):
                both_phase_cities += 1
        row["cities_with_at_least_4_of_6_in_both_phases"] = both_phase_cities
        per_fixture.append(row)

    city_count = sum(region != "Turkey" for region in regions)
    possible_per_phase = len(fixtures) * city_count * 6
    valid_per_phase = {
        phase: sum(
            count for (fixture_id, row_phase, city), count in counts.items()
            if row_phase == phase
        )
        for phase in ("pre", "post")
    }
    return {
        "method": "metadata-only; timestamps and trend-list lengths only",
        "trend_names_read": False,
        "fixtures": len(fixtures),
        "cities": city_count,
        "possible_city_bins_per_phase": possible_per_phase,
        "valid_city_bins_per_phase": valid_per_phase,
        "all_fixtures_have_all_cities_with_at_least_4_of_6_in_both_phases": all(
            row["cities_with_at_least_4_of_6_in_both_phases"] == city_count
            for row in per_fixture
        ),
        "duplicate_metadata_counts": duplicate_totals,
        "per_fixture": per_fixture,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixtures", type=Path, default=PROJECT_ROOT / "data/fixtures_2023_h1.csv")
    parser.add_argument("--data-dir", type=Path, default=PROJECT_ROOT / "data/raw")
    parser.add_argument("--output", type=Path, default=PROJECT_ROOT / "outputs/preflight_coverage.json")
    args = parser.parse_args()
    result = audit_coverage(load_main_fixtures(args.fixtures), args.data_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "per_fixture"}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

"""Reproducible analysis of event-specific trend visibility around Fenerbahce matches.

The main analysis is deliberately blocked until every held-out fixture has at
least one sourced, verified label in data/match_labels.csv.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import html
import json
import math
import random
import unicodedata
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import mean
from typing import Iterable, Mapping, Sequence


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CITY_REGIONS = (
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
)
DEVELOPMENT_MONTH = "2023-05"
MAIN_MATCH_COUNT = 21
DEVELOPMENT_MATCH_COUNT = 5
PHASES = ("pre", "post")
PHASE_LABELS = {"pre": "Before kickoff", "post": "Kickoff to +3h"}
BIN_LENGTH = timedelta(minutes=30)
WINDOW_LENGTH = timedelta(hours=3)
MAIN_TOLERANCE_MINUTES = 10
MIN_LIST_LENGTH = 10
MIN_VALID_BINS = 4
MIN_CITIES_PER_FIXTURE = 8
MIN_FIXTURES_FOR_TYPE_INFERENCE = 8
BOOTSTRAP_SEED = 20261130
BOOTSTRAP_REPLICATES = 10000

LABEL_COLUMNS = {
    "fixture_id",
    "label",
    "label_type",
    "tier",
    "status",
    "source_type",
    "source_url",
    "source_date",
    "rationale",
}
LABEL_TYPES = {"official_match_hashtag", "canonical_fixture_pair"}


def normalize_label(value: str) -> str:
    """Normalize Unicode, Turkish case, hashtag marks, punctuation, and spacing."""
    text = unicodedata.normalize("NFC", value)
    text = text.translate(str.maketrans({"I": "ı", "İ": "i"})).lower()
    text = "".join(
        " " if unicodedata.category(character).startswith("P") else character
        for character in text
    )
    return " ".join(text.split())


def parse_datetime(value: str) -> datetime:
    """Parse an ISO timestamp and return an aware UTC datetime."""
    timestamp = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    if timestamp.tzinfo is None:
        raise ValueError(f"Timestamp has no timezone: {value!r}")
    return timestamp.astimezone(timezone.utc)


def phase_intervals(kickoff: datetime, phase: str) -> list[tuple[datetime, datetime]]:
    """Return six half-open, kickoff-relative intervals for a phase."""
    if kickoff.tzinfo is None:
        raise ValueError("Kickoff must include a timezone")
    kickoff = kickoff.astimezone(timezone.utc)
    if phase == "pre":
        start = kickoff - WINDOW_LENGTH
    elif phase == "post":
        start = kickoff
    else:
        raise ValueError(f"Unknown match phase: {phase}")
    return [
        (start + i * BIN_LENGTH, start + (i + 1) * BIN_LENGTH)
        for i in range(6)
    ]


def select_nearest(
    records: Iterable[Mapping],
    start: datetime,
    end: datetime,
    target: datetime,
) -> Mapping | None:
    """Select a record in [start, end); exact ties go to the earlier timestamp."""
    candidates = [
        row for row in records
        if start <= row["time"] < end
    ]
    return min(
        candidates,
        key=lambda row: (abs(row["time"] - target), row["time"]),
        default=None,
    )


def classify_presence(
    country_names: Iterable[str],
    city_names: Iterable[str],
    aliases: set[str],
    depth: int | None = 10,
) -> str:
    """Classify a pair of lists into the four predeclared outcome cells."""
    country = set(country_names if depth is None else list(country_names)[:depth])
    city = set(city_names if depth is None else list(city_names)[:depth])
    country_seen = bool(country & aliases)
    city_seen = bool(city & aliases)
    if country_seen and city_seen:
        return "both"
    if city_seen:
        return "city_only"
    if country_seen:
        return "country_only"
    return "neither"


def load_fixtures(path: Path) -> tuple[list[dict], list[dict]]:
    """Validate the fixture ledger and return held-out and May pilot matches."""
    with path.open(encoding="utf-8-sig", newline="") as stream:
        fixtures = list(csv.DictReader(stream))
    required = {
        "fixture_id",
        "kickoff_tsi",
        "competition",
        "home",
        "away",
        "status",
        "source",
    }
    if not fixtures or not required.issubset(fixtures[0]):
        raise ValueError(f"Fixture CSV must contain columns: {sorted(required)}")

    seen_ids: set[str] = set()
    played: list[dict] = []
    not_played: list[dict] = []
    for row in fixtures:
        required_values = [
            row["fixture_id"],
            row["competition"],
            row["home"],
            row["away"],
            row["status"],
            row["source"],
        ]
        if any(not value or value != value.strip() for value in required_values):
            raise ValueError(f"Blank or padded field in fixture {row.get('fixture_id')}")
        fixture_id = row["fixture_id"]
        if fixture_id in seen_ids:
            raise ValueError(f"Duplicate fixture_id: {fixture_id}")
        seen_ids.add(fixture_id)
        if not row["source"].startswith("https://"):
            raise ValueError(f"Fixture source is not an HTTPS URL: {fixture_id}")
        if row["status"] == "played":
            if not row["kickoff_tsi"] or row["kickoff_tsi"] != row["kickoff_tsi"].strip():
                raise ValueError(f"Played fixture has no valid kickoff: {fixture_id}")
            parse_datetime(row["kickoff_tsi"])
            played.append(row)
        elif row["status"] == "not_played_awarded":
            if row["kickoff_tsi"]:
                raise ValueError(f"Unplayed fixture has an analysis kickoff: {fixture_id}")
            not_played.append(row)
        else:
            raise ValueError(f"Unexpected fixture status for {fixture_id}: {row['status']}")

    development = [
        row for row in played if row["kickoff_tsi"].startswith(DEVELOPMENT_MONTH)
    ]
    main = [
        row for row in played if not row["kickoff_tsi"].startswith(DEVELOPMENT_MONTH)
    ]
    if len(fixtures) != 28 or len(played) != 26 or len(not_played) != 2:
        raise ValueError("Fixture ledger no longer matches the frozen 28/26/2 scope")
    if len(main) != MAIN_MATCH_COUNT or len(development) != DEVELOPMENT_MATCH_COUNT:
        raise ValueError("Expected 21 held-out matches and five May development matches")
    return main, development


def load_label_map(
    path: Path,
    fixture_ids: set[str],
) -> tuple[dict[str, set[str]], dict[str, str]]:
    """Load one source-backed primary label and its type for every held-out fixture."""
    if not path.is_file():
        raise FileNotFoundError(
            f"Label dictionary not found: {path}. Main outcome calculation is blocked."
        )
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None or not LABEL_COLUMNS.issubset(reader.fieldnames):
            raise ValueError(f"Label CSV must contain columns: {sorted(LABEL_COLUMNS)}")
        rows = list(reader)

    labels: dict[str, set[str]] = defaultdict(set)
    label_types: dict[str, str] = {}
    primary_counts: dict[str, int] = defaultdict(int)
    for row in rows:
        fixture_id = row["fixture_id"].strip()
        if fixture_id not in fixture_ids:
            raise ValueError(f"Label references a fixture outside the main sample: {fixture_id}")
        if row["tier"].strip() not in {"primary", "sensitivity"}:
            raise ValueError(f"Unexpected label tier for {fixture_id}")
        if row["status"].strip() not in {"verified", "candidate", "ambiguous", "rejected"}:
            raise ValueError(f"Unexpected label status for {fixture_id}")
        label_type = row["label_type"].strip()
        if label_type not in LABEL_TYPES:
            raise ValueError(f"Unexpected label_type for {fixture_id}: {label_type}")
        if row["status"].strip() != "verified" or row["tier"].strip() != "primary":
            continue
        primary_counts[fixture_id] += 1
        if primary_counts[fixture_id] > 1:
            raise ValueError(f"Expected one verified primary label per fixture: {fixture_id}")
        label = row["label"].strip()
        if not label or label != row["label"]:
            raise ValueError(f"Blank or padded verified label for {fixture_id}")
        if not row["source_url"].startswith("https://"):
            raise ValueError(f"Verified label needs an HTTPS source for {fixture_id}")
        if not row["source_date"].strip() or not row["source_type"].strip() or not row["rationale"].strip():
            raise ValueError(f"Verified label needs a date, source type, and rationale for {fixture_id}")
        labels[fixture_id].add(normalize_label(label))
        label_types[fixture_id] = label_type

    missing = sorted(fixture_id for fixture_id in fixture_ids if primary_counts[fixture_id] != 1)
    if missing:
        raise ValueError(
            "Exactly one sourced, verified primary label is required for each "
            f"held-out fixture. Missing: {', '.join(missing)}"
        )
    return dict(labels), label_types


def read_window_snapshots(
    path: Path,
    active_windows: Sequence[tuple[datetime, datetime]],
) -> tuple[list[dict], dict[str, int]]:
    """Stream one compressed JSONL archive and retain only event-window records."""
    if not path.is_file():
        raise FileNotFoundError(f"Missing archive: {path}")
    snapshots: dict[datetime, dict] = {}
    conflicts: set[datetime] = set()
    identical_duplicates = 0
    conflicting_duplicates = 0

    with gzip.open(path, "rt", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            try:
                record = json.loads(line)
                timestamp = parse_datetime(record["as_of"])
            except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"Invalid record at {path.name}:{line_number}: {exc}") from exc
            if not any(start <= timestamp < end for start, end in active_windows):
                continue
            trend_items = record.get("trends")
            if not isinstance(trend_items, list):
                raise ValueError(f"Missing trends list at {path.name}:{line_number}")
            names = []
            for item in trend_items:
                if not isinstance(item, dict) or not isinstance(item.get("name"), str):
                    raise ValueError(f"Invalid trend name at {path.name}:{line_number}")
                names.append(normalize_label(item["name"]))
            if timestamp in conflicts:
                continue
            snapshot = {
                "time": timestamp,
                "id": f"{path.stem}|{timestamp.isoformat()}",
                "names": names,
            }
            prior = snapshots.get(timestamp)
            if prior is None:
                snapshots[timestamp] = snapshot
            elif prior["names"] == names:
                identical_duplicates += 1
            else:
                conflicts.add(timestamp)
                snapshots.pop(timestamp, None)
                conflicting_duplicates += 1

    return sorted(snapshots.values(), key=lambda row: row["time"]), {
        "identical_duplicates": identical_duplicates,
        "conflicting_timestamps": conflicting_duplicates,
    }


def build_window_rows(
    fixtures: Sequence[dict],
    labels: Mapping[str, set[str]],
    data_dir: Path,
    label_types: Mapping[str, str] | None = None,
) -> tuple[list[dict], dict[str, int]]:
    """Pair country/city snapshots for each fixture, phase, interval, and city."""
    by_month: dict[str, list[dict]] = defaultdict(list)
    for fixture in fixtures:
        month = fixture["kickoff_tsi"][:7]
        kickoff = parse_datetime(fixture["kickoff_tsi"])
        by_month[month].append(fixture)

    output_rows: list[dict] = []
    duplicate_totals = {"identical_duplicates": 0, "conflicting_timestamps": 0}
    regions = ("Turkey", *CITY_REGIONS)

    for month, month_fixtures in sorted(by_month.items()):
        active_windows = []
        for fixture in month_fixtures:
            kickoff = parse_datetime(fixture["kickoff_tsi"])
            active_windows.append((kickoff - WINDOW_LENGTH, kickoff + WINDOW_LENGTH))

        snapshots: dict[str, list[dict]] = {}
        for region in regions:
            path = data_dir / f"{region}_{month}.jsons.gz"
            snapshots[region], duplicate_counts = read_window_snapshots(path, active_windows)
            for key, value in duplicate_counts.items():
                duplicate_totals[key] += value

        for fixture in month_fixtures:
            fixture_id = fixture["fixture_id"]
            kickoff = parse_datetime(fixture["kickoff_tsi"])
            aliases = {normalize_label(label) for label in labels[fixture_id]}
            for phase in PHASES:
                bins = phase_intervals(kickoff, phase)
                for city in CITY_REGIONS:
                    for bin_index, (start, end) in enumerate(bins, start=1):
                        midpoint = start + BIN_LENGTH / 2
                        country = select_nearest(snapshots["Turkey"], start, end, midpoint)
                        city_record = None
                        if country is not None:
                            city_record = select_nearest(
                                snapshots[city], start, end, country["time"]
                            )
                        gap_minutes = (
                            abs((city_record["time"] - country["time"]).total_seconds()) / 60
                            if country is not None and city_record is not None
                            else None
                        )
                        country_length = len(country["names"]) if country is not None else None
                        city_length = len(city_record["names"]) if city_record is not None else None
                        minimum_length = (
                            min(country_length, city_length)
                            if country_length is not None and city_length is not None
                            else None
                        )
                        row = {
                            "fixture_id": fixture_id,
                            "label_type": (
                                label_types.get(fixture_id, "")
                                if label_types is not None else ""
                            ),
                            "date": fixture["kickoff_tsi"][:10],
                            "competition": fixture["competition"],
                            "home": fixture["home"],
                            "away": fixture["away"],
                            "phase": phase,
                            "phase_label": PHASE_LABELS[phase],
                            "bin": bin_index,
                            "bin_start_utc": start.isoformat(),
                            "bin_end_utc": end.isoformat(),
                            "country_record_id": country["id"] if country else "",
                            "city": city,
                            "city_record_id": city_record["id"] if city_record else "",
                            "time_gap_minutes": (
                                round(gap_minutes, 3) if gap_minutes is not None else ""
                            ),
                            "country_list_length": country_length if country_length is not None else "",
                            "city_list_length": city_length if city_length is not None else "",
                            "minimum_list_length": minimum_length if minimum_length is not None else "",
                            "cell_5": "",
                            "cell_10": "",
                            "cell_20": "",
                            "cell_full": "",
                        }
                        if country is None:
                            row["selection_status"] = "missing_turkey_record"
                        elif city_record is None:
                            row["selection_status"] = "missing_city_record"
                        elif gap_minutes > 15:
                            row["selection_status"] = "gap_over_15m"
                        else:
                            row["selection_status"] = "selected"
                            for depth in (5, 10, 20):
                                if country_length >= depth and city_length >= depth:
                                    row[f"cell_{depth}"] = classify_presence(
                                        country["names"], city_record["names"], aliases, depth
                                    )
                            row["cell_full"] = classify_presence(
                                country["names"], city_record["names"], aliases, None
                            )

                        output_rows.append(row)

    return output_rows, duplicate_totals


def city_phase_summaries(
    window_rows: Sequence[Mapping],
    tolerance_minutes: int = MAIN_TOLERANCE_MINUTES,
    depth: str = "10",
    common_minimum_length: int | None = None,
) -> list[dict]:
    """Summarize four-cell counts for each fixture, city, phase, and list depth."""
    cell_key = "cell_full" if depth == "full" else f"cell_{depth}"
    groups: dict[tuple[str, str, str], list[Mapping]] = defaultdict(list)
    for row in window_rows:
        groups[(row["fixture_id"], row["phase"], row["city"])].append(row)

    summaries = []
    all_fixtures = sorted({row["fixture_id"] for row in window_rows})
    for fixture_id in all_fixtures:
        for phase in PHASES:
            for city in CITY_REGIONS:
                group = groups.get((fixture_id, phase, city), [])
                counts = {"both": 0, "city_only": 0, "country_only": 0, "neither": 0}
                for row in group:
                    if not row["cell_10"] and depth == "full":
                        continue
                    gap = row["time_gap_minutes"]
                    if gap == "" or float(gap) > tolerance_minutes:
                        continue
                    min_length = row["minimum_list_length"]
                    if min_length == "" or (
                        common_minimum_length is not None
                        and int(min_length) < common_minimum_length
                    ):
                        continue
                    cell = row[cell_key]
                    if cell in counts:
                        counts[cell] += 1
                valid = sum(counts.values())
                mismatch = counts["city_only"] + counts["country_only"]
                summaries.append(
                    {
                        "fixture_id": fixture_id,
                        "label_type": group[0].get("label_type", "") if group else "",
                        "phase": phase,
                        "city": city,
                        "depth": depth,
                        "tolerance_minutes": tolerance_minutes,
                        "valid_bins": valid,
                        **{f"n_{key}": value for key, value in counts.items()},
                        "mismatch_bins": mismatch,
                        "mismatch_rate": mismatch / valid if valid else "",
                        "eligible_4_of_6": valid >= MIN_VALID_BINS,
                    }
                )
    return summaries


def fixture_phase_summaries(
    city_summaries: Sequence[Mapping],
    min_cities_per_fixture: int = MIN_CITIES_PER_FIXTURE,
) -> list[dict]:
    """Pair pre/post phases over cities eligible in both phases."""
    by_key = {
        (row["fixture_id"], row["phase"], row["city"], row["depth"]): row
        for row in city_summaries
    }
    fixture_ids = sorted({row["fixture_id"] for row in city_summaries})
    results = []
    for fixture_id in fixture_ids:
        eligible_cities = []
        for city in CITY_REGIONS:
            pre = by_key.get((fixture_id, "pre", city, "10"))
            post = by_key.get((fixture_id, "post", city, "10"))
            if pre and post and pre["eligible_4_of_6"] and post["eligible_4_of_6"]:
                eligible_cities.append(city)

        if len(eligible_cities) < min_cities_per_fixture:
            continue
        pre_rows = [
            by_key[(fixture_id, "pre", city, "10")] for city in eligible_cities
        ]
        post_rows = [
            by_key[(fixture_id, "post", city, "10")] for city in eligible_cities
        ]
        pre_full = [
            by_key[(fixture_id, "pre", city, "full")] for city in eligible_cities
        ]
        post_full = [
            by_key[(fixture_id, "post", city, "full")] for city in eligible_cities
        ]
        pre_rate = mean(float(row["mismatch_rate"]) for row in pre_rows)
        post_rate = mean(float(row["mismatch_rate"]) for row in post_rows)
        pre_full_rate = mean(float(row["mismatch_rate"]) for row in pre_full)
        post_full_rate = mean(float(row["mismatch_rate"]) for row in post_full)
        results.append(
            {
                "fixture_id": fixture_id,
                "label_type": pre_rows[0].get("label_type", "") if pre_rows else "",
                "eligible_cities_both_phases": len(eligible_cities),
                "pre_top10_mismatch_rate": pre_rate,
                "post_top10_mismatch_rate": post_rate,
                "post_minus_pre_top10": post_rate - pre_rate,
                "pre_full_list_mismatch_rate": pre_full_rate,
                "post_full_list_mismatch_rate": post_full_rate,
                "pre_full_minus_top10": pre_full_rate - pre_rate,
                "post_full_minus_top10": post_full_rate - post_rate,
            }
        )
    return results


def sign_test_two_sided(values: Sequence[float]) -> dict[str, float | int]:
    """Two-sided exact sign test, excluding zero differences."""
    epsilon = 1e-12
    nonzero = [value for value in values if abs(value) > epsilon]
    positive = sum(value > 0 for value in nonzero)
    negative = len(nonzero) - positive
    if not nonzero:
        return {"n_nonzero": 0, "positive": 0, "negative": 0, "p_value": 1.0}
    tail = min(positive, negative)
    probability = sum(math.comb(len(nonzero), k) for k in range(tail + 1))
    p_value = min(1.0, 2 * probability / (2 ** len(nonzero)))
    return {
        "n_nonzero": len(nonzero),
        "positive": positive,
        "negative": negative,
        "p_value": p_value,
    }


def bootstrap_mean_ci(
    values: Sequence[float],
    seed: int = BOOTSTRAP_SEED,
    replicates: int = BOOTSTRAP_REPLICATES,
) -> tuple[float | None, float | None]:
    """Percentile 95% interval resampling fixture-level values."""
    if not values:
        return None, None
    rng = random.Random(seed)
    n = len(values)
    samples = sorted(
        mean(rng.choice(values) for _ in range(n))
        for _ in range(replicates)
    )

    def quantile(probability: float) -> float:
        position = (len(samples) - 1) * probability
        low = math.floor(position)
        high = math.ceil(position)
        if low == high:
            return samples[low]
        fraction = position - low
        return samples[low] * (1 - fraction) + samples[high] * fraction

    return quantile(0.025), quantile(0.975)


def write_csv(path: Path, rows: Sequence[Mapping]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def overall_summary(fixture_rows: Sequence[Mapping]) -> list[dict]:
    """Create the primary paired phase estimate and descriptive depth results."""
    if not fixture_rows:
        raise ValueError("No fixtures meet the predeclared primary coverage threshold")
    deltas = [float(row["post_minus_pre_top10"]) for row in fixture_rows]
    low, high = bootstrap_mean_ci(deltas)
    test = sign_test_two_sided(deltas)
    return [
        {
            "measure": "primary_phase_change_top10_post_minus_pre",
            "n_fixtures": len(fixture_rows),
            "pre_mean_mismatch_rate": mean(
                float(row["pre_top10_mismatch_rate"]) for row in fixture_rows
            ),
            "post_mean_mismatch_rate": mean(
                float(row["post_top10_mismatch_rate"]) for row in fixture_rows
            ),
            "mean_difference": mean(deltas),
            "bootstrap_95_low": low,
            "bootstrap_95_high": high,
            "sign_test_n_nonzero": test["n_nonzero"],
            "sign_test_positive": test["positive"],
            "sign_test_negative": test["negative"],
            "sign_test_p_two_sided": test["p_value"],
        },
        {
            "measure": "secondary_full_list_pre_minus_top10",
            "n_fixtures": len(fixture_rows),
            "pre_mean_mismatch_rate": mean(
                float(row["pre_full_list_mismatch_rate"]) for row in fixture_rows
            ),
            "post_mean_mismatch_rate": "",
            "mean_difference": mean(
                float(row["pre_full_minus_top10"]) for row in fixture_rows
            ),
            "bootstrap_95_low": "",
            "bootstrap_95_high": "",
            "sign_test_n_nonzero": "",
            "sign_test_positive": "",
            "sign_test_negative": "",
            "sign_test_p_two_sided": "",
        },
        {
            "measure": "secondary_full_list_post_minus_top10",
            "n_fixtures": len(fixture_rows),
            "pre_mean_mismatch_rate": "",
            "post_mean_mismatch_rate": mean(
                float(row["post_full_list_mismatch_rate"]) for row in fixture_rows
            ),
            "mean_difference": mean(
                float(row["post_full_minus_top10"]) for row in fixture_rows
            ),
            "bootstrap_95_low": "",
            "bootstrap_95_high": "",
            "sign_test_n_nonzero": "",
            "sign_test_positive": "",
            "sign_test_negative": "",
            "sign_test_p_two_sided": "",
        },
    ]


def leave_one_fixture_out(fixture_rows: Sequence[Mapping]) -> list[dict]:
    """Recompute the primary descriptive contrast after omitting each fixture."""
    results = []
    for excluded in fixture_rows:
        remaining = [
            row for row in fixture_rows
            if row["fixture_id"] != excluded["fixture_id"]
        ]
        if not remaining:
            continue
        pre = mean(float(row["pre_top10_mismatch_rate"]) for row in remaining)
        post = mean(float(row["post_top10_mismatch_rate"]) for row in remaining)
        results.append(
            {
                "excluded_fixture_id": excluded["fixture_id"],
                "n_remaining_fixtures": len(remaining),
                "pre_mean_mismatch_rate": pre,
                "post_mean_mismatch_rate": post,
                "mean_difference": post - pre,
            }
        )
    return results


def make_slope_svg(fixture_rows: Sequence[Mapping], output_path: Path) -> None:
    """Render a compact, dependency-free two-panel match-level slope chart."""
    width, height = 960, 720
    left, right = 150, 850
    panel_tops = (112, 410)
    panel_height = 220
    y_axis_max = 0.4
    y_for = lambda value, top: top + panel_height * (1 - float(value) / y_axis_max)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text{font-family:Arial,sans-serif;fill:#172033}.grid{stroke:#d9dee8;stroke-width:1}.game{stroke:#52749e;stroke-opacity:.38;stroke-width:1.8}.point{fill:#315f91;fill-opacity:.65}.mean{stroke:#122b45;stroke-width:4}.meanpoint{fill:#122b45}</style>',
        '<text x="48" y="42" font-size="25" font-weight="700">When did a match label appear on only one list?</text>',
        '<text x="48" y="69" font-size="14">Each thin line shows one Fenerbahçe match. The thick line shows the mean across matches.</text>',
    ]
    panels = (
        ("First 10 archived entries", "pre_top10_mismatch_rate", "post_top10_mismatch_rate"),
        ("Full returned lists", "pre_full_list_mismatch_rate", "post_full_list_mismatch_rate"),
    )
    for panel_index, (title, pre_key, post_key) in enumerate(panels):
        top = panel_tops[panel_index]
        bottom = top + panel_height
        parts.append(f'<text x="{left}" y="{top - 22}" font-size="18" font-weight="700">{html.escape(title)}</text>')
        for tick in range(0, 41, 10):
            value = tick / 100
            y = y_for(value, top)
            parts.append(f'<line class="grid" x1="{left}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}"/>')
            parts.append(f'<text x="{left - 24}" y="{y + 5:.1f}" text-anchor="end" font-size="12">{tick}%</text>')
        points_pre = [float(row[pre_key]) for row in fixture_rows]
        points_post = [float(row[post_key]) for row in fixture_rows]
        for pre, post in zip(points_pre, points_post):
            y1, y2 = y_for(pre, top), y_for(post, top)
            parts.append(f'<line class="game" x1="{left}" y1="{y1:.1f}" x2="{right}" y2="{y2:.1f}"/>')
            parts.append(f'<circle class="point" cx="{left}" cy="{y1:.1f}" r="3.5"/>')
            parts.append(f'<circle class="point" cx="{right}" cy="{y2:.1f}" r="3.5"/>')
        pre_mean, post_mean = mean(points_pre), mean(points_post)
        change = 100 * (post_mean - pre_mean)
        parts.append(f'<text x="{right}" y="{top - 22}" text-anchor="end" font-size="15">'
                     f'Mean {pre_mean:.2%} → {post_mean:.2%} ({change:+.2f} pp)</text>')
        y1, y2 = y_for(pre_mean, top), y_for(post_mean, top)
        parts.append(f'<line class="mean" x1="{left}" y1="{y1:.1f}" x2="{right}" y2="{y2:.1f}"/>')
        parts.append(f'<circle class="meanpoint" cx="{left}" cy="{y1:.1f}" r="6"/>')
        parts.append(f'<circle class="meanpoint" cx="{right}" cy="{y2:.1f}" r="6"/>')
        parts.append(f'<text x="{left}" y="{bottom + 25}" text-anchor="middle" font-size="13">3 hours before kickoff</text>')
        parts.append(f'<text x="{right}" y="{bottom + 25}" text-anchor="middle" font-size="13">Kickoff to +3 hours</text>')
    parts.append('<text x="32" y="365" transform="rotate(-90 32 365)" text-anchor="middle" font-size="14">Share of pairs with the label on only one list</text>')
    parts.append('<text x="48" y="693" font-size="13">Each pair compares a city with Turkey in the same half hour. pp = percentage points.</text>')
    parts.append("</svg>")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(parts), encoding="utf-8")


def run_analysis(
    fixtures_path: Path,
    labels_path: Path,
    data_dir: Path,
    output_dir: Path,
) -> dict:
    main_fixtures, development_fixtures = load_fixtures(fixtures_path)
    fixture_ids = {row["fixture_id"] for row in main_fixtures}
    labels, label_types = load_label_map(labels_path, fixture_ids)
    window_rows, duplicates = build_window_rows(
        main_fixtures, labels, data_dir, label_types
    )

    city_top10 = city_phase_summaries(window_rows, depth="10")
    # Compare the full returned list on exactly the same matched windows as
    # top-10: both source lists must contain at least ten topics.
    city_full = city_phase_summaries(
        window_rows,
        depth="full",
        common_minimum_length=MIN_LIST_LENGTH,
    )
    city_all = city_top10 + city_full
    fixtures_by_phase = fixture_phase_summaries(city_all)
    summary = overall_summary(fixtures_by_phase)

    write_csv(output_dir / "paired_windows.csv", window_rows)
    write_csv(output_dir / "city_phase_summary.csv", city_all)
    write_csv(output_dir / "fixture_phase_summary.csv", fixtures_by_phase)
    write_csv(output_dir / "overall_summary.csv", summary)

    label_type_rows = []
    for label_type in sorted(LABEL_TYPES):
        typed_fixtures = [
            row for row in fixtures_by_phase if row["label_type"] == label_type
        ]
        if not typed_fixtures:
            continue
        if len(typed_fixtures) >= MIN_FIXTURES_FOR_TYPE_INFERENCE:
            label_type_rows.append(
                {"label_type": label_type, **overall_summary(typed_fixtures)[0]}
            )
        else:
            label_type_rows.append(
                {
                    "label_type": label_type,
                    "measure": "descriptive_only_small_label_type_group",
                    "n_fixtures": len(typed_fixtures),
                    "pre_mean_mismatch_rate": mean(
                        float(row["pre_top10_mismatch_rate"]) for row in typed_fixtures
                    ),
                    "post_mean_mismatch_rate": mean(
                        float(row["post_top10_mismatch_rate"]) for row in typed_fixtures
                    ),
                    "mean_difference": mean(
                        float(row["post_minus_pre_top10"]) for row in typed_fixtures
                    ),
                    "bootstrap_95_low": "",
                    "bootstrap_95_high": "",
                    "sign_test_n_nonzero": "",
                    "sign_test_positive": "",
                    "sign_test_negative": "",
                    "sign_test_p_two_sided": "",
                }
            )
    write_csv(output_dir / "label_type_sensitivity.csv", label_type_rows)

    depth_rows = []
    for depth in ("5", "10", "20"):
        city_depth = city_phase_summaries(
            window_rows,
            tolerance_minutes=MAIN_TOLERANCE_MINUTES,
            depth=depth,
            common_minimum_length=20,
        )
        for row in city_depth:
            depth_rows.append(row)
    write_csv(output_dir / "depth_sensitivity.csv", depth_rows)

    tolerance_rows = []
    for tolerance in (5, 10, 15):
        city_rows = city_phase_summaries(
            window_rows,
            tolerance_minutes=tolerance,
            depth="10",
        ) + city_phase_summaries(
            window_rows,
            tolerance_minutes=tolerance,
            depth="full",
        )
        fixture_rows = fixture_phase_summaries(city_rows)
        for row in fixture_rows:
            tolerance_rows.append({"tolerance_minutes": tolerance, **row})
    write_csv(output_dir / "tolerance_sensitivity.csv", tolerance_rows)
    city_coverage_rows = []
    for minimum_cities in (6, 8, 10):
        eligible_fixtures = fixture_phase_summaries(
            city_all, min_cities_per_fixture=minimum_cities
        )
        if eligible_fixtures:
            primary = overall_summary(eligible_fixtures)[0]
            city_coverage_rows.append(
                {
                    "minimum_eligible_cities": minimum_cities,
                    "n_fixtures": len(eligible_fixtures),
                    "pre_mean_mismatch_rate": primary["pre_mean_mismatch_rate"],
                    "post_mean_mismatch_rate": primary["post_mean_mismatch_rate"],
                    "mean_difference": primary["mean_difference"],
                    "bootstrap_95_low": primary["bootstrap_95_low"],
                    "bootstrap_95_high": primary["bootstrap_95_high"],
                    "sign_test_p_two_sided": primary["sign_test_p_two_sided"],
                }
            )
        else:
            city_coverage_rows.append(
                {
                    "minimum_eligible_cities": minimum_cities,
                    "n_fixtures": 0,
                    "pre_mean_mismatch_rate": "",
                    "post_mean_mismatch_rate": "",
                    "mean_difference": "",
                    "bootstrap_95_low": "",
                    "bootstrap_95_high": "",
                    "sign_test_p_two_sided": "",
                }
            )
    write_csv(output_dir / "city_coverage_sensitivity.csv", city_coverage_rows)
    write_csv(
        output_dir / "leave_one_fixture_out.csv",
        leave_one_fixture_out(fixtures_by_phase),
    )
    make_slope_svg(fixtures_by_phase, output_dir / "phase_disagreement.svg")

    metadata = {
        "main_played_fixtures": len(main_fixtures),
        "may_development_fixtures_excluded_from_primary": len(development_fixtures),
        "cities": len(CITY_REGIONS),
        "expected_window_rows": len(main_fixtures) * len(CITY_REGIONS) * 12,
        "actual_window_rows": len(window_rows),
        "fixtures_meeting_paired_city_coverage": len(fixtures_by_phase),
        "primary_label_type_counts": {
            label_type: sum(value == label_type for value in label_types.values())
            for label_type in sorted(LABEL_TYPES)
        },
        "fixture_coverage_threshold_sensitivity": [6, 8, 10],
        "identical_duplicate_rows_in_event_windows": duplicates["identical_duplicates"],
        "conflicting_timestamps_excluded": duplicates["conflicting_timestamps"],
        "bootstrap_seed": BOOTSTRAP_SEED,
        "bootstrap_replicates": BOOTSTRAP_REPLICATES,
        "main_outcome_is_top10_pre_post_phase_difference": True,
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "analysis_metadata.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return metadata


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixtures", type=Path, default=PROJECT_ROOT / "data/fixtures_2023_h1.csv")
    parser.add_argument("--labels", type=Path, default=PROJECT_ROOT / "data/match_labels.csv")
    parser.add_argument("--data-dir", type=Path, default=PROJECT_ROOT / "data/raw")
    parser.add_argument("--output-dir", type=Path, default=PROJECT_ROOT / "outputs")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    metadata = run_analysis(args.fixtures, args.labels, args.data_dir, args.output_dir)
    print(json.dumps(metadata, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

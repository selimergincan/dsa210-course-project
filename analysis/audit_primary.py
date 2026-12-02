"""Reconstruct the main paired estimates from the archives using exact fractions.

Run after run_analysis.py. Only the published audit report is written.
The production analysis is neither imported nor invoked.
"""

import csv
import gzip
import json
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from functools import cache
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
DATA = ROOT / "data"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


@cache
def title(value):
    text = unicodedata.normalize("NFC", value).replace("I", "ı").replace("İ", "i").lower()
    return " ".join("".join(" " if unicodedata.category(c)[0] == "P" else c
                            for c in text).split())


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def near(records, target):
    return min(records, key=lambda t: (abs(t - target), t), default=None)


def within_roundoff(value, printed, description):
    check(abs(float(value) - float(printed)) < 1e-12, description)


def main():
    fixtures = {r["fixture_id"]: r for r in read_csv(DATA / "fixtures_2023_h1.csv")
                if r["status"] == "played" and datetime.fromisoformat(r["kickoff_tsi"]).month != 5}
    labels = {r["fixture_id"]: title(r["label"]) for r in read_csv(DATA / "match_labels.csv")
              if r["tier"] == "primary" and r["status"] == "verified"}
    check(fixtures.keys() == labels.keys(), "Mismatch between fixtures and labels")
    manifest = read_csv(DATA / "dataverse_manifest.csv")
    cities = sorted({r["region"] for r in manifest} - {"Turkey"})
    # Index the scheduled intervals by UTC hour to avoid scanning every fixture per record.
    hours = defaultdict(list)
    for fixture, row in fixtures.items():
        kickoff = int(datetime.fromisoformat(row["kickoff_tsi"]).timestamp())
        for i in range(12):
            start = kickoff + (i - 6) * 1800
            for h in range(start // 3600, (start + 1799) // 3600 + 1):
                hours[h].append((start, fixture, i))

    buckets = defaultdict(dict)
    for item in manifest:
        if item["month"].endswith("-05"):
            continue
        with gzip.open(DATA / "raw" / item["file_name"], "rt", encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line)
                ts = datetime.fromisoformat(row["as_of"]).timestamp()
                for start, fixture, i in hours.get(int(ts // 3600), ()):
                    if start <= ts < start + 1800:
                        bucket = buckets[fixture, i, item["region"]]
                        # These archives have no duplicates in the selected windows.
                        # A changed archive requires resolving duplicates before certification.
                        check(ts not in bucket, f"Duplicate raw timestamp: {fixture}, {ts}")
                        bucket[ts] = [title(x["name"]) for x in row["trends"]]

    public = read_csv(OUT / "paired_windows.csv")
    published = {(r["fixture_id"], r["city"], (6 if r["phase"] == "post" else 0)
                  + int(r["bin"]) - 1): r for r in public}
    check(len(public) == len(published) == len(fixtures) * len(cities) * 12, "Output window count")
    counts = defaultdict(Counter)
    for fixture, row in fixtures.items():
        kickoff = datetime.fromisoformat(row["kickoff_tsi"]).timestamp()
        for i in range(12):
            country = buckets[fixture, i, "Turkey"]
            national = near(country, kickoff + (i - 6) * 1800 + 900)
            for city in cities:
                local = buckets[fixture, i, city]
                selected = near(local, national) if national is not None else None
                p = published[fixture, city, i]
                for ts, column in [(national, "country_record_id"), (selected, "city_record_id")]:
                    record_id = p[column]
                    public_ts = datetime.fromisoformat(record_id.split("|")[1]).timestamp() if record_id else None
                    check(ts == public_ts, f"Timestamp mismatch: {fixture} {city} {i} {column}")
                valid = (selected is not None and abs(selected - national) <= 600
                         and min(len(country[national]), len(local[selected])) >= 10)
                public_valid = bool(p["cell_10"]) and float(p["time_gap_minutes"]) <= 10
                check(valid == public_valid, f"Eligibility mismatch: {fixture} {city} {i}")
                if valid:
                    pair = labels[fixture] in country[national][:10], labels[fixture] in local[selected][:10]
                    cell = {(True, True): "both", (False, True): "city_only",
                            (True, False): "country_only", (False, False): "neither"}[pair]
                    check(cell == p["cell_10"], f"Cell mismatch: {fixture} {city} {i}")
                    counts[fixture, city, i // 6][cell] += 1

    summaries = {r["fixture_id"]: r for r in read_csv(OUT / "fixture_phase_summary.csv")}
    rates = {}
    for fixture in fixtures:
        accepted = [c for c in cities if all(counts[fixture, c, f].total() >= 4 for f in (0, 1))]
        if len(accepted) < 8:
            continue
        phase_rates = []
        for f, column in enumerate(("pre_top10_mismatch_rate", "post_top10_mismatch_rate")):
            groups = [counts[fixture, c, f] for c in accepted]
            rate = mean(Fraction(g["city_only"] + g["country_only"], g.total()) for g in groups)
            within_roundoff(rate, summaries[fixture][column], f"{fixture}: {column}")
            phase_rates.append(rate)
        rates[fixture] = phase_rates
    check(rates.keys() == summaries.keys(), "Fixture inclusion mismatch")
    pre, post = map(mean, zip(*rates.values()))
    overall = read_csv(OUT / "overall_summary.csv")[0]
    for rate, column in [(pre, "pre_mean_mismatch_rate"), (post, "post_mean_mismatch_rate"),
                         (post - pre, "mean_difference")]:
        within_roundoff(rate, overall[column], column)
    example = min(fixtures, key=lambda f: fixtures[f]["kickoff_tsi"])
    report = {
        "scope": "Primary top-10 estimate, read from raw archive records",
        "window_timestamp_pairs_checked": len(public), "fixtures": len(rates), "cities": len(cities),
        "valid_city_bins_pre_post": [sum(g.total() for (*_, phase), g in counts.items() if phase == f)
                                     for f in (0, 1)],
        "overall_exact_fractions_pre_post_difference": list(map(str, [pre, post, post - pre])),
        "example_selection": "Earliest held-out kickoff",
        "example_id": example, "example_label": labels[example],
        "example_fixture_rates_pre_post": list(map(str, rates[example])),
        "example_city_counts": {city: [dict(counts[example, city, f]) for f in (0, 1)]
                                for city in cities},
    }
    (OUT / "primary_audit.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n",
                                           encoding="utf-8")
    print(f"Checked {len(public)} pairs across {len(rates)} fixtures. Difference: {post - pre}.")


if __name__ == "__main__":
    main()

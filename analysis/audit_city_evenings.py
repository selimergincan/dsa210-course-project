"""Explore all national top-ten topics at matched city and evening times.

See city_evening_plan.md. The raw pass exports counts only. The offline pass
reconstructs the date-pair eligibility, weighting, sensitivities and interval.
"""

import argparse
from collections import defaultdict
from datetime import datetime, timedelta
from fractions import Fraction
from random import Random
from statistics import mean

from audit_evenings import METRICS, MIN_GAMES, SIDES, TRT
from audit_primary import DATA, OUT, ROOT, check, read_csv
from run_analysis import (BIN_LENGTH, CITY_REGIONS, MAIN_TOLERANCE_MINUTES,
                          MIN_CITIES_PER_FIXTURE, MIN_LIST_LENGTH, MIN_VALID_BINS,
                          PHASES, WINDOW_LENGTH, load_label_map, phase_intervals,
                          read_window_snapshots, select_nearest, write_csv)


CITY = "Istanbul"
SLOTS = [(p, i) for p in PHASES for i in range(1, 7)]
RULES = ("all", "without_label")
BIN_PATH = OUT / "city_evening_bins.csv"


def top_ten(record):
    return set(record["names"][:10]) - {""} if record else set()


def extract(anchors):
    original = {(r["fixture_id"], r["phase"], int(r["bin"]), r["city"]): r
                for r in read_csv(OUT / "paired_windows.csv")}
    labels, _ = load_label_map(DATA / "match_labels.csv", {k[0] for k in original})
    windows = [(t - WINDOW_LENGTH, t + WINDOW_LENGTH) for t in sorted(set(anchors.values()))]
    snapshots = defaultdict(list)
    for region in ("Turkey", *CITY_REGIONS):
        for month in range(1, 7):
            path = DATA / "raw" / f"{region}_2023-{month:02}.jsons.gz"
            rows, _ = read_window_snapshots(path, windows)
            snapshots[region].extend(rows)

    rows = []
    for (game, day), anchor in sorted(anchors.items()):
        label, = labels[game]
        for phase in PHASES:
            for i, (a, b) in enumerate(phase_intervals(anchor, phase), 1):
                national = select_nearest(snapshots["Turkey"], a, b, a + BIN_LENGTH / 2)
                topics = top_ten(national)
                row = dict(fixture_id=game, date=day, phase=phase, bin=i,
                           topics=len(topics), has_label=int(label in topics))
                for city in CITY_REGIONS:
                    local = select_nearest(snapshots[city], a, b, national["time"]) if national else None
                    old = original[game, phase, i, city]
                    if day == old["date"]:
                        for key, record in (("country_record_id", national), ("city_record_id", local)):
                            check(old[key] == (record["id"] if record else ""), "Match snapshot changed")
                    row[city] = row[city + "_label"] = ""
                    if not local or min(len(national["names"]), len(local["names"])) < MIN_LIST_LENGTH:
                        continue
                    if abs(local["time"] - national["time"]) > timedelta(minutes=MAIN_TOLERANCE_MINUTES):
                        continue
                    missing = topics - top_ten(local)
                    row[city] = len(missing)
                    row[city + "_label"] = int(label in missing)
                rows.append(row)
    return rows


def unpack(row):
    total, label = int(row["topics"]), int(row["has_label"])
    check(0 <= label <= total <= 10 and label <= 1, "Invalid national counts")
    scores = {}
    for city in CITY_REGIONS:
        miss, label_miss = row[city], row[city + "_label"]
        check((miss == "") == (label_miss == ""), "Incomplete city counts")
        if miss == "":
            continue
        n, m = int(miss), int(label_miss)
        check(0 <= m <= label and 0 <= n - m <= total - label, "Invalid miss counts")
        if total > label:
            scores[city] = (Fraction(n, total), Fraction(n - m, total - label))
    return scores


def match_bins(left, right):
    common = {s: left[s].keys() & right[s].keys() for s in SLOTS}
    eligible = {city for city in CITY_REGIONS if all(
        sum(city in common[p, i] for i in range(1, 7)) >= MIN_VALID_BINS for p in PHASES)}
    retained = {}
    for s, cities in common.items():
        keep = cities & eligible
        if CITY in keep and len(keep) >= MIN_CITIES_PER_FIXTURE:
            retained[s] = sorted(keep - {CITY})
    return retained


def levels(bins, nights, rule):
    values = {}
    for side, night in zip(SIDES, nights, strict=True):
        for phase in PHASES:
            gaps = []
            for s, cities in bins.items():
                if s[0] == phase:
                    scores = night[s]
                    gaps.append(scores[CITY][rule] - mean(scores[c][rule] for c in cities))
            values[f"{side}_{phase}"] = 100 * mean(gaps)
        values[side + "_change"] = values[side + "_post"] - values[side + "_pre"]
    values["contrast"] = values["match_change"] - values["comparison_change"]
    return values


def blocks(records):
    """Connected components of games sharing any comparison date."""
    groups = []
    for game, dates in sorted(records.items()):
        members, used = {game}, set(dates)
        independent = []
        for games, days in groups:
            if days & used:
                members.update(games)
                used.update(days)
            else:
                independent.append((games, days))
        groups = independent + [(members, used)]
    return sorted((sorted(games, key=int) for games, _ in groups), key=lambda g: int(g[0]))


def interval(groups):
    rng = Random(20270101)
    draws = []
    for _ in range(10000):
        draw = rng.choices(groups, k=len(groups))
        draws.append(sum(sum(g) for g in draw) / sum(map(len, draw)))
    draws.sort()
    return draws[249], draws[9749]


def formatted(values):
    return {k: f"{float(v):.6f}" for k, v in values.items()}


def summary(name, records):
    components = blocks(records)
    result = dict(sample=name, games=len(records), date_pairs=sum(map(len, records.values())),
                  dates=len({d for row in records.values() for d in row}), groups=len(components),
                  status="coverage_shortfall", positive="", tied="", negative="",
                  **dict.fromkeys(METRICS, ""), omit_min="", omit_max="", lower="", upper="")
    if len(records) < MIN_GAMES:
        return result
    games = {g: {k: mean(d[k] for d in days.values()) for k in METRICS}
             for g, days in records.items()}
    effects = {g: v["contrast"] for g, v in games.items()}
    result.update(status="reported", positive=sum(x > 0 for x in effects.values()),
                  tied=sum(x == 0 for x in effects.values()), negative=sum(x < 0 for x in effects.values()))
    values = {k: mean(game[k] for game in games.values()) for k in METRICS}
    if len(components) > 1:
        omissions = [mean(x for g, x in effects.items() if g not in block) for block in components]
        values.update(omit_min=min(omissions), omit_max=max(omissions))
    if name == "all" and len(components) >= 10:
        grouped = [[float(effects[g]) for g in block] for block in components]
        values["lower"], values["upper"] = interval(grouped)
    result.update(formatted(values))
    return result


def compare(pairs, nights, league_dates):
    samples = {key: defaultdict(dict) for key in (*RULES, "no_league_on_comparison_date")}
    ledger = []
    for pair in pairs:
        game, other = pair["fixture_id"], pair["comparison_date"]
        dates = [nights[game, pair[side + "_date"]] for side in SIDES]
        bins = match_bins(*dates)
        counts = {p: sum(s[0] == p for s in bins) for p in PHASES}
        included = min(counts.values()) >= MIN_VALID_BINS
        for index, name in enumerate(RULES):
            values = dict.fromkeys(METRICS, "")
            if included:
                scores = levels(bins, dates, index)
                samples[name][game][other] = scores
                if index == 0 and other not in league_dates:
                    samples["no_league_on_comparison_date"][game][other] = scores
                values = formatted(scores)
            ledger.append(dict(fixture_id=game, comparison_date=other, rule=name,
                               league_on_comparison=int(other in league_dates),
                               common_pre=counts["pre"], common_post=counts["post"],
                               status="included" if included else "insufficient_common_bins", **values))
    return ledger, [summary(name, records) for name, records in samples.items()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    offline = parser.parse_args().offline
    pairs = [r for r in read_csv(OUT / "evening_pairs.csv") if r["status"] == "included"]
    anchors = {}
    for r in pairs:
        for side in SIDES:
            day = r[side + "_date"]
            anchors[r["fixture_id"], day] = datetime.fromisoformat(
                day + "T" + r["anchor_trt"]).replace(tzinfo=TRT)
    league = {r["date"] for r in read_csv(ROOT / "extension/fixtures.csv") if r["status"] == "played"}
    dates = {r["comparison_date"] for r in pairs}
    check((len(pairs), len(dates), len(dates & league)) == (32, 27, 10), "Calendar changed")
    rows = read_csv(BIN_PATH) if offline else extract(anchors)
    nights = defaultdict(dict)
    for r in rows:
        night = nights[r["fixture_id"], r["date"]]
        slot = r["phase"], int(r["bin"])
        check(slot not in night, "Repeated bin")
        night[slot] = unpack(r)
    check(nights.keys() == anchors.keys() and all(set(n) == set(SLOTS) for n in nights.values()),
          "Unexpected date or missing bin")
    ledger, estimates = compare(pairs, nights, league)
    if not offline:
        write_csv(BIN_PATH, rows)
    write_csv(OUT / "city_evening_pairs.csv", ledger)
    write_csv(OUT / "city_evening_summary.csv", estimates)


if __name__ == "__main__":
    main()

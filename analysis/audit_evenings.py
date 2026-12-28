"""Apply evening_plan.md to İstanbul, keeping all candidate dates in the ledger.

With --offline, check the ledger's calendar, bin masks and arithmetic and
rebuild the summary without loading topic names. The raw run checks the actual
match-night record choices against paired_windows.csv. No topics are exported.
"""

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from fractions import Fraction
from statistics import mean

from audit_context import first_distinct
from audit_primary import DATA, OUT, check, read_csv
from run_analysis import (BIN_LENGTH, MAIN_TOLERANCE_MINUTES, MIN_LIST_LENGTH,
                          MIN_VALID_BINS, PHASES, WINDOW_LENGTH, load_fixtures,
                          load_label_map, phase_intervals, read_window_snapshots,
                          select_nearest, write_csv)


TRT = timezone(timedelta(hours=3))
START = datetime(2023, 1, 1, tzinfo=TRT)
END = datetime(2023, 7, 1, tzinfo=TRT)
MIN_GAMES = 15
SIDES = ("match", "comparison")


def calendar(fixtures, pilot):
    """Use the local date of each anchor. Awarded matches were not played."""
    def kickoff(row):
        return datetime.fromisoformat(row["kickoff_tsi"]).astimezone(TRT)

    played = {kickoff(r).date() for r in fixtures + pilot}
    for game in fixtures:
        anchor = kickoff(game)
        for offset in (-7, 7):
            other = anchor + timedelta(days=offset)
            reason = ""
            if other - WINDOW_LENGTH < START or other + WINDOW_LENGTH > END:
                reason = "outside_period"
            elif other.date() in played:
                reason = "played_fixture"
            yield game["fixture_id"], anchor, other, reason


def snapshots(candidates):
    anchors = {a for _, a, _, _ in candidates} | {b for _, _, b, why in candidates if not why}
    windows = [(a - WINDOW_LENGTH, a + WINDOW_LENGTH) for a in sorted(anchors)]
    records = {}
    for region in ("Turkey", "Istanbul"):
        records[region] = []
        for month in range(1, 7):
            path = DATA / "raw" / f"{region}_2023-{month:02}.jsons.gz"
            rows, _ = read_window_snapshots(path, windows)
            records[region].extend(rows)
    return records


def overlap(country, city, aliases):
    if not country or not city:
        return None
    if abs(city["time"] - country["time"]) > timedelta(minutes=MAIN_TOLERANCE_MINUTES):
        return None
    if min(len(country["names"]), len(city["names"])) < MIN_LIST_LENGTH:
        return None
    left, right = (first_distinct(r["names"], 9, aliases)[0] for r in (country, city))
    return len(left & right)


def evening(anchor, records, aliases, reference=None):
    counts = {}
    for phase in PHASES:
        bins = []
        for i, (start, end) in enumerate(phase_intervals(anchor, phase), 1):
            country = select_nearest(records["Turkey"], start, end, start + BIN_LENGTH / 2)
            city = select_nearest(records["Istanbul"], start, end, country["time"]) if country else None
            if reference is not None:
                original = reference[phase, i]
                for key, selected in (("country_record_id", country), ("city_record_id", city)):
                    check(original[key] == (selected["id"] if selected else ""),
                          f"Different {key} at {anchor} {phase} {i}")
            bins.append(overlap(country, city, aliases))
        counts[phase] = bins
    return counts


def encode(values):
    return "|".join("." if n is None else str(n) for n in values)


def decode(text):
    parts = text.split("|")
    check(len(parts) == 6 and all(n in {".", *"0123456789"} for n in parts),
          "Expected six overlap counts from zero to nine or missing (.)")
    return [None if n == "." else int(n) for n in parts]


def compare(match, comparison):
    """Return common-bin counts and exact phase means, or no means if ineligible."""
    counts, means = {}, {}
    for phase in PHASES:
        common = [(a, b) for a, b in zip(match[phase], comparison[phase], strict=True)
                  if a is not None and b is not None]
        counts[phase] = len(common)
        if len(common) >= MIN_VALID_BINS:
            for i, side in enumerate(SIDES):
                means[f"{side}_{phase}"] = Fraction(sum(p[i] for p in common), len(common))
    if min(counts.values()) < MIN_VALID_BINS:
        return counts, {}
    for side in SIDES:
        means[f"{side}_change"] = means[f"{side}_post"] - means[f"{side}_pre"]
    means["contrast"] = means["match_change"] - means["comparison_change"]
    return counts, means


METRICS = ("match_pre", "match_post", "comparison_pre", "comparison_post",
           "match_change", "comparison_change", "contrast")


def ledger(candidates, reference, get_counts):
    rows, grouped, cache = [], defaultdict(list), {}
    for index, (fixture, a, b, reason) in enumerate(candidates):
        match, comparison = get_counts(index, fixture, a, b, reason)
        check(cache.setdefault(fixture, match) == match, "Inconsistent match counts")
        for phase in PHASES:
            for i, value in enumerate(match[phase], 1):
                item = reference[fixture][phase, i]
                valid = (item["selection_status"] == "selected" and
                         float(item["time_gap_minutes"]) <= MAIN_TOLERANCE_MINUTES and
                         int(item["minimum_list_length"]) >= MIN_LIST_LENGTH)
                check(valid == (value is not None), "Match validity differs from original pairing")
        counts, means = {}, {}
        if not reason:
            counts, means = compare(match, comparison)
            if means:
                grouped[fixture].append(means)
            else:
                reason = "insufficient_common_bins"
        row = dict(fixture_id=fixture, match_date=a.date().isoformat(),
                   comparison_date=b.date().isoformat(), offset_days=(b-a).days,
                   anchor_trt=a.strftime("%H:%M"), status=reason or "included")
        for phase in PHASES:
            row[f"match_{phase}_bins"] = encode(match[phase])
            row[f"comparison_{phase}_bins"] = encode(comparison[phase]) if comparison else ""
            row[f"common_{phase}"] = counts.get(phase, "")
        row.update({key: float(means[key]) if means else "" for key in METRICS})
        rows.append(row)
    return rows, grouped


def summary(rows, grouped):
    dates = Counter(r["comparison_date"] for r in rows if r["status"] == "included")
    status = Counter(r["status"] for r in rows)
    result = dict(candidates=len(rows), outside_period=status["outside_period"],
                  played_fixture=status["played_fixture"],
                  insufficient_common_bins=status["insufficient_common_bins"],
                  included=status["included"], unique_dates=len(dates),
                  reused_dates=sum(n > 1 for n in dates.values()),
                  eligible_games=len(grouped), games_with_both_dates=sum(
                      len(g) == 2 for g in grouped.values()))
    if len(grouped) < MIN_GAMES:
        return dict(result, status="coverage_shortfall")
    # Exact arithmetic keeps a true tie when comparing two averaged contrasts.
    games = [{k: mean(d[k] for d in dates) for k in METRICS} for dates in grouped.values()]
    result.update(status="reported", negative=sum(g["contrast"] < 0 for g in games),
                  tied=sum(g["contrast"] == 0 for g in games),
                  positive=sum(g["contrast"] > 0 for g in games))
    result.update({k: float(mean(g[k] for g in games)) for k in METRICS})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    offline = parser.parse_args().offline
    fixtures, pilot = load_fixtures(DATA / "fixtures_2023_h1.csv")
    candidates = list(calendar(fixtures, pilot))
    reference = defaultdict(dict)
    for r in read_csv(OUT / "paired_windows.csv"):
        if r["city"] == "Istanbul":
            reference[r["fixture_id"]][r["phase"], int(r["bin"])] = r
    path = OUT / "evening_pairs.csv"
    if offline:
        saved = read_csv(path)

        def get_counts(i, fixture, a, b, reason):
            def unpack(side):
                return {p: decode(saved[i][f"{side}_{p}_bins"]) for p in PHASES}
            return unpack("match"), {} if reason else unpack("comparison")
    else:
        labels, _ = load_label_map(DATA / "match_labels.csv", set(reference))
        records = snapshots(candidates)
        matches = {}

        def get_counts(i, fixture, a, b, reason):
            if fixture not in matches:
                matches[fixture] = evening(a, records, labels[fixture], reference[fixture])
            other = {} if reason else evening(b, records, labels[fixture])
            return matches[fixture], other

    rows, groups = ledger(candidates, reference, get_counts)
    if offline:
        check(saved == [{k: str(v) for k, v in r.items()} for r in rows],
              "Calendar, validity or recalculated contrast differs from the saved ledger")
    else:
        write_csv(path, rows)
    write_csv(OUT / "evening_summary.csv", [summary(rows, groups)])


if __name__ == "__main__":
    main()

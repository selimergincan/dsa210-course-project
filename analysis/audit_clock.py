"""Vary one common sampling target, holding slots fixed or reapplying coverage.

The target refers to a second within every half hour, not a different kickoff.
See clock_plan.md. The raw pass exports ranks and times without topic names.
"""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from statistics import mean

from audit_evenings import MIN_GAMES
from audit_primary import DATA, OUT, check, read_csv
from run_analysis import (BIN_LENGTH, CITY_REGIONS, MAIN_MATCH_COUNT, MAIN_TOLERANCE_MINUTES,
                          MIN_CITIES_PER_FIXTURE, MIN_LIST_LENGTH, MIN_VALID_BINS, PHASES,
                          load_fixtures, load_label_map, parse_datetime, phase_intervals,
                          read_window_snapshots, write_csv)


LENGTH = int(BIN_LENGTH.total_seconds())
MID = LENGTH // 2
REGIONS = ("Turkey", *CITY_REGIONS)
LEDGER = OUT / "clock_snapshots.csv"


def schedule():
    matches, _ = load_fixtures(DATA / "fixtures_2023_h1.csv")
    return {(m["fixture_id"], p, i): start for m in matches for p in PHASES
            for i, (start, _) in enumerate(phase_intervals(parse_datetime(m["kickoff_tsi"]), p), 1)}


def extract(starts):
    labels, _ = load_label_map(DATA / "match_labels.csv", {g for g, _, _ in starts})
    windows = [(s, s + BIN_LENGTH) for s in starts.values()]
    # Bins do not overlap. Index both UTC hours if a half hour straddles an hour.
    lookup = defaultdict(list)
    for slot, start in starts.items():
        first = int(start.timestamp())
        for hour in sorted({first // 3600, (first + LENGTH - 1) // 3600}):
            lookup[hour].append((slot, start))
    months = sorted({s.strftime("%Y-%m") for pair in windows for s in pair})
    for region in REGIONS:
        for month in months:
            path = DATA / "raw" / f"{region}_{month}.jsons.gz"
            records, _ = read_window_snapshots(path, windows)
            for r in records:
                t, names = r["time"], r["names"]
                check(t.microsecond == 0, "Expected whole-second timestamps")
                matches = [(slot, int((t - start).total_seconds()))
                           for slot, start in lookup[int(t.timestamp()) // 3600]
                           if start <= t < start + BIN_LENGTH]
                check(len(matches) == 1, "Overlapping games or missing half hour")
                (g, phase, i), offset = matches[0]
                label, = labels[g]
                yield dict(fixture_id=g, phase=phase, bin=i, region=region, second=offset,
                           entries=len(names), rank=names.index(label) + 1 if label in names else "")


def index(rows, starts):
    buckets = {slot: {region: {} for region in REGIONS} for slot in starts}
    for row in rows:
        slot = row["fixture_id"], row["phase"], int(row["bin"])
        region, t = row["region"], int(row["second"])
        check(slot in buckets and region in REGIONS and 0 <= t < LENGTH, "Foreign clock record")
        series = buckets[slot][region]
        length = int(row["entries"])
        rank = int(row["rank"]) if row["rank"] != "" else None
        check(length >= 0 and (rank is None or 1 <= rank <= length), "Invalid rank or length")
        check(t not in series, "Duplicate clock record")
        series[t] = length, rank
    return buckets


def nearest(series, target):
    return min(series, key=lambda t: (abs(t - target), t), default=None)


def pair(national, local, t):
    """Pick by time first. A short nearest list is not replaced with another one."""
    u = nearest(local, t)
    if (u is None or abs(u - t) > 60 * MAIN_TOLERANCE_MINUTES
            or min(national[t][0], local[u][0]) < MIN_LIST_LENGTH):
        return u, None
    a, b = national[t][1], local[u][1]
    left, right = a is not None and a <= 10, b is not None and b <= 10
    if left and right:
        return u, "both"
    if left or right:
        return u, "country_only" if left else "city_only"
    return u, "neither"


def check_midpoint(row, start, t, u, cell):
    for label, offset in (("country", t), ("city", u)):
        record = row[label + "_record_id"]
        expected = (parse_datetime(record.split("|")[-1]) - start).total_seconds() if record else None
        check(expected == offset, "Midpoint selects different " + label + " time")
    valid = (row["selection_status"] == "selected"
             and float(row["time_gap_minutes"]) <= MAIN_TOLERANCE_MINUTES
             and int(row["minimum_list_length"]) >= MIN_LIST_LENGTH)
    check(cell == (row["cell_10"] if valid else None), "Midpoint classification changed")


def choices(starts, buckets, windows):
    """A choice maps one national time to all its eligible local mismatch flags."""
    reference = {(r["fixture_id"], r["phase"], int(r["bin"]), r["city"]): r for r in windows}
    check(len(windows) == len(reference) == len(starts) * len(CITY_REGIONS), "Incomplete reference")
    fixed, free = {}, {}
    for slot, start in starts.items():
        records = buckets[slot]
        country = records["Turkey"]
        original = nearest(country, MID)
        candidates = {}
        for t in sorted(country) or [None]:
            flags = {}
            for city in CITY_REGIONS:
                u, cell = pair(country, records[city], t) if t is not None else (None, None)
                if t == original:
                    check_midpoint(reference[(*slot, city)], start, t, u, cell)
                if cell is not None:
                    flags[city] = cell.endswith("_only")
            candidates[t] = flags
        free[slot] = candidates
        keep = candidates[original].keys()
        if keep:
            fixed[slot] = {t: {c: flags[c] for c in keep} for t, flags in candidates.items()
                           if keep <= flags.keys()}
        else:
            fixed[slot] = {None: {}}
    return fixed, free


def game_rates(bins):
    counts = Counter((city, phase) for (phase, _), flags in bins.items() for city in flags)
    kept = [c for c in CITY_REGIONS if all(counts[c, p] >= MIN_VALID_BINS for p in PHASES)]
    if len(kept) < MIN_CITIES_PER_FIXTURE:
        return None
    misses = Counter((c, p) for (p, _), flags in bins.items() for c, flag in flags.items() if flag)
    sizes = [sum(counts[c, p] for c in kept) for p in PHASES]
    rates = [mean(Fraction(misses[c, p], counts[c, p]) for c in kept) for p in PHASES]
    return len(kept), *sizes, *rates


def switches(choices):
    # Adjacent national records trade places just AFTER their midpoint.
    # Sorting times first makes the tie break independent of CSV row order.
    previous = None
    for t in sorted(choices):
        yield (0 if previous is None else (previous + t) // 2 + 1), choices[t]
        previous = t


def sweep(options):
    events = defaultdict(list)
    for slot, candidates in options.items():
        for tick, flags in switches(candidates):
            events[tick].append((*slot, flags))
    current = defaultdict(dict)
    scores = {}
    for tick in range(LENGTH):
        if tick in events:
            changed = set()
            for g, p, i, flags in events[tick]:
                current[g][p, i] = flags
                changed.add(g)
            for g in changed:
                scores[g] = game_rates(current[g])
            kept = [s for s in scores.values() if s is not None]
            result = dict(games=len(kept), cities=sum(s[0] for s in kept),
                          pre_n=sum(s[1] for s in kept), post_n=sum(s[2] for s in kept),
                          pre_pct="", post_pct="", change_pp="")
            if len(kept) >= MIN_GAMES:
                a, b = (100 * mean(s[j] for s in kept) for j in (3, 4))
                result.update(pre_pct=f"{float(a):.6f}", post_pct=f"{float(b):.6f}",
                              change_pp=f"{float(b - a):.6f}")
        yield result


def fixed_diagnostics(options):
    """Compute attainable bounds, respecting the national time shared within a bin."""
    counts = Counter((g, p, city) for (g, p, _), choices in options.items()
                     for city in next(iter(choices.values())))
    games = {g for g, _, _ in options}
    check(len(games) == MAIN_MATCH_COUNT and all(
        counts[g, p, c] >= MIN_VALID_BINS for g in games for p in PHASES for c in CITY_REGIONS),
        "Stress test requires all cities in every game")
    scale = Fraction(100, len(games) * len(CITY_REGIONS))
    for (g, p, i), choices in options.items():
        baseline = next(iter(choices.values()))
        if not baseline:
            continue
        changed = [c for c in baseline if any(row[c] != baseline[c] for row in choices.values())]
        sign = 1 if p == "post" else -1
        # A national anchor cannot be optimized separately for different cities.
        values = {t: sign * scale * sum(Fraction(int(flag), counts[g, p, c])
                                       for c, flag in row.items())
                  for t, row in choices.items()}
        low, high = min(values, key=values.get), max(values, key=values.get)
        mid = nearest(choices, MID)
        yield dict(fixture_id=g, phase=p, bin=i, slots=len(baseline), choices=len(choices),
                   switchable=len(changed), lower_s=low, midpoint_s=mid, upper_s=high,
                   lower_pp=f"{float(values[low]):.12f}", midpoint_pp=f"{float(values[mid]):.12f}",
                   upper_pp=f"{float(values[high]):.12f}")


def analyze(rows, windows, starts):
    fixed, free = choices(starts, index(rows, starts), windows)
    details = list(fixed_diagnostics(fixed))
    series = []
    for t, (a, b) in enumerate(zip(sweep(fixed), sweep(free), strict=True)):
        if t == MID:
            check(a == b, "Rules differ at the original midpoint")
        check((a["games"], a["cities"], a["pre_n"], a["post_n"]) ==
              (21, 252, 1447, 1456), "Fixed support changed")
        series.append(dict(second=t, fixed_pre_pct=a["pre_pct"], fixed_post_pct=a["post_pct"],
                           fixed_change_pp=a["change_pp"], **{"free_" + k: v for k, v in b.items()}))
    change = sum(float(r["midpoint_pp"]) for r in details)
    check(abs(change - float(series[MID]["fixed_change_pp"])) < 0.000001,
          "Midpoint contributions do not add up")
    return details, series


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    offline = parser.parse_args().offline
    starts = schedule()
    rows = read_csv(LEDGER) if offline else list(extract(starts))
    details, series = analyze(rows, read_csv(OUT / "paired_windows.csv"), starts)
    reference = read_csv(OUT / "overall_summary.csv")[0]
    for k, field in (("fixed_pre_pct", "pre_mean_mismatch_rate"),
                     ("fixed_post_pct", "post_mean_mismatch_rate"),
                     ("fixed_change_pp", "mean_difference")):
        check(abs(float(series[MID][k]) - 100 * float(reference[field])) < 0.000001,
              "Original estimate not reproduced at the midpoint")
    if not offline:
        write_csv(LEDGER, rows)
    write_csv(OUT / "clock_bins.csv", details)
    write_csv(OUT / "clock_sweep.csv", series)


if __name__ == "__main__":
    main()

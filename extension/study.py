"""Reconstruct the calendar and paired ranks for PLAN.md using standard Python.

Run --national first. --raw repeats that screen before any city files open.
The default checks committed results offline. Zero is absence, blank is missing.
"""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import timedelta
from io import StringIO
from pathlib import Path
import sys

from tff import CLUBS, check

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "analysis"))
import run_analysis as base

DATA = ROOT / "data"
WIDTH = 2 * base.WINDOW_LENGTH
BINS = tuple(range(-6, 0)) + tuple(range(1, 7))


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def output(name, rows, write):
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    path = HERE / name
    if write:
        path.write_bytes(buf.getvalue().encode())
    else:
        check(path.read_text(encoding="utf-8") == buf.getvalue(), f"Stale table: {name}")


def calendar():
    codes = read(HERE / "codes.csv")
    code = {r["club_id"]: r["code"] for r in codes}
    check(code.keys() == CLUBS.keys() and len(set(code.values())) == len(codes) == 19,
          "Incomplete code dictionary")
    check(all(r["code"] in r["example"][1:].split("v") for r in codes), "Missing code evidence")
    original = [r for r in read(DATA / "fixtures_2023_h1.csv") if r["status"] == "played"]
    fb = {r["fixture_id"]: base.parse_datetime(r["kickoff_tsi"]) for r in original}
    league = {r["fixture_id"] for r in original if r["competition"] == "Süper Lig"}
    fixtures = read(HERE / "fixtures.csv")
    check(len(fixtures) == len({r["match_id"] for r in fixtures}) == 199 and len(fb) == 26,
          "Unexpected calendar")
    games, group, last = {}, 0, None
    for row in fixtures:
        if row["status"] == "awarded":
            continue
        kick = base.parse_datetime(row["date"] + "T" + row["time"] + ":00+03:00")
        teams = (row["home_id"], row["away_id"])
        key = row["match_id"]
        if "3592" in teams:
            check(key in league and fb[key] == kick, "FB calendar discrepancy")
            league.remove(key)
            continue
        check(last is None or kick >= last, "Sort fixtures by kickoff")
        if last is None or kick - last >= WIDTH:
            group += 1
        last = kick
        months = {(kick + delta).strftime("%Y-%m") for delta in
                  (-base.WINDOW_LENGTH, base.WINDOW_LENGTH - timedelta(seconds=1))}
        check(months == {row["date"][:7]}, "Window crosses UTC file boundary")
        games[key] = dict(date=row["date"], kick=kick, teams=teams,
                          label="#" + "v".join(code[t] for t in teams), group=group,
                          fb_overlap=any(abs(t - kick) < WIDTH for t in fb.values()))
    check(not league and len(games) == len({g["label"] for g in games.values()}) == 151,
          "Wrong games or repeated labels")
    return games


def qualify(games, ids):
    sizes = (len(ids), len({games[k]["group"] for k in ids}),
             len({team for k in ids for team in games[k]["teams"]}))
    print("Games, overlap groups, clubs:", *sizes)
    return all(n >= m for n, m in zip(sizes, (20, 10, 8)))


def windows(game):
    intervals = [interval for phase in base.PHASES
                 for interval in base.phase_intervals(game["kick"], phase)]
    return dict(zip(BINS, intervals))


def extract(games, regions, national=None):
    result = []
    for month in sorted({g["date"][:7] for g in games.values()}):
        cohort = {k: g for k, g in games.items() if g["date"][:7] == month}
        active = [(g["kick"] - base.WINDOW_LENGTH, g["kick"] + base.WINDOW_LENGTH)
                  for g in cohort.values()]
        for region in regions:
            records, _ = base.read_window_snapshots(DATA / "raw" / f"{region}_{month}.jsons.gz", active)
            for key, game in cohort.items():
                target = base.normalize_label(game["label"])
                for b, (start, end) in windows(game).items():
                    aim = start + (end - start) / 2 if national is None else national[key, b][0]
                    record = base.select_nearest(records, start, end, aim) if aim else None
                    when = length = rank = ""
                    if record:
                        names = record["names"]
                        when = record["time"].isoformat()
                        length = len(names)
                        rank = names.index(target) + 1 if target in names else 0
                    result.append(dict(match_id=key, bin=b, region=region, utc=when,
                                       length=length, rank=rank))
    return result


def index(rows, games, regions):
    remaining = {(k, b, c): limits for k, g in games.items()
                 for b, limits in windows(g).items() for c in regions}
    result = {}
    for r in rows:
        k, b, c = r["match_id"], int(r["bin"]), r["region"]
        check((k, b, c) in remaining, "Unexpected or repeated observation")
        start, end = remaining.pop((k, b, c))
        value = (None, 0, None)
        if r["utc"]:
            time, n, rank = base.parse_datetime(r["utc"]), int(r["length"]), int(r["rank"])
            check(start <= time < end and 0 <= rank <= n, "Bad rank or timestamp")
            value = (time, n, rank)
        else:
            check(not r["length"] and not r["rank"], "Rank without record")
        result[(k, b) if c == "Turkey" else (k, b, c)] = value
    check(not remaining, "Incomplete rank table")
    return result


def screen(games, national):
    counts = []
    for key, g in games.items():
        bins = [national[key, b] for b in range(1, 7)]
        counts.append(dict(match_id=key, date=g["date"], label=g["label"], group=g["group"],
                           fb_overlap=int(g["fb_overlap"]), available=sum(bool(t) for t, _, _ in bins),
                           anywhere=sum(bool(rank) for _, _, rank in bins),
                           top10=sum(n >= 10 and 1 <= rank <= 10 for _, n, rank in bins)))
    ids = {r["match_id"] for r in counts if r["top10"]}
    print("National coverage, anywhere / top ten / scheduled:",
          sum(bool(r["anywhere"]) for r in counts), len(ids), len(games))
    return counts, {k: g for k, g in games.items() if k in ids}


def pair_cities(candidates, national, cities):
    counts, valid = Counter(), {}
    for (k, b, c), (time, length, rank) in cities.items():
        t, n, nr = national[k, b]
        if not t or not time or min(length, n) < 10 or abs(t - time) > timedelta(minutes=10):
            continue
        counts[k, c, b > 0] += 1

        def cell(depth):
            a, z = 1 <= nr <= depth, 1 <= rank <= depth
            return (("both" if z else "country_only") if a else
                    ("city_only" if z else "neither"))

        valid[k, b, c] = dict(country_record_id=t.isoformat(), cell_10=cell(10),
                              cell_full=cell(max(length, n)))
    eligible = {k: {c for c in base.CITY_REGIONS
                    if min(counts[k, c, True], counts[k, c, False]) >= 4} for k in candidates}
    return {(k, b, c): v for (k, b, c), v in valid.items()
            if b > 0 and len(eligible[k]) >= 8 and c in eligible[k]}


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--national", action="store_true", help="Run only the national screen")
    mode.add_argument("--raw", action="store_true", help="Rebuild from the 78 local archives")
    parser.add_argument("--write", action="store_true", help="Refresh derived files instead of checking")
    args = parser.parse_args()
    games = calendar()
    raw = args.raw or args.national
    rows = extract(games, ["Turkey"]) if raw else read(HERE / "national.csv")
    national = index(rows, games, ["Turkey"])
    if raw:
        output("national.csv", rows, args.write)
    counts, candidates = screen(games, national)
    output("coverage.csv", counts, args.write)
    if not qualify(games, candidates):
        print("National coverage too thin. Stop before city extraction.")
        return
    if args.national:
        return
    from reference import outcomes
    rows = (extract(candidates, base.CITY_REGIONS, national)
            if args.raw else read(HERE / "cities.csv"))
    if args.raw:
        output("cities.csv", rows, args.write)
    cities = index(rows, candidates, base.CITY_REGIONS)
    pairs = pair_cities(candidates, national, cities)
    measures = outcomes(pairs)
    if not qualify(games, {k for k, _, _ in measures["miss"]}):
        print("Matched coverage too thin. Stop before interpreting the gap.")
        return
    from report import compare
    tables = compare(games, measures, read(HERE / "codes.csv"), read(HERE / "sources.csv"))
    from entry import reconcile
    from reference import read_pairs
    original = read_pairs()
    tables["entry.csv"] = (
        reconcile("without_FB", pairs, measures["next_top10"], {k: g["group"] for k, g in games.items()})
        + reconcile("original_FB", original, outcomes(original)["next_top10"], {k: k for k, _, _ in original}))
    from benchmarks import compare_context, raw_flags
    starts = measures["miss"]
    flags = raw_flags(games, starts, cities) if args.raw else read(HERE / "neighbours.csv")
    if args.raw:
        tables["neighbours.csv"] = flags
    tables["context.csv"] = compare_context(games, starts, national, cities, flags)
    baseline = next(r for r in tables["comparison.csv"]
                    if r["sample"] == "without_FB" and r["measure"] == "miss")
    label = next(r for r in tables["context.csv"] if r["measure"] == "label")
    for key in ("games", "groups", "starts", "gap_pp", "lower_pp", "upper_pp",
                "omit_group_min_pp", "omit_group_max_pp"):
        check(label[key] == baseline[key], f"Benchmark changed {key}")
    for filename, table in tables.items():
        output(filename, table, args.write)
    print("Wrote" if args.write else "Verified", len(tables["starts.csv"]), "shared snapshots.")


if __name__ == "__main__":
    run()

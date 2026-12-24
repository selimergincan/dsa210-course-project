"""Post hoc city and timing checks for the original top ten, after summarize_visibility.py.

Counts pool valid half hours. Rates average fixtures equally. A negative time
gap means the city was sampled first. Sample order does not establish how
quickly a label entered either list.
"""

from collections import Counter, defaultdict
from statistics import mean, median

from audit_primary import OUT, check, read_csv, within_roundoff
from run_analysis import (CITY_REGIONS, MAIN_MATCH_COUNT, MAIN_TOLERANCE_MINUTES,
                          MIN_LIST_LENGTH, MIN_VALID_BINS, PHASES, parse_datetime, write_csv)
from summarize_visibility import CELLS


def signed_seconds(row):
    city, country = (parse_datetime(row[side + "_record_id"].split("|")[1])
                     for side in ("city", "country"))
    return (city - country).total_seconds()


def valid_pairs(windows, details):
    """Cross-check each matched city, fixture and phase against the published cells."""
    seen, cells, pairs = set(), defaultdict(Counter), []
    for row in windows:
        key = row["city"], row["fixture_id"], row["phase"]
        slot = (*key, row["bin"])
        check(slot not in seen, f"Duplicate window {slot}")
        seen.add(slot)
        if row["selection_status"] != "selected":
            continue
        seconds = signed_seconds(row)
        check(round(abs(seconds) / 60, 3) == float(row["time_gap_minutes"]), f"Bad gap {slot}")
        if abs(seconds) > MAIN_TOLERANCE_MINUTES * 60 or int(row["minimum_list_length"]) < MIN_LIST_LENGTH:
            continue
        check(row["cell_10"] in CELLS and row["cell_full"] in CELLS, f"Bad cells {slot}")
        cells[key][row["cell_10"]] += 1
        pairs.append(dict(row, seconds=seconds, mismatch=row["cell_10"].endswith("_only")))
    for row in details:
        if row["depth"] != "10" or int(row["minimum_list_length"]) != MIN_LIST_LENGTH:
            continue
        key = row["city"], row["fixture_id"], row["phase"]
        actual = cells.pop(key, Counter())
        check(MIN_VALID_BINS <= actual.total() == int(row["valid_bins"])
              and all(actual[c] == int(row["n_" + c]) for c in CELLS)
              and actual["country_only"] + actual["city_only"] == int(row["mismatch_bins"]),
              f"Inconsistent top-ten summary {key}")
    check(not cells, "Missing city summaries")
    return pairs


def city_rows(pairs):
    groups = defaultdict(list)
    for pair in pairs:
        groups[pair["city"], pair["phase"], pair["fixture_id"]].append(pair)
    fixtures = sorted({p["fixture_id"] for p in pairs})
    report = []
    for city in sorted({p["city"] for p in pairs}):
        row = dict(city=city, fixtures=len(fixtures))
        rates = {}
        for phase in PHASES:
            matches = [groups[city, phase, f] for f in fixtures]
            check(all(matches), f"Incomplete city panel for {city}, {phase}")
            slots = [p for match in matches for p in match]
            row[phase + "_valid"] = len(slots)
            row[phase + "_mismatches"] = sum(p["mismatch"] for p in slots)
            row[phase + "_city_earlier"] = sum(p["seconds"] < 0 for p in slots)
            row[phase + "_mismatches_city_earlier"] = sum(p["seconds"] < 0 for p in slots if p["mismatch"])
            rates[phase] = 100 * mean(mean(p["mismatch"] for p in match) for match in matches)
            if phase == "post":
                for cell in ("country_only", "city_only"):
                    row["post_" + cell] = sum(p["cell_10"] == cell for p in slots)
                row["post_city_below_10"] = sum(p["cell_10"] == "country_only" and p["cell_full"] == "both"
                                                for p in slots)
        row.update(pre_mean_pct=rates["pre"], post_mean_pct=rates["post"],
                   change_pp=rates["post"] - rates["pre"])
        report.append(row)
    # Every city contributes in both phases of every match, so the two means commute.
    for row in report:
        row["without_city_change_pp"] = mean(r["change_pp"] for r in report if r["city"] != row["city"])
    return report


def show_timing(label, pairs):
    gaps = [p["seconds"] for p in pairs]
    print(f"{label}: n={len(gaps)}, earlier={sum(g < 0 for g in gaps)}, tied={gaps.count(0)}, "
          f"later={sum(g > 0 for g in gaps)}, median absolute gap={median(map(abs, gaps)):g}s, "
          f"national snapshots={len({p['country_record_id'] for p in pairs})}")


def main():
    windows = read_csv(OUT / "paired_windows.csv")
    pairs = valid_pairs(windows, read_csv(OUT / "visibility_by_city_fixture_phase.csv"))
    report = city_rows(pairs)
    check(len(windows) == 3024 and {r["city"] for r in report} == set(CITY_REGIONS)
          and report[0]["fixtures"] == MAIN_MATCH_COUNT, "Unexpected study coverage")
    check(len({p["country_record_id"] for p in pairs}) == 250, "Unexpected national snapshot count")
    for phase, expected in (("pre", (1447, 50, 125)), ("post", (1456, 100, 125))):
        rows = [p for p in pairs if p["phase"] == phase]
        check((len(rows), sum(p["mismatch"] for p in rows), len({p["country_record_id"] for p in rows}))
              == expected, f"Unexpected {phase} totals")
        for city, subset in (("all", rows), ("Istanbul", [p for p in rows if p["city"] == "Istanbul"])):
            show_timing(f"{phase} {city}", subset)
            show_timing(f"{phase} {city} mismatches", [p for p in subset if p["mismatch"]])
    ist = next(r for r in report if r["city"] == "Istanbul")
    check((ist["pre_mismatches"], ist["post_mismatches"], ist["post_city_below_10"]) == (8, 53, 25)
          and sum(r["post_city_below_10"] for r in report) == 56, "Unexpected city breakdown")
    within_roundoff(mean(r["change_pp"] for r in report), 100 * 19 / 560, "Primary rate changed")
    write_csv(OUT / "city_influence.csv", report)


if __name__ == "__main__":
    main()

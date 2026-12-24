"""Trace the 100 post-kickoff top-ten mismatches to the published ranks.

Run after build_explorer_data.py. No raw archives are needed. The bin within
each post-kickoff window is one-based. An empty local rank means the chosen
label did not occur anywhere in the returned city list.
"""

import json
from collections import Counter

from audit_primary import DATA, OUT, check, read_csv
from build_explorer_data import OUTPUT, TRT, outcome
from run_analysis import (CITY_REGIONS, MAIN_TOLERANCE_MINUTES, MIN_LIST_LENGTH,
                          PHASES, load_fixtures, load_label_map, parse_datetime,
                          phase_intervals, write_csv)


def rank_group(rank):
    """Separate the top-20 extension from ranks past the shared maximum of 33."""
    check(rank == 0 or rank > 10, "City label already in the top ten")
    if not rank:
        return "absent"
    if rank <= 20:
        return "11-20"
    return "21-33" if rank <= 33 else "34+"


def check_slot(row, slot, start, end):
    """Match the browser export to its exact half hour, including exclusions."""
    status = row["selection_status"]
    if status in ("missing_city_record", "missing_turkey_record"):
        check(slot == "missing", "Missing snapshot displayed as a pair")
        return False
    times = [parse_datetime(row[k + "_record_id"].split("|")[1]) for k in ("country", "city")]
    check(all(start <= t < end for t in times), "Snapshot outside its half hour")
    seconds = abs((times[0] - times[1]).total_seconds())
    gap = round(seconds / 60, 3)
    check(gap == float(row["time_gap_minutes"]), "Incorrect time gap")
    if seconds > MAIN_TOLERANCE_MINUTES * 60:
        check(slot == "gap", "Out-of-tolerance pair included")
        return False
    check(status == "selected" and isinstance(slot, list) and len(slot) == 7,
          "Eligible pair missing from export")
    lengths = [int(row[k + "_list_length"]) for k in ("country", "city")]
    check(min(lengths) == int(row["minimum_list_length"]) >= MIN_LIST_LENGTH,
          "Incorrect minimum length")
    check(all(type(r) is int and 0 <= r <= n for r, n in zip(slot[:2], lengths)),
          "Rank outside returned list")
    clocks = [t.astimezone(TRT).strftime("%H:%M:%S") for t in times]
    check(slot[2:] == [*lengths, *clocks, gap], "List length or local time changed")
    for k in (5, 10, 20, "full"):
        check(outcome(slot, k) == row[f"cell_{k}"], f"Rank disagrees with cell at {k}")
    return True


def ledger(fixtures, windows):
    rows = {(r["fixture_id"], r["city"], r["phase"], int(r["bin"])): r for r in windows}
    check(len(rows) == len(windows) == len(fixtures) * len(CITY_REGIONS) * 12,
          "Incomplete or duplicated window grid")
    result, national = [], {}
    valid = post = 0
    for f in fixtures:
        kickoff = parse_datetime(f["kickoff"])
        date = kickoff.astimezone(TRT).date().isoformat()
        check(set(f["series"]) == set(CITY_REGIONS) and all(len(v) == 12 for v in f["series"].values()),
              f"Unexpected cities or slots for {f['id']}")
        for phase in PHASES:
            for i, (start, end) in enumerate(phase_intervals(kickoff, phase), 1):
                for city in sorted(CITY_REGIONS):
                    row = rows[f["id"], city, phase, i]
                    slot = f["series"][city][i - 1 + (6 if phase == "post" else 0)]
                    check(row["date"] == date and parse_datetime(row["bin_start_utc"]) == start and
                          parse_datetime(row["bin_end_utc"]) == end, "Fixture window changed")
                    if not check_slot(row, slot, start, end):
                        continue
                    valid += 1
                    n, c, ln, lc, tn, tc, _ = slot
                    snapshot = n, ln, tn
                    check(national.setdefault(start, snapshot) == snapshot, "National ranks differ by city")
                    if phase != "post":
                        continue
                    post += 1
                    cell = outcome(slot, 10)
                    check(cell != "city_only", "Unexpected reverse mismatch after kickoff")
                    if cell == "country_only":
                        result.append(dict(date=date, label=f["label"], city=city, national_time_trt=tn,
                                           city_time_trt=tc, national_rank=n, city_rank=c or "",
                                           national_length=ln, city_length=lc, city_rank_group=rank_group(c),
                                           fixture_id=f["id"], bin=i))
    check((valid, post) == (2903, 1456), "Unexpected comparison counts")
    return sorted(result, key=lambda r: (r["date"], r["bin"], r["city"]))


def main():
    source = OUTPUT.read_text(encoding="utf8").strip()
    check(source.startswith("window.MATCH_DATA = ") and source.endswith(";"), "Invalid rank export")
    fixtures = json.loads(source.removeprefix("window.MATCH_DATA = ")[:-1])["fixtures"]
    held_out, _ = load_fixtures(DATA / "fixtures_2023_h1.csv")
    starts = {r["fixture_id"]: r["kickoff_tsi"] for r in held_out}
    check(len(fixtures) == len(starts) and {f["id"]: f["kickoff"] for f in fixtures} == starts,
          "Fixture sample or kickoff changed")
    label_path = DATA / "match_labels.csv"
    load_label_map(label_path, set(starts))
    labels = {r["fixture_id"]: r["label"] for r in read_csv(label_path)
              if r["tier"] == "primary" and r["status"] == "verified"}
    check(all(f["label"] == labels[f["id"]] for f in fixtures), "Label differs from source")
    rows = ledger(fixtures, read_csv(OUT / "paired_windows.csv"))
    groups = Counter(r["city_rank_group"] for r in rows)
    snapshots = {(r["fixture_id"], r["national_time_trt"]) for r in rows}
    check(len(snapshots) == 54 and groups == {"11-20": 18, "21-33": 8, "34+": 30, "absent": 44},
          "Headline observations changed")
    write_csv(OUT / "headline_pairs.csv", rows)
    print(f"Checked all 3,024 slots. {len(rows)} post-kickoff mismatches across {len(snapshots)} national snapshots.")


if __name__ == "__main__":
    main()

"""Exploratory check of the frozen label plus the ordered home–away name.

For all 21 fixtures accept either expression on each side independently.
Terms come from the two frozen CSVs. They need not be the same expression
across lists. No additional spelling variants or team names are accepted.

Run after summarize_visibility.py. Use --offline to rebuild from the rank
ledger. A blank rank means absent from the returned list, never a missing
snapshot. Only the two target ranks are exported per selected snapshot.
The phase comparison uses the 19 fixtures with a hashtag as the primary
label. The other two use the fixture name itself, so the two expressions
cannot be distinguished for those matches.
"""

import argparse
import json
from collections import Counter, defaultdict
from statistics import mean

from audit_cities import valid_pairs
from audit_equal_depth import selected_names
from audit_primary import DATA, OUT, ROOT, check, read_csv
from build_explorer_data import TRT, outcome
from run_analysis import (CITY_REGIONS, PHASES, load_fixtures, load_label_map,
                          normalize_label, parse_datetime, write_csv)


def fixture_name(row):
    return f"{row['home']} - {row['away']}"


def first_rank(names, target):
    return next((i for i, name in enumerate(names, 1) if name == target), "")


def rank_ledger(pairs, fixtures, labels, names):
    """Use first occurrences in the original order. National records recur across cities."""
    targets = {f: (next(iter(labels[f])), normalize_label(fixture_name(row)))
               for f, row in fixtures.items()}
    records = {}
    for pair in pairs:
        f = pair["fixture_id"]
        for side in ("country", "city"):
            key = pair[side + "_record_id"]
            check(len(names[key]) == int(pair[side + "_list_length"]), f"Length changed for {key}")
            check(records.setdefault(key, f) == f, f"Overlapping fixtures for {key}")
    return [dict(fixture_id=f, record_id=key,
                 primary_rank=first_rank(names[key], targets[f][0]),
                 fixture_name_rank=first_rank(names[key], targets[f][1]))
            for key, f in sorted(records.items())]


def ranks(record, length):
    """Return primary and expanded ranks, using the explorer's 0 for absence."""
    primary, name = (int(record[k] or 0) for k in ("primary_rank", "fixture_name_rank"))
    check(0 <= primary <= length and 0 <= name <= length, "Rank outside the returned list")
    return primary, min((i for i in (primary, name) if i), default=0)


def clock(record):
    return parse_datetime(record["record_id"].split("|")[1]).astimezone(TRT).strftime("%H:%M:%S")


def audit(pairs, fixtures, ledger):
    records = {r["record_id"]: r for r in ledger}
    keys = {p[k] for p in pairs for k in ("country_record_id", "city_record_id")}
    check(len(ledger) == len(records) and keys == records.keys(), "Inconsistent rank ledger")
    cells, groups = Counter(), defaultdict(list)
    hits = defaultdict(set)
    changed, examples = Counter(), []
    for p in pairs:
        f, city, phase = p["fixture_id"], p["city"], p["phase"]
        n, c = (records[p[side + "_record_id"]] for side in ("country", "city"))
        check(n["fixture_id"] == c["fixture_id"] == f, "Rank assigned to wrong fixture")
        ln, lc = int(p["country_list_length"]), int(p["city_list_length"])
        national, local = ranks(n, ln), ranks(c, lc)
        for rule, nr, cr in zip(("primary", "plus_fixture_name"), national, local):
            slot = [nr, cr, ln, lc]
            for depth in (10, "full"):
                cell = outcome(slot, depth)
                if rule == "primary":
                    check(cell == p[f"cell_{depth}"], "Original classification changed")
                elif cell != p[f"cell_{depth}"]:
                    changed[phase, depth] += 1
                if cell != "neither":
                    hits[rule, depth].add(f)
                cells[rule, phase, depth, cell] += 1
                groups[rule, phase, depth, f, city].append(cell.endswith("_only"))
            if phase == "post" and outcome(slot, 10) == "country_only" and cr > 10:
                cells[rule, "below"] += 1
        # Follow the original 44 city absences even if the added name reaches a top ten.
        if phase == "post" and p["cell_10"] == p["cell_full"] == "country_only" and local[1]:
            examples.append(dict(
                fixture_id=f, date=p["date"], bin=p["bin"], city=city,
                fixture_name=fixture_name(fixtures[f]), national_time_trt=clock(n), city_time_trt=clock(c),
                national_primary_rank=n["primary_rank"], city_primary_rank=c["primary_rank"],
                national_fixture_name_rank=n["fixture_name_rank"], city_fixture_name_rank=c["fixture_name_rank"]))

    summary = []
    for rule in ("primary", "plus_fixture_name"):
        for depth in (10, "full"):
            row = dict(rule=rule, depth=depth, fixtures=len(fixtures),
                       fixtures_with_hit=len(hits[rule, depth]))
            for phase in PHASES:
                for cell in ("both", "country_only", "city_only", "neither"):
                    row[f"{phase}_{cell}"] = cells[rule, phase, depth, cell]
                row[f"{phase}_changed_cells"] = changed[phase, depth] if rule != "primary" else 0
                row[f"{phase}_weighted_pct"] = 100 * mean(
                    mean(mean(groups[rule, phase, depth, f, c]) for c in CITY_REGIONS)
                    for f in fixtures)
            row["change_pp"] = row["post_weighted_pct"] - row["pre_weighted_pct"]
            row["post_country_only_with_city_below_10"] = cells[rule, "below"] if depth == 10 else ""
            summary.append(row)
    return summary, sorted(examples, key=lambda r: (r["date"], int(r["bin"]), r["city"]))


def name_by_phase(pairs, ledger):
    """Among city lists with either expression, how often is the name alone visible?

    Count each valid city list once. A national record can accompany several
    cities. The matched percentage averages eligible cities within each game,
    then games equally, requiring a nonzero denominator in both phases.
    """
    records = {r["record_id"]: r for r in ledger}
    counts = {p: Counter() for p in PHASES}
    games = {p: set() for p in PHASES}
    name_games = {p: set() for p in PHASES}
    groups = {p: defaultdict(list) for p in PHASES}
    seen = set()
    for p in pairs:
        if p["label_type"] != "official_match_hashtag":
            continue
        phase, f = p["phase"], p["fixture_id"]
        city_key = p["city_record_id"]
        check(city_key not in seen, "Repeated city snapshot in the phase comparison")
        seen.add(city_key)
        games[phase].add(f)
        local, national = records[city_key], records[p["country_record_id"]]
        tag, name = bool(local["primary_rank"]), bool(local["fixture_name_rank"])
        cell = ("neither", "name_only", "hashtag_only", "both")[2 * tag + name]
        counts[phase][cell] += 1
        if tag or name:
            groups[phase][f, p["city"]].append(not tag)
        if cell == "name_only":
            name_games[phase].add(f)
            counts[phase]["below_10"] += int(local["fixture_name_rank"]) > 10
            counts[phase]["national_name"] += bool(national["fixture_name_rank"])
            counts[phase]["national_tag"] += bool(national["primary_rank"])

    shared = groups["pre"].keys() & groups["post"].keys()
    matched = defaultdict(list)
    for f, city in sorted(shared):
        matched[f].append(city)
    rows = []
    for phase in PHASES:
        n = counts[phase]
        either = n["hashtag_only"] + n["both"] + n["name_only"]
        data = groups[phase]
        matched_rates = [mean(mean(data[f, city]) for city in cities) for f, cities in matched.items()]
        rows.append(dict(
            phase=phase, hashtag_fixtures=len(games[phase]), city_lists=n["neither"] + either,
            neither=n["neither"], hashtag_only=n["hashtag_only"], both=n["both"],
            name_only=n["name_only"], either=either,
            name_only_pct=100 * n["name_only"] / either if either else "",
            name_only_below_10=n["below_10"], name_only_fixtures=len(name_games[phase]),
            name_only_with_national_name=n["national_name"],
            name_only_without_national_hashtag=n["name_only"] - n["national_tag"],
            name_only_with_national_hashtag=n["national_tag"],
            matched_groups=len(shared), matched_fixtures=len(matched),
            matched_either=sum(len(data[key]) for key in shared),
            matched_name_only=sum(sum(data[key]) for key in shared),
            matched_name_only_pct=100 * mean(matched_rates) if matched_rates else ""))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Read the committed snapshot ranks")
    args = parser.parse_args()
    pairs = valid_pairs(read_csv(OUT / "paired_windows.csv"),
                        read_csv(OUT / "visibility_by_city_fixture_phase.csv"))
    held_out, _ = load_fixtures(DATA / "fixtures_2023_h1.csv")
    fixtures = {r["fixture_id"]: r for r in held_out}
    check(fixtures.keys() == {p["fixture_id"] for p in pairs}, "Fixture sample changed")
    path = OUT / "fixture_name_ranks.csv"
    if args.offline:
        ledger = read_csv(path)
    else:
        labels, _ = load_label_map(DATA / "match_labels.csv", set(fixtures))
        ledger = rank_ledger(pairs, fixtures, labels, selected_names(pairs))
    summary, examples = audit(pairs, fixtures, ledger)
    if not args.offline:
        write_csv(path, ledger)
    write_csv(OUT / "fixture_names.csv", summary)
    write_csv(OUT / "fixture_name_pairs.csv", examples)
    write_csv(OUT / "name_by_phase.csv", name_by_phase(pairs, ledger))
    # The explorer already has all original ranks and both timestamps.
    # Export only the new ranks for original absences with an exact name hit.
    export = {f"{r['fixture_id']}|{r['city']}|{int(r['bin']) + 5}":
              [int(r[k] or 0) for k in ("national_fixture_name_rank", "city_fixture_name_rank")]
              for r in examples}
    check(len(export) == len(examples), "Duplicate name example")
    (ROOT / "docs" / "names.js").write_text(
        "window.FIXTURE_NAMES = " + json.dumps(export, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8")
    print(f"{len(ledger)} snapshots, {len(pairs)} pairs, {len(examples)} recovered city entries.")


if __name__ == "__main__":
    main()

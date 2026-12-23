"""Build the offline explorer after audit_equal_depth.py. No raw trend text is published.

Each city has six pre- and six post-kickoff slots in chronological order. A valid
slot holds [national rank, city rank, national length, city length, national time,
city time, gap in minutes]. Ranks start at one. Zero means absent from the
returned list. Excluded slots carry the reason "missing" or "gap" instead.
"""

import json
from datetime import timedelta, timezone
from statistics import mean

from audit_equal_depth import selected_names
from audit_primary import DATA, OUT, ROOT, check, read_csv, within_roundoff
from run_analysis import (
    CITY_REGIONS, MAIN_TOLERANCE_MINUTES, MIN_VALID_BINS, load_fixtures,
    load_label_map, parse_datetime,
)

OUTPUT = ROOT / "docs" / "data.js"
TRT = timezone(timedelta(hours=3))


def outcome(slot, depth):
    national, city, n, c = slot[:4]
    limit = {"pair_min": min(n, c), "full": max(n, c)}.get(depth, depth)
    in_city = 0 < city <= limit
    if 0 < national <= limit:
        return "both" if in_city else "country_only"
    return "city_only" if in_city else "neither"


def pack(row, names, labels):
    if row["selection_status"] in ("missing_city_record", "missing_turkey_record"):
        return "missing"
    gap = float(row["time_gap_minutes"])
    if gap > MAIN_TOLERANCE_MINUTES:
        return "gap"
    ids = [row["country_record_id"], row["city_record_id"]]
    ranks = [next((i for i, t in enumerate(names[k], 1) if t in labels), 0) for k in ids]
    lengths = [len(names[k]) for k in ids]
    times = [parse_datetime(k.split("|")[1]).astimezone(TRT) for k in ids]
    check(lengths == [int(row[k + "_list_length"]) for k in ("country", "city")],
          f"List length mismatch for {ids}")
    check(round(abs(times[0] - times[1]).total_seconds() / 60, 3) == gap,
          f"Time gap mismatch for {ids}")
    slot = [*ranks, *lengths, *(t.strftime("%H:%M:%S") for t in times), gap]
    for depth in (5, 10, 20, "full"):
        check(outcome(slot, depth) == row[f"cell_{depth}"], f"Rank mismatch at {depth} for {ids}")
    return slot


def validate(fixtures):
    """Reconstruct the five original-spelling contrasts using just the displayed ranks."""
    expected = read_csv(OUT / "equal_depth_audit.csv")
    primary = read_csv(OUT / "overall_summary.csv")[0]
    for row in expected:
        if row["normalization"] != "frozen":
            continue
        depth = int(row["depth"]) if row["depth"].isdigit() else row["depth"]
        for phase, start in (("pre", 0), ("post", 6)):
            rates = []
            count = mismatch = 0
            for fixture in fixtures:
                for slots in fixture["series"].values():
                    valid = [s for s in slots[start:start + 6] if isinstance(s, list)]
                    check(len(valid) >= MIN_VALID_BINS, f"City coverage failed for {fixture['id']}")
                    hits = sum(outcome(s, depth).endswith("_only") for s in valid)
                    count += len(valid)
                    mismatch += hits
                    rates.append(hits / len(valid))
            # All fixtures have the same 12 cities, so each fixture-city has equal weight.
            detail = f"Explorer mismatch at {depth} during {phase}"
            check((count, mismatch) == (int(row[phase + "_valid"]), int(row[phase + "_mismatches"])), detail)
            within_roundoff(100 * mean(rates), row[phase + "_weighted_pct"], detail)
            if depth == 10:
                within_roundoff(mean(rates), primary[phase + "_mean_mismatch_rate"], detail)


def study_summary():
    """Percentages and percentage-point contrasts in top-ten, shared, full order."""
    primary = read_csv(OUT / "overall_summary.csv")[0]
    rows = {(r["normalization"], r["depth"]): r for r in read_csv(OUT / "equal_depth_audit.csv")}
    fields = ("pre_weighted_pct", "post_weighted_pct", "change_pp")
    summary = {}
    for key, rule in (("frozen", "frozen"), ("fold", "fold_i")):
        summary[key] = [[float(rows[rule, depth][field]) for field in fields]
                        for depth in ("10", "pair_min", "full")]
    summary["ci"] = [100 * float(primary[f"bootstrap_95_{bound}"]) for bound in ("low", "high")]
    top = rows["frozen", "10"]
    summary["valid"] = int(top["pre_valid"]) + int(top["post_valid"])
    summary["unequal"] = int(top["pre_unequal_lengths"]) + int(top["post_unequal_lengths"])
    return summary


def main():
    fixtures, _ = load_fixtures(DATA / "fixtures_2023_h1.csv")
    labels, _ = load_label_map(DATA / "match_labels.csv", {f["fixture_id"] for f in fixtures})
    sources = {r["fixture_id"]: r for r in read_csv(DATA / "match_labels.csv")
               if r["tier"] == "primary" and r["status"] == "verified"}
    windows = read_csv(OUT / "paired_windows.csv")
    rows = {(r["fixture_id"], r["city"], r["phase"], int(r["bin"])): r for r in windows}
    check(len(rows) == len(windows) == len(fixtures) * len(CITY_REGIONS) * 12, "Window count")
    names = selected_names(r for r in windows if r["selection_status"] == "selected"
                           and float(r["time_gap_minutes"]) <= MAIN_TOLERANCE_MINUTES)
    result = []
    for fixture in sorted(fixtures, key=lambda f: f["kickoff_tsi"]):
        key = fixture["fixture_id"]
        series = {city: [pack(rows[key, city, phase, index], names, labels[key])
                         for phase in ("pre", "post") for index in range(1, 7)]
                  for city in CITY_REGIONS}
        result.append(dict(id=key, home=fixture["home"], away=fixture["away"],
                           kickoff=fixture["kickoff_tsi"], competition=fixture["competition"],
                           label=sources[key]["label"], source=sources[key]["source_url"], series=series))
    validate(result)
    data = json.dumps(dict(cities=CITY_REGIONS, fixtures=result, study=study_summary()),
                      ensure_ascii=False, separators=(",", ":"))
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(f"window.MATCH_DATA = {data};\n", encoding="utf-8", newline="\n")
    print(f"Verified {len(rows)} slots across {len(result)} matches and {len(CITY_REGIONS)} cities.")


if __name__ == "__main__":
    main()

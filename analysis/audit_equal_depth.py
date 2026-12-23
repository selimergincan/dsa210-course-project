"""Post hoc checks on the original city–Turkey pairs. Run after summarize_visibility.py.

pair_min compares lists up to the shorter length of each pair. The largest
common fixed depth uses the shortest list across all pairs. The fold_i check
merges dotted and dotless i after the original Turkish normalization.
"""

import gzip
import json
from collections import Counter, defaultdict
from math import isclose

from audit_primary import DATA, OUT, read_csv
from run_analysis import (
    MAIN_TOLERANCE_MINUTES, MIN_LIST_LENGTH, classify_presence, load_label_map,
    normalize_label, parse_datetime, write_csv,
)
from summarize_visibility import CELLS, summarize


def selected_names(pairs):
    """Read just the names needed for the original, already selected timestamps."""
    wanted = defaultdict(set)
    for row in pairs:
        for side in ("country", "city"):
            filename, timestamp = row[f"{side}_record_id"].split("|")
            wanted[filename].add(parse_datetime(timestamp))
    names = {}
    for item in read_csv(DATA / "dataverse_manifest.csv"):
        path = DATA / "raw" / item["file_name"]
        times = wanted.get(path.stem)
        if not times:
            continue
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            for line in stream:
                record = json.loads(line)
                time = parse_datetime(record["as_of"])
                if time in times:
                    key = f"{path.stem}|{time.isoformat()}"
                    if key in names:
                        raise ValueError(f"Duplicate timestamp in archive: {key}")
                    names[key] = [normalize_label(t["name"]) for t in record["trends"]]
    return names


def check_pair(row, names, labels, fixed_depth):
    country = names[row["country_record_id"]]
    city = names[row["city_record_id"]]
    limit = min(len(country), len(city))
    if (len(country), len(city), limit) != tuple(
        int(row[key]) for key in ("country_list_length", "city_list_length", "minimum_list_length")
    ):
        raise ValueError(f"Archive lengths changed for {row['city_record_id']}")

    for depth in (10, 20, None):
        key = f"cell_{depth or 'full'}"
        if classify_presence(country, city, labels, depth) != row[key]:
            raise ValueError(f"{key} disagrees with archive for {row['city_record_id']}")
    row[f"cell_{fixed_depth}"] = classify_presence(country, city, labels, fixed_depth)
    row["cell_pair_min"] = classify_presence(country, city, labels, limit)

    country_i = [name.replace("ı", "i") for name in country]
    city_i = [name.replace("ı", "i") for name in city]
    labels_i = {name.replace("ı", "i") for name in labels}
    for key, depth in (("10", 10), ("pair_min", limit), ("full", None)):
        row[f"cell_fold_i_{key}"] = classify_presence(country_i, city_i, labels_i, depth)


def transitions(pairs, key):
    """Count raw mismatches lost or gained relative to the same spelling rule at full depth."""
    full = "cell_fold_i_full" if key.startswith("fold_i_") else "cell_full"
    mismatch = {"country_only", "city_only"}
    counts = Counter()
    for row in pairs:
        previous = row[full] in mismatch
        current = row[f"cell_{key}"] in mismatch
        if previous != current:
            counts[row["phase"], "added" if current else "resolved"] += 1
    return counts


def main():
    windows = read_csv(OUT / "paired_windows.csv")
    labels, _ = load_label_map(DATA / "match_labels.csv", {r["fixture_id"] for r in windows})
    groups = {(r["fixture_id"], r["city"]) for r in read_csv(OUT / "visibility_by_city_fixture_phase.csv")
              if r["depth"] == "10"}
    pairs = [r for r in windows if (r["fixture_id"], r["city"]) in groups
             and r["selection_status"] == "selected"
             and float(r["time_gap_minutes"]) <= MAIN_TOLERANCE_MINUTES
             and int(r["minimum_list_length"]) >= MIN_LIST_LENGTH]
    fixed_depth = min(int(r["minimum_list_length"]) for r in pairs)
    if fixed_depth < 20:
        raise ValueError("The fixed top-20 check requires at least 20 entries in every list")
    names = selected_names(pairs)
    unequal = Counter()
    for row in pairs:
        check_pair(row, names, labels[row["fixture_id"]], fixed_depth)
        if row["country_list_length"] != row["city_list_length"]:
            unequal[row["phase"]] += 1

    depths = tuple(dict.fromkeys(("10", "20", str(fixed_depth), "pair_min", "full",
                                  "fold_i_10", "fold_i_pair_min", "fold_i_full")))
    _, summary = summarize(pairs, MIN_LIST_LENGTH, depths)
    rates = {(r["depth"], r["phase"]): r for r in summary}
    for prior in read_csv(OUT / "visibility_by_depth_phase.csv"):
        if prior["depth"] in ("10", "20", "full"):
            current = rates[prior["depth"], prior["phase"]]
            if (current["valid_bins"] != int(prior["valid_bins"])
                    or not isclose(current["weighted_mismatch_rate"], float(prior["weighted_mismatch_rate"]))):
                raise ValueError(f"Baseline mismatch at depth {prior['depth']} in {prior['phase']}")

    report = []
    for key in depths:
        pre, post = rates[key, "pre"], rates[key, "post"]
        result = {
            "normalization": "fold_i" if key.startswith("fold_i_") else "frozen",
            "depth": key.removeprefix("fold_i_"),
            "fixtures": pre["fixtures"],
            "fixture_city_pairs": pre["fixture_city_pairs"],
        }
        changes = transitions(pairs, key)
        for phase, stats in (("pre", pre), ("post", post)):
            result[f"{phase}_valid"] = stats["valid_bins"]
            result[f"{phase}_unequal_lengths"] = unequal[phase]
            result[f"{phase}_mismatches"] = stats["mismatch_bins"]
            result[f"{phase}_weighted_pct"] = 100 * stats["weighted_mismatch_rate"]
        result["change_pp"] = result["post_weighted_pct"] - result["pre_weighted_pct"]
        for phase, stats in (("pre", pre), ("post", post)):
            for cell in CELLS:
                result[f"{phase}_{cell}"] = stats[f"n_{cell}"]
            result[f"{phase}_resolved_vs_full"] = changes[phase, "resolved"]
            result[f"{phase}_added_vs_full"] = changes[phase, "added"]
        report.append(result)
    write_csv(OUT / "equal_depth_audit.csv", report)
    print(f"Checked {len(pairs)} pairs. Largest shared fixed depth: {fixed_depth}.")
    for depth in ("10", "pair_min", "full"):
        changed = Counter(r["fixture_id"] for r in pairs if r[f"cell_fold_i_{depth}"] != r[f"cell_{depth}"])
        print(f"Changed cells after folding dotted and dotless i at depth {depth}: {dict(changed)}")


if __name__ == "__main__":
    main()

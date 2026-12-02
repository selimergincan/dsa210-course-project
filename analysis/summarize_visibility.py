"""Summarize direction and rank depth from the frozen analysis's paired windows.

Run after run_analysis.py. All depths in a comparison use the same snapshots,
bins, cities and fixtures. Counts pool observations; ordinary rates weight
cities equally within fixtures and then weight fixtures equally. Conditional
rates divide discordant bins by bins with either list visible; an empty
conditional denominator is written as a blank field.
"""

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean


CELLS = ("both", "city_only", "country_only", "neither")
PHASES = ("pre", "post")
DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "outputs"


def write_rows(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def read_counts(rows, minimum_length, depths):
    """Use one eligibility decision for every requested depth on each row."""
    counts = defaultdict(Counter)
    all_keys = set()
    snapshots = set()
    for row in rows:
        key = (row["fixture_id"], row["phase"], row["city"])
        snapshot = (*key, row["bin"])
        if snapshot in snapshots:
            raise ValueError(f"Repeated interval: {snapshot}")
        snapshots.add(snapshot)
        all_keys.add(key)
        if (row["selection_status"] != "selected"
                or float(row["time_gap_minutes"]) > 10
                or int(row["minimum_list_length"]) < minimum_length):
            continue
        for depth in depths:
            cell = row[f"cell_{depth}"]
            if cell not in CELLS:
                raise ValueError(f"Missing depth {depth} outcome in {snapshot}")
            counts[(*key, depth)][cell] += 1
    return counts, all_keys


def summarize(rows, minimum_length, depths):
    counts, keys = read_counts(rows, minimum_length, depths)
    paired = defaultdict(set)
    for fixture, _, city in keys:
        if all(sum(counts[fixture, phase, city, depths[0]].values()) >= 4 for phase in PHASES):
            paired[fixture].add(city)
    detail = []
    summary = []
    for depth in depths:
        for phase in PHASES:
            totals = Counter()
            fixture_rates = []
            undefined = 0
            n_cities = 0
            for fixture, cities in sorted(paired.items()):
                if len(cities) < 8:
                    continue
                rates = []
                for city in sorted(cities):
                    cell = counts[fixture, phase, city, depth]
                    valid = sum(cell.values())
                    mismatch = cell["city_only"] + cell["country_only"]
                    visible = valid - cell["neither"]
                    rates.append({k: cell[k] / valid for k in CELLS})
                    totals.update(cell)
                    undefined += int(visible == 0)
                    n_cities += 1
                    detail.append({
                        "minimum_list_length": minimum_length, "depth": depth,
                        "fixture_id": fixture, "phase": phase, "city": city,
                        "valid_bins": valid, **{f"n_{k}": cell[k] for k in CELLS},
                        "city_only_rate": cell["city_only"] / valid,
                        "country_only_rate": cell["country_only"] / valid,
                        "mismatch_bins": mismatch, "either_visible_bins": visible,
                        "conditional_mismatch_rate": mismatch / visible if visible else "",
                    })
                fixture_rates.append({k: mean(r[k] for r in rates) for k in CELLS})
            if not fixture_rates:
                raise ValueError("No fixtures meet the paired coverage criteria")
            macro = {k: mean(r[k] for r in fixture_rates) for k in CELLS}
            mismatch = totals["city_only"] + totals["country_only"]
            visible = sum(totals.values()) - totals["neither"]
            summary.append({
                "minimum_list_length": minimum_length, "depth": depth, "phase": phase,
                "fixtures": len(fixture_rates), "fixture_city_pairs": n_cities,
                "valid_bins": sum(totals.values()), **{f"n_{k}": totals[k] for k in CELLS},
                **{f"weighted_{k}_rate": macro[k] for k in CELLS},
                "weighted_mismatch_rate": macro["city_only"] + macro["country_only"],
                "mismatch_bins": mismatch, "either_visible_bins": visible,
                "pooled_conditional_mismatch_rate": mismatch / visible if visible else "",
                "city_fixture_groups_with_zero_visible_bins": undefined,
            })
    return detail, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    output = parser.parse_args().output_dir
    with (output / "paired_windows.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    primary_detail, primary = summarize(rows, 10, ("10", "full"))
    _, secondary = summarize(rows, 20, ("5", "10", "20", "full"))
    write_rows(output / "visibility_by_city_fixture_phase.csv", primary_detail)
    write_rows(output / "visibility_by_depth_phase.csv", primary + secondary)


if __name__ == "__main__":
    main()

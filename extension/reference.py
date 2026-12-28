"""Reweight the original 21-game Fenerbahçe sample for the extension.

Run python extension/reference.py offline. Only the frozen-label post-kickoff
cells in outputs/paired_windows.csv are needed. Raw counts describe coverage.
Percentages weight cities within a snapshot, snapshots within a match and
eligible matches equally, so they generally differ from the pooled rates.
"""

import csv
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean


SOURCE = Path(__file__).resolve().parents[1] / "outputs" / "paired_windows.csv"
CITY = "Istanbul"


def read_pairs():
    pairs = {}
    with SOURCE.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if (row["phase"] != "post" or row["selection_status"] != "selected"
                    or float(row["time_gap_minutes"]) > 10 or int(row["minimum_list_length"]) < 10):
                continue
            key = row["fixture_id"], int(row["bin"]), row["city"]
            if key in pairs:
                raise ValueError("Duplicate city and bin within a match")
            pairs[key] = row
    if len(pairs) != 1456 or len({k[0] for k in pairs}) != 21:
        raise ValueError("Expected the original 1,456 valid post-kickoff pairs across 21 games")
    return pairs


def outcomes(pairs):
    starts = defaultdict(dict)
    for (game, b, city), row in pairs.items():
        if row["cell_10"] in ("country_only", "both"):
            starts[game, b, row["country_record_id"]][city] = row

    measures = {k: {} for k in ("miss", "rank_11_or_lower", "absent", "next_top10")}
    for start, cities in starts.items():
        if CITY not in cities or len(cities) < 8:
            continue
        game, b, _ = start
        missed = {city: int(r["cell_10"] == "country_only") for city, r in cities.items()}
        measures["miss"][start] = missed
        for name, cell in (("rank_11_or_lower", "both"), ("absent", "country_only")):
            measures[name][start] = {c: int(missed[c] and r["cell_full"] == cell)
                                     for c, r in cities.items()}

        # Both sides must miss at the shared start and have valid b+1 pairs.
        # The label need not remain in the national top ten in the next bin.
        if b < 6:
            follow = {}
            for city, miss in missed.items():
                nxt = pairs.get((game, b + 1, city))
                if miss and nxt:
                    follow[city] = int(nxt["cell_10"] in ("both", "city_only"))
            if CITY in follow and len(follow) >= 2:
                measures["next_top10"][start] = follow
    return measures


def summarize(starts):
    games = defaultdict(list)
    i_hits = o_hits = o_total = 0
    for (game, _, _), values in starts.items():
        local = values[CITY]
        hits, n = sum(values.values()) - local, len(values) - 1
        games[game].append((Fraction(local), Fraction(hits, n)))
        i_hits += local
        o_hits += hits
        o_total += n
    rates = [tuple(mean(side) for side in zip(*matches)) for matches in games.values()]
    istanbul, others = (100 * mean(side) for side in zip(*rates))
    return dict(games=len(games), starts=len(starts), istanbul_hits=i_hits,
                other_hits=o_hits, other_pairs=o_total, istanbul_pct=istanbul,
                other_pct=others, gap_pp=istanbul - others)


def main():
    stats = {name: summarize(data) for name, data in outcomes(read_pairs()).items()}
    for key in ("istanbul_pct", "other_pct", "gap_pp"):
        if stats["miss"][key] != stats["rank_11_or_lower"][key] + stats["absent"][key]:
            raise ValueError("Miss decomposition does not add up")
    print("Raw counts by city group, then equal-game rates. Gap = Istanbul minus others.")
    for name, s in stats.items():
        print(f"{name}: {s['games']} games, {s['starts']} shared national starts, "
              f"Istanbul {s['istanbul_hits']}/{s['starts']}, others {s['other_hits']}/{s['other_pairs']}, "
              f"{float(s['istanbul_pct']):.4f}% vs {float(s['other_pct']):.4f}%, "
              f"gap {float(s['gap_pp']):+.4f} pp")


if __name__ == "__main__":
    main()

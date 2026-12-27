"""Exploratory rank comparison among the original post-kickoff city misses.

Run after summarize_visibility.py or use --offline with neighbour_recovery.csv.
For each adjacent national name, a blank means there is no distinct neighbour
at that position and 0 means the neighbour was absent from the returned city
list. The match label itself uses a blank for absence, as in headline_pairs.csv.
"""

import argparse
from collections import Counter
from statistics import mean

from audit_cities import valid_pairs
from audit_equal_depth import selected_names
from audit_neighbours import compare_names
from audit_primary import DATA, OUT, check, read_csv
from run_analysis import load_label_map, write_csv


def recovery_ledger(pairs, names, labels):
    """Retrieve local ranks without moving the national cutoff or exporting other names."""
    rows = []
    for p in pairs:
        if p["phase"] != "post" or p["cell_10"] != "country_only":
            continue
        national, local = names[p["country_record_id"]], names[p["city_record_id"]]
        label, = labels[p["fixture_id"]]
        result = compare_names(national, local, label)
        check(result and result["label_missed"], "Pair is not a national-only label hit")
        k = result["rank"]
        local_ranks = {}
        for pos, name in enumerate(local, 1):
            if name:
                local_ranks.setdefault(name, pos)
        # compare_names retains only the first position of each nonempty normalized
        # name in the national top ten. Never step over a duplicate or past rank 10.
        adjacent = []
        for i in (k - 1, k + 1):
            if i not in result["flags"]:
                adjacent.append("")
                continue
            rank = local_ranks.get(national[i - 1], 0)
            check(int(not 1 <= rank <= 10) == result["flags"][i], "Neighbour flag changed")
            adjacent.append(rank)
        if result["distance"] == 1:
            check(len([v for v in adjacent if v != ""]) == result["neighbours"],
                  "Unexpected adjacent rank count")
        rows.append(dict(fixture_id=p["fixture_id"], date=p["date"], city=p["city"], bin=p["bin"],
                         country_record_id=p["country_record_id"], city_record_id=p["city_record_id"],
                         national_rank=k, city_rank=local_ranks.get(label, ""),
                         above_city_rank=adjacent[0], below_city_rank=adjacent[1]))
    return sorted(rows, key=lambda r: (r["date"], int(r["bin"]), r["city"]))


def summarize_recovery(ledger):
    """Give each eligible pair one vote, split equally over its missed neighbours."""
    scored = []
    for row in ledger:
        check(1 <= int(row["national_rank"]) <= 10, "National label outside top ten")
        check(row["city_rank"] == "" or int(row["city_rank"]) > 10, "Invalid city label rank")
        ranks = [int(row[key]) for key in ("above_city_rank", "below_city_rank") if row[key] != ""]
        check(all(r >= 0 for r in ranks), "Invalid neighbour rank")
        missed = [r for r in ranks if r == 0 or r > 10]
        if missed:
            scored.append((row, len(missed), mean(r > 10 for r in missed)))

    output = []
    for group in ("all", "Istanbul", "other_cities"):
        def included(r):
            return group == "all" or (r["city"] == "Istanbul") == (group == "Istanbul")

        sample = [(r, m, s) for r, m, s in scored if included(r)]
        n = len(sample)
        scores = Counter(s for _, _, s in sample)
        total = sum(s for _, _, s in sample)
        labels = sum(r["city_rank"] != "" for r, _, _ in sample)
        output.append(dict(
            group=group, headline_pairs=sum(included(r) for r in ledger), eligible_pairs=n,
            fixtures=len({r["fixture_id"] for r, _, _ in sample}),
            national_snapshots=len({r["country_record_id"] for r, _, _ in sample}),
            one_missed_neighbour=sum(m == 1 for _, m, _ in sample),
            two_missed_neighbours=sum(m == 2 for _, m, _ in sample),
            label_below_10=labels, score_zero=scores[0], score_half=scores[0.5], score_one=scores[1],
            neighbour_score_sum=total, label_below_pct=100 * labels / n if n else "",
            neighbour_below_pct=100 * total / n if n else "",
            label_minus_neighbour_pp=100 * (labels - total) / n if n else ""))
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Read the committed neighbour ranks")
    args = parser.parse_args()
    path = OUT / "neighbour_recovery.csv"
    if args.offline:
        ledger = read_csv(path)
    else:
        pairs = valid_pairs(read_csv(OUT / "paired_windows.csv"),
                            read_csv(OUT / "visibility_by_city_fixture_phase.csv"))
        labels, _ = load_label_map(DATA / "match_labels.csv", {r["fixture_id"] for r in pairs})
        cases = [r for r in pairs if r["phase"] == "post" and r["cell_10"] == "country_only"]
        ledger = recovery_ledger(cases, selected_names(cases), labels)
    check(len(ledger) == len({r["city_record_id"] for r in ledger}) == 100,
          "Unexpected headline sample")
    check(sum(r["city_rank"] != "" for r in ledger) == 56, "Headline ranks changed")
    summary = summarize_recovery(ledger)
    if not args.offline:
        write_csv(path, ledger)
    write_csv(OUT / "neighbour_recovery_summary.csv", summary)
    print(f'{summary[0]["eligible_pairs"]} of {len(ledger)} pairs missed a neighbour too.')


if __name__ == "__main__":
    main()

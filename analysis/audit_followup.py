"""Trace post-kickoff national-only top-ten pairs through later city lists.

Use the four single-label rules from audit_context, selecting the starting
pairs anew each time. A city rank of zero means absent from a valid list.
Blank outcomes have no eligible observation. The next bin is always b+1,
even when a later bin is available. The national label need not stay visible.
All observations are within the original six post-kickoff bins. Several
starting pairs can share national snapshots or a subsequent city observation.

Run after audit_context.py, or use --offline with the committed pair ledger.
"""

import argparse
from collections import defaultdict
from statistics import mean

from audit_cities import valid_pairs
from audit_equal_depth import selected_names
from audit_primary import DATA, OUT, check, read_csv
from run_analysis import load_label_map, normalize_label, write_csv


def top_ten(rank):
    return 1 <= rank <= 10


def followup_ledger(pairs, names, labels, rule, spelling):
    """Index only valid post-kickoff pairs, retaining each bin's original number."""
    def normalize(s):
        return s.replace("ı", "i") if spelling == "fold_i" else s

    series = defaultdict(dict)
    for p in pairs:
        if p["phase"] != "post":
            continue
        f, b = p["fixture_id"], int(p["bin"])
        bins = series[f, p["city"]]
        check(1 <= b <= 6 and b not in bins, "Invalid post-kickoff bin")
        label, = labels[f]
        target = normalize(label)
        ranks = []
        for side in ("country", "city"):
            entries = names[p[side + "_record_id"]]
            ranks.append(next((i for i, name in enumerate(entries, 1) if normalize(name) == target), 0))
        bins[b] = (p, *ranks)

    result = []
    for (f, city), bins in series.items():
        for b, (p, national, local) in bins.items():
            if not top_ten(national) or top_ten(local):
                continue
            status = "end" if b == 6 else "valid" if b + 1 in bins else "invalid"
            next_id = next_rank = next_hit = ""
            if status == "valid":
                nxt, _, next_rank = bins[b + 1]
                next_id = nxt["city_record_id"]
                next_hit = int(top_ten(next_rank))
            earlier = [rank for i, (_, _, rank) in bins.items() if i < b]
            later = [rank for i, (_, _, rank) in bins.items() if i > b]
            result.append(dict(
                label_rule=rule, spelling=spelling, fixture_id=f, date=p["date"], city=city, bin=b,
                country_record_id=p["country_record_id"], city_record_id=p["city_record_id"],
                national_rank=national, city_rank=local, next_status=status, next_city_record_id=next_id,
                next_city_rank=next_rank, next_top10=next_hit, later_valid_bins=len(later),
                later_top10=int(any(map(top_ten, later))) if later else "",
                earlier_valid_bins=len(earlier), earlier_seen=int(any(earlier)) if earlier else "",
                later_seen=int(any(later)) if later else "", other_post_seen=int(any(earlier + later))))
    return sorted(result, key=lambda r: (r["date"], r["bin"], r["city"]))


def rates(rows, horizon, shared):
    """Pool eligible pairs within a fixture. Leave-one-out ranges use pooled pairs."""
    field = horizon + "_top10"
    sample = [r for r in rows if r[field] != ""]
    games = defaultdict(list)
    for r in sample:
        games[r["fixture_id"]].append(int(r[field]))
    by_time = defaultdict(list)
    shared_games = set()
    for r in sample:
        if shared and r["country_record_id"] in shared:
            by_time[r["country_record_id"]].append(int(r[field]))
            shared_games.add(r["fixture_id"])
    n = len(sample)
    hits = sum(sum(v) for v in games.values())
    leave_out = [100 * (hits - sum(v)) / (n - len(v)) for v in games.values() if len(v) < n]
    result = dict(
        eligible=n, hits=hits, fixtures=len(games),
        national_snapshots=len({r["country_record_id"] for r in sample}),
        pooled_pct=100 * hits / n if n else "",
        equal_fixture_pct=100 * mean(map(mean, games.values())) if games else "",
        omit_one_min_pct=min(leave_out, default=""), omit_one_max_pct=max(leave_out, default=""),
        shared_snapshots=len(by_time) if shared is not None else "",
        shared_fixtures=len(shared_games) if shared is not None else "",
        shared_pairs=sum(map(len, by_time.values())) if shared is not None else "",
        shared_hits=sum(map(sum, by_time.values())) if shared is not None else "",
        shared_equal_snapshot_pct=100 * mean(map(mean, by_time.values())) if by_time else "")
    return {horizon + "_" + key: value for key, value in result.items()}


def summarize_followup(ledger):
    rules = defaultdict(list)
    for r in ledger:
        rules[r["label_rule"], r["spelling"]].append(r)
    result = []
    for (rule, spelling), rows in rules.items():
        istanbul = [r for r in rows if r["city"] == "Istanbul"]
        others = [r for r in rows if r["city"] != "Istanbul"]
        for group, sample in (("all", rows), ("Istanbul", istanbul), ("other_cities", others)):
            absent = [r for r in sample if not int(r["city_rank"])]
            summary = dict(
                label_rule=rule, spelling=spelling, group=group, pairs=len(sample),
                fixtures=len({r["fixture_id"] for r in sample}),
                national_snapshots=len({r["country_record_id"] for r in sample}),
                next_end=sum(r["next_status"] == "end" for r in sample),
                next_invalid=sum(r["next_status"] == "invalid" for r in sample),
                absent=len(absent), absent_seen_elsewhere=sum(int(r["other_post_seen"]) for r in absent),
                absent_earlier_only=sum(int(r["earlier_seen"] or 0) and not int(r["later_seen"] or 0)
                                        for r in absent),
                absent_later_only=sum(int(r["later_seen"] or 0) and not int(r["earlier_seen"] or 0)
                                      for r in absent),
                absent_both=sum(int(r["earlier_seen"] or 0) and int(r["later_seen"] or 0) for r in absent))
            for horizon in ("next", "later"):
                shared = None
                if group != "all":
                    # Match the starting national snapshot, not later collection times.
                    shared = set.intersection(*(
                        {r["country_record_id"] for r in side if r[horizon + "_top10"] != ""}
                        for side in (istanbul, others)))
                summary.update(rates(sample, horizon, shared))
            check(len(sample) == summary["next_eligible"] + summary["next_invalid"] + summary["next_end"],
                  "Unaccounted next-bin status")
            result.append(summary)
    return result


def from_archives():
    pairs = valid_pairs(read_csv(OUT / "paired_windows.csv"),
                        read_csv(OUT / "visibility_by_city_fixture_phase.csv"))
    post = [r for r in pairs if r["phase"] == "post"]
    names = selected_names(post)
    labels, _ = load_label_map(DATA / "match_labels.csv", {r["fixture_id"] for r in post})
    alternative = {r["fixture_id"]: {normalize_label(r["strict_sensitivity_label"])}
                   for r in read_csv(OUT / "label_source_timing_audit.csv")}
    check(labels.keys() == alternative.keys(), "Missing alternative labels")
    reference = {(r["label_rule"], r["spelling"]): r for r in read_csv(OUT / "headline_sensitivity.csv")}
    original = {r["city_record_id"] for r in post if r["cell_10"] == "country_only"}
    ledger = []
    for rule, dictionary in (("original", labels), ("pre_match", alternative)):
        for spelling in ("original", "fold_i"):
            rows = followup_ledger(post, names, dictionary, rule, spelling)
            prior = reference[rule, spelling]
            keys = {r["city_record_id"] for r in rows}
            check(len(keys) == len(rows) == int(prior["national_only"])
                  and len(post) == int(prior["valid_post"])
                  and len(keys & original) == int(prior["retained"])
                  and sum(not r["city_rank"] for r in rows) == int(prior["city_absent"]),
                  f"Starting observations changed for {rule}, {spelling}")
            ledger.extend(rows)
    return ledger


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Rebuild the summary from committed pairs")
    args = parser.parse_args()
    path = OUT / "followup_pairs.csv"
    ledger = read_csv(path) if args.offline else from_archives()
    summary = summarize_followup(ledger)
    check(len(summary) == 12, "Expected three groups for each of four label rules")
    if not args.offline:
        write_csv(path, ledger)
    write_csv(OUT / "followup_summary.csv", summary)
    print(f"{len(ledger)} starting rows across four overlapping rules.")


if __name__ == "__main__":
    main()

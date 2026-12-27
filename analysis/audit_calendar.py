"""Check whether a different fixture's label occurs in a selected window.

This exploratory check uses the normalized, ordered names already loaded by
audit_context.py. A snapshot contributes at most once per count, even when
many cities share one national record or a name occurs twice. A label can
match outside its assigned window without revealing which game people meant.
"""

from collections import Counter, defaultdict
from statistics import mean

from audit_primary import DATA, check, read_csv
from run_analysis import CITY_REGIONS, normalize_label


# These alternatives were chosen after inspecting the three empty windows.
# They never enter the original dictionary or the four systematic label rules.
ZERO_ALTERNATIVES = {
    "2037607": "Sevilla - Fenerbahçe",
    "234955": "#FKGvFB",
    "234982": "#FBvIST",
}


def zero_hit_audit(pairs, names, calendar, alternatives=ZERO_ALTERNATIVES, cities=CITY_REGIONS):
    """Separate counts of distinct snapshots from paired top-ten outcomes."""
    empty = {r["fixture_id"]: r for r in calendar if not r["own_full"]}
    check(empty.keys() == alternatives.keys(), "Expected one alternative for every zero-hit match")
    rows = []
    for f, original in empty.items():
        target = normalize_label(alternatives[f])
        ranks, groups, counts = {}, defaultdict(list), Counter()
        for pair in pairs:
            if pair["fixture_id"] != f:
                continue
            phase = pair["phase"]
            keys = (pair["country_record_id"], pair["city_record_id"])
            for key in keys:
                if key not in ranks:
                    rank = names[key].index(target) + 1 if target in names[key] else 0
                    ranks[key] = rank
                    counts[phase + "_hits"] += rank > 0
                    counts["top10_hits"] += 0 < rank <= 10
            national, local = (ranks[k] for k in keys)
            nt, ct = 0 < national <= 10, 0 < local <= 10
            groups[phase, pair["city"]].append(nt != ct)
            counts[phase + "_pairs"] += 1
            counts[phase + "_national_only"] += nt and not ct
            counts[phase + "_city_only"] += ct and not nt
            if phase == "post" and nt and local > 10:
                counts["below"] += 1
        check(len(ranks) == original["snapshots"], "Inconsistent snapshot count")
        change = mean(mean(groups["post", c]) - mean(groups["pre", c]) for c in cities)
        rows.append(dict(fixture_id=f, date=original["date"], original=original["label"],
                         alternative=alternatives[f], snapshots=len(ranks),
                         pre_hits=counts["pre_hits"], post_hits=counts["post_hits"],
                         top10_hits=counts["top10_hits"], pre_pairs=counts["pre_pairs"],
                         post_pairs=counts["post_pairs"], pre_national_only=counts["pre_national_only"],
                         pre_city_only=counts["pre_city_only"], post_national_only=counts["post_national_only"],
                         post_city_only=counts["post_city_only"], post_city_below_10=counts["below"],
                         match_change_pp=100 * change))
    return rows


def calendar_audit(pairs, names, labels, display=None):
    """Return one row per fixture, including fixtures without a label hit."""
    if display is None:
        display = {r["fixture_id"]: r["label"] for r in read_csv(DATA / "match_labels.csv")
                   if r["tier"] == "primary" and r["status"] == "verified"}
    check({f: {normalize_label(s)} for f, s in display.items()} == labels,
          "Calendar audit needs the original one-label dictionary")
    owner = {normalize_label(s): f for f, s in display.items()}
    check(len(owner) == len(labels), "Different fixture labels normalize to the same name")

    dates, snapshots = {}, defaultdict(dict)
    for p in pairs:
        fixture = p["fixture_id"]
        dates[fixture] = p["date"]
        for side in ("country", "city"):
            key = p[side + "_record_id"]
            slot = (p["phase"], p["bin"])
            check(snapshots[fixture].setdefault(key, slot) == slot,
                  "One snapshot assigned to different half hours")
    check(snapshots.keys() == labels.keys(), "Incomplete fixture coverage")

    rows = []
    for f in sorted(dates, key=lambda k: (dates[k], k)):
        own, others, crossed = [], [], set()
        for key, slot in snapshots[f].items():
            first = {}
            for pos, name in enumerate(names[key], 1):
                if name in owner:
                    first.setdefault(owner[name], pos)
            rank = first.pop(f, None)
            if rank:
                own.append(rank)
            if first:
                crossed.update(first)
                others.append((key, slot, rank, min(first.values())))
        # Prefer a national example so a reader can find it in several city rows.
        example = min(others, key=lambda r: (not r[0].startswith("Turkey_"), r[0]), default=None)
        ranks = [r[3] for r in others]
        rows.append(dict(
            fixture_id=f, date=dates[f], label=display[f], snapshots=len(snapshots[f]),
            own_top10=sum(r <= 10 for r in own), own_full=len(own),
            other_top10=sum(r <= 10 for r in ranks), other_full=len(others),
            other_labels=" | ".join(sorted(display[k] for k in crossed)),
            other_half_hours=len({r[1] for r in others}),
            other_min_rank=min(ranks, default=""), other_max_rank=max(ranks, default=""),
            own_at_rank_1_with_other=sum(r[2] == 1 for r in others),
            example_record_id=example[0] if example else "",
            example_own_rank=example[2] if example else "",
            example_other_rank=example[3] if example else "",
        ))
    return rows

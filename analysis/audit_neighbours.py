"""Exploratory benchmark for a national top-ten match label.

Use the same pair of lists for every comparison. Other names may concern
football too. Retain original positions and never export the other names.
"""

from collections import Counter, defaultdict
from statistics import mean

from audit_primary import check


def compare_names(national, local, label):
    """Score each pair once, averaging the two neighbours if equally near."""
    check(min(len(national), len(local)) >= 10, "Need two top tens")
    ranks = {}
    for i, name in enumerate(national[:10], 1):
        if name:
            ranks.setdefault(name, i)
    if label not in ranks:
        return None
    position = ranks.pop(label)
    check(bool(ranks), "No distinct name to compare")
    present = set(local[:10])
    distance = min(abs(i - position) for i in ranks.values())
    near = [name for name, i in ranks.items() if abs(i - position) == distance]
    flags = {rank: int(name not in present) for name, rank in ranks.items()}
    flags[position] = int(label not in present)
    return dict(rank=position, label_missed=int(label not in present), flags=flags,
                near_miss=mean(int(name not in present) for name in near),
                all_miss=mean(int(name not in present) for name in ranks),
                distance=distance, neighbours=len(near))


def neighbour_audit(pairs, names, labels, cities, ledger=None):
    """Also require all cities to share the same national timestamp as a sensitivity check."""
    coverage = defaultdict(set)
    scores = []
    for row in pairs:
        if row["phase"] != "post":
            continue
        key = row["country_record_id"]
        label, = labels[row["fixture_id"]]
        score = compare_names(names[key], names[row["city_record_id"]], label)
        check((score is not None) == (row["cell_10"] in ("country_only", "both")),
              "National eligibility differs from original pair")
        if score is not None:
            check(score["label_missed"] == (row["cell_10"] == "country_only"), "City outcome changed")
            check(row["city"] not in coverage[key], "Repeated city at a national timestamp")
            coverage[key].add(row["city"])
            if ledger is not None:
                ledger.append(dict(fixture_id=row["fixture_id"], city=row["city"], bin=row["bin"],
                                   country_record_id=key, label_rank=score["rank"],
                                   **{f"miss_{i}": score["flags"].get(i, "") for i in range(1, 11)}))
            scores.append(dict(score, key=key, city=row["city"], fixture=row["fixture_id"]))
    output = []
    for scope in ("all_eligible", "all_cities_paired"):
        for group in ("Istanbul", "other_cities"):
            sample = [s for s in scores if (s["city"] == "Istanbul") == (group == "Istanbul")
                      and (scope == "all_eligible" or coverage[s["key"]] == set(cities))]
            check(bool(sample), "Empty comparison group")
            counts = Counter(s["neighbours"] for s in sample)
            output.append(dict(
                scope=scope, group=group, pairs=len(sample),
                fixtures=len({s["fixture"] for s in sample}),
                national_snapshots=len({s["key"] for s in sample}),
                label_misses=sum(s["label_missed"] for s in sample),
                label_miss_pct=100*mean(s["label_missed"] for s in sample),
                nearest_miss_pct=100*mean(s["near_miss"] for s in sample),
                all_other_miss_pct=100*mean(s["all_miss"] for s in sample),
                label_rank_1=sum(s["rank"] == 1 for s in sample),
                one_neighbour=counts[1], two_neighbours=counts[2],
                max_rank_distance=max(s["distance"] for s in sample)))
    return output

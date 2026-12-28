"""Post hoc reconciliation of the two next-bin denominators, after the main comparisons."""
from collections import defaultdict
from random import Random

from reference import CITY, summarize
from tff import check


def partition(pairs, shared):
    """Keep every valid next pair, then identify the subset shared across sides."""
    rows = defaultdict(dict)
    for (k, b, city), r in pairs.items():
        nxt = pairs.get((k, b + 1, city))
        if b < 6 and r["cell_10"] == "country_only" and nxt:
            key = k, b, r["country_record_id"]
            rows[key][city] = int(nxt["cell_10"] in {"city_only", "both"})
    check(all(rows[s] == v for s, v in shared.items()), "Mismatch in shared starts")
    return rows, {k: v for k, v in rows.items() if k not in shared}


def contributions(rows, equal):
    """Each game contributes two numerators and two denominators."""
    games = defaultdict(list)
    for s in rows:
        games[s[0]].append(s)
    result = {}
    for k, keys in games.items():
        starts = {s: rows[s] for s in keys}
        if equal:
            rates = summarize(starts)
            result[k] = (float(rates["istanbul_pct"])/100, 1, float(rates["other_pct"])/100, 1)
        else:
            i = [v[CITY] for v in starts.values() if CITY in v]
            o = [x for v in starts.values() for c, x in v.items() if c != CITY]
            result[k] = (sum(i), len(i), sum(o), len(o))
    return result


def contrast(blocks):
    a, b, c, d = map(sum, zip(*blocks))
    if b and d:
        return 100 * (a/b - c/d)


def interval(data, groups):
    bag = defaultdict(list)
    for game, record in data.items():
        bag[groups[game]].append(record)
    blocks = [tuple(map(sum, zip(*v))) for _, v in sorted(bag.items())]
    rng = Random(20261228)
    draws = []
    for _ in range(10000):
        value = contrast(rng.choices(blocks, k=len(blocks)))
        if value is not None:
            draws.append(value)
    draws.sort()
    check(len(draws) >= 9900, "Sparse resamples")
    return (len(blocks), len(draws), draws[(len(draws)-1)//40], draws[-1-(len(draws)//40)])


def reconcile(sample, pairs, shared, groups):
    result = []
    full, excluded = partition(pairs, shared)
    for name, pool in [("all_pairs", full), ("shared_pairs", shared),
                       ("excluded_pairs", excluded), ("shared_equal_game", shared)]:
        equal = name == "shared_equal_game"
        raw = contributions(pool, False)
        obs = contributions(pool, True) if equal else raw
        ih, it, oh, ot = map(sum, zip(*raw.values()))
        a, b, c, d = map(sum, zip(*obs.values()))
        row = dict(sample=sample, rule=name, games=len(obs), istanbul_hits=ih, istanbul_total=it,
                   other_hits=oh, other_total=ot, istanbul_pct=f"{100*a/b:.6f}",
                   other_pct=f"{100*c/d:.6f}", gap_pp=f"{contrast(obs.values()):.6f}",
                   groups="", draws="", lower_pp="", upper_pp="")
        if name in {"all_pairs", "shared_equal_game"}:
            n, draws, lo, hi = interval(obs, groups)
            row.update(groups=n, draws=draws, lower_pp=f"{lo:.6f}", upper_pp=f"{hi:.6f}")
        result.append(row)
    return result

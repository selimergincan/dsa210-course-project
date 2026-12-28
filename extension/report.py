"""Summaries for the fixed cross-club comparison. See PLAN.md for weights."""
from collections import Counter, defaultdict
from fractions import Fraction
from random import Random
from statistics import mean

from reference import CITY, outcomes, read_pairs, summarize
from tff import check


def display(value):
    return f"{float(value):.6f}" if isinstance(value, (float, Fraction)) else value


def uncertainty(by_group):
    """Draw whole groups but keep equal weight per game within each draw."""
    blocks = [(float(sum(values)), len(values)) for _, values in sorted(by_group.items())]
    rng = Random(20261228)

    def estimate(sample):
        return sum(t for t, _ in sample) / sum(n for _, n in sample)

    simulations = sorted(estimate(rng.choices(blocks, k=len(blocks))) for _ in range(10000))
    omit = [estimate(blocks[:j] + blocks[j+1:]) for j in range(len(blocks))]
    return dict(lower_pp=simulations[249], upper_pp=simulations[9749],
                omit_group_min_pp=min(omit), omit_group_max_pp=max(omit))


def compare(games, measures, codes, sources):
    clubs = {r["club_id"]: r for r in codes}
    verified = set()
    for r in sources:
        k = r["match_id"]
        exact = r["tag"] == games[k]["label"]
        check(exact == (r["agrees"] == "1"), "Bad source classification")
        if exact:
            verified.add(k)
    check(len(verified) == 40, "Source log changed")
    sizes = Counter(g["group"] for g in games.values())
    sides = {k: {clubs[t]["archive_province"] for t in g["teams"]} for k, g in games.items()}
    starts = measures["miss"]
    selected = {k for k, _, _ in starts}
    blocks, details = defaultdict(list), []

    def only(rows, keys):
        return {s: v for s, v in rows.items() if s[0] in keys}

    for k, g in games.items():
        if k not in selected:
            continue
        stat = summarize(only(starts, {k}))
        blocks[g["group"]].append(stat["gap_pp"])
        details.append(dict(match_id=k, label=g["label"], date=g["date"], group=g["group"],
                            corroborated=int(k in verified), istanbul_club=int(CITY in sides[k]),
                            **{field: display(value) for field, value in stat.items() if field != "games"}))

    summary = []

    def add(sample, metric, rows, limits=None):
        stats = summarize(rows) if rows else dict(
            games=0, starts=0, istanbul_hits=0, other_hits=0, other_pairs=0,
            istanbul_pct="", other_pct="", gap_pp="")
        groups = len({games[s[0]]["group"] for s in rows}) if sample != "original_FB" else ""
        row = dict(sample=sample, measure=metric, groups=groups, **stats,
                   lower_pp="", upper_pp="", omit_group_min_pp="", omit_group_max_pp="")
        row.update(limits or {})
        summary.append({k: display(v) for k, v in row.items()})
        return stats

    for sample, data in [("without_FB", measures), ("original_FB", outcomes(read_pairs()))]:
        values = {}
        for name, rows in data.items():
            limits = uncertainty(blocks) if sample == "without_FB" and name == "miss" else None
            values[name] = add(sample, name, rows, limits)
        for field in ("istanbul_pct", "other_pct", "gap_pp"):
            check(values["miss"][field] == values["rank_11_or_lower"][field] + values["absent"][field],
                  "Lower ranks and absences must partition misses")

    for name, keys in [
        ("Istanbul_club", {k for k in selected if CITY in sides[k]}),
        ("no_Istanbul_club", {k for k in selected if CITY not in sides[k]}),
        ("isolated", {k for k in selected if sizes[games[k]["group"]] == 1 and not games[k]["fb_overlap"]}),
        ("no_FB_overlap", {k for k in selected if not games[k]["fb_overlap"]}),
        ("excluding_May", {k for k in selected if games[k]["date"][5:7] != "05"}),
        ("corroborated", verified),
    ]:
        add(name, "miss", only(starts, keys))

    adjusted = {}
    for s, cities in starts.items():
        other = {c: v for c, v in cities.items() if c == CITY or c not in sides[s[0]]}
        if len(other) >= 2:
            adjusted[s] = other
    add("exclude_participating_provinces_from_others", "miss", adjusted)
    for team, info in clubs.items():
        if team != "3592":
            keep = {k for k in selected if team not in games[k]["teams"]}
            add("omit_" + info["code"], "miss", only(starts, keep))
    # Added after inspection to describe how much the two most frequent clubs contribute.
    outside = {k for k in selected if not {"3590", "3604"}.intersection(games[k]["teams"])}
    add("posthoc_without_BJK_and_GS", "miss", only(starts, outside))
    snapshots = []
    for s in sorted(starts, key=lambda s: (s[2], s[0])):
        k, b, stamp = s
        row = dict(match_id=k, label=games[k]["label"], bin=b, national_utc=stamp)
        for key, series in measures.items():
            cities = series.get(s, {})
            row[key + "_istanbul"] = cities.get(CITY, "")
            row[key + "_others"] = sum(v for c, v in cities.items() if c != CITY) if cities else ""
            row[key + "_denominator"] = len(cities) - 1 if cities else ""
        snapshots.append(row)
    return {"games.csv": details, "comparison.csv": summary, "starts.csv": snapshots}

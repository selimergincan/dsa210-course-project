"""Post hoc checks on the 33 games with shared national top-ten observations.

Use exactly the starts in the league comparison. No topic names are exported.
The comparison unit is a city at a national snapshot for one specific game.
"""
from collections import defaultdict
from statistics import mean

from reference import CITY
from report import display, uncertainty
from tff import check


def raw_flags(games, starts, cities):
    """Apply the original neighbour rule to the same pairs used for the gap."""
    from audit_equal_depth import selected_names
    from audit_neighbours import compare_names
    from run_analysis import normalize_label

    def record(region, time):
        return f"{region}_{time[:7]}.jsons|{time}"

    records = {}
    for (key, b, time), values in starts.items():
        for city in values:
            local = cities[key, b, city][0].isoformat()
            records[key, b, city] = dict(country_record_id=record("Turkey", time),
                                         city_record_id=record(city, local))
    names = selected_names(records.values())
    rows = []
    for (key, b, city), r in sorted(records.items()):
        score = compare_names(names[r["country_record_id"]], names[r["city_record_id"]],
                              normalize_label(games[key]["label"]))
        check(score is not None, "Expected national top-ten label")
        rows.append(dict(match_id=key, bin=b, city=city, label_rank=score["rank"],
                         **{f"miss_{i}": score["flags"].get(i, "") for i in range(1, 11)}))
    return rows


def topic_scores(row, rank, missed):
    """Return the nearest-topic and all-other-topic means for one pair."""
    flags = {i: int(row[f"miss_{i}"]) for i in range(1, 11) if row[f"miss_{i}"] != ""}
    check(set(flags.values()) <= {0, 1} and flags.pop(rank, None) == missed,
          "Unexpected rank flags or changed label outcome")
    check(flags, "No neighbouring name")
    distance = min(abs(i - rank) for i in flags)
    nearest = mean(v for i, v in flags.items() if abs(i - rank) == distance)
    return nearest, mean(flags.values())


def ordered_rates(misses, times):
    """Compare only starts that have cities on both sides of İstanbul's time."""
    earlier = [m for c, m in misses.items() if times[c] < times[CITY]]
    later = [m for c, m in misses.items() if times[c] > times[CITY]]
    if earlier and later:
        return mean(earlier), mean(later)
    return None


def summarize(name, observations, games):
    """Average the city contrasts within games and resample entire groups."""
    by_game = defaultdict(list)
    for (key, _, _), rates in observations.items():
        by_game[key].append(rates)
    by_group = defaultdict(list)
    ist, rest = [], []
    for key, rates in by_game.items():
        a, b = (100 * mean(side) for side in zip(*rates))
        ist.append(a)
        rest.append(b)
        by_group[games[key]["group"]].append(a - b)
    row = dict(measure=name, games=len(by_game), groups=len(by_group), starts=len(observations),
               istanbul_points=mean(ist), other_points=mean(rest), gap_pp=mean(ist) - mean(rest),
               **uncertainty(by_group))
    return {k: display(v) for k, v in row.items()}


def compare_context(games, starts, national, cities, rows):
    flags = {(r["match_id"], int(r["bin"]), r["city"]): r for r in rows}
    check(len(rows) == len(flags), "Duplicate neighbour row")
    samples = defaultdict(dict)
    for s, missed in starts.items():
        key, b, stamp = s
        time, _, rank = national[key, b]
        check(time.isoformat() == stamp, "National record mismatch")
        near, remaining, times = {}, {}, {}
        for city, value in missed.items():
            slot = (key, b, city)
            row = flags.pop(slot, None)
            check(row and int(row["label_rank"]) == rank, "Missing or misaligned rank flags")
            near[city], remaining[city] = topic_scores(row, rank, value)
            times[city] = cities[slot][0]

        def others(values):
            return mean(v for c, v in values.items() if c != CITY)

        a, b_other = missed[CITY], others(missed)
        samples["label"][s] = a, b_other
        for name, scores in [("neighbours", near), ("all_others", remaining)]:
            samples[name][s] = scores[CITY], others(scores)
            # Subtract within pairs before aggregating and resampling.
            paired = {c: v - scores[c] for c, v in missed.items()}
            samples["label_minus_" + name][s] = paired[CITY], others(paired)
        sides = ordered_rates(missed, times)
        if sides is not None:
            samples["common_all"][s] = a, b_other
            samples["earlier_than_Istanbul"][s] = a, sides[0]
            samples["later_than_Istanbul"][s] = a, sides[1]
    check(not flags, "Unexpected neighbour rows")
    return [summarize(name, observations, games) for name, observations in samples.items()]

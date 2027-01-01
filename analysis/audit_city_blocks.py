"""Split the matched comparison into four 90-minute blocks (clock_plan.md)."""

from collections import defaultdict
from statistics import mean

from audit_city_evenings import BIN_PATH, CITY, SLOTS, blocks, interval, match_bins, unpack
from audit_evenings import MIN_GAMES, SIDES
from audit_primary import OUT, check, read_csv
from run_analysis import MIN_CITIES_PER_FIXTURE, write_csv


PERIODS = ("pre_early", "pre_late", "post_early", "post_late")


def gap(night, slot, cities):
    return night[slot][CITY][0] - mean(night[slot][c][0] for c in cities)


def block_levels(match, comparison):
    """Preserve the same cities within each paired half hour on the two dates."""
    bins = match_bins(match, comparison)
    levels = []
    for start in range(0, len(SLOTS), 3):
        matched = [s for s in SLOTS[start:start + 3] if s in bins]
        if len(matched) < 2:
            return None

        levels.append(tuple(100 * mean(gap(night, s, bins[s]) for s in matched)
                            for night in (match, comparison)))
    return levels


def summarize(games):
    groups = blocks(games)
    dates = {d for pairs in games.values() for d in pairs}
    previous = {}
    for i, period in enumerate(PERIODS):
        row = dict(block=period, games=len(games), pairs=sum(map(len, games.values())),
                   dates=len(dates), groups=len(groups), match_gap="", comparison_gap="",
                   difference="", change="", lower="", upper="")
        if len(games) >= MIN_GAMES:
            # First average within each game. Two comparison dates give no extra vote.
            def level(days, side):
                return mean(cells[i][side] for cells in days.values())

            gaps = {g: tuple(level(days, j) for j in (0, 1)) for g, days in games.items()}
            delta = {g: a - b for g, (a, b) in gaps.items()}
            row.update(match_gap=mean(a for a, _ in gaps.values()),
                       comparison_gap=mean(b for _, b in gaps.values()),
                       difference=mean(delta.values()))
            if previous:
                changes = {g: delta[g] - previous[g] for g in games}
                row["change"] = mean(changes.values())
                if len(groups) >= 10:
                    draws = [[float(changes[g]) for g in group] for group in groups]
                    row["lower"], row["upper"] = interval(draws)
            previous = delta
        yield {k: f"{float(v):.6f}" if k not in ("block", "games", "pairs", "dates", "groups")
               and v != "" else v for k, v in row.items()}


def profile(slots):
    """Plot each available half hour separately. The set of games can change."""
    for i, slot in enumerate(SLOTS):
        games = slots[slot]
        row = dict(phase=slot[0], bin=slot[1], start_min=(i - 6) * 30, games=len(games),
                   pairs=sum(map(len, games.values())), match_gap="", comparison_gap="")
        if len(games) >= MIN_GAMES:
            for j, side in enumerate(SIDES):
                rates = [mean(v[j] for v in values) for values in games.values()]
                row[side + "_gap"] = f"{float(mean(rates)):.6f}"
        yield row


POST = tuple(s for s in SLOTS if s[0] == "post")
ENDS = (POST[0], POST[-1])


def common_endpoints(dates, bins, required):
    """Within a date pair, hold the other cities fixed across the requested bins."""
    if any(s not in bins for s in required):
        return None
    others = sorted(set.intersection(*(set(bins[s]) for s in required)))
    if len(others) + 1 < MIN_CITIES_PER_FIXTURE:  # İstanbul is already required in bins.
        return None
    return tuple(100 * gap(night, s, others) for s in ENDS for night in dates)


def endpoint_summary(panels):
    """Compare two endpoints, or report coverage alone below the game minimum."""
    keys = [f"{when}_{side}_gap" for when in ("first", "last") for side in SIDES]
    for rule, games in panels.items():
        row = dict(held_bins=rule, games=len(games), pairs=sum(map(len, games.values())))
        for k, key in enumerate(keys):
            row[key] = ""
            if len(games) >= MIN_GAMES:
                rates = [mean(pair[k] for pair in dates) for dates in games.values()]
                row[key] = f"{float(mean(rates)):.6f}"
        yield row


def compare(pairs, rows):
    nights = defaultdict(dict)
    for r in rows:
        night = nights[r["fixture_id"], r["date"]]
        s = r["phase"], int(r["bin"])
        check(s not in night, "Repeated half hour")
        night[s] = unpack(r)
    expected = {(p["fixture_id"], p[side + "_date"]) for p in pairs for side in SIDES}
    check(nights.keys() == expected and all(set(n) == set(SLOTS) for n in nights.values()),
          "Unmatched evening or incomplete slot ledger")
    games = defaultdict(dict)
    slots = {s: defaultdict(list) for s in SLOTS}
    windows = {"post_1_and_6": ENDS, "post_all_six": POST}
    panels = {rule: defaultdict(list) for rule in windows}
    seen = set()
    for p in pairs:
        g, day = p["fixture_id"], p["comparison_date"]
        check((g, day) not in seen, "Repeated date pair")
        seen.add((g, day))
        dates = [nights[g, p[side + "_date"]] for side in SIDES]
        levels = block_levels(*dates)
        if levels is not None:
            games[g][day] = levels
            bins = match_bins(*dates)
            for rule, required in windows.items():
                ends = common_endpoints(dates, bins, required)
                if ends is not None:
                    panels[rule][g].append(ends)
            for s, cities in bins.items():
                slots[s][g].append(tuple(100 * gap(n, s, cities) for n in dates))
    return list(summarize(games)), list(profile(slots)), list(endpoint_summary(panels))


if __name__ == "__main__":
    pairs = [p for p in read_csv(OUT / "evening_pairs.csv") if p["status"] == "included"]
    check(len(pairs) == 32, "Unexpected date pairs")
    blocks_table, half_hours, endpoints = compare(pairs, read_csv(BIN_PATH))
    write_csv(OUT / "city_blocks.csv", blocks_table)
    write_csv(OUT / "city_half_hours.csv", half_hours)
    write_csv(OUT / "city_endpoints.csv", endpoints)

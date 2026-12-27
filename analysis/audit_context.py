"""Post hoc context for the top-ten result. Run after the city and source timing audits.

The headline pools pairs. The topic comparison instead weights the same 21
fixtures equally within each city and uses a fixed denominator of nine.
Only counts, never the names of the other trends, leave this script.
"""

from collections import Counter, defaultdict
from statistics import mean

from audit_calendar import calendar_audit, zero_hit_audit
from audit_neighbours import neighbour_audit
from audit_cities import valid_pairs
from audit_equal_depth import selected_names
from audit_primary import DATA, OUT, check, read_csv, within_roundoff
from run_analysis import (CITY_REGIONS, MAIN_MATCH_COUNT, MIN_VALID_BINS, PHASES,
                          classify_presence, load_label_map, normalize_label, write_csv)


def first_distinct(names, count, excluded=()):
    """Keep the original order, skip empty names and return the last position used."""
    seen = set()
    for pos, name in enumerate(names, 1):
        if name and name not in excluded:
            seen.add(name)
        if len(seen) == count:
            return seen, pos
    raise ValueError(f"Too few distinct names for a denominator of {count}")


def per_fixture(pairs):
    """Keep fixtures with zero qualifying mismatches in the ledger."""
    groups = defaultdict(list)
    for row in pairs:
        if row["phase"] == "post":
            groups[row["fixture_id"]].append(row)
    total = sum(r["mismatch"] for g in groups.values() for r in g)
    below = sum(r["mismatch"] and r["cell_full"] == "both" for g in groups.values() for r in g)
    result = []
    for fixture, items in sorted(groups.items(), key=lambda x: x[1][0]["date"]):
        mismatches = [r for r in items if r["mismatch"]]
        check(all(r["cell_10"] == "country_only" for r in mismatches),
              "City-only mismatch makes the national-only headline inapplicable")
        hits = sum(r["cell_full"] == "both" for r in mismatches)
        n = len(mismatches)
        result.append(dict(fixture_id=fixture, date=items[0]["date"], valid_post=len(items),
                           mismatches=n, national_snapshots=len({r["country_record_id"] for r in mismatches}),
                           city_below_10=hits, city_absent=n-hits,
                           below_share_pct=100*hits/n if n else "",
                           pooled_pct_without_fixture=100*(below-hits)/(total-n) if total>n else ""))
    return result


def conditional_cities(cells, fixtures, rule, spelling):
    """Count city misses among pairs where Türkiye listed the label in its top ten.

    Pool the other 11 cities' pairs before comparing with İstanbul inside each
    match. A one-sided match still contributes to the pooled counts, but cannot
    contribute to a comparison of the two rates. Shared snapshots can recur.
    """
    rows = []
    for phase in PHASES:
        totals = Counter()
        for f in fixtures:
            local = cells[f, phase, True]
            others = cells[f, phase, False]
            a, b = local["country_only"], others["country_only"]
            n, m = a + local["both"], b + others["both"]
            totals.update(istanbul_misses=a, istanbul_national_top10=n,
                          others_misses=b, others_national_top10=m)
            if n and m:
                difference = a*m - b*n
                totals["higher" if difference > 0 else "lower" if difference < 0 else "tied"] += 1

        row = dict(label_rule=rule, spelling=spelling, phase=phase)
        for group in ("istanbul", "others"):
            misses, eligible = totals[group+"_misses"], totals[group+"_national_top10"]
            row[group+"_misses"] = misses
            row[group+"_national_top10"] = eligible
            row[group+"_miss_pct"] = 100*misses/eligible if eligible else ""
        row.update(comparable_fixtures=totals["higher"]+totals["tied"]+totals["lower"],
                   istanbul_higher=totals["higher"], tied=totals["tied"], istanbul_lower=totals["lower"])
        rows.append(row)
    return rows


def headline_sensitivity(pairs, names, labels, alternative):
    """Re-select the national-only cases under each rule on the same paired records.

    Preserve city and fixture weights for the main change. The headline itself
    pools post-kickoff pairs, so membership and its denominator can both move.
    """
    post = {i for i, r in enumerate(pairs) if r["phase"] == "post"}
    original = {i for i in post if pairs[i]["cell_10"] == "country_only"}

    def fold(values):
        return [s.replace("ı", "i") for s in values]

    folded = {k: fold(v) for k, v in names.items()}
    output, conditional = [], []
    for rule, dictionary in (("original", labels), ("pre_match", alternative)):
        for merge in (False, True):
            source = folded if merge else names
            chosen = {f: set(fold(tags)) for f, tags in dictionary.items()} if merge else dictionary
            groups = defaultdict(list)
            cells = defaultdict(Counter)
            hits, below, reverse = set(), 0, 0
            resolved, added = Counter(), Counter()
            added_snapshots = set()
            for i, r in enumerate(pairs):
                f = r["fixture_id"]
                national, city = (source[r[side + "_record_id"]] for side in ("country", "city"))
                cell = classify_presence(national, city, chosen[f])
                cells[f, r["phase"], r["city"] == "Istanbul"][cell] += 1
                groups[f, r["city"], r["phase"]].append(cell.endswith("_only"))
                if i in post:
                    # Membership can change when reading ten more ranks. Count both
                    # directions on the entire post-kickoff sample for each rule.
                    deeper = classify_presence(national, city, chosen[f], 20)
                    if cell.endswith("_only") and deeper == "both":
                        resolved[r["city"]] += 1
                    if cell == "neither" and deeper.endswith("_only"):
                        added[r["city"]] += 1
                        added_snapshots.add(r["country_record_id"])
                    reverse += cell == "city_only"
                    if cell == "country_only":
                        hits.add(i)
                        below += bool(chosen[f].intersection(city[10:]))
            def change(f):
                return mean(mean(groups[f, c, "post"]) - mean(groups[f, c, "pre"]) for c in CITY_REGIONS)

            spelling = "fold_i" if merge else "original"
            conditional.extend(conditional_cities(cells, labels, rule, spelling))
            output.append(dict(label_rule=rule, spelling=spelling,
                               valid_post=len(post), national_only=len(hits), city_only=reverse,
                               retained=len(hits & original), lost=len(original - hits), added=len(hits - original),
                               city_below_10=below, city_absent=len(hits)-below,
                               below_share_pct=100*below/len(hits) if hits else "",
                               weighted_change_pp=100*mean(change(f) for f in labels),
                               top20_resolved=resolved.total(), top20_resolved_istanbul=resolved["Istanbul"],
                               top20_added=added.total(), top20_added_istanbul=added["Istanbul"],
                               top20_added_national_snapshots=len(added_snapshots)))
    return output, conditional


def city_context(pairs, names, labels):
    groups = defaultdict(list)
    extra = set()
    repeated = set()
    for row in pairs:
        f = row["fixture_id"]
        aliases = labels[f]
        keys = (row["country_record_id"], row["city_record_id"])
        check(classify_presence(names[keys[0]], names[keys[1]], aliases) == row["cell_10"],
              "Original ranking changed")
        other, distinct = [], []
        for key in keys:
            distinct.append(first_distinct(names[key], 10)[0])
            if len(set(names[key][:10])) < 10:
                repeated.add(key)
            topics, last = first_distinct(names[key], 9, aliases)
            if last > 10:
                extra.add(key)
            other.append(topics)
        unique_cell = classify_presence(*distinct, aliases, depth=None)
        groups[row["city"], row["phase"], f].append((
            len(other[0] & other[1]), row["mismatch"], unique_cell.endswith("_only"),
            unique_cell != row["cell_10"]))
    fixtures = sorted({r["fixture_id"] for r in pairs})
    cities = []
    for city in sorted({r["city"] for r in pairs}):
        for phase in PHASES:
            games = [groups[city, phase, f] for f in fixtures]
            check(all(len(g) >= MIN_VALID_BINS for g in games), "Incomplete panel")
            def avg(index):
                return mean(mean(item[index] for item in g) for g in games)
            cities.append(dict(city=city, phase=phase, fixtures=len(games),
                               pairs=sum(map(len, games)), shared_out_of_9=avg(0),
                               original_mismatch_pct=100*avg(1), distinct_mismatch_pct=100*avg(2),
                               changed_cells=sum(item[3] for g in games for item in g)))
    return cities, len(extra), len(repeated)


def main():
    pairs = valid_pairs(read_csv(OUT / "paired_windows.csv"),
                        read_csv(OUT / "visibility_by_city_fixture_phase.csv"))
    games = per_fixture(pairs)
    check(len(games) == MAIN_MATCH_COUNT and len(pairs) == 2903, "Unexpected match sample")
    check(tuple(sum(r[k] for r in games) for k in
                ("valid_post", "mismatches", "national_snapshots", "city_below_10", "city_absent"))
          == (1456, 100, 54, 56, 44), "Opening figure differs from paired observations")
    labels, _ = load_label_map(DATA / "match_labels.csv", {r["fixture_id"] for r in games})
    names = selected_names(pairs)
    alternative = {r["fixture_id"]: {normalize_label(r["strict_sensitivity_label"])}
                   for r in read_csv(OUT / "label_source_timing_audit.csv")}
    check(alternative.keys() == labels.keys() and
          {f for f in labels if alternative[f] != labels[f]} == {"247199", "234919"},
          "Unexpected source changes")
    sensitivity, conditional = headline_sensitivity(pairs, names, labels, alternative)
    check(sensitivity[0]["national_only"] == 100 and sensitivity[0]["city_below_10"] == 56,
          "Original headline changed")
    timing = {r["scenario"]: r for r in read_csv(OUT / "source_timing_sensitivity.csv")}
    for row, scenario in zip(sensitivity[::2], ("frozen_primary", "strict_pre_match_source_labels_for_two_affected_fixtures")):
        expected = timing[scenario]
        within_roundoff(row["weighted_change_pp"], 100*float(expected["post_minus_pre"]),
                        "Source check disagrees with the independent Node.js calculation")
    folded = next(r for r in read_csv(OUT / "equal_depth_audit.csv")
                  if r["normalization"] == "fold_i" and r["depth"] == "10")
    within_roundoff(sensitivity[1]["weighted_change_pp"], folded["change_pp"], "Spelling check changed")
    cities, extra, repeated = city_context(pairs, names, labels)
    check(set(CITY_REGIONS) == {r["city"] for r in cities}, "Unexpected city sample")
    reference = {r["city"]: r for r in read_csv(OUT / "city_influence.csv")}
    for r in cities:
        within_roundoff(r["original_mismatch_pct"], reference[r["city"]][r["phase"]+"_mean_pct"],
                        "City average changed")
    print(f"{extra} of {len(names)} lists needed entries beyond rank 10 for nine other names.")
    print(f"{repeated} distinct lists contain repeated normalized names in the first ten.")
    for phase in PHASES:
        rows = [r for r in cities if r["phase"] == phase]
        other = mean(r["shared_out_of_9"] for r in rows if r["city"] != "Istanbul")
        unique = mean(r["distinct_mismatch_pct"] for r in rows)
        print(phase, "Other 11 mean overlap", other, "Distinct top ten %", unique,
              "Changed cells", sum(r["changed_cells"] for r in rows))
    write_csv(OUT / "headline_by_fixture.csv", games)
    write_csv(OUT / "headline_sensitivity.csv", sensitivity)
    write_csv(OUT / "conditional_city_misses.csv", conditional)
    calendar = calendar_audit(pairs, names, labels)
    write_csv(OUT / "calendar_label_audit.csv", calendar)
    write_csv(OUT / "zero_hit_audit.csv", zero_hit_audit(pairs, names, calendar))
    ledger = []
    write_csv(OUT / "national_neighbours.csv", neighbour_audit(pairs, names, labels, CITY_REGIONS, ledger))
    write_csv(OUT / "neighbour_pairs.csv", ledger)
    write_csv(OUT / "list_context_by_city.csv", cities)


if __name__ == "__main__":
    main()

"""Explain the weighted primary change without dropping never-visible groups.

Let V be the weighted chance of either top ten showing the label, D the chance
of a mismatch and Q = D/V. The two paths between V0*Q0 and V1*Q1 change one
factor at a time. Average them so the order of the changes has no priority.
"""

from collections import defaultdict
from fractions import Fraction
from random import Random
from statistics import mean, quantiles

from audit_primary import OUT, check, read_csv, within_roundoff
from run_analysis import (BOOTSTRAP_REPLICATES, BOOTSTRAP_SEED, CITY_REGIONS,
                          MAIN_MATCH_COUNT, MIN_VALID_BINS, PHASES, write_csv)


def by_match(rows):
    cells = defaultdict(dict)
    for r in rows:
        if (r["depth"], r["minimum_list_length"]) != ("10", "10"):
            continue
        game = cells[r["fixture_id"]]
        key = r["phase"], r["city"]
        n, visible, misses = (int(r[k]) for k in ("valid_bins", "either_visible_bins", "mismatch_bins"))
        check(MIN_VALID_BINS <= n <= 6 and 0 <= misses <= visible <= n, "Invalid counts")
        check(key not in game, "Repeated city in phase")
        game[key] = Fraction(visible, n), Fraction(misses, n)
    check(len(cells) == MAIN_MATCH_COUNT, "Game count changed")
    expected = {(p, c) for p in PHASES for c in CITY_REGIONS}
    for _, game in sorted(cells.items()):
        check(game.keys() == expected, "Incomplete city panel")
        yield tuple(mean(game[p, c][j] for c in CITY_REGIONS) for p in PHASES for j in (0, 1))


def split(v0, d0, v1, d1):
    check(v0 > 0 and v1 > 0, "Undefined visible share")
    q0, q1 = d0 / v0, d1 / v1
    more_visible = (v1 - v0) * (q0 + q1) / 2
    among_visible = (q1 - q0) * (v0 + v1) / 2
    return more_visible, among_visible, d1 - d0


def report(matches):
    v0, d0, v1, d1 = map(mean, zip(*matches))
    values = split(v0, d0, v1, d1)
    check(values[0] + values[1] == values[2], "Identity failed")

    # Repeat the original paired fixture draws. Recompute Q from the weighted
    # totals on each draw. Per-city conditional fractions can be undefined.
    rng = Random(BOOTSTRAP_SEED)
    sample = [tuple(map(float, row)) for row in matches]
    n = len(matches)
    samples = []
    for _ in range(BOOTSTRAP_REPLICATES):
        draw = [rng.choice(sample) for _ in range(n)]
        samples.append(split(*(sum(x) / n for x in zip(*draw))))
    rows = []
    for i, (term, pre, post) in enumerate((
            ("in_either_top_ten", v0, v1), ("mismatch_given_visible", d0 / v0, d1 / v1),
            ("mismatch_overall", d0, d1))):
        q = quantiles([v[i] for v in samples], n=40, method="inclusive")
        rows.append(dict(term=term, pre_pct=100 * float(pre), post_pct=100 * float(post),
                         contribution_pp=100 * float(values[i]), lower_pp=100 * q[0], upper_pp=100 * q[-1]))
    return rows


if __name__ == "__main__":
    results = report(list(by_match(read_csv(OUT / "visibility_by_city_fixture_phase.csv"))))
    reference = read_csv(OUT / "overall_summary.csv")[0]
    for key, original in (("pre_pct", "pre_mean_mismatch_rate"), ("post_pct", "post_mean_mismatch_rate"),
                          ("contribution_pp", "mean_difference"), ("lower_pp", "bootstrap_95_low"),
                          ("upper_pp", "bootstrap_95_high")):
        within_roundoff(results[-1][key] / 100, reference[original], key)
    write_csv(OUT / "visibility_parts.csv", results)

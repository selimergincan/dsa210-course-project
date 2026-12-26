"""Post hoc paired depth comparisons. Run after build_explorer_data.py.

In depth_by_fixture.csv, pre_pp and post_pp give mismatch rates on the 0–100
scale for individual depths, or differences between those rates for contrasts.
change_pp is post minus pre. A contrast A_minus_B subtracts B's change from
A's change within each fixture before bootstrapping. All intervals are
pointwise percentile intervals over matches, without multiplicity adjustment.
"""

import json
from statistics import mean, median

from audit_primary import OUT, check, read_csv, within_roundoff
from build_explorer_data import OUTPUT, outcome, validate
from run_analysis import CITY_REGIONS, MIN_VALID_BINS, bootstrap_mean_ci, write_csv

DEPTHS = (10, 20, 33, "full", "pair_min")
CONTRASTS = (("10", "full"), ("full", "pair_min"), ("10", "pair_min"))


def phase_values(series, start):
    """Keep the same eligible city slots across depths, weighting cities equally."""
    groups = [[s for s in slots[start:start + 6] if isinstance(s, list)]
              for slots in series.values()]
    check(all(len(g) >= MIN_VALID_BINS for g in groups), "Insufficient paired coverage")
    check(all(min(s[2:4]) >= 33 for g in groups for s in g), "Unsupported fixed depth")
    rates = {}
    for depth in DEPTHS:
        rates[str(depth)] = 100 * mean(
            mean(outcome(s, depth).endswith("_only") for s in group) for group in groups
        )
    for left, right in CONTRASTS:
        rates[f"{left}_minus_{right}"] = rates[left] - rates[right]
    return rates


def fixture_rows(fixtures):
    rows = []
    for fixture in sorted(fixtures, key=lambda f: f["id"]):
        pre, post = (phase_values(fixture["series"], start) for start in (0, 6))
        for key in pre:
            rows.append(dict(fixture_id=fixture["id"], home=fixture["home"], away=fixture["away"],
                             measure=key, pre_pp=pre[key], post_pp=post[key],
                             change_pp=post[key] - pre[key]))
    return rows


def summarize(rows):
    """Use the primary analysis's seed and ordering for each matched vector."""
    summaries = []
    for measure in dict.fromkeys(r["measure"] for r in rows):
        changes = [r["change_pp"] for r in rows if r["measure"] == measure]
        low, high = bootstrap_mean_ci(changes)
        omitted = [mean(changes[:i] + changes[i + 1:]) for i in range(len(changes))]
        summaries.append(dict(measure=measure, n_fixtures=len(changes), mean_change_pp=mean(changes),
                              median_change_pp=median(changes),
                              ci95_low_pp=low, ci95_high_pp=high,
                              loo_min_pp=min(omitted), loo_max_pp=max(omitted)))
    return summaries


def cutoff_profile(fixtures):
    """Hold rows fixed at every shared cutoff. Rates are in percentage points."""
    cities = sorted(fixtures[0]["series"])
    maximum = min(min(s[2:4]) for f in fixtures for seq in f["series"].values()
                  for s in seq if isinstance(s, list))
    rows = []
    for k in range(1, maximum + 1):
        phases = []
        for start in (0, 6):
            phases.append({city: 100 * mean(
                mean(outcome(s, k).endswith("_only") for s in f["series"][city][start:start + 6]
                     if isinstance(s, list)) for f in fixtures) for city in cities})
        pre, post = phases
        changes = {c: post[c] - pre[c] for c in cities}
        rows.append(dict(cutoff=k, pre_pct=mean(pre.values()), post_pct=mean(post.values()),
                         change_pp=mean(changes.values()), **{
                             "without_" + c: mean(changes[j] for j in cities if j != c)
                             for c in cities}))
    return rows


def main():
    source = OUTPUT.read_text(encoding="utf-8").strip()
    check(source.startswith("window.MATCH_DATA = ") and source.endswith(";"), "Unexpected export")
    fixtures = json.loads(source.removeprefix("window.MATCH_DATA = ")[:-1])["fixtures"]
    baseline = {row["fixture_id"]: row for row in read_csv(OUT / "fixture_phase_summary.csv")}
    check(len(fixtures) == len(baseline) and {f["id"] for f in fixtures} == baseline.keys(),
          "Different fixture sample")
    for f in fixtures:
        check(set(f["series"]) == set(CITY_REGIONS) and all(len(v) == 12 for v in f["series"].values()),
              f"Unexpected cities or time slots for {f['id']}")
    validate(fixtures)
    rows = fixture_rows(fixtures)
    for row in rows:
        if row["measure"] in ("10", "full"):
            depth = "top10" if row["measure"] == "10" else "full_list"
            expected = baseline[row["fixture_id"]]
            for phase in ("pre", "post"):
                within_roundoff(row[f"{phase}_pp"] / 100, expected[f"{phase}_{depth}_mismatch_rate"],
                                f"Phase mismatch in {row['fixture_id']}, {phase}, {depth}")
    summaries = summarize(rows)
    primary = read_csv(OUT / "overall_summary.csv")[0]
    top = next(s for s in summaries if s["measure"] == "10")
    for field, ref in (("mean_change_pp", "mean_difference"), ("ci95_low_pp", "bootstrap_95_low"),
                       ("ci95_high_pp", "bootstrap_95_high")):
        within_roundoff(top[field] / 100, primary[ref], f"Primary result changed for {ref}")
    profile = cutoff_profile(fixtures)
    check(len(profile) == 33, "Shared depth changed")
    for row in summaries:
        if row["measure"].isdigit():
            within_roundoff(profile[int(row["measure"])-1]["change_pp"], row["mean_change_pp"],
                            "Cutoff profile disagrees with paired estimate")
    write_csv(OUT / "cutoff_profile.csv", profile)
    write_csv(OUT / "depth_by_fixture.csv", rows)
    write_csv(OUT / "depth_contrasts.csv", summaries)
    # A small separate file lets the offline explorer display uncertainty without
    # creating a circular dependency between the rank export and this audit.
    chart = {r["measure"]: [r["mean_change_pp"], r["ci95_low_pp"], r["ci95_high_pp"]]
             for r in summaries if r["measure"] in (
                 "10", "full", "pair_min", "10_minus_full", "10_minus_pair_min")}
    OUTPUT.with_name("intervals.js").write_text(
        f"window.MATCH_INTERVALS = {json.dumps(chart)};\n", encoding="utf-8", newline="\n"
    )
    print(f"Verified {len(fixtures)} fixtures, {len(DEPTHS)} depths and {len(CONTRASTS)} paired contrasts.")


if __name__ == "__main__":
    main()

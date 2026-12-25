"""Follow the same post-kickoff pairs from ten to twenty entries per list.

These are pooled counts. Timing brackets concern national top-ten status only.
Run after audit_headline.py and audit_timing.py, or use the committed tables.
"""

from collections import Counter

from audit_cities import valid_pairs
from audit_primary import OUT, check, read_csv
from run_analysis import write_csv


def post_index(rows):
    index = {}
    for row in rows:
        if row.get("phase", "post") != "post":
            continue
        key = row["fixture_id"], row["city"], row["bin"]
        check(key not in index, f"Duplicate post-kickoff pair {key}")
        index[key] = row
    return index


def transitions(pairs, timing, ledger):
    slots, brackets, ranks = map(post_index, (pairs, timing, ledger))
    check(slots.keys() == brackets.keys(), "Timing coverage differs from the valid pairs")
    check(ranks.keys() == {k for k, p in slots.items() if p["cell_10"] == "country_only"},
          "Rank ledger differs from the top-ten mismatches")
    # This sample has no city-only cases at either cutoff. With fixed pairs,
    # moving deeper cannot remove a label that already appeared on a list.
    for key, p in slots.items():
        a, b = p["cell_10"], p["cell_20"]
        check(int(p["minimum_list_length"]) >= 20, f"Insufficient depth {key}")
        check(a in ("neither", "country_only", "both") and b in ("neither", "country_only", "both")
              and (a == "neither" or b in (a, "both")), f"Unexpected transition {key}")
        t = brackets[key]
        check(t["cell_10"] == a and t["national_check"] in ("confirmed", "different", "unavailable"),
              f"Inconsistent bracket {key}")
        if key in ranks:
            rank = int(ranks[key]["city_rank"] or 0)
            check(1 <= int(ranks[key]["national_rank"]) <= 10 and (rank == 0 or rank > 10)
                  and (b == "both") == (11 <= rank <= 20), f"Rank contradicts transition {key}")

    def summary(group, keys):
        counts = Counter((slots[k]["cell_10"], slots[k]["cell_20"]) for k in keys)
        recovered = [k for k in keys if slots[k]["cell_10"] == "country_only" and slots[k]["cell_20"] == "both"]
        retained = counts["country_only", "country_only"]
        added = [k for k in keys if slots[k]["cell_10"] == "neither" and slots[k]["cell_20"] == "country_only"]
        checks = Counter(brackets[k]["national_check"] for k in recovered)
        return dict(group=group, valid=len(keys), top10=retained+len(recovered),
                    resolved=len(recovered), added=len(added), top20=retained+len(added), retained=retained,
                    resolved_fixtures=len({k[0] for k in recovered}),
                    resolved_national_snapshots=len({slots[k]["country_record_id"] for k in recovered}),
                    resolved_bracket_confirmed=checks["confirmed"], resolved_bracket_different=checks["different"],
                    resolved_bracket_unavailable=checks["unavailable"],
                    added_fixtures=len({k[0] for k in added}),
                    added_national_snapshots=len({slots[k]["country_record_id"] for k in added}))

    return [summary("all", slots.keys()),
            summary("Istanbul", [k for k in slots if k[1] == "Istanbul"]),
            summary("other_cities", [k for k in slots if k[1] != "Istanbul"])]


def main():
    pairs = valid_pairs(read_csv(OUT / "paired_windows.csv"),
                        read_csv(OUT / "visibility_by_city_fixture_phase.csv"))
    rows = transitions(pairs, read_csv(OUT / "timing_brackets.csv"), read_csv(OUT / "headline_pairs.csv"))
    check((rows[0]["valid"], rows[0]["top10"], rows[0]["top20"]) == (1456, 100, 91),
          "Unexpected post-kickoff sample or counts")
    write_csv(OUT / "top20_transitions.csv", rows)


if __name__ == "__main__":
    main()

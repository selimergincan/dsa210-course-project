"""Look for each May pilot hashtag in every non-May study window.

Pilot hashtags are dictionary entries, not necessarily observed trends in May.
This exploratory audit reads only the main study's selected lists. It neither
adds pilot observations nor substitutes labels in the original analysis.
"""

import json
from collections import defaultdict

from audit_cities import valid_pairs
from audit_equal_depth import selected_names
from audit_primary import DATA, OUT, ROOT, check, read_csv
from run_analysis import (DEVELOPMENT_MATCH_COUNT, MAIN_MATCH_COUNT,
                          normalize_label, write_csv)


def pilot_overlap(pairs, names, primary, pilot):
    """One row per main fixture and pilot hashtag, including zero counts."""
    snapshots = defaultdict(dict)
    dates = {}
    for row in pairs:
        fixture = row["fixture_id"]
        dates[fixture] = row["date"]
        for side in ("country", "city"):
            key = row[side + "_record_id"]
            slot = row["phase"], row["bin"]
            check(snapshots[fixture].setdefault(key, slot) == slot,
                  "Same observation in multiple half hours")
    check(snapshots.keys() == primary.keys(), "Incomplete set of main fixtures")

    result = []
    for fixture in sorted(dates, key=dates.get):
        own = normalize_label(primary[fixture])
        records = snapshots[fixture]
        for kickoff, tag, _ in pilot:
            target = normalize_label(tag)
            hits = []
            for key in records:
                ordered = names[key]
                if target in ordered:
                    own_rank = ordered.index(own) + 1 if own in ordered else ""
                    hits.append((key, ordered.index(target) + 1, own_rank))
            # Prefer a national example that readers can trace across city rows.
            example = min(hits, key=lambda h: (not h[0].startswith("Turkey_"), h[0]),
                          default=("", "", ""))
            ranks = [rank for _, rank, _ in hits]
            result.append(dict(
                fixture_id=fixture, date=dates[fixture], primary_label=primary[fixture],
                pilot_date=kickoff[:10], pilot_tag=tag, same_as_primary=target == own,
                snapshots=len(records), pilot_tag_top10=sum(r <= 10 for r in ranks),
                pilot_tag_full=len(hits), half_hours=len({records[k] for k, _, _ in hits}),
                best_rank=min(ranks, default=""), worst_rank=max(ranks, default=""),
                also_contain_primary=sum(rank != "" for _, _, rank in hits),
                example_record_id=example[0], example_pilot_rank=example[1],
                example_primary_rank=example[2]))
    return result


def main():
    pilot = json.loads((ROOT / "pilot/fixtures.json").read_text(encoding="utf8"))
    fixtures = read_csv(DATA / "fixtures_2023_h1.csv")
    may = {(r["kickoff_tsi"], r["home"] + " - " + r["away"]) for r in fixtures
           if r["status"] == "played" and r["kickoff_tsi"].startswith("2023-05-")}
    check(len(pilot) == len(may) == DEVELOPMENT_MATCH_COUNT and
          {(time, pair) for time, _, pair in pilot} == may, "Pilot fixture mismatch")
    primary = {r["fixture_id"]: r["label"] for r in read_csv(DATA / "match_labels.csv")
               if r["tier"] == "primary" and r["status"] == "verified"}
    check(len(primary) == MAIN_MATCH_COUNT, "Missing primary label")
    pairs = valid_pairs(read_csv(OUT / "paired_windows.csv"),
                        read_csv(OUT / "visibility_by_city_fixture_phase.csv"))
    result = pilot_overlap(pairs, selected_names(pairs), primary, pilot)
    write_csv(OUT / "pilot_label_overlap.csv", result)


if __name__ == "__main__":
    main()

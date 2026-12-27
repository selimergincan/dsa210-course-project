"""Check the expanded-label audit against the committed ranks, without the archives."""

from collections import Counter, defaultdict
from fractions import Fraction
from statistics import mean
import unittest

from audit_fixture_names import rank_ledger, ranks
from audit_primary import OUT, read_csv


class FixtureNameTests(unittest.TestCase):
    def test_first_exact_ordered_name_and_duplicate_target(self):
        fixtures = {"A": {"home": "İzmir", "away": "Fenerbahçe"}}
        labels = {"A": {"izmir fenerbahçe"}}
        names = {"national": ["fenerbahçe izmir", "izmir fenerbahçe", "izmir fenerbahçe"],
                 "city": ["izmir", "izmir fenerbahçe bugün"]}
        pair = dict(fixture_id="A", country_record_id="national", city_record_id="city",
                    country_list_length=3, city_list_length=2)
        ledger = rank_ledger([pair], fixtures, labels, names)
        self.assertEqual({r["record_id"]: ranks(r, 3) for r in ledger},
                         {"national": (2, 2), "city": (0, 0)})

    def test_keep_earlier_rank_or_use_alternative(self):
        for primary, name, expected in ((11, 10, 10), (3, 25, 3), ("", 50, 50), (11, "", 11)):
            self.assertEqual(ranks(dict(primary_rank=primary, fixture_name_rank=name), 50),
                             (primary or 0, expected))
        with self.assertRaises(ValueError):
            ranks(dict(primary_rank="", fixture_name_rank=51), 50)

    def test_seven_names_in_original_absences(self):
        absent = [r for r in read_csv(OUT / "headline_pairs.csv") if not r["city_rank"]]
        self.assertEqual(len(absent), 44)
        key = lambda r: (r["fixture_id"], r["bin"], r["city"])
        cases = read_csv(OUT / "fixture_name_pairs.csv")
        expected = {("234938", "1", "Istanbul"): 19, ("234938", "3", "Istanbul"): 23,
                    ("247187", "4", "Adana"): 24, ("247187", "4", "Eskişehir"): 21,
                    ("247187", "4", "Istanbul"): 24, ("247187", "4", "Konya"): 20,
                    ("247187", "4", "Mersin"): 21}
        self.assertEqual(len(cases), 7)
        self.assertEqual({key(r): int(r["city_fixture_name_rank"]) for r in cases}, expected)
        self.assertEqual(len({(r["date"], r["national_time_trt"]) for r in cases}), 3)
        originals = {key(r): r for r in absent}
        for r in cases:
            original = originals[key(r)]
            for field in ("national_time_trt", "city_time_trt", "date"):
                self.assertEqual(r[field], original[field])
            self.assertEqual(r["national_primary_rank"], original["national_rank"])
            self.assertEqual(r["city_primary_rank"], "")

    def test_reconstruct_expanded_rates_from_snapshot_flags(self):
        # Use a side-by-side OR, independently of the production min-rank and outcome code.
        ledger = read_csv(OUT / "fixture_name_ranks.csv")
        index = {r["record_id"]: r for r in ledger}
        self.assertEqual(len(ledger), len(index))
        windows = [p for p in read_csv(OUT / "paired_windows.csv")
                   if p["selection_status"] == "selected" and float(p["time_gap_minutes"]) <= 10
                   and int(p["minimum_list_length"]) >= 10]
        self.assertEqual(set(index), {p[k] for p in windows for k in ("city_record_id", "country_record_id")})
        self.assertEqual((len(windows), len(index)), (2903, 3153))
        summary = {r["depth"]: r for r in read_csv(OUT / "fixture_names.csv")
                   if r["rule"] == "plus_fixture_name"}
        for depth in ("10", "full"):
            hits, newly_local, groups = set(), set(), defaultdict(list)
            counts = Counter()
            for p in windows:
                flags = []
                for side in ("country", "city"):
                    record = index[p[side + "_record_id"]]
                    limit = 10 if depth == "10" else int(p[side + "_list_length"])
                    flags.append(any(record[k] and int(record[k]) <= limit
                                     for k in ("primary_rank", "fixture_name_rank")))
                if any(flags):
                    hits.add(p["fixture_id"])
                phase = p["phase"]
                cell = ("neither", "city_only", "country_only", "both")[2 * flags[0] + flags[1]]
                counts[phase + "_" + cell] += 1
                groups[phase, p["fixture_id"], p["city"]].append(flags[0] != flags[1])
                if p["cell_" + depth] != cell:
                    counts[phase + "_changed_cells"] += 1
                if phase == "post" and p["cell_10"] == p["cell_full"] == "country_only" and flags[1]:
                    newly_local.add((p["fixture_id"], p["bin"], p["city"]))
            row = summary[depth]
            self.assertEqual(len(hits), int(row["fixtures_with_hit"]))
            self.assertEqual(len(groups), 2 * 21 * 12)
            for item, count in counts.items():
                self.assertEqual(count, int(row[item]))
            pre, post = [mean(Fraction(sum(v), len(v)) for (p, _, _), v in groups.items() if p == phase)
                         for phase in ("pre", "post")]
            self.assertAlmostEqual(float(100 * (post - pre)), float(row["change_pp"]))
            if depth == "10":
                self.assertEqual((counts["pre_changed_cells"], counts["post_changed_cells"]), (2, 0))
                self.assertEqual(newly_local, set())
            else:
                cases = read_csv(OUT / "fixture_name_pairs.csv")
                self.assertEqual(newly_local, {(r["fixture_id"], r["bin"], r["city"]) for r in cases})
                self.assertEqual(int(summary["10"]["post_country_only_with_city_below_10"]), 56 + len(cases))


if __name__ == "__main__":
    unittest.main()

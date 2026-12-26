import unittest
from collections import Counter, defaultdict

from audit_context import city_context, conditional_cities, first_distinct, headline_sensitivity, per_fixture
from run_analysis import CITY_REGIONS


class ListContextTests(unittest.TestCase):
    def test_city_rank_11_resolves_while_national_rank_11_creates_a_mismatch(self):
        names = {"high": ["tag"] + ["x"]*19, "low": ["x"]*10 + ["tag"] + ["x"]*9,
                 "absent": ["x"]*20}
        pairs = []
        for city in CITY_REGIONS:
            for phase, country, local in (("pre", "high", "low"),
                                          ("post", "high", "low" if city == "Istanbul" else "high"),
                                          ("post", "low", "absent")):
                pairs.append(dict(city=city, fixture_id="f", phase=phase, country_record_id=country,
                                  city_record_id=local, cell_10="country_only" if local=="low" else
                                  "both" if local=="high" else "neither"))
        (row, _, alternate, _), _ = headline_sensitivity(pairs, names, {"f": {"tag"}}, {"f": {"other"}})
        self.assertEqual((row["top20_resolved"], row["top20_resolved_istanbul"]), (1, 1))
        self.assertEqual((row["top20_added"], row["top20_added_istanbul"],
                          row["top20_added_national_snapshots"]), (12, 1, 1))
        self.assertEqual((alternate["top20_added"], alternate["top20_resolved"]), (0, 0))

    def test_new_labels_can_replace_pairs_even_if_totals_match(self):
        names = {"blank": ["n"]*11, "original": ["a"]+["n"]*10,
                 "new": ["b"]+["n"]*10, "deep": ["n"]*10+["a"]}
        pairs = [dict(fixture_id="f", city=c, phase=phase, country_record_id=n,
                      city_record_id=local, cell_10=cell)
                 for c in CITY_REGIONS for phase, n, local, cell in (
                     ("pre", "blank", "blank", "neither"),
                     ("post", "original", "deep", "country_only"),
                     ("post", "new", "blank", "neither"))]
        (old, _, new, _), _ = headline_sensitivity(pairs, names, {"f": {"a"}}, {"f": {"b"}})
        self.assertEqual(old["below_share_pct"], 100)
        self.assertEqual(new["below_share_pct"], 0)
        self.assertEqual((new["retained"], new["lost"], new["added"]), (0, 12, 12))
        self.assertEqual(new["weighted_change_pp"], 50)

    def test_empty_denominator_and_reverse_mismatch(self):
        names = {"n": ["ı"]*10, "c": ["x"]*10}
        pairs = [dict(fixture_id="f", city=c, phase=phase, country_record_id="n",
                      city_record_id="c", cell_10="neither")
                 for c in CITY_REGIONS for phase in ("pre", "post")]
        (old, folded, new, _), rows = headline_sensitivity(pairs, names, {"f": {"i"}}, {"f": {"x"}})
        self.assertEqual(old["below_share_pct"], "")
        self.assertEqual(folded["added"], 12)
        self.assertEqual(new["city_only"], 12)
        self.assertEqual(new["national_only"], 0)
        self.assertEqual(len(rows), 8)
        self.assertEqual([r["others_national_top10"] for r in rows], [0, 0, 11, 11, 0, 0, 0, 0])
        self.assertEqual(rows[4]["istanbul_miss_pct"], "")

    def test_condition_on_national_presence_and_compare_only_two_sided_matches(self):
        cells = defaultdict(Counter)
        # Miss counts are smaller in İstanbul for A but its proportion is larger.
        for game, a, n, b, m in (("A", 1, 2, 2, 5), ("B", 2, 3, 4, 6),
                                  ("C", 0, 1, 1, 3), ("D", 1, 1, 0, 0)):
            cells[game, "post", True].update(country_only=a, both=n-a, neither=2)
            cells[game, "post", False].update(country_only=b, both=m-b, city_only=1)
        pre, post = conditional_cities(cells, "ABCD", "original", "original")
        self.assertEqual((pre["comparable_fixtures"], pre["others_miss_pct"]), (0, ""))
        self.assertEqual((post["istanbul_misses"], post["istanbul_national_top10"]), (4, 7))
        self.assertEqual((post["others_misses"], post["others_national_top10"]), (7, 14))
        self.assertEqual((post["comparable_fixtures"], post["istanbul_higher"],
                          post["tied"], post["istanbul_lower"]), (3, 1, 1, 1))

    def test_exclusion_empty_names_and_repeats_preserve_order(self):
        names = ["", "x", "x", "target", "y", "z"]
        self.assertEqual(first_distinct(names, 2, {"target"}), ({"x", "y"}, 5))
        self.assertEqual(first_distinct(names, 2), ({"x", "target"}, 4))
        with self.assertRaises(ValueError):
            first_distinct(names, 4, {"target"})

    def test_do_not_reweight_by_available_half_hours(self):
        topics = [str(i) for i in range(10)]
        names = {"n": ["target", *topics], "same": topics,
                 "other": ["item" + str(i) for i in range(10)]}
        pairs = [dict(fixture_id=f, phase=phase, country_record_id="n",
                      city_record_id=f, city="A", cell_10="country_only", mismatch=True)
                 for phase in ("pre", "post") for f, n in (("same", 4), ("other", 6))
                 for _ in range(n)]
        rows, extra, repeated = city_context(pairs, names, {"same": {"target"}, "other": {"target"}})
        self.assertEqual((extra, repeated), (0, 0))
        self.assertEqual([r["shared_out_of_9"] for r in rows], [4.5, 4.5])

    def test_count_shared_national_records_once_and_keep_zero_fixtures(self):
        def record(fixture, cell, full):
            return dict(fixture_id=fixture, date=fixture, phase="post", country_record_id="n"+fixture,
                        cell_10=cell, cell_full=full, mismatch=cell.endswith("_only"))
        first, second = per_fixture([record("a", "country_only", "both"),
                                     record("a", "country_only", "country_only"),
                                     record("b", "neither", "neither")])
        self.assertEqual(first["mismatches"], 2)
        self.assertEqual(first["national_snapshots"], 1)
        self.assertEqual(first["below_share_pct"], 50)
        self.assertEqual(first["pooled_pct_without_fixture"], "")
        self.assertEqual(second["below_share_pct"], "")
        self.assertEqual(second["pooled_pct_without_fixture"], 50)

    def test_reject_reversing_the_headline_direction(self):
        with self.assertRaises(ValueError):
            per_fixture([dict(fixture_id="one", date="one", phase="post", cell_10="city_only",
                              cell_full="both", mismatch=True)])

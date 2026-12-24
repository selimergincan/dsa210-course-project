import unittest

from audit_context import city_context, first_distinct, per_fixture


class ListContextTests(unittest.TestCase):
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

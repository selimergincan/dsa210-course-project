import unittest

from audit_depth_contrasts import cutoff_profile, fixture_rows, phase_values, summarize


class DepthContrastTests(unittest.TestCase):
    def test_profile_holds_missing_slots_and_city_weights_fixed(self):
        absent = [0, 0, 4, 5]
        series = {"A": [absent]*6 + [[2, 4, 4, 5]]*4 + ["gap", "missing"],
                  "B": [absent]*12}
        rows = cutoff_profile([{"series": series}])
        self.assertEqual([r["change_pp"] for r in rows], [0, 50, 50, 0])
        self.assertEqual(rows[1]["without_A"], 0)
        self.assertEqual(rows[1]["without_B"], 100)

    def test_shared_pairs_equal_city_weights_and_contrast_signs(self):
        both = [4, 7, 50, 50]
        boundary = [4, 11, 50, 50]
        tail = [50, 0, 50, 49]
        # The two cities have four and six usable slots, respectively.
        a = [tail] * 4 + ["missing", "gap"] + [boundary] * 4 + ["gap", "missing"]
        f = dict(id="1", home="H", away="A", series={"A": a, "B": [both] * 12})
        rows = {r["measure"]: r for r in fixture_rows([f])}
        self.assertEqual(rows["10"]["change_pp"], 50)
        self.assertEqual(rows["full"]["change_pp"], -50)
        self.assertEqual(rows["pair_min"]["change_pp"], 0)
        self.assertEqual(rows["10_minus_full"]["change_pp"], 100)
        self.assertEqual(rows["full_minus_pair_min"]["change_pp"], -50)
        self.assertEqual(rows["10_minus_pair_min"]["change_pp"], 50)

    def test_top_ten_vs_equal_length_resamples_matches_not_interval_endpoints(self):
        # A national rank of 50 only counts in the full list when the city stops at 49.
        tail, boundary = [50, 0, 50, 49], [3, 12, 50, 50]
        fixtures = [dict(id=str(i), home="H", away="A", series={"A": series})
                    for i, series in enumerate(([tail]*6 + [boundary]*6, [boundary]*6 + [tail]*6))]
        rows = [r for r in fixture_rows(fixtures) if r["measure"] == "10_minus_pair_min"]
        self.assertEqual([r["change_pp"] for r in rows], [100, -100])
        estimate = summarize(rows)[0]
        self.assertEqual(estimate["mean_change_pp"], 0)
        self.assertEqual((estimate["ci95_low_pp"], estimate["ci95_high_pp"]), (-100, 100))

    def test_paired_uncertainty_uses_the_within_match_difference(self):
        # The underlying estimates vary together, but their paired difference is fixed.
        early = [2, 7, 50, 50]
        late = [2, 0, 50, 50]
        fixtures = [dict(id=str(k), home="H", away="A", series={"A": series})
                    for k, series in enumerate(([early] * 6 + [late] * 6, [late] * 6 + [early] * 6))]
        rows = [r for r in fixture_rows(fixtures) if r["measure"] == "10_minus_full"]
        result = summarize(rows)[0]
        for metric in ("mean_change_pp", "ci95_low_pp", "ci95_high_pp", "loo_min_pp", "loo_max_pp"):
            self.assertEqual(result[metric], 0)

    def test_insufficient_coverage_and_short_lists_are_rejected(self):
        for series in (["gap"] * 6, [[0, 0, 32, 50]] * 6):
            with self.assertRaises(ValueError):
                phase_values({"A": series}, 0)

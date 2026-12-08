import unittest

from summarize_visibility import missing_pair_bounds


class MissingPairBoundsTests(unittest.TestCase):
    def test_equal_fixture_weight_with_unequal_numbers_of_cities(self):
        rows = []
        for fixture, city, pre, post in (
            ("A", "city1", (0, 6), (6, 6)),
            ("B", "city1", (0, 6), (0, 6)),
            ("B", "city2", (2, 4), (0, 5)),
        ):
            for phase, (mismatch, valid) in (("pre", pre), ("post", post)):
                rows.append(dict(depth="10", fixture_id=fixture, city=city, phase=phase,
                                 mismatch_bins=mismatch, valid_bins=valid))
        result, = missing_pair_bounds(rows)
        self.assertEqual(result["planned_per_phase"], 18)
        self.assertEqual((result["missing_pre"], result["missing_post"]), (2, 1))
        self.assertAlmostEqual(result["lower_change_pp"], 100 * (1 - 2 / 6) / 2)
        self.assertAlmostEqual(result["upper_change_pp"], 100 * (1 - 1 / 12) / 2)

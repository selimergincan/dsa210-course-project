import unittest
from fractions import Fraction as F
from statistics import mean

from audit_primary import OUT, read_csv
from audit_visibility_parts import by_match, report, split


class VisibilityPartsTests(unittest.TestCase):
    def test_both_factor_orders_and_reverse_time(self):
        v0, v1, q0, q1 = F(1, 5), F(3, 4), F(2, 5), F(1, 10)
        parts = split(v0, v0 * q0, v1, v1 * q1)
        self.assertEqual(parts[0], mean([v1 * q0 - v0 * q0, v1 * q1 - v0 * q1]))
        self.assertEqual(parts[1], mean([v1 * q1 - v1 * q0, v0 * q1 - v0 * q0]))
        self.assertEqual(sum(parts[:2]), parts[2])
        self.assertEqual(split(v1, v1 * q1, v0, v0 * q0), tuple(-x for x in parts))
        with self.assertRaisesRegex(ValueError, "Undefined"):
            split(0, 0, v1, v1 * q1)

    def test_original_weights_and_fixture_resampling(self):
        rows = read_csv(OUT / "visibility_by_city_fixture_phase.csv")
        with self.assertRaisesRegex(ValueError, "Repeated"):
            list(by_match(rows + [rows[0]]))
        games = list(by_match(rows))
        self.assertEqual(tuple(map(mean, zip(*games))),
                         (F(311, 1680), F(17, 504), F(11659, 15120), F(341, 5040)))
        results = report(games)
        self.assertEqual([round(r["contribution_pp"], 2) for r in results], [7.91, -4.52, 3.39])
        self.assertAlmostEqual(results[0]["contribution_pp"] + results[1]["contribution_pp"],
                               results[2]["contribution_pp"])
        original = read_csv(OUT / "overall_summary.csv")[0]
        for k, name in [("lower_pp", "bootstrap_95_low"), ("upper_pp", "bootstrap_95_high")]:
            self.assertAlmostEqual(results[-1][k], 100 * float(original[name]))
        for row, stored in zip(results, read_csv(OUT / "visibility_parts.csv"), strict=True):
            self.assertEqual(row["term"], stored["term"])
            for key in row.keys() - {"term"}:
                self.assertAlmostEqual(row[key], float(stored[key]))

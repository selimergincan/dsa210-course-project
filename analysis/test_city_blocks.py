import unittest
from fractions import Fraction as F

from audit_city_blocks import BIN_PATH, PERIODS, block_levels, compare, summarize
from audit_city_evenings import CITY, SLOTS
from audit_primary import OUT, read_csv
from run_analysis import CITY_REGIONS


class EveningTimeTests(unittest.TestCase):
    def test_same_city_within_each_half_hour(self):
        a, b = ({s: dict.fromkeys(CITY_REGIONS, (F(0),)) for s in SLOTS} for _ in range(2))
        a["pre", 1][CITY] = (F(3, 5),)
        b["post", 6][CITY] = (F(9, 10),)
        a["post", 6]["Ankara"] = (F(1),)
        del b["post", 6]["Ankara"]
        self.assertEqual(block_levels(a, b), [(20, 0), (0, 0), (0, 0), (0, 30)])
        del a["pre", 3][CITY]
        self.assertEqual(block_levels(a, b)[0], (30, 0))
        del b["pre", 2][CITY]
        self.assertIsNone(block_levels(a, b))

    def test_dates_are_averaged_within_game_and_floor_is_respected(self):
        games = {str(g): {"day": [(0, 0)] * 4} for g in range(14)}
        self.assertTrue(all(row["match_gap"] == "" for row in summarize(games)))
        games["14"] = {"day": [(0, 0), (15, 0), (15, 0), (0, 0)],
                       "next": [(0, 0), (45, 0), (45, 0), (0, 0)]}
        rows = list(summarize(games))
        self.assertEqual([r["change"] for r in rows], ["", "2.000000", "0.000000", "-2.000000"])
        self.assertTrue(all(r["groups"] == 1 and r["lower"] == "" for r in rows))

    def test_published_levels_and_counts(self):
        pairs = [p for p in read_csv(OUT / "evening_pairs.csv") if p["status"] == "included"]
        rows = read_csv(BIN_PATH)
        with self.assertRaisesRegex(ValueError, "Repeated"):
            compare(pairs, rows + rows[:1])
        with self.assertRaisesRegex(ValueError, "incomplete"):
            compare(pairs, rows[1:])
        blocks, halves = compare(pairs, rows)
        self.assertEqual(tuple(r["block"] for r in blocks), PERIODS)
        for r in blocks:
            self.assertEqual((r["games"], r["pairs"], r["groups"]), (20, 32, 15))
        self.assertEqual([r["change"] for r in blocks], ["", "-3.647694", "16.155411", "25.906242"])
        self.assertLess(float(blocks[1]["lower"]), 0)
        self.assertGreater(float(blocks[1]["upper"]), 0)
        self.assertEqual(sum(r["pairs"] for r in halves), 367)
        self.assertEqual([r["games"] for r in halves], [20, 20, 19, 20, 19, 18, 19, 20, 19, 18, 20, 20])
        self.assertEqual([r["start_min"] for r in halves], list(range(-180, 180, 30)))
        for table, name in [(blocks, "city_blocks"), (halves, "city_half_hours")]:
            self.assertEqual([{k: str(v) for k, v in row.items()} for row in table],
                             read_csv(OUT / (name + ".csv")))

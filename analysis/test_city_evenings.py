import unittest
from fractions import Fraction

from audit_city_evenings import (CITY, SLOTS, blocks, interval, levels, match_bins,
                                 summary, top_ten, unpack)
from audit_evenings import METRICS
from run_analysis import CITY_REGIONS


class CityEveningTests(unittest.TestCase):
    def test_top_ten_skips_duplicates_and_empty_names_without_promoting_rank_eleven(self):
        record = {"names": ["a", "a", "", *"bcdefgh", "extra"]}
        self.assertEqual(top_ten(record), set("abcdefgh"))
        self.assertEqual(top_ten(None), set())

    def test_remove_label_from_both_counts(self):
        row = {field: "" for city in CITY_REGIONS for field in (city, city + "_label")}
        row.update(topics=3, has_label=1, Istanbul=2, Istanbul_label=1, Ankara=2, Ankara_label=0)
        scores = unpack(row)
        self.assertEqual(scores[CITY], (Fraction(2, 3), Fraction(1, 2)))
        self.assertEqual(scores["Ankara"], (Fraction(2, 3), 1))
        row["Ankara"] = 3
        with self.assertRaises(ValueError):
            unpack(row)

    def test_no_other_topics_drops_both_versions(self):
        row = {field: "" for city in CITY_REGIONS for field in (city, city + "_label")}
        row.update(topics=1, has_label=1, Istanbul=1, Istanbul_label=1)
        self.assertEqual(unpack(row), {})

    def test_same_cities_and_phase_floor_across_dates(self):
        cities = [CITY] + [c for c in CITY_REGIONS if c != CITY][:7]
        a, b = ({s: dict.fromkeys(cities) for s in SLOTS} for _ in range(2))
        del a["pre", 1]["Ankara"]
        del b["pre", 2]["Ankara"]
        self.assertEqual(len(match_bins(a, b)), 10)
        # Three common pre bins disqualify Ankara even after kickoff.
        del b["pre", 3]["Ankara"]
        self.assertEqual(match_bins(a, b), {})

    def test_subtract_changes_and_weight_bins_equally(self):
        a, b = ({s: {CITY: (0,), "A": (0,), "B": (0,)} for s in SLOTS} for _ in range(2))
        bins = {s: ["A", "B"] for s in SLOTS}
        bins["post", 1] = ["A"]
        a["post", 1][CITY] = (1,)
        b["pre", 2]["A"] = (1,)
        scores = levels(bins, [a, b], 0)
        self.assertAlmostEqual(scores["contrast"], 100 / 12)

    def test_reuse_is_transitive(self):
        self.assertEqual(blocks({"1": ["a"], "2": ["b"], "3": ["b", "a"], "4": ["c"]}),
                         [["1", "2", "3"], ["4"]])
        self.assertEqual(blocks({"11": ["a"], "2": ["b"]}), [["2"], ["11"]])

    def test_game_weights_and_coverage(self):
        scores = {str(i): {"day": dict.fromkeys(METRICS, 0)} for i in range(14)}
        self.assertEqual(summary("all", scores)["contrast"], "")
        scores["14"] = {"day": dict.fromkeys(METRICS, 10), "extra": dict.fromkeys(METRICS, 20)}
        result = summary("all", scores)
        self.assertEqual(result["contrast"], "1.000000")
        self.assertEqual(result["groups"], 1)
        self.assertEqual(result["lower"], "")

    def test_resample_whole_groups_retaining_game_weights(self):
        self.assertEqual(interval([[0, 3], [1]]), (1, 1.5))

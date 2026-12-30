"""Small, offline tests for the two additional context checks."""
from datetime import datetime, timedelta, timezone
from unittest import TestCase
from unittest.mock import patch

from benchmarks import compare_context, ordered_rates, summarize, topic_scores
from reference import CITY


class Benchmarks(TestCase):
    def test_nearest_uses_only_first_distinct_positions_and_averages_ties(self):
        row = {f"miss_{i}": "" for i in range(1, 11)}
        row.update(miss_1="1", miss_3="0", miss_4="1", miss_5="1")
        self.assertEqual(topic_scores(row, 4, 1), (.5, 2/3))
        self.assertEqual(topic_scores(row, 3, 0), (1, 1))
        self.assertEqual(topic_scores(row, 1, 1), (0, 2/3))
        self.assertRaises(ValueError, topic_scores, row, 4, 0)

    def test_omits_repeats_and_never_treats_blank_as_a_hit(self):
        row = {f"miss_{i}": "" for i in range(1, 11)}
        row.update(miss_1="0", miss_3="1", miss_4="0", miss_10="1")
        self.assertEqual(topic_scores(row, 1, 0), (1, 2/3))
        for bad in (dict(row, miss_3="-1"), dict(row, miss_1=""),
                    dict(row, miss_3="", miss_4="", miss_10="")):
            self.assertRaises(ValueError, topic_scores, bad, 1, 0)

    def test_common_support_and_no_ties_in_the_order_comparison(self):
        misses = {CITY: 1, "A": 0, "B": 1, "C": 1, "D": 0}
        times = {CITY: 8, "A": 6, "B": 7, "C": 9, "D": 8}
        self.assertEqual(ordered_rates(misses, times), (.5, 1))
        times["C"] = 8
        self.assertIsNone(ordered_rates(misses, times))

    def test_weight_games_equally_even_when_two_games_share_one_time(self):
        games = {"a": {"group": 1}, "b": {"group": 1}, "c": {"group": 2}}
        obs = {("a", 1, "t"): (1, .5), ("a", 2, "u"): (0, .5),
               ("b", 1, "t"): (1, 0), ("c", 4, "v"): (0, .25)}
        with patch("benchmarks.uncertainty", return_value={}) as bootstrap:
            row = summarize("check", obs, games)
        self.assertEqual(row["starts"], 4)
        self.assertEqual(row["games"], 3)
        self.assertEqual(float(row["gap_pp"]), 25)
        bootstrap.assert_called_once_with({1: [0, 100], 2: [-25]})

    def test_neighbour_difference_paired_before_resampling(self):
        base = datetime(2023, 3, 1, 18, tzinfo=timezone.utc)
        games = {"g": {"group": 1}}
        starts = {("g", 2, base.isoformat()): {CITY: 1, "A": 0, "B": 0}}
        national = {("g", 2): (base, 50, 1)}
        cities, rows = {}, []
        for c, delta, label, near in [(CITY, 0, 1, 1), ("A", -1, 0, 1), ("B", 1, 0, 0)]:
            cities["g", 2, c] = (base + timedelta(minutes=delta), 50, 13 if label else 1)
            flags = {f"miss_{i}": "" for i in range(3, 11)}
            rows.append(dict(match_id="g", bin=2, city=c, label_rank=1,
                             miss_1=label, miss_2=near, **flags))
        with patch("benchmarks.uncertainty", return_value={}):
            stats = compare_context(games, starts, national, cities, rows)
            gaps = {r["measure"]: float(r["gap_pp"]) for r in stats}
            self.assertEqual(gaps["label"], 100)
            self.assertEqual(gaps["neighbours"], 50)
            self.assertEqual(gaps["label_minus_neighbours"], 50)
            for bad in [rows[:-1], rows + rows[:1], [dict(rows[0], label_rank=3), *rows[1:]]]:
                self.assertRaises(ValueError, compare_context, games, starts, national, cities, bad)

"""Synthetic offline checks for the cross-club study. No archive or network."""

import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from reference import CITY, outcomes, summarize
from report import uncertainty
from study import BINS, base, index, pair_cities, qualify, windows
from tff import status


KICK = datetime(2023, 4, 8, 17, tzinfo=timezone.utc)
OTHERS = [c for c in base.CITY_REGIONS if c != CITY][:7]


def cell(name, full=None, time="shared"):
    return dict(country_record_id=time, cell_10=name, cell_full=full or name)


def start(game="a", b=1):
    return {(game, b, c): cell("country_only" if c in (CITY, OTHERS[0]) else "both")
            for c in [CITY, *OTHERS]}


class StudyTests(unittest.TestCase):
    def test_pooled_entry_includes_unshared_local_misses(self):
        from entry import contributions, partition
        pairs = start() | start("b")
        pairs["a", 2, CITY] = cell("neither")
        pairs["a", 2, OTHERS[0]] = cell("city_only")
        pairs["b", 2, CITY] = cell("both")
        shared = outcomes(pairs)["next_top10"]
        full, excluded = partition(pairs, shared)
        self.assertEqual(contributions(full, False), {"a": (0, 1, 1, 1), "b": (1, 1, 0, 0)})
        self.assertEqual(excluded, {("b", 1, "shared"): {CITY: 1}})
        self.assertEqual(set(full), set(shared) | set(excluded))

    def test_missing_side_has_no_contrast(self):
        from entry import contrast
        self.assertIsNone(contrast([(1, 1, 0, 0)]))
        self.assertAlmostEqual(contrast([(0, 1, 1, 1), (1, 1, 0, 0)]), -50)

    def test_awards_require_withdrawn_loser_correct_date_missing_time_and_score(self):
        self.assertEqual(status("2023-02-04", "19:00", "3672", "3604", ("0", "3")), "played")
        self.assertEqual(status("2023-03-05", "", "3672", "3604", ("0", "3")), "awarded")
        self.assertEqual(status("2023-03-05", "", "3604", "121", ("3", "0")), "awarded")
        for time, home, score in [("19:00", "3672", ("0", "3")), ("", "121", ("3", "0")),
                                  ("", "3590", ("0", "3"))]:
            with self.assertRaises(ValueError):
                status("2023-03-05", time, home, "3604", score)

    @patch("builtins.print")
    def test_three_coverage_floors_are_independent(self, _):
        for n, groups, teams, passed in [(20, 10, 8, True), (19, 10, 8, False),
                                        (20, 9, 8, False), (20, 10, 7, False)]:
            games = {i: dict(group=i % groups, teams=(i % teams, (i+1) % teams))
                     for i in range(n)}
            self.assertEqual(qualify(games, set(games)), passed)

    def test_rank_zero_is_observed_absence_not_a_missing_bin(self):
        game = dict(kick=KICK)
        rows = [dict(match_id="a", bin=b, region="Turkey", utc="", length="", rank="")
                for b in BINS]
        rows[0].update(utc=windows(game)[-6][0].isoformat(), length="10", rank="0")
        ranks = index(rows, {"a": game}, ["Turkey"])
        self.assertEqual(ranks["a", -6][1:], (10, 0))
        self.assertEqual(ranks["a", -5], (None, 0, None))
        rows[0]["utc"] = windows(game)[-6][1].isoformat()
        with self.assertRaisesRegex(ValueError, "timestamp"):
            index(rows, {"a": game}, ["Turkey"])

    def test_four_bins_in_each_phase_for_each_of_eight_cities(self):
        slots = windows(dict(kick=KICK))
        national = {("a", b): (t, 10, 10) for b, (t, _) in slots.items()}
        cities = {("a", b, c): (t + timedelta(minutes=10), 15, 11 if c == CITY else 0)
                  for b, (t, _) in slots.items() if abs(b) <= 4 for c in [CITY, *OTHERS]}
        paired = pair_cities(["a"], national, cities)
        self.assertEqual(len(paired), 32)
        result = outcomes(paired)
        key = "a", 1, KICK.isoformat()
        self.assertEqual(result["rank_11_or_lower"][key][CITY], 1)
        self.assertEqual(result["absent"][key][OTHERS[0]], 1)
        for b in (-4, 4):
            t = slots[b][0]
            for invalid in [(t, 9, 0), (t + timedelta(minutes=10, seconds=1), 15, 0),
                            (None, 0, None)]:
                changed = {**cities, ("a", b, CITY): invalid}
                self.assertFalse(pair_cities(["a"], national, changed))

    def test_start_requires_same_snapshot_istanbul_and_seven_other_cities(self):
        for c in (CITY, OTHERS[-1]):
            pairs = start()
            pairs["a", 1, c] = cell("both", time="different")
            self.assertFalse(outcomes(pairs)["miss"])
        self.assertEqual(len(outcomes(start() | start("b"))["miss"]), 2)

    def test_next_bin_never_skips_a_gap_or_crosses_the_endpoint(self):
        pairs = start()
        pairs["a", 2, CITY] = cell("city_only")
        pairs["a", 2, OTHERS[1]] = cell("both")  # Not a miss at the start.
        pairs["a", 3, OTHERS[0]] = cell("both")
        self.assertFalse(outcomes(pairs)["next_top10"])
        pairs["a", 2, OTHERS[0]] = cell("neither")
        self.assertEqual(outcomes(pairs)["next_top10"],
                         {("a", 1, "shared"): {CITY: 1, OTHERS[0]: 0}})
        self.assertFalse(outcomes(start(b=6) | start(b=7))["next_top10"])

    def test_weight_cities_then_starts_then_games(self):
        rates = summarize({("a", 1, "x"): {CITY: 1, "A": 1, "B": 0},
                           ("a", 2, "y"): {CITY: 1, "A": 0},
                           ("b", 1, "x"): {CITY: 0, "A": 0}})
        self.assertEqual((rates["istanbul_pct"], rates["other_pct"], rates["gap_pp"]),
                         (50, 12.5, 37.5))

    def test_omitting_one_group_keeps_all_other_games_equally_weighted(self):
        stats = uncertainty({1: [0, 0], 2: [60], 3: [90]})
        self.assertEqual((stats["omit_group_min_pp"], stats["omit_group_max_pp"]), (20, 75))

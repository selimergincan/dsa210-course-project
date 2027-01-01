import unittest
from fractions import Fraction
from statistics import median

from audit_clock import (LENGTH, MID, LEDGER, REGIONS, analyze, choices, game_rates, index,
                         nearest, pair, schedule, switches)
from audit_primary import OUT, read_csv
from run_analysis import CITY_REGIONS


class ClockRules(unittest.TestCase):
    def test_switch_only_after_midpoint_even_with_reversed_input(self):
        records = {104: "late", 101: "middle", 99: "early", 105: "last"}
        events = dict(switches(records))
        self.assertEqual(events, {0: "early", 101: "middle", 103: "late", 105: "last"})
        for target in range(LENGTH):
            if target in events:
                active = events[target]
            self.assertEqual(active, records[nearest(records, target)])

    def test_tie_gap_short_list_and_absence(self):
        national = {700: (40, 10)}
        self.assertEqual(pair(national, {1300: (10, 3), 100: (40, None)}, 700), (100, "country_only"))
        self.assertEqual(pair(national, {1301: (10, 1)}, 700), (1301, None))
        self.assertEqual(pair(national, {700: (9, 1), 703: (12, 1)}, 700), (700, None))
        self.assertEqual(pair(national, {}, 700), (None, None))
        self.assertEqual(pair({700: (11, 11)}, {700: (30, 9)}, 700), (700, "city_only"))
        self.assertEqual(pair({700: (11, None)}, {700: (30, 11)}, 700), (700, "neither"))

    def test_boundary_rank_and_key_validation(self):
        slots = {("g", "post", 1): None}
        record = dict(fixture_id="g", phase="post", bin=1, region="Turkey",
                      second=0, rank="", entries=30)
        self.assertEqual(index([record], slots)["g", "post", 1]["Turkey"], {0: (30, None)})
        for change in [dict(second=LENGTH), dict(rank=31), dict(rank=0), dict(region="?"),
                       dict(phase="pre"), dict(second=-1), {}]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                index([record, dict(record, **change)], slots)

    def test_reapply_city_and_match_floors_before_averaging(self):
        bins = {(p, i): dict.fromkeys(CITY_REGIONS[:8], False)
                for p in ("pre", "post") for i in range(6)}
        city = CITY_REGIONS[0]
        for i in (0, 1):
            del bins["pre", i][city]
        bins["pre", 2][city] = True
        self.assertEqual(game_rates(bins), (8, 46, 48, Fraction(1, 32), 0))
        del bins["pre", 3][city]
        self.assertIsNone(game_rates(bins))


class PublishedClocks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.starts = schedule()
        cls.records = read_csv(LEDGER)
        cls.windows = read_csv(OUT / "paired_windows.csv")
        cls.buckets = index(cls.records, cls.starts)
        cls.fixed, cls.free = choices(cls.starts, cls.buckets, cls.windows)

    def test_all_candidate_lists_and_support(self):
        self.assertEqual(len(self.records), 9750)
        self.assertEqual(len(self.buckets), 21 * 12)
        self.assertEqual({r["region"] for r in self.records}, set(REGIONS))
        for slot, alternatives in self.free.items():
            anchor = nearest(alternatives, MID) if None not in alternatives else None
            keep = set(alternatives[anchor])
            options = self.fixed[slot]
            self.assertTrue(all(set(cities) == keep for cities in options.values()))
            if keep:
                self.assertEqual(set(options), {t for t, flags in alternatives.items() if keep <= flags.keys()})

    def test_changed_original_record_is_detected(self):
        corrupt = [dict(self.windows[0], city_record_id=""), *self.windows[1:]]
        with self.assertRaisesRegex(ValueError, "time"):
            choices(self.starts, self.buckets, corrupt)

    def test_fixed_slot_bounds_and_actual_weighting(self):
        details, series = analyze(self.records, self.windows, self.starts)
        self.assertEqual(len(series), 1800)
        self.assertEqual(sum(r["choices"] > 1 for r in details), 177)
        self.assertEqual({p: sum(r["switchable"] for r in details if r["phase"] == p)
                                  for p in ("pre", "post")}, {"pre": 39, "post": 50})
        limits = [sum(float(r[k + "_pp"]) for r in details) for k in ("lower", "midpoint", "upper")]
        self.assertAlmostEqual(limits[1], 100 * 19 / 560)
        self.assertEqual([round(x, 3) for x in limits], [-1.104, 3.393, 4.861])
        self.assertTrue(all(limits[0] <= float(r["fixed_change_pp"]) <= limits[2] for r in series))
        self.assertEqual([series[t]["fixed_change_pp"] for t in (300, 900, 1500)],
                         ["1.488095", "3.392857", "1.607143"])
        for field, expected in (("fixed_change_pp", ("1.488095", "3.412698")),
                                ("free_change_pp", ("0.669192", "3.437951"))):
            values = [r[field] for r in series]
            self.assertEqual((min(values, key=float), max(values, key=float)), expected)
        fixed = [float(r["fixed_change_pp"]) for r in series]
        self.assertEqual(median(fixed), 1.607143)
        self.assertEqual(sum(x >= fixed[MID] for x in fixed), 40)
        self.assertEqual({r["free_games"] for r in series}, {21})
        self.assertEqual([{k: str(v) for k, v in row.items()} for row in series],
                         read_csv(OUT / "clock_sweep.csv"))

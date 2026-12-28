import unittest
from datetime import datetime, timedelta
from fractions import Fraction

from audit_evenings import (METRICS, TRT, calendar, compare, decode, encode,
                            evening, overlap, summary)


class EveningTests(unittest.TestCase):
    def test_fixed_offsets_no_replacements_and_pilot_exclusion(self):
        games = [dict(fixture_id="a", kickoff_tsi="2023-01-03T20:00:00+03:00"),
                 dict(fixture_id="b", kickoff_tsi="2023-04-26T20:45:00+03:00")]
        pilot = [dict(fixture_id="p", kickoff_tsi="2023-05-03T20:30:00+03:00")]
        rows = list(calendar(games, pilot))
        self.assertEqual([r[3] for r in rows], ["outside_period", "", "", "played_fixture"])
        self.assertEqual([(b-a).days for _, a, b, _ in rows], [-7, 7, -7, 7])
        self.assertEqual(rows[-1][2].isoformat(), "2023-05-03T20:45:00+03:00")

    def test_local_coverage_uses_the_whole_six_hours(self):
        games = [dict(fixture_id="a", kickoff_tsi="2023-06-23T21:00:00+03:00"),
                 dict(fixture_id="b", kickoff_tsi="2023-06-23T21:01:00+03:00")]
        self.assertEqual([why for _, _, _, why in calendar(games, []) if why], ["outside_period"])

    def test_remove_only_the_fixed_label_skip_repeats_preserve_nine_distinct(self):
        t = datetime(2023, 4, 8, 20, 30, tzinfo=TRT)
        country = dict(time=t, names=list("Laabcdefghij"))
        city = dict(time=t + timedelta(minutes=10), names=list("abcdefghiL"))
        self.assertEqual(overlap(country, city, {"L"}), 9)
        self.assertEqual(overlap(country, city, {"other"}), 8)
        self.assertIsNone(overlap(country, dict(city, names=list("abcdefghi")), {"L"}))
        late = dict(city, time=city["time"] + timedelta(seconds=1))
        self.assertIsNone(overlap(country, late, {"L"}))

    def test_both_ties_choose_earlier_and_bins_are_half_open(self):
        anchor = datetime(2023, 4, 8, 20, 30, tzinfo=TRT)

        def snap(minutes, name, letters):
            return dict(time=anchor+timedelta(minutes=minutes), id=name, names=list(letters))

        records = {"Turkey": [snap(13, "n", "abcdefghix"), snap(17, "m", "klmnopqrst")],
                   "Istanbul": [snap(11, "i", "abcdefghix"), snap(15, "j", "klmnopqrst"),
                                snap(30, "z", "abcdefghix")]}
        counts = evening(anchor, records, {"x"})
        self.assertEqual(counts["post"], [9, None, None, None, None, None])
        self.assertEqual(counts["pre"], [None] * 6)
        reference = {(p, i): dict(country_record_id="", city_record_id="")
                     for p in ("pre", "post") for i in range(1, 7)}
        reference["post", 1].update(country_record_id="n", city_record_id="i")
        self.assertEqual(evening(anchor, records, {"x"}, reference), counts)
        reference["post", 1]["city_record_id"] = "j"
        with self.assertRaisesRegex(ValueError, "Different city_record_id"):
            evening(anchor, records, {"x"}, reference)

    def test_common_positions_in_both_phases_drive_the_contrast(self):
        game = dict(pre=[9, 5, 5, 5, 6, None], post=[1] * 6)
        other = dict(pre=[None, 4, 4, 4, 4, 9], post=[2] * 6)
        n, means = compare(game, other)
        self.assertEqual(n, {"pre": 4, "post": 6})
        self.assertEqual(means["match_pre"], Fraction(21, 4))
        self.assertEqual(means["contrast"], Fraction(-9, 4))
        # Each date alone still has four or more bins, but only three coincide.
        other["pre"][1] = None
        self.assertEqual(compare(game, other), ({"pre": 3, "post": 6}, {}))

    def test_coverage_threshold_then_equal_game_weights_and_reuse(self):
        def entry(n):
            return {k: Fraction(n if k in ("contrast", "match_change", "match_post") else 0)
                    for k in METRICS}
        data = [[entry(0)] for _ in range(13)] + [[entry(2), entry(-2)], [entry(-3)]]
        groups = dict(enumerate(data))
        rows = [dict(status="included", comparison_date=i) for i in [*range(15), 0]]
        short = summary(rows[:-1], dict(enumerate(data[:-1])))
        self.assertEqual(short["status"], "coverage_shortfall")
        self.assertNotIn("contrast", short)
        result = summary(rows, groups)
        self.assertEqual((result["eligible_games"], result["unique_dates"], result["reused_dates"]),
                         (15, 15, 1))
        self.assertEqual((result["tied"], result["negative"], result["positive"]), (14, 1, 0))
        self.assertAlmostEqual(result["contrast"], -3 / 15)

    def test_missing_positions_and_zero_overlap_survive_roundtrip(self):
        values = [0, 2, None, 4, 0, 9]
        self.assertEqual(decode(encode(values)), values)
        for invalid in ("0|1|1|1|1|10", "1|2|3|4|5", "1|2|3|4|5|"):
            with self.assertRaises(ValueError):
                decode(invalid)

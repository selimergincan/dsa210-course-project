import unittest

from audit_calendar import calendar_audit, zero_hit_audit
from audit_primary import OUT, read_csv
from run_analysis import normalize_label


class CalendarAuditTests(unittest.TestCase):
    def setUp(self):
        self.display = {"a": "#FBvGS", "b": "#GSvFB"}
        self.labels = {f: {normalize_label(s)} for f, s in self.display.items()}
        self.pairs = [dict(fixture_id=f, date=date, phase="post", bin="1",
                           country_record_id="Turkey_" + f, city_record_id=city)
                      for f, date, city in (("a", "2023-01-08", "A"),
                                            ("b", "2023-06-04", "B"),
                                            ("b", "2023-06-04", "C"))]
        self.names = {"Turkey_a": ["fbvgsx"], "A": ["gs"], "B": ["gsvfb"],
                      "C": ["x"] * 9 + ["fbvgs", "fbvgs"],
                      "Turkey_b": ["gsvfb"] + ["x"] * 9 + ["fbvgs", "fbvgs"]}

    def audit(self):
        return calendar_audit(self.pairs, self.names, self.labels, self.display)

    def test_reverse_fixture_and_first_position_per_record(self):
        a, b = self.audit()
        self.assertEqual((a["snapshots"], a["own_full"], a["other_full"]), (2, 0, 0))
        self.assertEqual(a["example_record_id"], "")
        self.assertEqual((b["snapshots"], b["own_top10"], b["own_full"]), (3, 2, 2))
        self.assertEqual((b["other_top10"], b["other_full"], b["other_half_hours"]), (1, 2, 1))
        self.assertEqual((b["other_min_rank"], b["other_max_rank"]), (10, 11))
        self.assertEqual((b["other_labels"], b["own_at_rank_1_with_other"]), ("#FBvGS", 1))
        self.assertEqual((b["example_record_id"], b["example_own_rank"], b["example_other_rank"]),
                         ("Turkey_b", 1, 11))

    def test_reject_ambiguous_dictionary(self):
        self.display["b"] = "FBvGS"
        self.labels["b"] = self.labels["a"]
        with self.assertRaisesRegex(ValueError, "normalize to the same"):
            self.audit()

    def test_reject_reusing_snapshot_in_another_interval(self):
        self.pairs[-1]["bin"] = "2"
        with self.assertRaisesRegex(ValueError, "different half hours"):
            self.audit()

    def test_zero_hit_shared_snapshot_and_different_slot_counts(self):
        pairs = [dict(fixture_id="a", city=c, phase=phase,
                      country_record_id=phase, city_record_id=local)
                 for c, phase, local in [("X", "pre", "a"), ("Y", "pre", "b"),
                                         ("X", "post", "c"), ("Y", "post", "d"),
                                         ("Y", "post", "e")]]
        tag = normalize_label("#FBvIST")
        names = {"pre": [], "post": [tag], "a": [], "b": [],
                 "c": ["x"] * 10 + [tag, tag], "d": [tag], "e": []}
        original = [dict(fixture_id="a", date="2023-04-24", label="#FBvİST", snapshots=7, own_full=0)]
        row, = zero_hit_audit(pairs, names, original, {"a": "#FBvIST"}, ["X", "Y"])
        self.assertEqual((row["post_hits"], row["top10_hits"]), (3, 2))
        self.assertEqual((row["post_national_only"], row["post_city_below_10"]), (2, 1))
        self.assertEqual(row["match_change_pp"], 75)  # mean of 1 and 1/2, not 2/3
        with self.assertRaisesRegex(ValueError, "every zero-hit"):
            zero_hit_audit(pairs, names, original, {})

    def test_three_alternatives_leave_other_eighteen_unchanged(self):
        games = {r["fixture_id"]: float(r["post_minus_pre_top10"]) * 100
                 for r in read_csv(OUT / "fixture_phase_summary.csv")}
        empty = {r["fixture_id"] for r in read_csv(OUT / "calendar_label_audit.csv")
                 if int(r["own_full"]) == 0}
        rows = read_csv(OUT / "zero_hit_audit.csv")
        self.assertEqual({r["fixture_id"] for r in rows}, empty)
        self.assertEqual(len(rows), 3)
        for r in rows:
            self.assertEqual(games[r["fixture_id"]], 0)
            games[r["fixture_id"]] = float(r["match_change_pp"])
        self.assertAlmostEqual(sum(games.values()) / len(games), 3.869047619)
        cases = read_csv(OUT / "headline_pairs.csv")
        self.assertTrue(all(r["fixture_id"] not in empty for r in cases))
        total = len(cases) + sum(int(r["post_national_only"]) for r in rows)
        lower = sum(bool(r["city_rank"]) for r in cases) + sum(int(r["post_city_below_10"]) for r in rows)
        self.assertEqual((lower, total, sum(int(r["post_city_only"]) for r in rows)), (57, 117, 0))

import unittest

from audit_calendar import calendar_audit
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

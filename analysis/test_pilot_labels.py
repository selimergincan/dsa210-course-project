import unittest

from audit_pilot_labels import pilot_overlap


class PilotLabelTests(unittest.TestCase):
    def setUp(self):
        self.pairs = [dict(fixture_id="a", date="2023-01-03", phase="post", bin="1",
                           country_record_id="Turkey_1", city_record_id=city)
                      for city in ("A", "B")]
        self.primary = {"a": "#ANTvFB"}
        self.pilot = [("2023-05-30", "#FBvANT", "Fenerbahçe - Antalyaspor")]
        self.names = {"Turkey_1": ["antvfb"] + ["x"] * 9 + ["fbvant", "fbvant"],
                      "A": ["x"] * 9 + ["fbvant"], "B": ["fbvantx"]}

    def audit(self):
        return pilot_overlap(self.pairs, self.names, self.primary, self.pilot)

    def test_shared_national_list_and_duplicate_entries_count_once(self):
        row, = self.audit()
        self.assertFalse(row["same_as_primary"])
        self.assertEqual((row["snapshots"], row["half_hours"]), (3, 1))
        self.assertEqual((row["pilot_tag_full"], row["pilot_tag_top10"]), (2, 1))
        self.assertEqual((row["best_rank"], row["worst_rank"]), (10, 11))
        self.assertEqual(row["also_contain_primary"], 1)
        self.assertEqual((row["example_record_id"], row["example_pilot_rank"],
                          row["example_primary_rank"]), ("Turkey_1", 11, 1))

    def test_identical_normalized_tag_and_zero_hits_stay_distinct(self):
        self.pilot.extend([("2023-05-01", "#ANTVFB", "A"),
                           ("2023-05-02", "#FBvTS", "B")])
        _, shared, absent = self.audit()
        self.assertTrue(shared["same_as_primary"])
        self.assertEqual(shared["pilot_tag_full"], 1)
        self.assertFalse(absent["same_as_primary"])
        self.assertEqual((absent["pilot_tag_full"], absent["best_rank"],
                          absent["example_record_id"]), (0, "", ""))

    def test_inconsistent_bins_are_rejected(self):
        self.pairs[-1]["bin"] = "2"
        with self.assertRaisesRegex(ValueError, "multiple half hours"):
            self.audit()

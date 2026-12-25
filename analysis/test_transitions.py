import unittest

from audit_transitions import transitions


class TransitionTests(unittest.TestCase):
    def setUp(self):
        self.pairs, self.timing, self.ranks = [], [], []
        for city, slot, before, after, rank, status in (
            ("Istanbul", 1, "country_only", "both", "11", "confirmed"),
            ("Adana", 1, "country_only", "both", "20", "unavailable"),
            ("Adana", 2, "country_only", "country_only", "21", "different"),
            ("Istanbul", 3, "neither", "country_only", None, "different"),
            ("Adana", 3, "neither", "both", None, "different"),
        ):
            key = dict(fixture_id="game", city=city, bin=str(slot))
            self.pairs.append(dict(key, phase="post", cell_10=before, cell_20=after,
                                   minimum_list_length="50", country_record_id=str(slot)))
            self.timing.append(dict(key, phase="post", cell_10=before, national_check=status))
            if rank:
                self.ranks.append(dict(key, city_rank=rank, national_rank="4"))

    def run_audit(self):
        return transitions(self.pairs, self.timing, self.ranks)

    def test_offsetting_changes_and_shared_national_snapshot(self):
        self.pairs.append(dict(self.pairs[0], phase="pre"))
        self.timing.append(dict(self.timing[0], phase="pre"))
        overall, istanbul, others = self.run_audit()
        self.assertEqual((overall["valid"], overall["top10"], overall["top20"]), (5, 3, 2))
        self.assertEqual((overall["resolved"], overall["resolved_national_snapshots"]), (2, 1))
        self.assertEqual((overall["resolved_bracket_confirmed"], overall["resolved_bracket_unavailable"]), (1, 1))
        self.assertEqual((istanbul["top10"], istanbul["top20"], istanbul["retained"]), (1, 1, 0))
        self.assertEqual((others["resolved"], others["retained"], others["added"]), (1, 1, 0))

    def test_absence_and_rank_beyond_twenty_both_remain_mismatches(self):
        self.ranks[2]["city_rank"] = ""
        self.assertEqual(self.run_audit()[0]["retained"], 1)
        self.ranks[2]["city_rank"] = "20"
        with self.assertRaises(ValueError):
            self.run_audit()

    def test_new_mismatches_can_share_a_single_national_observation(self):
        self.pairs[-1]["cell_20"] = "country_only"
        overall = self.run_audit()[0]
        self.assertEqual((overall["added"], overall["added_fixtures"], overall["added_national_snapshots"]),
                         (2, 1, 1))

    def test_reject_direction_flip_or_lost_presence(self):
        for invalid in ("city_only", "neither"):
            self.pairs[0]["cell_20"] = invalid
            with self.assertRaises(ValueError):
                self.run_audit()

    def test_reject_missing_or_duplicate_join_keys(self):
        self.timing.append(self.timing[0])
        with self.assertRaises(ValueError):
            self.run_audit()
        self.timing.pop()
        self.ranks.pop()
        with self.assertRaises(ValueError):
            self.run_audit()

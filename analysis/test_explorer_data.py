import unittest

from build_explorer_data import outcome, pack


class ExplorerDataTests(unittest.TestCase):
    def test_ranks_and_local_times_preserve_the_first_match_example(self):
        national = "Turkey|2023-01-03T17:42:53+00:00"
        local = "Istanbul|2023-01-03T17:39:47+00:00"
        names = {national: ["other"] * 50, local: ["other"] * 50}
        names[national][1] = names[local][11] = "antvfb"
        row = dict(selection_status="selected", country_record_id=national, city_record_id=local,
                   country_list_length="50", city_list_length="50", time_gap_minutes="3.1",
                   cell_5="country_only", cell_10="country_only", cell_20="both", cell_full="both")
        slot = pack(row, names, {"antvfb"})
        self.assertEqual(slot, [2, 12, 50, 50, "20:42:53", "20:39:47", 3.1])
        self.assertEqual(outcome(slot, 11), "country_only")
        self.assertEqual(outcome(slot, 12), "both")
        with self.assertRaisesRegex(ValueError, "Rank mismatch"):
            pack({**row, "cell_10": "both"}, names, {"antvfb"})

    def test_rank_zero_and_excluded_windows_remain_distinct(self):
        self.assertEqual(outcome([50, 0, 50, 49], "full"), "country_only")
        self.assertEqual(outcome([50, 0, 50, 49], "pair_min"), "neither")
        self.assertEqual(pack({"selection_status": "missing_city_record"}, {}, set()), "missing")
        row = {"selection_status": "selected", "time_gap_minutes": "10.017"}
        self.assertEqual(pack(row, {}, set()), "gap")

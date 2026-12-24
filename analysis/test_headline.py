import unittest

from audit_headline import check_slot, rank_group
from run_analysis import parse_datetime, phase_intervals


class HeadlineTests(unittest.TestCase):
    def setUp(self):
        kickoff = parse_datetime("2023-04-15T20:30:00+03:00")
        self.window = phase_intervals(kickoff, "post")[1]
        self.row = dict(selection_status="selected", country_list_length="50", city_list_length="50",
                        country_record_id="Turkey|2023-04-15T18:10:25+00:00",
                        city_record_id="Istanbul|2023-04-15T18:08:06+00:00",
                        time_gap_minutes="2.317", minimum_list_length="50",
                        cell_5="country_only", cell_10="country_only", cell_20="both", cell_full="both")
        self.slot = [4, 11, 50, 50, "21:10:25", "21:08:06", 2.317]

    def test_rank_boundaries_and_absence(self):
        self.assertEqual([rank_group(i) for i in (0, 11, 20, 21, 33, 34)],
                         ["absent", "11-20", "11-20", "21-33", "21-33", "34+"])
        with self.assertRaises(ValueError):
            rank_group(10)

    def test_opening_example_and_timestamps(self):
        self.assertTrue(check_slot(self.row, self.slot, *self.window))
        self.slot[4], self.slot[5] = self.slot[5], self.slot[4]
        with self.assertRaises(ValueError):
            check_slot(self.row, self.slot, *self.window)

    def test_reject_impossible_or_inconsistent_ranks(self):
        for city_rank in (-1, 0, 10, 21, 51):
            with self.subTest(city_rank=city_rank), self.assertRaises(ValueError):
                check_slot(self.row, [4, city_rank, *self.slot[2:]], *self.window)

    def test_distinguish_exclusions_from_absence(self):
        missing = dict(self.row, selection_status="missing_city_record", city_record_id="")
        late = dict(self.row, city_record_id="Istanbul|2023-04-15T18:21:25+00:00", time_gap_minutes="11")
        for row, reason in ((missing, "missing"), (late, "gap")):
            self.assertFalse(check_slot(row, reason, *self.window))
            with self.assertRaises(ValueError):
                check_slot(row, [4, 0, *self.slot[2:]], *self.window)

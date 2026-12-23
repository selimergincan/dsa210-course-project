import unittest

from audit_equal_depth import check_pair, transitions
from run_analysis import normalize_label


class EqualDepthTests(unittest.TestCase):
    def test_longer_tail_and_letter_folding_change_different_outcomes(self):
        # The city has only the ASCII spelling. The national label is at rank 21.
        names = {
            "tr": ["other"] * 20 + [normalize_label("#FBvİST")],
            "city": [normalize_label("#FBvIST")] + ["other"] * 19,
        }
        row = {
            "country_record_id": "tr", "city_record_id": "city", "phase": "pre",
            "country_list_length": 21, "city_list_length": 20, "minimum_list_length": 20,
            "cell_10": "neither", "cell_20": "neither", "cell_full": "country_only",
        }
        check_pair(row, names, {normalize_label("#FBvİST")}, 20)
        self.assertEqual(row["cell_pair_min"], "neither")
        self.assertEqual(row["cell_fold_i_full"], "both")
        self.assertEqual(row["cell_fold_i_pair_min"], "city_only")
        self.assertEqual(transitions([row], "pair_min")["pre", "resolved"], 1)
        self.assertEqual(transitions([row], "fold_i_pair_min")["pre", "added"], 1)

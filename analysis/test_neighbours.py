import unittest

from audit_neighbours import compare_names, neighbour_audit


class NeighbourTests(unittest.TestCase):
    def test_ties_and_strict_top_ten(self):
        row = compare_names("abcdefghij", "axxxxxxxxxbc", "b")
        self.assertEqual((row["label_missed"], row["neighbours"], row["near_miss"]), (1, 2, .5))
        self.assertEqual(row["all_miss"], 8/9)
        self.assertIsNone(compare_names("abcdefghijk", "abcdefghij", "k"))

    def test_first_occurrence_and_no_backfill(self):
        row = compare_names("aabbccddexy", "ayyyyyyyyy", "a")
        self.assertEqual((row["rank"], row["distance"], row["neighbours"]), (1, 2, 1))
        self.assertEqual((row["label_missed"], row["near_miss"], row["all_miss"]), (0, 1, 1))

    def test_common_snapshot_and_pair_weighting(self):
        names = {"n1": "abcdefghij", "n2": "bacdefghij", "hit": "abcdefghij", "miss": "xxxxxxxxxx"}
        pairs = [dict(country_record_id=n, city=city, city_record_id=key, fixture_id="f", phase="post",
                      cell_10="both" if key == "hit" else "country_only")
                 for n, city, key in (("n1", "Istanbul", "miss"), ("n1", "B", "hit"),
                                      ("n2", "Istanbul", "hit"))]
        rows = neighbour_audit(pairs, names, {"f": {"a"}}, ["Istanbul", "B"])
        self.assertEqual([r["pairs"] for r in rows], [2, 1, 1, 1])
        self.assertEqual([r["nearest_miss_pct"] for r in rows], [50, 0, 100, 0])
        with self.assertRaisesRegex(ValueError, "Repeated city"):
            neighbour_audit(pairs + [pairs[0]], names, {"f": {"a"}}, ["Istanbul", "B"])

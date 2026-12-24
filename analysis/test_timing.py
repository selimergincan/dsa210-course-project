import unittest

from audit_timing import bracket


class TimingTests(unittest.TestCase):
    def test_nearest_on_each_side_and_inclusive_tolerance(self):
        self.assertEqual(bracket([0, 100, 1300, 1350], 700, 0), (100, 1300))
        self.assertIsNone(bracket([99, 1300], 700, 0))
        self.assertIsNone(bracket([100, 1301], 700, 0))

    def test_never_cross_bin_edges(self):
        self.assertEqual(bracket([10, 110], 40, 10), (10, 110))
        self.assertIsNone(bracket([9, 110], 40, 10))
        self.assertIsNone(bracket([1650, 1810], 1750, 10))

    def test_require_two_distinct_neighbors(self):
        for records in ([], [90], [110], [90, 100, 110]):
            self.assertIsNone(bracket(records, 100, 0))

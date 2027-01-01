import unittest
from datetime import datetime, timezone
from statistics import mean

from audit_city_evenings import CITY, SLOTS
from audit_zero_overlap import contributions, describe, measure, movement, verify
from run_analysis import CITY_REGIONS


def record(names):
    return {"time": datetime(2023, 1, 1, tzinfo=timezone.utc), "names": names}


def sample():
    national = record(list("abcdefghij") + ["x"])
    local = record(list("klmnopqrsx") + ["a", "b", "a"])
    return dict(fixture_id="1", date="2023-01-01", phase="post", bin=1, side="match",
                **measure(national, local, "b"), previous="", following="set_changed")


class ZeroOverlapTests(unittest.TestCase):
    def test_counts_are_distinct_and_cut_at_the_shorter_list(self):
        row = sample()
        self.assertEqual(row["shared"], 0)
        self.assertEqual(row["local_label_rank"], 12)
        self.assertEqual(row["found_lower_local"], 2)
        self.assertEqual(row["equal_depth_local"], 1)
        self.assertEqual(row["found_lower_national"], 1)

    def test_no_backfill_or_double_count_of_shared_names(self):
        national = record(["", "a", "a"] + list("bcdefgh") + ["k"])
        local = record(["a", "k"] + list("lmnopqrs") + ["a", "b"])
        result = measure(national, local, "team")
        self.assertEqual(result["national_ten"], 8)
        self.assertEqual(result["shared"], 1)
        self.assertEqual(result["found_lower_local"], 1)
        self.assertEqual(result["local_label_rank"], 0)

    def test_literal_name_only_in_top_ten(self):
        for word, expected in [("fenerbahçemiz", 1), ("fenerbahce", 1), ("fb", 0)]:
            local = record([word] + list("abcdefghi") + ["fenerbahçe"])
            self.assertEqual(measure(local, local, "a")["contains_name"], expected)

    def test_order_set_and_lower_changes_are_distinct(self):
        first = list("abcdefghijk")
        self.assertEqual(movement(first, None), "")
        self.assertEqual(movement(first, list(first)), "identical")
        self.assertEqual(movement(first, first[:10]), "below_only")
        self.assertEqual(movement(first, first[9::-1]), "order_only")
        self.assertEqual(movement(first, first[1:]), "set_changed")

    def test_reused_comparison_timestamps_count_once(self):
        row = dict(sample(), side="comparison", following="")
        other = dict(row, fixture_id="2", previous="order_only")
        summary = next(r for r in describe([row, other]) if r["snapshots"])
        self.assertEqual(summary["snapshots"], 1)
        self.assertEqual(summary["no_adjacent"], 0)
        self.assertEqual(summary["sets_changed"], 0)
        self.assertEqual(summary["top_changed"], 1)
        self.assertEqual(summary["label_lower"], "")

    def test_checks_against_original_top_ten(self):
        row = sample()
        bins = [dict(fixture_id="1", date=row["date"], phase="post", bin=1, topics=10,
                     Istanbul=10, has_label=1, Istanbul_label=1)]
        pairs = [dict(fixture_id="1", match_date=row["date"], comparison_date="2023-01-08")]
        verify([row], bins, pairs)
        for bad in ([], [row, row], [dict(row, shared=1)], [dict(row, local_label_rank=8)]):
            with self.assertRaises(ValueError):
                verify(bad, bins, pairs)

    def test_preserve_weights_and_remove_both_dates_together(self):
        rows, pairs = [], []
        for day in ("match", "earlier", "later"):
            for phase, i in SLOTS:
                row = dict(fixture_id="1", date=day, phase=phase, bin=i, topics=10, has_label=0)
                for city in CITY_REGIONS:
                    row[city] = row[city + "_label"] = 0
                if day == "match" and phase == "post":
                    row[CITY] = 10 if i <= 2 else 5
                if day == "later" and phase == "post" and i == 3:
                    row[CITY] = 10
                rows.append(row)
            if day != "match":
                pairs.append(dict(fixture_id="1", match_date="match", comparison_date=day))
        part, = contributions(pairs, rows)
        self.assertEqual((part["slots"], part["either_zero"], part["eligible_after_removal"]), (24, 5, 1))
        self.assertAlmostEqual(float(part["zero_part_pp"]), mean([200 / 6, 150 / 6]), places=5)
        self.assertAlmostEqual(float(part["shared_part_pp"]), mean([200 / 6, 150 / 6]), places=5)
        self.assertAlmostEqual(float(part["total_pp"]), mean([400 / 6, 300 / 6]), places=5)

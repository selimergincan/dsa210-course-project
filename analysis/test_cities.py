import unittest

from audit_cities import city_rows, signed_seconds, valid_pairs


class CityAuditTests(unittest.TestCase):
    def test_city_time_order_uses_full_timestamps(self):
        row = {"city_record_id": "city|2023-03-09T23:59:30+03:00",
               "country_record_id": "Turkey|2023-03-10T00:01:00+03:00"}
        self.assertEqual(signed_seconds(row), -90)
        row["city_record_id"] = "city|2023-03-09T21:01:40Z"
        self.assertEqual(signed_seconds(row), 40)

    def test_each_match_gets_one_vote_even_with_missing_pairs(self):
        pairs = []
        for city in ("A", "B", "C"):
            for fixture, valid in (("X", 4), ("Y", 6)):
                for phase in ("pre", "post"):
                    hit = fixture == "X" and ((city == "A" and phase == "post")
                                              or (city == "B" and phase == "pre"))
                    pairs.extend(dict(city=city, fixture_id=fixture, phase=phase, seconds=-60,
                                      mismatch=hit, cell_10="country_only" if hit else "both",
                                      cell_full="both") for _ in range(valid))
        a, b, c = city_rows(pairs)
        self.assertEqual((a["post_valid"], a["post_mismatches"], a["post_city_below_10"]), (10, 4, 4))
        self.assertEqual((a["post_mean_pct"], b["pre_mean_pct"]), (50, 50))
        self.assertEqual([r["without_city_change_pp"] for r in (a, b, c)], [-25, 25, 0])

    def test_reconcile_cells_and_exclude_large_gaps(self):
        base = dict(fixture_id="X", phase="post", city="A", selection_status="selected",
                    minimum_list_length=45, country_record_id="Turkey|2023-03-09T21:10:00Z",
                    city_record_id="A|2023-03-09T21:00:00Z", time_gap_minutes="10",
                    cell_10="country_only", cell_full="both")
        windows = [dict(base, bin=i) for i in range(4)]
        windows.append(dict(base, bin=4, time_gap_minutes="11", city_record_id="A|2023-03-09T21:21:00Z"))
        windows.append(dict(base, bin=5, selection_status="missing_city_record", city_record_id=""))
        detail = dict(city="A", fixture_id="X", phase="post", minimum_list_length="10", depth="10",
                      n_country_only=4, n_city_only=0, n_both=0, n_neither=0, valid_bins=4, mismatch_bins=4)
        verified = valid_pairs(windows, [detail])
        self.assertEqual([r["seconds"] for r in verified], [-600] * 4)
        with self.assertRaisesRegex(ValueError, "Inconsistent top-ten summary"):
            valid_pairs(windows, [dict(detail, n_country_only=3)])

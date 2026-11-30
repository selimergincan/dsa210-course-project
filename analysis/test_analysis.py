from __future__ import annotations

import csv
import gzip
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from run_analysis import (
    bootstrap_mean_ci,
    city_phase_summaries,
    CITY_REGIONS,
    build_window_rows,
    classify_presence,
    fixture_phase_summaries,
    leave_one_fixture_out,
    load_label_map,
    normalize_label,
    parse_datetime,
    phase_intervals,
    read_window_snapshots,
    select_nearest,
    sign_test_two_sided,
    write_csv,
)
from preflight_coverage import read_metadata_snapshots, select_nearest_metadata


class AnalysisUnitTests(unittest.TestCase):
    def test_turkish_case_and_whitespace_normalization(self):
        self.assertEqual(
            normalize_label("  İSTANBUL\tIsparta  "),
            "istanbul ısparta",
        )

    def test_label_normalization_unifies_hashtag_and_punctuation_variants(self):
        self.assertEqual(normalize_label("#FBvRİZ"), normalize_label("FBvRİZ"))
        self.assertEqual(
            normalize_label("Fenerbahçe / Konyaspor"),
            normalize_label("Fenerbahçe-Konyaspor"),
        )

    def test_parse_datetime_requires_timezone(self):
        self.assertEqual(
            parse_datetime("2023-01-03T20:00:00+03:00"),
            datetime(2023, 1, 3, 17, 0, tzinfo=timezone.utc),
        )
        with self.assertRaises(ValueError):
            parse_datetime("2023-01-03T20:00:00")

    def test_pre_and_post_phases_meet_at_kickoff(self):
        kickoff = datetime.fromisoformat("2023-01-03T20:00:00+03:00")
        before = phase_intervals(kickoff, "pre")
        after = phase_intervals(kickoff, "post")
        self.assertEqual(len(before), 6)
        self.assertEqual(len(after), 6)
        self.assertEqual(before[0][0], datetime(2023, 1, 3, 14, 0, tzinfo=timezone.utc))
        self.assertEqual(before[-1][1], datetime(2023, 1, 3, 17, 0, tzinfo=timezone.utc))
        self.assertEqual(after[0][0], before[-1][1])
        self.assertEqual(after[-1][1], datetime(2023, 1, 3, 20, 0, tzinfo=timezone.utc))

    def test_phase_rejects_unknown_label(self):
        with self.assertRaises(ValueError):
            phase_intervals(datetime.now(timezone.utc), "during")

    def test_select_nearest_uses_earlier_record_on_tie(self):
        start = datetime(2023, 1, 1, tzinfo=timezone.utc)
        end = datetime(2023, 1, 1, 0, 30, tzinfo=timezone.utc)
        target = datetime(2023, 1, 1, 0, 15, tzinfo=timezone.utc)
        earlier = {"time": datetime(2023, 1, 1, 0, 10, tzinfo=timezone.utc), "id": "early"}
        later = {"time": datetime(2023, 1, 1, 0, 20, tzinfo=timezone.utc), "id": "late"}
        self.assertEqual(select_nearest([later, earlier], start, end, target)["id"], "early")

    def test_interval_is_half_open(self):
        start = datetime(2023, 1, 1, tzinfo=timezone.utc)
        end = datetime(2023, 1, 1, 0, 30, tzinfo=timezone.utc)
        target = start
        at_end = {"time": end, "id": "excluded"}
        self.assertIsNone(select_nearest([at_end], start, end, target))

    def test_select_nearest_returns_none_if_interval_is_empty(self):
        start = datetime(2023, 1, 1, tzinfo=timezone.utc)
        end = datetime(2023, 1, 1, 0, 30, tzinfo=timezone.utc)
        self.assertIsNone(select_nearest([], start, end, start))

    def test_four_visibility_cells(self):
        aliases = {"#match"}
        self.assertEqual(classify_presence(["#match"], ["#match"], aliases), "both")
        self.assertEqual(classify_presence(["#match"], [], aliases), "country_only")
        self.assertEqual(classify_presence([], ["#match"], aliases), "city_only")
        self.assertEqual(classify_presence([], [], aliases), "neither")

    def test_exact_label_matching_avoids_substrings(self):
        aliases = {"fenerbahçe"}
        self.assertEqual(
            classify_presence(["fenerbahçe haberleri"], [], aliases),
            "neither",
        )

    def test_top10_and_full_list_use_same_selected_lists(self):
        aliases = {"#fbvsvs"}
        country = ["a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "#fbvsvs"]
        city = ["#fbvsvs", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k"]
        self.assertEqual(classify_presence(country, city, aliases, depth=10), "city_only")
        self.assertEqual(classify_presence(country, city, aliases, depth=None), "both")

    def test_sign_test_exact_two_sided(self):
        result = sign_test_two_sided([1, 1, 1, 1])
        self.assertEqual(result["n_nonzero"], 4)
        self.assertEqual(result["positive"], 4)
        self.assertAlmostEqual(result["p_value"], 0.125)
        self.assertEqual(sign_test_two_sided([0, 0])["p_value"], 1.0)

    def test_bootstrap_is_reproducible_and_exact_for_constant_values(self):
        first = bootstrap_mean_ci([0.25] * 8, seed=7, replicates=250)
        second = bootstrap_mean_ci([0.25] * 8, seed=7, replicates=250)
        self.assertEqual(first, second)
        self.assertEqual(first, (0.25, 0.25))
        self.assertEqual(bootstrap_mean_ci([]), (None, None))

    def test_conflicting_duplicate_timestamp_is_excluded(self):
        timestamp = "2023-01-03T17:10:00Z"
        row_a = {"as_of": timestamp, "trends": [{"name": "A"}]}
        row_b = {"as_of": timestamp, "trends": [{"name": "B"}]}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tiny.jsons.gz"
            with gzip.open(path, "wt", encoding="utf-8") as stream:
                stream.write(json.dumps(row_a) + "\n")
                stream.write(json.dumps(row_a) + "\n")
                stream.write(json.dumps(row_b) + "\n")
            start = datetime(2023, 1, 3, 17, 0, tzinfo=timezone.utc)
            end = datetime(2023, 1, 3, 17, 30, tzinfo=timezone.utc)
            snapshots, counts = read_window_snapshots(path, [(start, end)])
        self.assertEqual(snapshots, [])
        self.assertEqual(counts["identical_duplicates"], 1)
        self.assertEqual(counts["conflicting_timestamps"], 1)

    def test_verified_primary_labels_require_source_and_cover_fixture(self):
        fixture_id = "game-1"
        rows = [
            {
                "fixture_id": fixture_id,
                "label": "#FBvTS",
                "label_type": "official_match_hashtag",
                "tier": "primary",
                "status": "verified",
                "source_type": "official club post quoted by press",
                "source_url": "https://example.org/match",
                "source_date": "2023-01-01",
                "rationale": "Official match-specific label.",
            },
            {
                "fixture_id": fixture_id,
                "label": "Fenerbahçe",
                "label_type": "official_match_hashtag",
                "tier": "primary",
                "status": "candidate",
                "source_type": "unverified",
                "source_url": "https://example.org/match",
                "source_date": "2023-01-01",
                "rationale": "Too broad to count.",
            },
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "labels.csv"
            with path.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            labels, label_types = load_label_map(path, {fixture_id})
        self.assertEqual(labels[fixture_id], {"fbvts"})
        self.assertEqual(label_types[fixture_id], "official_match_hashtag")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty.csv"
            path.write_text(",".join(rows[0]) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_label_map(path, {fixture_id})

    def test_canonical_fixture_pair_label_type_is_preserved(self):
        fixture_id = "game-2"
        row = {
            "fixture_id": fixture_id,
            "label": "Kayserispor - Fenerbahçe",
            "label_type": "canonical_fixture_pair",
            "tier": "primary",
            "status": "verified",
            "source_type": "official fixture record",
            "source_url": "https://example.org/fixture",
            "source_date": "2023-01-01",
            "rationale": "Pair phrase constructed from official home and away names.",
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "labels.csv"
            with path.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(row))
                writer.writeheader()
                writer.writerow(row)
            labels, label_types = load_label_map(path, {fixture_id})
        self.assertEqual(labels[fixture_id], {"kayserispor fenerbahçe"})
        self.assertEqual(label_types[fixture_id], "canonical_fixture_pair")

    def test_duplicate_verified_primary_labels_are_rejected(self):
        fixture_id = "game-3"
        row = {
            "fixture_id": fixture_id,
            "label": "#FBvTS",
            "label_type": "official_match_hashtag",
            "tier": "primary",
            "status": "verified",
            "source_type": "official club post",
            "source_url": "https://example.org/match",
            "source_date": "2023-01-01",
            "rationale": "Official event hashtag.",
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "labels.csv"
            with path.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(row))
                writer.writeheader()
                writer.writerows([row, row])
            with self.assertRaises(ValueError):
                load_label_map(path, {fixture_id})

    def test_fixture_aggregation_weights_cities_equally(self):
        rows = []
        for city_index, city in enumerate((
            "Adana", "Ankara", "Antalya", "Bursa", "Diyarbakır", "Eskişehir",
            "Gaziantep", "Istanbul", "Izmir", "Kayseri", "Konya", "Mersin",
        )):
            for phase in ("pre", "post"):
                bins = 4 if city_index == 0 and phase == "pre" else 6
                for bin_index in range(bins):
                    mismatch = city_index == 0 and phase == "pre"
                    cell = "city_only" if mismatch else "neither"
                    rows.append(
                        {
                            "fixture_id": "game-1",
                            "phase": phase,
                            "city": city,
                            "time_gap_minutes": 5,
                            "minimum_list_length": 50,
                            "cell_10": cell,
                            "cell_full": cell,
                        }
                    )
        city_rows = city_phase_summaries(rows, depth="10")
        full_rows = city_phase_summaries(rows, depth="full")
        fixture_rows = fixture_phase_summaries(city_rows + full_rows)
        self.assertEqual(len(fixture_rows), 1)
        self.assertEqual(fixture_rows[0]["eligible_cities_both_phases"], 12)
        self.assertAlmostEqual(fixture_rows[0]["pre_top10_mismatch_rate"], 1 / 12)
        self.assertAlmostEqual(fixture_rows[0]["post_top10_mismatch_rate"], 0)
        self.assertAlmostEqual(fixture_rows[0]["post_minus_pre_top10"], -1 / 12)
        self.assertEqual(fixture_phase_summaries(city_rows, min_cities_per_fixture=13), [])

    def test_full_list_sensitivity_uses_only_pairs_eligible_for_top10(self):
        rows = []
        for phase in ("pre", "post"):
            for bin_index in range(6):
                rows.append(
                    {
                        "fixture_id": "game-1",
                        "phase": phase,
                        "city": "Adana",
                        "label_type": "official_match_hashtag",
                        "selection_status": "selected",
                        "time_gap_minutes": 5,
                        "minimum_list_length": 10 if bin_index < 4 else 9,
                        "cell_10": "neither" if bin_index < 4 else "",
                        "cell_full": "neither",
                    }
                )

        summaries = city_phase_summaries(
            rows, depth="full", common_minimum_length=10
        )
        adana = [row for row in summaries if row["city"] == "Adana"]
        self.assertEqual(len(adana), 2)
        self.assertTrue(all(row["valid_bins"] == 4 for row in adana))

    def test_write_csv_creates_missing_output_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "not-created" / "rows.csv"
            write_csv(path, [{"value": 3}])
            self.assertEqual(path.read_text(encoding="utf-8"), "value\n3\n")

    def test_metadata_preflight_returns_only_time_and_list_length(self):
        timestamp = "2023-01-03T17:10:00Z"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "metadata.jsons.gz"
            with gzip.open(path, "wt", encoding="utf-8") as stream:
                stream.write(json.dumps({
                    "as_of": timestamp,
                    "trends": [{"name": "DO_NOT_RETURN_THIS_LABEL"}] * 12,
                }) + "\n")
            start = datetime(2023, 1, 3, 17, 0, tzinfo=timezone.utc)
            end = datetime(2023, 1, 3, 17, 30, tzinfo=timezone.utc)
            rows, duplicates = read_metadata_snapshots(path, [(start, end)])
        self.assertEqual(rows[0]["list_length"], 12)
        self.assertEqual(set(rows[0]), {"time", "list_length"})
        self.assertNotIn("DO_NOT_RETURN_THIS_LABEL", str(rows))
        self.assertEqual(duplicates["conflicting_length_timestamps"], 0)

    def test_leave_one_fixture_out_recomputes_primary_contrast(self):
        rows = [
            {
                "fixture_id": "a",
                "pre_top10_mismatch_rate": 0.1,
                "post_top10_mismatch_rate": 0.3,
            },
            {
                "fixture_id": "b",
                "pre_top10_mismatch_rate": 0.2,
                "post_top10_mismatch_rate": 0.2,
            },
            {
                "fixture_id": "c",
                "pre_top10_mismatch_rate": 0.5,
                "post_top10_mismatch_rate": 0.2,
            },
        ]
        results = leave_one_fixture_out(rows)
        self.assertEqual(len(results), 3)
        by_id = {row["excluded_fixture_id"]: row for row in results}
        self.assertAlmostEqual(by_id["a"]["mean_difference"], -0.15)
        self.assertAlmostEqual(by_id["b"]["mean_difference"], -0.05)
        self.assertAlmostEqual(by_id["c"]["mean_difference"], 0.1)

    def test_window_pipeline_pairs_records_and_compares_list_depth(self):
        kickoff = datetime.fromisoformat("2023-01-03T20:00:00+03:00")
        fixture = {
            "fixture_id": "synthetic-game",
            "kickoff_tsi": kickoff.isoformat(),
            "competition": "test",
            "home": "Fenerbahçe",
            "away": "Opponent",
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            region_names = ("Turkey", *CITY_REGIONS)
            snapshots = {region: [] for region in region_names}
            for phase in ("pre", "post"):
                for start, _ in phase_intervals(kickoff, phase):
                    center = start + timedelta(minutes=15)
                    stamp = center.isoformat().replace("+00:00", "Z")
                    country_names = [f"country-{i}" for i in range(10)] + ["#fixture"]
                    city_names = ["#fixture"] + [f"city-{i}" for i in range(10)]
                    snapshots["Turkey"].append(
                        {"as_of": stamp, "trends": [{"name": name} for name in country_names]}
                    )
                    for city in CITY_REGIONS:
                        city_time = center + timedelta(minutes=5)
                        city_stamp = city_time.isoformat().replace("+00:00", "Z")
                        snapshots[city].append(
                            {
                                "as_of": city_stamp,
                                "trends": [{"name": name} for name in city_names],
                            }
                        )
            for region, records in snapshots.items():
                archive = root / f"{region}_2023-01.jsons.gz"
                with gzip.open(archive, "wt", encoding="utf-8") as stream:
                    for record in records:
                        stream.write(json.dumps(record) + "\n")

            rows, duplicates = build_window_rows(
                [fixture], {"synthetic-game": {"#fixture"}}, root
            )

        self.assertEqual(len(rows), 12 * len(CITY_REGIONS))
        self.assertEqual(duplicates, {"identical_duplicates": 0, "conflicting_timestamps": 0})
        self.assertTrue(all(row["selection_status"] == "selected" for row in rows))
        self.assertTrue(all(float(row["time_gap_minutes"]) == 5 for row in rows))
        self.assertTrue(all(row["cell_10"] == "city_only" for row in rows))
        self.assertTrue(all(row["cell_full"] == "both" for row in rows))


if __name__ == "__main__":
    unittest.main()

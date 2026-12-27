"""Reconstruct the worked examples in EVIDENCE.md using only the published CSVs."""

import csv
import unittest
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean


def rows(filename):
    with (Path(__file__).resolve().parents[1] / "outputs" / filename).open(
            encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


class EvidenceTests(unittest.TestCase):
    def test_same_groups_two_denominators(self):
        groups = defaultdict(list)
        for r in rows("paired_windows.csv"):
            if (r["selection_status"] == "selected" and float(r["time_gap_minutes"]) <= 10
                    and int(r["minimum_list_length"]) >= 10):
                groups[r["fixture_id"], r["city"], r["phase"]].append(r["cell_10"])
        phases = ("pre", "post")
        visible = [{(f, c) for (f, c, p), values in groups.items()
                    if p == phase and set(values) - {"neither"}} for phase in phases]
        eligible = visible[0] & visible[1]
        matches = {f for f, _ in eligible}
        self.assertEqual((len(visible[0]), len(visible[1]), len(eligible), len(matches)),
                         (119, 216, 119, 11))
        for conditional, expected in [
                (False, [Fraction(73, 792), Fraction(529, 3960)]),
                (True, [Fraction(13, 48), Fraction(559, 3960)])]:
            rates = []
            for phase in phases:
                by_match = defaultdict(list)
                for f, city in eligible:
                    cells = groups[f, city, phase]
                    n = len(cells) - (cells.count("neither") if conditional else 0)
                    by_match[f].append(Fraction(sum(v.endswith("_only") for v in cells), n))
                rates.append(mean(mean(v) for v in by_match.values()))
            self.assertEqual(rates, expected)

    def test_neighbour_rates_from_rank_flags(self):
        ledger = rows("neighbour_pairs.csv")
        eligible = {(r["fixture_id"], r["city"], r["bin"]): r for r in rows("paired_windows.csv")
                    if r["phase"] == "post" and r["selection_status"] == "selected"
                    and float(r["time_gap_minutes"]) <= 10 and r["cell_10"] in ("both", "country_only")}
        self.assertEqual(len(ledger), 1122)
        counts = Counter(r["country_record_id"] for r in ledger)
        groups = defaultdict(list)
        for r in ledger:
            pair = eligible.pop((r["fixture_id"], r["city"], r["bin"]))
            self.assertEqual(pair["country_record_id"], r["country_record_id"])
            k = int(r["label_rank"])
            flags = {i: int(r[f"miss_{i}"]) for i in range(1, 11) if r[f"miss_{i}"] != ""}
            self.assertTrue(set(flags.values()) <= {0, 1})
            miss = flags.pop(k)
            self.assertEqual(miss, int(pair["cell_10"] == "country_only"))
            adjacent = [v for i, v in flags.items() if abs(i-k) == 1]
            scores = (miss, mean(adjacent), mean(flags.values()))
            city = "Istanbul" if r["city"] == "Istanbul" else "other_cities"
            groups["all_eligible", city].append(scores)
            if counts[r["country_record_id"]] == 12:
                groups["all_cities_paired", city].append(scores)
        self.assertFalse(eligible)
        self.assertEqual(Counter(near for miss, near, _ in groups["all_eligible", "Istanbul"] if miss),
                         {1: 42, .5: 7, 0: 4})
        for r in rows("national_neighbours.csv"):
            sample = groups.pop((r["scope"], r["group"]))
            self.assertEqual(len(sample), int(r["pairs"]))
            for key, values in zip(("label_miss_pct", "nearest_miss_pct", "all_other_miss_pct"), zip(*sample)):
                self.assertAlmostEqual(100*mean(values), float(r[key]))
        self.assertFalse(groups)

    def test_candidate_vs_primary_pairs(self):
        windows = rows("paired_windows.csv")
        candidates = [r for r in windows if r["selection_status"] == "selected"]
        valid = [r for r in candidates if float(r["time_gap_minutes"]) <= 10
                 and int(r["minimum_list_length"]) >= 10]
        self.assertEqual((len(windows), len(candidates)), (3024, 2974))
        self.assertEqual(Counter(r["phase"] for r in valid), {"pre": 1447, "post": 1456})

    def test_january_example(self):
        cities = defaultdict(dict)
        for r in rows("paired_windows.csv"):
            if r["fixture_id"] != "234850":
                continue
            self.assertEqual(r["selection_status"], "selected")
            self.assertLessEqual(float(r["time_gap_minutes"]), 10)
            cities[r["city"]][r["phase"], int(r["bin"])] = r["cell_10"]
        self.assertEqual(len(cities), 12)
        national = "000000111111"
        late = {"Eskişehir", "Gaziantep", "Izmir", "Kayseri", "Konya"}
        self.assertTrue(late.union({"Istanbul"}).issubset(cities))
        for city, slots in cities.items():
            local = "001100000000" if city == "Istanbul" else "000000011111" if city in late else national
            cells = [slots[p, i] for p in ("pre", "post") for i in range(1, 7)]
            expected = {"00": "neither", "01": "city_only", "10": "country_only", "11": "both"}
            self.assertEqual(cells, [expected[n + c] for n, c in zip(national, local)], city)

    def test_may_rules_by_depth(self):
        pilot = rows("may_pairing_audit.csv")
        for depth in ("10", "50"):
            group = [r for r in pilot if r["depth"] == depth]
            self.assertEqual(len({r["city"] for r in group}), 4)
            totals = [sum(int(r[k]) for r in group)
                      for k in ("original_pairs", "original_over_10min", "new_pairs")]
            self.assertEqual(totals, [119, 16, 111])
            for r in group:
                self.assertEqual(sum(int(r[k]) for k in ("both", "city_only", "national_only", "neither")),
                                 int(r["new_pairs"]))

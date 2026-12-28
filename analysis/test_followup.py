"""Offline checks of temporal follow-up, including an independent explorer reconstruction."""

import json
import unittest
from collections import Counter
from fractions import Fraction
from statistics import mean

from audit_followup import followup_ledger, summarize_followup
from audit_primary import OUT, ROOT, read_csv


class FollowupTests(unittest.TestCase):
    def test_disjoint_phases_skipped_bin_and_last_bin(self):
        pairs = [dict(fixture_id="f", date="test", city="A", phase="post", bin=i,
                      city_record_id=f"c{i}", country_record_id=f"n{i}") for i in (2, 4, 5, 6)]
        pairs.append(dict(pairs[0], phase="pre", bin=1))
        names = {"n2": ["ı"], "n4": ["x"], "n5": ["i"], "n6": ["i"],
                 "c2": [], "c4": ["x"] * 9 + ["i"], "c5": ["x"] * 10 + ["i"], "c6": []}
        rows = followup_ledger(pairs, names, {"f": {"ı"}}, "original", "fold_i")
        missing, valid, end = rows
        # A later top ten is eligible even when the immediately following bin is unavailable.
        self.assertEqual((missing["next_status"], missing["next_top10"], missing["later_top10"]),
                         ("invalid", "", 1))
        self.assertEqual((missing["earlier_seen"], missing["later_valid_bins"]), ("", 3))
        self.assertEqual((valid["city_rank"], valid["next_city_rank"], valid["next_top10"]), (11, 0, 0))
        self.assertEqual((end["next_status"], end["next_city_rank"], end["later_top10"]), ("end", "", ""))
        self.assertEqual(end["other_post_seen"], 1)
        original, = followup_ledger(pairs, names, {"f": {"ı"}}, "original", "original")
        self.assertEqual(original["other_post_seen"], 0)

    def test_original_from_explorer(self):
        source = (ROOT / "docs" / "data.js").read_text(encoding="utf8").strip()
        fixtures = json.loads(source.removeprefix("window.MATCH_DATA = ")[:-1])["fixtures"]
        original = [r for r in read_csv(OUT / "followup_pairs.csv")
                    if r["label_rule"] == r["spelling"] == "original"]
        self.assertEqual(len(original), 100)
        index = {(r["fixture_id"], r["city"], int(r["bin"])): r for r in original}
        for fixture in fixtures:
            for city, series in fixture["series"].items():
                slots = series[6:]
                for i, s in enumerate(slots):
                    if not isinstance(s, list) or not 1 <= s[0] <= 10 or 1 <= s[1] <= 10:
                        continue
                    r = index.pop((fixture["id"], city, i + 1))
                    self.assertEqual((int(r["national_rank"]), int(r["city_rank"])), tuple(s[:2]))
                    valid = i < 5 and isinstance(slots[i+1], list)
                    self.assertEqual(r["next_status"], "valid" if valid else "end" if i == 5 else "invalid")
                    self.assertEqual(r["next_city_rank"], str(slots[i+1][1]) if valid else "")
                    self.assertEqual(r["next_top10"], str(int(0 < slots[i+1][1] <= 10)) if valid else "")
                    before = [v[1] for v in slots[:i] if isinstance(v, list)]
                    after = [v[1] for v in slots[i+1:] if isinstance(v, list)]
                    for part, seq in (("earlier", before), ("later", after)):
                        self.assertEqual(int(r[part + "_valid_bins"]), len(seq))
                        self.assertEqual(r[part + "_seen"], str(int(max(seq) > 0)) if seq else "")
                    self.assertEqual(r["other_post_seen"], str(int(max(before + after) > 0)))
                    self.assertEqual(r["later_top10"], str(int(any(1 <= v <= 10 for v in after))) if after else "")
        self.assertFalse(index)
        absent = Counter((r["earlier_seen"] == "1", r["later_seen"] == "1")
                         for r in original if r["city_rank"] == "0")
        self.assertEqual(absent, {(True, False): 18, (False, True): 19, (True, True): 7})

    def test_all_rules_and_opening_example(self):
        ledger = read_csv(OUT / "followup_pairs.csv")
        summary = read_csv(OUT / "followup_summary.csv")
        self.assertEqual([{k: str(v) for k, v in r.items()} for r in summarize_followup(ledger)], summary)
        windows = {(r["fixture_id"], r["city"], int(r["bin"])): r
                   for r in read_csv(OUT / "paired_windows.csv")
                   if r["phase"] == "post" and r["selection_status"] == "selected"
                   and float(r["time_gap_minutes"]) <= 10 and int(r["minimum_list_length"]) >= 10}
        for r in ledger:
            f, city, b = r["fixture_id"], r["city"], int(r["bin"])
            p = windows[f, city, b]
            self.assertEqual(r["country_record_id"], p["country_record_id"])
            self.assertEqual(r["city_record_id"], p["city_record_id"])
            nxt = windows.get((f, city, b+1))
            self.assertEqual(r["next_city_record_id"], nxt["city_record_id"] if nxt else "")
        for ref in read_csv(OUT / "headline_sensitivity.csv"):
            sample = [r for r in ledger if r["label_rule"] == ref["label_rule"] and r["spelling"] == ref["spelling"]]
            self.assertEqual(len(sample), int(ref["national_only"]))
            self.assertEqual(sum(r["city_rank"] == "0" for r in sample), int(ref["city_absent"]))
            example = [r for r in sample if r["fixture_id"] == "234962" and r["bin"] == "2"]
            self.assertEqual({r["country_record_id"] for r in example},
                             {"Turkey_2023-04.jsons|2023-04-15T18:10:25+00:00"})
            self.assertEqual({r["city"]: (r["city_rank"], r["next_city_rank"]) for r in example},
                             {"Istanbul": ("11", "11"), "Izmir": ("33", "2")})

    def test_equal_snapshots_equal_fixtures_and_omissions(self):
        pairs = read_csv(OUT / "followup_pairs.csv")
        for row in read_csv(OUT / "followup_summary.csv"):
            rule = [p for p in pairs if p["label_rule"] == row["label_rule"] and p["spelling"] == row["spelling"]]
            group = row["group"]
            for prefix in ("next_", "later_"):
                field = prefix + "top10"
                eligible = [p for p in rule if p[field] != ""]
                sample = [p for p in eligible if group == "all" or (p["city"] == "Istanbul") == (group == "Istanbul")]
                self.assertEqual(len(sample), int(row[prefix + "eligible"]))
                self.assertEqual(sum(int(p[field]) for p in sample), int(row[prefix + "hits"]))
                sizes = Counter(p["fixture_id"] for p in sample)
                weighted = sum(Fraction(int(p[field]), sizes[p["fixture_id"]]) for p in sample) / len(sizes)
                self.assertAlmostEqual(100 * float(weighted), float(row[prefix + "equal_fixture_pct"]))
                omissions = [100 * mean(int(p[field]) for p in sample if p["fixture_id"] != f) for f in sizes]
                self.assertAlmostEqual(min(omissions), float(row[prefix + "omit_one_min_pct"]))
                self.assertAlmostEqual(max(omissions), float(row[prefix + "omit_one_max_pct"]))
                if group != "all":
                    other = {p["country_record_id"] for p in eligible if p not in sample}
                    matched = [p for p in sample if p["country_record_id"] in other]
                    counts = Counter(p["country_record_id"] for p in matched)
                    self.assertEqual(len(counts), int(row[prefix + "shared_snapshots"]))
                    self.assertEqual(len(matched), int(row[prefix + "shared_pairs"]))
                    self.assertEqual(len({p["fixture_id"] for p in matched}), int(row[prefix + "shared_fixtures"]))
                    self.assertEqual(sum(int(p[field]) for p in matched), int(row[prefix + "shared_hits"]))
                    rate = sum(Fraction(int(p[field]), counts[p["country_record_id"]]) for p in matched) / len(counts)
                    self.assertAlmostEqual(100 * float(rate), float(row[prefix + "shared_equal_snapshot_pct"]))


if __name__ == "__main__":
    unittest.main()

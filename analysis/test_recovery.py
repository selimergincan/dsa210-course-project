"""Cross-check the conditional comparison using both existing pair ledgers."""

from collections import Counter
from fractions import Fraction
from statistics import mean
import unittest

from audit_recovery import recovery_ledger, summarize_recovery
from test_evidence import rows


class RecoveryTests(unittest.TestCase):
    def test_local_first_rank_and_national_cutoff(self):
        primary = dict(fixture_id="a", city="C", phase="post", date="2023-01-01",
                       bin="1", country_record_id="n", city_record_id="c", cell_10="country_only")
        national = ["x"]*8 + ["above", "label", "below"]
        local = ["below"]*10 + ["above", "above", "label"]
        entry, = recovery_ledger([primary, dict(primary, phase="pre")],
                                 {"n": national, "c": local}, {"a": {"label"}})
        self.assertEqual((entry["city_rank"], entry["above_city_rank"], entry["below_city_rank"]),
                         (13, 11, ""))

    def test_one_pair_one_vote_and_no_comparison(self):
        def row(a, b, rank):
            return dict(fixture_id="a", country_record_id="n", city="Istanbul", national_rank=4,
                        above_city_rank=a, below_city_rank=b, city_rank=rank)
        result, _, empty = summarize_recovery([row(11, 0, ""), row(10, 25, 33), row(7, 8, 14)])
        self.assertEqual((result["headline_pairs"], result["eligible_pairs"]), (3, 2))
        self.assertEqual((result["label_below_pct"], result["neighbour_below_pct"]), (50, 75))
        self.assertEqual(empty["neighbour_below_pct"], "")

    def test_reconcile_all_ranks_and_weights(self):
        def key(r):
            return r["fixture_id"], r["city"], r["bin"]
        original = {key(r): r for r in rows("headline_pairs.csv")}
        flags = {key(r): r for r in rows("neighbour_pairs.csv")}
        scored = []
        for r in rows("neighbour_recovery.csv"):
            p, earlier = original.pop(key(r)), flags[key(r)]
            self.assertEqual(r["country_record_id"], earlier["country_record_id"])
            self.assertEqual((r["date"], r["national_rank"], r["city_rank"]),
                             (p["date"], p["national_rank"], p["city_rank"]))
            k = int(p["national_rank"])
            missing = []
            for col, pos in (("above_city_rank", k-1), ("below_city_rank", k+1)):
                flag = earlier.get(f"miss_{pos}", "")
                self.assertEqual(r[col] == "", flag == "")
                if not flag:
                    continue
                local = int(r[col])
                self.assertTrue(0 <= local <= int(p["city_length"]))
                self.assertEqual(1 <= local <= 10, flag == "0")
                if flag == "1":
                    missing.append(bool(local))
            if missing:
                scored.append((r, Fraction(sum(missing), len(missing))))
        self.assertFalse(original)
        self.assertEqual(len(scored), 71)
        for s in rows("neighbour_recovery_summary.csv"):
            group = s["group"]
            sample = [(r, v) for r, v in scored if group == "all" or
                      (r["city"] == "Istanbul") == (group == "Istanbul")]
            self.assertEqual(len(sample), int(s["eligible_pairs"]))
            self.assertEqual(len({r["country_record_id"] for r, _ in sample}), int(s["national_snapshots"]))
            tally = Counter(v for _, v in sample)
            self.assertEqual([tally[0], tally[Fraction(1, 2)], tally[1]],
                             [int(s[f"score_{k}"]) for k in ("zero", "half", "one")])
            label = [bool(r["city_rank"]) for r, _ in sample]
            other = [v for _, v in sample]
            self.assertAlmostEqual(mean(label)*100, float(s["label_below_pct"]))
            self.assertAlmostEqual(mean(other)*100, float(s["neighbour_below_pct"]))
            self.assertAlmostEqual((mean(label)-mean(other))*100, float(s["label_minus_neighbour_pp"]))
        self.assertEqual((sum(bool(r["city_rank"]) for r, _ in scored), sum(v for _, v in scored)), (36, 52))

"""Check the expanded-label audit against the committed ranks, without the archives."""

from collections import Counter, defaultdict
from fractions import Fraction
from statistics import mean
import unittest

from audit_fixture_names import name_by_phase, rank_ledger, ranks
from audit_primary import DATA, OUT, read_csv


def valid_windows():
    return [p for p in read_csv(OUT / "paired_windows.csv")
            if p["selection_status"] == "selected" and float(p["time_gap_minutes"]) <= 10
            and int(p["minimum_list_length"]) >= 10]


class FixtureNameTests(unittest.TestCase):
    def test_first_exact_ordered_name_and_duplicate_target(self):
        fixtures = {"A": {"home": "İzmir", "away": "Fenerbahçe"}}
        labels = {"A": {"izmir fenerbahçe"}}
        names = {"national": ["fenerbahçe izmir", "izmir fenerbahçe", "izmir fenerbahçe"],
                 "city": ["izmir", "izmir fenerbahçe bugün"]}
        pair = dict(fixture_id="A", country_record_id="national", city_record_id="city",
                    country_list_length=3, city_list_length=2)
        ledger = rank_ledger([pair], fixtures, labels, names)
        self.assertEqual({r["record_id"]: ranks(r, 3) for r in ledger},
                         {"national": (2, 2), "city": (0, 0)})

    def test_keep_earlier_rank_or_use_alternative(self):
        for primary, name, expected in ((11, 10, 10), (3, 25, 3), ("", 50, 50), (11, "", 11)):
            self.assertEqual(ranks(dict(primary_rank=primary, fixture_name_rank=name), 50),
                             (primary or 0, expected))
        with self.assertRaises(ValueError):
            ranks(dict(primary_rank="", fixture_name_rank=51), 50)

    def test_seven_names_in_original_absences(self):
        absent = [r for r in read_csv(OUT / "headline_pairs.csv") if not r["city_rank"]]
        self.assertEqual(len(absent), 44)
        key = lambda r: (r["fixture_id"], r["bin"], r["city"])
        cases = read_csv(OUT / "fixture_name_pairs.csv")
        expected = {("234938", "1", "Istanbul"): 19, ("234938", "3", "Istanbul"): 23,
                    ("247187", "4", "Adana"): 24, ("247187", "4", "Eskişehir"): 21,
                    ("247187", "4", "Istanbul"): 24, ("247187", "4", "Konya"): 20,
                    ("247187", "4", "Mersin"): 21}
        self.assertEqual(len(cases), 7)
        self.assertEqual({key(r): int(r["city_fixture_name_rank"]) for r in cases}, expected)
        self.assertEqual(len({(r["date"], r["national_time_trt"]) for r in cases}), 3)
        originals = {key(r): r for r in absent}
        for r in cases:
            original = originals[key(r)]
            for field in ("national_time_trt", "city_time_trt", "date"):
                self.assertEqual(r[field], original[field])
            self.assertEqual(r["national_primary_rank"], original["national_rank"])
            self.assertEqual(r["city_primary_rank"], "")

    def test_reconstruct_expanded_rates_from_snapshot_flags(self):
        # Use a side-by-side OR, independently of the production min-rank and outcome code.
        ledger = read_csv(OUT / "fixture_name_ranks.csv")
        index = {r["record_id"]: r for r in ledger}
        self.assertEqual(len(ledger), len(index))
        windows = valid_windows()
        self.assertEqual(set(index), {p[k] for p in windows for k in ("city_record_id", "country_record_id")})
        self.assertEqual((len(windows), len(index)), (2903, 3153))
        summary = {r["depth"]: r for r in read_csv(OUT / "fixture_names.csv")
                   if r["rule"] == "plus_fixture_name"}
        for depth in ("10", "full"):
            hits, newly_local, groups = set(), set(), defaultdict(list)
            counts = Counter()
            for p in windows:
                flags = []
                for side in ("country", "city"):
                    record = index[p[side + "_record_id"]]
                    limit = 10 if depth == "10" else int(p[side + "_list_length"])
                    flags.append(any(record[k] and int(record[k]) <= limit
                                     for k in ("primary_rank", "fixture_name_rank")))
                if any(flags):
                    hits.add(p["fixture_id"])
                phase = p["phase"]
                cell = ("neither", "city_only", "country_only", "both")[2 * flags[0] + flags[1]]
                counts[phase + "_" + cell] += 1
                groups[phase, p["fixture_id"], p["city"]].append(flags[0] != flags[1])
                if p["cell_" + depth] != cell:
                    counts[phase + "_changed_cells"] += 1
                if phase == "post" and p["cell_10"] == p["cell_full"] == "country_only" and flags[1]:
                    newly_local.add((p["fixture_id"], p["bin"], p["city"]))
            row = summary[depth]
            self.assertEqual(len(hits), int(row["fixtures_with_hit"]))
            self.assertEqual(len(groups), 2 * 21 * 12)
            for item, count in counts.items():
                self.assertEqual(count, int(row[item]))
            pre, post = [mean(Fraction(sum(v), len(v)) for (p, _, _), v in groups.items() if p == phase)
                         for phase in ("pre", "post")]
            self.assertAlmostEqual(float(100 * (post - pre)), float(row["change_pp"]))
            if depth == "10":
                self.assertEqual((counts["pre_changed_cells"], counts["post_changed_cells"]), (2, 0))
                self.assertEqual(newly_local, set())
            else:
                cases = read_csv(OUT / "fixture_name_pairs.csv")
                self.assertEqual(newly_local, {(r["fixture_id"], r["bin"], r["city"]) for r in cases})
                self.assertEqual(int(summary["10"]["post_country_only_with_city_below_10"]), 56 + len(cases))

    def test_phase_counts_and_matched_means(self):
        windows = valid_windows()
        ledger = read_csv(OUT / "fixture_name_ranks.csv")
        saved = read_csv(OUT / "name_by_phase.csv")
        self.assertEqual([{k: str(v) for k, v in r.items()} for r in name_by_phase(windows, ledger)], saved)
        # Select from the source dictionary independently of the window label_type.
        games = {r["fixture_id"] for r in read_csv(DATA / "match_labels.csv")
                 if r["tier"] == "primary" and r["status"] == "verified" and r["label"].startswith("#")}
        index = {r["record_id"]: r for r in ledger}
        visible = defaultdict(Counter)
        for p in windows:
            if p["fixture_id"] in games:
                city = index[p["city_record_id"]]
                if city["primary_rank"] or city["fixture_name_rank"]:
                    group = p["fixture_id"], p["city"]
                    visible[p["phase"]][group] += 1
        shared = visible["pre"].keys() & visible["post"].keys()
        self.assertEqual((len(games), len(shared)), (19, 185))
        for r in saved:
            phase = r["phase"]
            sample = [p for p in windows if p["fixture_id"] in games and p["phase"] == phase]
            only = [p for p in sample if p["cell_full"] in ("neither", "country_only")
                    and index[p["city_record_id"]]["fixture_name_rank"]]
            self.assertEqual(len(sample), int(r["city_lists"]))
            self.assertEqual(sum(int(r[k]) for k in ("neither", "hashtag_only", "both", "name_only")), len(sample))
            self.assertEqual(sum(visible[phase].values()), int(r["either"]))
            self.assertEqual(len(only), int(r["name_only"]))
            self.assertAlmostEqual(100 * len(only) / int(r["either"]), float(r["name_only_pct"]))
            self.assertEqual(len({p["fixture_id"] for p in only}), int(r["name_only_fixtures"]))
            self.assertEqual(sum(int(index[p["city_record_id"]]["fixture_name_rank"]) > 10 for p in only),
                             int(r["name_only_below_10"]))
            self.assertTrue(all(index[p["country_record_id"]]["fixture_name_rank"] for p in only))
            self.assertEqual(len(only), int(r["name_only_with_national_name"]))
            self.assertEqual(sum(p["cell_full"] == "neither" for p in only),
                             int(r["name_only_without_national_hashtag"]))
            counts = Counter((p["fixture_id"], p["city"]) for p in only)
            sizes = Counter(f for f, city in shared)
            rate = sum(Fraction(counts[g], visible[phase][g] * sizes[g[0]]) for g in shared) / len(sizes)
            self.assertEqual((int(r["matched_groups"]), int(r["matched_fixtures"])), (len(shared), len(sizes)))
            self.assertEqual(int(r["matched_either"]), sum(visible[phase][g] for g in shared))
            self.assertEqual(int(r["matched_name_only"]), sum(counts[g] for g in shared))
            self.assertAlmostEqual(float(rate * 100), float(r["matched_name_only_pct"]))

    def test_april_6_new_top20_misses_and_seven_original_misses(self):
        def key(p):
            return p["fixture_id"], p["bin"], p["city"]

        post = {key(p): p for p in valid_windows() if p["phase"] == "post"}
        index = {r["record_id"]: r for r in read_csv(OUT / "fixture_name_ranks.csv")}
        added = {k for k, p in post.items() if p["cell_10"] == "neither" and p["cell_20"] == "country_only"}
        total, = [r for r in read_csv(OUT / "top20_transitions.csv") if r["group"] == "all"]
        self.assertEqual(len(added), int(total["added"]))
        expected = {"Adana": 21, "Ankara": 21, "Bursa": 21, "Diyarbakır": 21, "Eskişehir": 20,
                    "Istanbul": 24, "Kayseri": 20, "Konya": 18, "Mersin": 23}
        self.assertEqual(added, {("247187", "3", city) for city in expected})
        self.assertEqual({post[k]["country_record_id"] for k in added},
                         {"Turkey_2023-04.jsons|2023-04-06T18:43:55+00:00"})
        expanded = Counter()
        for k in added:
            p = post[k]
            n, c = index[p["country_record_id"]], index[p["city_record_id"]]
            self.assertEqual((n["primary_rank"], n["fixture_name_rank"]), ("11", "22"))
            self.assertEqual((c["primary_rank"], int(c["fixture_name_rank"])), ("", expected[p["city"]]))
            expanded["both" if int(c["fixture_name_rank"]) <= 20 else "country_only"] += 1
        self.assertEqual(expanded, {"both": 3, "country_only": 6})

        seven = {key(p) for p in read_csv(OUT / "fixture_name_pairs.csv")}
        recovered = {k for k, p in post.items() if p["cell_full"] == "country_only"
                     and index[p["city_record_id"]]["fixture_name_rank"]}
        self.assertTrue(added.isdisjoint(seven))
        self.assertEqual(recovered, seven | added)
        phase, = [r for r in read_csv(OUT / "name_by_phase.csv") if r["phase"] == "post"]
        self.assertEqual((len(seven), len(added), len(recovered)), (7, 9, 16))
        self.assertEqual(len(recovered), int(phase["name_only_with_national_hashtag"]))


if __name__ == "__main__":
    unittest.main()

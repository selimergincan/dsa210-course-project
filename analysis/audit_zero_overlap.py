"""Post hoc check on disjoint İstanbul and Türkiye top tens.

See zero_overlap_plan.md. Export counts, timestamps and ranks only.
"""
import argparse
from collections import defaultdict
from datetime import datetime, timedelta
from fractions import Fraction
from statistics import mean

from audit_city_evenings import (BIN_PATH, CITY, SLOTS, levels, match_bins, top_ten,
                                 unpack)
from audit_evenings import MIN_GAMES, SIDES, TRT, snapshots
from audit_primary import DATA, OUT, check, read_csv
from run_analysis import (BIN_LENGTH, MAIN_TOLERANCE_MINUTES, MIN_LIST_LENGTH,
                          MIN_VALID_BINS, PHASES, load_label_map, phase_intervals,
                          select_nearest, write_csv)


LEDGER = OUT / "zero_overlap_lists.csv"


def measure(national, local, label):
    national_ten, local_ten = top_ten(national), top_ten(local)
    a, b = national["names"], local["names"]
    stop = min(len(a), len(b))
    # A name already in both top tens cannot also be a recovery below ten.
    return dict(national_utc=national["time"].isoformat(), local_utc=local["time"].isoformat(),
                national_size=len(a), local_size=len(b), national_ten=len(national_ten),
                local_ten=len(local_ten), shared=len(national_ten & local_ten),
                found_lower_local=len((national_ten - local_ten) & set(b[10:])),
                found_lower_national=len((local_ten - national_ten) & set(a[10:])),
                equal_depth_local=len((national_ten - local_ten) & set(b[10:stop])),
                equal_depth_national=len((local_ten - national_ten) & set(a[10:stop])),
                local_label_rank=b.index(label) + 1 if label in b else 0,
                contains_name=int(any("fenerbahçe" in n or "fenerbahce" in n for n in local_ten)))


def movement(first, second):
    if first is None or second is None:
        return ""
    if first == second:
        return "identical"
    if first[:10] == second[:10]:
        return "below_only"
    if set(first[:10]) - {""} == set(second[:10]) - {""}:
        return "order_only"
    return "set_changed"


def raw_rows(pairs):
    games = {r["fixture_id"] for r in read_csv(OUT / "evening_pairs.csv")}
    labels, _ = load_label_map(DATA / "match_labels.csv", games)
    anchors = {}
    for r in pairs:
        for side in SIDES:
            day = r[side + "_date"]
            anchors[r["fixture_id"], day, side] = datetime.fromisoformat(
                day + "T" + r["anchor_trt"]).replace(tzinfo=TRT)
    records = snapshots([(key, t, t, "") for key, t in anchors.items()])
    rows = []
    for (game, day, side), anchor in sorted(anchors.items()):
        label, = labels[game]
        chosen, lists = {}, {}
        for phase in PHASES:
            for i, (a, b) in enumerate(phase_intervals(anchor, phase), 1):
                nat = select_nearest(records["Turkey"], a, b, a + BIN_LENGTH / 2)
                loc = select_nearest(records[CITY], a, b, nat["time"]) if nat else None
                if not loc or min(len(nat["names"]), len(loc["names"])) < MIN_LIST_LENGTH:
                    continue
                if abs(loc["time"] - nat["time"]) > timedelta(minutes=MAIN_TOLERANCE_MINUTES):
                    continue
                chosen[phase, i] = measure(nat, loc, label)
                lists[SLOTS.index((phase, i))] = loc["names"]
        for (phase, i), stats in chosen.items():
            j = SLOTS.index((phase, i))
            rows.append(dict(fixture_id=game, date=day, side=side, phase=phase, bin=i, **stats,
                             previous=movement(lists.get(j-1), lists[j]),
                             following=movement(lists[j], lists.get(j+1))))
    return rows


def verify(rows, bins, pairs):
    expected = {(r["fixture_id"], r["date"], r["phase"], int(r["bin"])): r
                for r in bins if r[CITY] != ""}
    dates = {(r["fixture_id"], r[s + "_date"]): s for r in pairs for s in SIDES}
    for r in rows:
        key = r["fixture_id"], r["date"], r["phase"], int(r["bin"])
        check(key in expected and dates[key[:2]] == r["side"], "Unexpected date, slot or side")
        src = expected.pop(key)
        count = int(r["national_ten"])
        shared = int(r["shared"])
        check(count == int(src["topics"]) and count - shared == int(src[CITY]),
              "Top-ten count disagrees with the original city table")
        check(0 <= shared <= min(count, int(r["local_ten"])) and
              max(count, int(r["local_ten"])) <= 10, "Invalid shared count")
        check(0 <= int(r["equal_depth_local"]) <= int(r["found_lower_local"]) <= count - shared and
              0 <= int(r["equal_depth_national"]) <= int(r["found_lower_national"]) <= int(r["local_ten"]) - shared,
              "Impossible number recovered below tenth")
        rank = int(r["local_label_rank"])
        check(0 <= rank <= int(r["local_size"]), "Invalid local rank")
        if int(src["has_label"]):
            check((1 <= rank <= 10) == (int(src[CITY + "_label"]) == 0), "Label status changed")
        gap = datetime.fromisoformat(r["local_utc"]) - datetime.fromisoformat(r["national_utc"])
        check(abs(gap) <= timedelta(minutes=MAIN_TOLERANCE_MINUTES), "Unpaired timestamps")
    check(not expected, "Missing valid İstanbul bins")


def describe(rows):
    # The same clock times on one comparison evening may serve two games.
    for side in SIDES:
        for phase in PHASES:
            groups = defaultdict(list)
            for r in rows:
                if (r["side"], r["phase"]) == (side, phase):
                    groups[r["national_utc"], r["local_utc"]].append(r)
            for zero in (True, False):
                sample = [group for group in groups.values() if (int(group[0]["shared"]) == 0) == zero]
                selected = [group[0] for group in sample]
                movements = [{r[k] for r in group for k in ("previous", "following") if r[k]}
                             for group in sample]

                def total(field):
                    return sum(int(r[field]) for r in selected)

                yield dict(side=side, phase=phase, zero=int(zero), snapshots=len(sample),
                           dates=len({r["date"] for r in selected}),
                           national_topics=total("national_ten"), below_local=total("found_lower_local"),
                           local_topics=total("local_ten"), below_national=total("found_lower_national"),
                           equal_local=total("equal_depth_local"), equal_national=total("equal_depth_national"),
                           sets_changed=sum("set_changed" in m for m in movements),
                           top_changed=sum(bool(m & {"set_changed", "order_only"}) for m in movements),
                           lists_changed=sum(bool(m - {"identical"}) for m in movements),
                           no_adjacent=sum(not m for m in movements),
                           label_lower=sum(int(r["local_label_rank"]) > 10 for r in selected)
                           if side == "match" else "", name_present=total("contains_name"))


def contributions(pairs, bins):
    """Split the original contrast without redistributing any slot's weight."""
    nights = defaultdict(dict)
    for r in bins:
        nights[r["fixture_id"], r["date"]][r["phase"], int(r["bin"])] = unpack(r)
    by_game = defaultdict(list)
    for pair in pairs:
        game = pair["fixture_id"]
        evenings = [nights[game, pair[s + "_date"]] for s in SIDES]
        common = match_bins(*evenings)
        clean = {s for s in common if all(n[s][CITY][0] < 1 for n in evenings)}
        contrast = levels(common, evenings, 0)["contrast"]
        part = Fraction()
        eligible = True
        for phase, sign in zip(PHASES, (-1, 1), strict=True):
            slots = [s for s in common if s[0] == phase]
            check(len(slots) >= MIN_VALID_BINS, "Insufficient original coverage")
            eligible &= sum(s in clean for s in slots) >= MIN_VALID_BINS
            for s in slots:
                if s not in clean:
                    for night, direction in zip(evenings, (1, -1), strict=True):
                        rates = night[s]
                        gap = rates[CITY][0] - mean(rates[c][0] for c in common[s])
                        part += 100 * sign * direction * gap / len(slots)
        by_game[game].append((len(common), len(clean), eligible, contrast, part))

    def summarize(key, records):
        value = mean(r[3] for r in records)
        portion = mean(r[4] for r in records)
        return dict(fixture_id=key, date_pairs=len(records), slots=sum(r[0] for r in records),
                    either_zero=sum(r[0]-r[1] for r in records),
                    eligible_after_removal=sum(r[2] for r in records),
                    total_pp=f"{float(value):.6f}", zero_part_pp=f"{float(portion):.6f}",
                    shared_part_pp=f"{float(value-portion):.6f}")

    return [summarize(g, records) for g, records in sorted(by_game.items())]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    offline = parser.parse_args().offline
    pairs = [r for r in read_csv(OUT / "evening_pairs.csv") if r["status"] == "included"]
    bins = read_csv(BIN_PATH)
    rows = read_csv(LEDGER) if offline else raw_rows(pairs)
    verify(rows, bins, pairs)
    if not offline:
        write_csv(LEDGER, rows)
    parts = contributions(pairs, bins)
    reference = read_csv(OUT / "city_evening_summary.csv")[0]
    check(abs(mean(float(r["total_pp"]) for r in parts) - float(reference["contrast"])) < 0.000002,
          "Contributions do not recover the original estimate")
    write_csv(OUT / "zero_overlap_parts.csv", parts)
    write_csv(OUT / "zero_overlap_summary.csv", list(describe(rows)))
    remaining = sum(r["eligible_after_removal"] > 0 for r in parts)
    print("Games after removal:", remaining, "Coverage minimum:", MIN_GAMES)


if __name__ == "__main__":
    main()

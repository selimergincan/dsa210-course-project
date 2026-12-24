"""Exploratory check of national top-ten status around each local observation."""

import gzip
import json
from bisect import bisect_left
from collections import Counter
from datetime import datetime

from audit_primary import DATA, OUT, check, read_csv, title
from run_analysis import write_csv, load_label_map


def bracket(times, local, start):
    """Strictly straddle the city within the original bin and ten minutes each way."""
    i = bisect_left(times, local)
    if not i or i == len(times) or times[i] == local:
        return None
    a, b = times[i-1:i+1]
    if start <= a < local < b < start + 1800 and max(local-a, b-local) <= 600:
        return a, b
    return None


def stamp(value):
    return int(datetime.fromisoformat(value.split("|")[-1]).timestamp())


def main():
    windows = [r for r in read_csv(OUT / "paired_windows.csv")
               if r["selection_status"] == "selected" and float(r["time_gap_minutes"]) <= 10
               and int(r["minimum_list_length"]) >= 10]
    check(len(windows) == 2903, "Unexpected valid pair count")
    labels, _ = load_label_map(DATA / "match_labels.csv", {r["fixture_id"] for r in windows})
    records = {}
    for item in read_csv(DATA / "dataverse_manifest.csv"):
        if item["region"] != "Turkey" or item["month"].endswith("-05"):
            continue
        with gzip.open(DATA / "raw" / item["file_name"], "rt", encoding="utf8") as stream:
            for line in stream:
                row = json.loads(line)
                ts = stamp(row["as_of"])
                check(ts not in records, "Duplicate national timestamp")
                records[ts] = [title(x["name"]) for x in row["trends"][:10]]
    times = sorted(records)
    rows = []
    for r in windows:
        f = r["fixture_id"]
        local = stamp(r["city_record_id"])
        national = stamp(r["country_record_id"])
        def visible(ts):
            return bool(set(records[ts]).intersection(labels[f]))
        original = r["cell_10"] in ("both", "country_only")
        check(visible(national) == original, "National label mismatch")
        pair = bracket(times, local, stamp(r["bin_start_utc"]))
        left = right = before = after = ""
        status = "unavailable"
        if pair and all(len(records[t]) == 10 for t in pair):
            a, b = pair
            left, right = local-a, b-local
            before, after = int(visible(a)), int(visible(b))
            status = "confirmed" if before == after == original else "different"
        rows.append(dict(fixture_id=f, city=r["city"], phase=r["phase"], bin=r["bin"],
                         cell_10=r["cell_10"], seconds_before=left, seconds_after=right,
                         visible_before=before, visible_after=after, national_check=status))
    write_csv(OUT / "timing_brackets.csv", rows)
    export = {}
    for r in rows:
        key = f"{r['fixture_id']}|{r['city']}|{int(r['bin'])-1+(6 if r['phase']=='post' else 0)}"
        check(key not in export, "Duplicate interval")
        export[key] = None if r["national_check"] == "unavailable" else [
            r[k] for k in ("seconds_before", "visible_before", "seconds_after", "visible_after")]
    target = OUT.parent / "docs" / "timing.js"
    target.write_text("window.MATCH_TIMING = " + json.dumps(export, ensure_ascii=False,
                      separators=(",", ":")) + ";\n", encoding="utf8", newline="\n")
    for phase in ("pre", "post"):
        for city in ("all", "Istanbul"):
            group = [r for r in rows if r["phase"] == phase and city in ("all", r["city"])]
            print(phase, city, Counter(r["national_check"] for r in group),
                  Counter(r["national_check"] for r in group if r["cell_10"].endswith("_only")))


if __name__ == "__main__":
    main()

"""Compare the two timestamp matching rules on the five May pilot fixtures."""

import argparse
import csv
import gzip
import json
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path


CITIES = ("Istanbul", "Ankara", "Adana", "Antalya")
BIN = timedelta(minutes=30)
LIMIT = timedelta(minutes=10)


def normalize(title):
    title = unicodedata.normalize("NFC", title).translate(str.maketrans("Iİ", "ıi"))
    return " ".join(title.lower().split())


def read_region(directory, region):
    names = [f"{region}_2023-05.jsons.gz", f"dsa210-trends-{region}-202305.gz"]
    for name in names:
        source = directory / name
        if source.is_file():
            break
    else:
        raise FileNotFoundError(f"Missing archive for {region} in {directory}")
    rows = []
    with gzip.open(source, "rt", encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            time = datetime.fromisoformat(row["as_of"].replace("Z", "+00:00"))
            titles = [normalize(item["name"]) for item in row["trends"]]
            rows.append((time, titles))
    return rows


def nearest(rows, start, target):
    candidates = (row for row in rows if start <= row[0] < start + BIN)
    return min(candidates, key=lambda row: (abs(row[0] - target), row[0]), default=None)


def audit(directory):
    games = json.loads(Path(__file__).with_name("fixtures.json").read_text(encoding="utf-8"))
    regions = {r: read_region(directory, r) for r in ("Turkey", *CITIES)}
    original = Counter()
    counts = Counter()
    for kickoff, tag, fixture in games:
        labels = {normalize(tag), normalize(fixture)}
        for slot in range(6):
            left = datetime.fromisoformat(kickoff) + slot * BIN
            midpoint = left + BIN / 2
            country = nearest(regions["Turkey"], left, midpoint)
            if country is None:
                continue
            for city in CITIES:
                old = nearest(regions[city], left, midpoint)
                if old is None:
                    continue
                original[city, "paired"] += 1
                original[city, "over_limit"] += abs(old[0] - country[0]) > LIMIT
                local = nearest(regions[city], left, country[0])
                if abs(local[0] - country[0]) > LIMIT or min(len(local[1]), len(country[1])) < 10:
                    continue
                for depth in (10, 50):
                    city_hit = not labels.isdisjoint(local[1][:depth])
                    country_hit = not labels.isdisjoint(country[1][:depth])
                    counts[city, depth, city_hit, country_hit] += 1
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("city", "depth", "original_pairs", "original_over_10min", "new_pairs",
                     "both", "city_only", "national_only", "neither"))
    for city in CITIES:
        for depth in (10, 50):
            cells = [counts[city, depth, c, n] for c, n in
                     ((True, True), (True, False), (False, True), (False, False))]
            writer.writerow((city, depth, original[city, "paired"], original[city, "over_limit"],
                             sum(cells), *cells))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Directory containing the five May archives")
    audit(parser.parse_args().directory)

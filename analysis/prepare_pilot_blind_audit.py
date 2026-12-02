"""Prepare a blinded semantic review sheet from the May discovery pilot only.

The output contains trend names, but no city, timestamp, phase, or outcome fields.
It is a targeted review of football-like candidate strings, not a prevalence or
classifier-accuracy sample. The held-out January-April/June files are never read.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import random
import re
import unicodedata
from datetime import datetime, timedelta
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PILOT_REGIONS = ("Turkey", "Istanbul", "Ankara", "Adana", "Antalya")
DEFAULT_SEED = 2105
DEFAULT_SAMPLE_SIZE = 12
PREVIOUSLY_EXPOSED_LABELS = ("#FenerinMaçıVar", "#FBvTS", "Sivasspor - Fenerbahçe")
CANDIDATE_PATTERN = re.compile(
    r"fener|(?<![a-z])fb(?![a-z])|sivasspor|sivas|giresun|trabzon|antalyaspor|"
    r"(?<![a-z])(svs|grs|ts|ant)(?![a-z])",
    flags=re.IGNORECASE,
)


def normalized_key(value: str) -> str:
    return unicodedata.normalize("NFC", value).casefold().strip()


def load_pilot_matches(path: Path) -> list[tuple[datetime, str, str]]:
    rows = json.loads(path.read_text(encoding="utf-8"))
    matches = [(datetime.fromisoformat(row[0]), row[1], row[2]) for row in rows]
    if len(matches) != 5:
        raise ValueError(f"Expected five May pilot fixtures, found {len(matches)}")
    return matches


def in_pilot_window(timestamp: datetime, kickoffs: list[datetime]) -> bool:
    return any(kickoff - timedelta(hours=3) <= timestamp < kickoff + timedelta(hours=3)
               for kickoff in kickoffs)


def collect_candidates(raw_dir: Path, matches: list[tuple[datetime, str, str]]) -> dict[str, str]:
    kickoffs = [row[0] for row in matches]
    # Include the exact pilot tags explicitly: compact tags such as #FBvTS do
    # not match a generic standalone "FB" token because their letters touch.
    tag_patterns = [r"#?" + re.escape(tag.lstrip("#")) for _, tag, _ in matches]
    candidate_pattern = re.compile(
        "(?:" + "|".join(tag_patterns) + r")|" + CANDIDATE_PATTERN.pattern,
        flags=re.IGNORECASE,
    )
    candidates: dict[str, str] = {}
    for region in PILOT_REGIONS:
        archive = raw_dir / f"{region}_2023-05.jsons.gz"
        if not archive.is_file():
            raise FileNotFoundError(f"Missing May pilot archive: {archive.name}")
        with gzip.open(archive, "rt", encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, start=1):
                record = json.loads(line)
                timestamp = datetime.fromisoformat(record["as_of"])
                if not in_pilot_window(timestamp, kickoffs):
                    continue
                for trend in record["trends"]:
                    name = trend.get("name")
                    if not isinstance(name, str) or not candidate_pattern.search(name):
                        continue
                    key = normalized_key(name)
                    if key:
                        candidates.setdefault(key, name.strip())
    return candidates


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=PROJECT_ROOT / "data/raw")
    parser.add_argument("--fixtures", type=Path, default=PROJECT_ROOT / "pilot/fixtures.json")
    parser.add_argument("--output", type=Path,
                        default=PROJECT_ROOT / "outputs/selim_pilot_blind_audit.csv")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--sample-size", type=int, default=DEFAULT_SAMPLE_SIZE)
    args = parser.parse_args()
    if args.sample_size < 1:
        raise SystemExit("--sample-size must be positive")

    matches = load_pilot_matches(args.fixtures)
    pool = collect_candidates(args.raw_dir, matches)
    if not pool:
        raise ValueError("No football-like candidate trend names found in May pilot windows")

    exposed_keys = {normalized_key(value) for value in PREVIOUSLY_EXPOSED_LABELS}
    excluded = {key for key in pool if key in exposed_keys}
    eligible_pool = {key: value for key, value in pool.items() if key not in exposed_keys}
    if not eligible_pool:
        raise ValueError("No unseen candidate names remain after excluding prior calibration examples")

    keys = sorted(eligible_pool)
    sample_size = min(args.sample_size, len(keys))
    selected = random.Random(args.seed).sample(keys, sample_size)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["case_id", "trend_label", "selim_class", "fixture_if_A", "reason"])
        for index, key in enumerate(selected, start=1):
            writer.writerow([f"P{index:02d}", eligible_pool[key], "", "", ""])

    sample_text = "\n".join(f"P{i:02d}\t{eligible_pool[key]}" for i, key in enumerate(selected, start=1))
    digest = hashlib.sha256(sample_text.encode("utf-8")).hexdigest()
    fixture_tag_keys = {normalized_key(tag) for _, tag, _ in matches}
    metadata = {
        "source": "May 2023 discovery pilot only",
        "regions_read": list(PILOT_REGIONS),
        "pilot_fixtures": len(matches),
        "candidate_filter": "pilot fixture tags, Fenerbahce/team-name, or common abbreviation strings",
        "unique_candidate_pool": len(pool),
        "prior_calibration_names_excluded": len(excluded),
        "eligible_unseen_candidate_pool": len(eligible_pool),
        "selected_unique_names": sample_size,
        "selection_probability_per_eligible_unique_name": sample_size / len(eligible_pool),
        "pilot_fixture_tags_in_candidate_pool": sum(key in pool for key in fixture_tag_keys),
        "pilot_fixture_tags_in_sample": sum(key in selected for key in fixture_tag_keys),
        "seed": args.seed,
        "names_sha256": digest,
        "hidden_fields": ["region", "timestamp", "phase", "visibility outcome"],
        "interpretation": "targeted semantic review only; not an accuracy or prevalence estimate",
        "held_out_main_archives_read": False,
    }
    metadata_path = args.output.with_suffix(".metadata.json")
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "metadata": str(metadata_path),
        "pilot_regions_read": len(PILOT_REGIONS),
        "candidate_pool_size": len(pool),
        "sample_size": sample_size,
        "held_out_main_archives_read": False,
        "trend_names_printed": False,
    }, indent=2))


if __name__ == "__main__":
    main()

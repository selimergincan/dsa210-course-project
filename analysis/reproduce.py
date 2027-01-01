"""Rebuild results in scratch space without modifying any published output.

python analysis/reproduce.py         # offline from committed ranks and paired tables
python analysis/reproduce.py --raw   # 78 local archives and Node.js, no network
"""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from audit_context import per_fixture
from audit_cities import valid_pairs
from audit_primary import OUT, ROOT, check, read_csv
from run_analysis import write_csv


def compare(root, files):
    differences = []
    for path in files:
        target, original = root / path, ROOT / path
        if (not target.is_file() or not original.is_file() or
                target.read_bytes().replace(b"\r\n", b"\n") !=
                original.read_bytes().replace(b"\r\n", b"\n")):
            differences.append(str(path))
    check(not differences, "Missing or changed outputs: " + ", ".join(differences))
    print(f"Reproduced {len(files)} files, ignoring CRLF vs LF only.")


def copy_inputs(root, files):
    for relative in files:
        target = root / relative
        target.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(ROOT / relative, target)


def rebuild(root, raw):
    def run(*command):
        print("Running", *command[1:], flush=True)
        proc = subprocess.run(command, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if proc.returncode:
            raise RuntimeError(proc.stdout.decode("utf8", errors="replace"))
        return proc.stdout

    def stage(name):
        run(sys.executable, "-X", "utf8", "-B", f"analysis/{name}.py")

    copy_inputs(root, [p.relative_to(ROOT) for p in (ROOT / "analysis").glob("*.py")])
    copy_inputs(root, ["extension/fixtures.csv"])
    (root / "outputs").mkdir()
    (root / "docs").mkdir()
    if raw:
        check(shutil.which("node") is not None, "The supplementary source-timing check needs Node.js")
        sources = list((ROOT / "data/raw").glob("*.jsons.gz"))
        check(len(sources) == 78, "Run python analysis/download_data.py first")
        copy_inputs(root, [p.relative_to(ROOT) for p in sources] + [
            "data/dataverse_manifest.csv", "data/fixtures_2023_h1.csv", "data/match_labels.csv",
            "pilot/fixtures.json", "pilot/audit_pairing.py", "analysis/audit_label_source_timing.cjs"])
        for name in ("verify_data", "preflight_coverage", "run_analysis", "summarize_visibility",
                     "audit_equal_depth", "build_explorer_data", "audit_depth_contrasts",
                     "audit_cities", "audit_timing", "audit_headline", "audit_transitions", "audit_primary",
                     "prepare_pilot_blind_audit"):
            stage(name)
        run("node", "analysis/audit_label_source_timing.cjs")
        stage("audit_context")
        stage("audit_followup")
        stage("audit_evenings")
        stage("audit_city_evenings")
        stage("audit_zero_overlap")
        stage("audit_clock")
        stage("audit_recovery")
        stage("audit_fixture_names")
        stage("audit_pilot_labels")
        # Keep the five method-development games separate from the 21 study games.
        pilot = run(sys.executable, "-X", "utf8", "-B", "pilot/audit_pairing.py", "data/raw")
        (root / "outputs/may_pairing_audit.csv").write_bytes(pilot)
        excluded = {"pre_analysis_versions.json", "selim_pilot_responses.csv",
                    "euroleague_calendar_screen.csv"}
        files = {p.relative_to(ROOT) for p in OUT.iterdir()
                 if p.suffix in {".csv", ".json", ".svg"} and p.name not in excluded}
        files.update(Path("docs") / f for f in ("data.js", "intervals.js", "timing.js", "names.js", "clock.js"))
        files.update(p.relative_to(root) for folder in ("docs", "outputs")
                     for p in (root / folder).iterdir() if p.is_file())
    else:
        copy_inputs(root, ["docs/data.js", "data/fixtures_2023_h1.csv", "data/match_labels.csv",
                           "outputs/paired_windows.csv", "outputs/timing_brackets.csv",
                           "outputs/visibility_by_city_fixture_phase.csv", "outputs/overall_summary.csv",
                           "outputs/fixture_phase_summary.csv", "outputs/equal_depth_audit.csv",
                           "outputs/fixture_name_ranks.csv", "outputs/neighbour_recovery.csv",
                           "outputs/followup_pairs.csv", "outputs/evening_pairs.csv",
                           "outputs/city_evening_bins.csv", "outputs/zero_overlap_lists.csv",
                           "outputs/clock_snapshots.csv"])
        stage("audit_depth_contrasts")
        stage("audit_cities")
        stage("audit_headline")
        stage("audit_transitions")
        for name in ("audit_fixture_names", "audit_recovery", "audit_followup", "audit_evenings",
                     "audit_city_evenings", "audit_zero_overlap", "audit_clock"):
            run(sys.executable, "-X", "utf8", "-B", f"analysis/{name}.py", "--offline")
        pairs = valid_pairs(read_csv(OUT / "paired_windows.csv"),
                            read_csv(OUT / "visibility_by_city_fixture_phase.csv"))
        write_csv(root / "outputs/headline_by_fixture.csv", per_fixture(pairs))
        files = {Path("outputs") / f for f in ("depth_contrasts.csv", "depth_by_fixture.csv",
                 "cutoff_profile.csv", "city_influence.csv", "headline_by_fixture.csv", "headline_pairs.csv",
                 "top20_transitions.csv", "fixture_names.csv", "fixture_name_pairs.csv",
                 "name_by_phase.csv", "neighbour_recovery_summary.csv",
                 "followup_summary.csv", "evening_summary.csv",
                 "city_evening_pairs.csv", "city_evening_summary.csv",
                 "zero_overlap_parts.csv", "zero_overlap_summary.csv")}
        files.update([Path("docs/intervals.js"), Path("docs/names.js")])
    for name in ("audit_visibility_parts", "audit_city_blocks", "build_clock_data"):
        stage(name)
    files.update(Path("outputs") / f for f in (
        "clock_bins.csv", "clock_sweep.csv", "city_blocks.csv", "city_half_hours.csv",
        "city_endpoints.csv", "visibility_parts.csv"))
    files.add(Path("docs/clock.js"))
    compare(root, sorted(files))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", action="store_true", help="Rebuild from local raw files")
    args = parser.parse_args()
    fingerprints = json.loads((OUT / "pre_analysis_versions.json").read_bytes())
    check(len(fingerprints) == 4, "Incomplete pre-analysis record")
    for item in fingerprints:
        digest = hashlib.sha256((ROOT / item["File"]).read_bytes()).hexdigest()
        check(digest == item["Hash"].lower(), f"Fingerprint changed: {item['File']}")
    print("Four design fingerprints match.", flush=True)
    with tempfile.TemporaryDirectory(prefix="matchday-") as temp:
        rebuild(Path(temp), args.raw)


if __name__ == "__main__":
    main()

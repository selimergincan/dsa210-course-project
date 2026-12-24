"""Download the pinned #Secim2023 files listed in the project manifest."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Callable, Mapping


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BASE_URL = "https://dataverse.harvard.edu"
REQUIRED_COLUMNS = {
    "file_name",
    "file_id",
    "bytes",
    "checksum_type",
    "checksum",
    "dataverse_version",
}
CHUNK_SIZE = 1024 * 1024
USER_AGENT = "dsa210-course-project/1.0 (Dataverse archival download)"
RETRYABLE_HTTP_CODES = {408, 425, 429, 500, 502, 503, 504}


def load_manifest(path: Path) -> list[dict[str, str]]:
    """Read and validate safe filenames and checksum metadata before download."""
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None or not REQUIRED_COLUMNS.issubset(reader.fieldnames):
            raise ValueError(f"Manifest must contain columns: {sorted(REQUIRED_COLUMNS)}")
        rows = list(reader)

    if len(rows) != 78:
        raise ValueError(f"Expected 78 manifest records, found {len(rows)}")
    filenames: set[str] = set()
    file_ids: set[str] = set()
    for row in rows:
        filename = row["file_name"]
        file_id = row["file_id"]
        if (
            not filename
            or Path(filename).name != filename
            or "/" in filename
            or "\\" in filename
            or not filename.endswith(".jsons.gz")
        ):
            raise ValueError(f"Unsafe or unexpected manifest filename: {filename!r}")
        if not file_id.isdigit():
            raise ValueError(f"Dataverse file ID must be numeric: {file_id!r}")
        if filename in filenames or file_id in file_ids:
            raise ValueError("Manifest contains a duplicate filename or Dataverse file ID")
        filenames.add(filename)
        file_ids.add(file_id)
        try:
            size = int(row["bytes"])
            digest = hashlib.new(row["checksum_type"].lower())
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Invalid size or checksum type for {filename}") from exc
        if size <= 0 or not row["checksum"].strip():
            raise ValueError(f"Invalid expected size or checksum for {filename}")
        if len(row["checksum"].strip()) != digest.digest_size * 2:
            raise ValueError(f"Checksum length does not match its type for {filename}")
    return rows


def verified_file(path: Path, row: Mapping[str, str]) -> bool:
    """Return whether an existing file matches its manifest size and digest."""
    if not path.is_file() or path.stat().st_size != int(row["bytes"]):
        return False
    digest = hashlib.new(row["checksum_type"].lower())
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest().lower() == row["checksum"].strip().lower()


def download_file(
    row: Mapping[str, str],
    output_dir: Path,
    base_url: str = DEFAULT_BASE_URL,
    timeout: int = 60,
    retries: int = 3,
    urlopen_fn: Callable | None = None,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> str:
    """Download one file atomically; never replace it with an unverified response."""
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / row["file_name"]
    if verified_file(destination, row):
        return "skipped"

    opener = urlopen_fn or urllib.request.urlopen
    url = f"{base_url.rstrip('/')}/api/access/datafile/{row['file_id']}"
    expected_size = int(row["bytes"])
    expected_digest = row["checksum"].strip().lower()
    algorithm = row["checksum_type"].lower()

    for attempt in range(1, retries + 1):
        file_descriptor, temporary_name = tempfile.mkstemp(
            prefix=f".{destination.name}.", suffix=".part", dir=output_dir
        )
        os.close(file_descriptor)
        temporary_path = Path(temporary_name)
        try:
            request = urllib.request.Request(
                url,
                headers={"User-Agent": USER_AGENT, "Accept": "application/octet-stream"},
            )
            digest = hashlib.new(algorithm)
            byte_count = 0
            with opener(request, timeout=timeout) as response, temporary_path.open("wb") as target:
                # Maintenance redirects can return an HTML page with HTTP 200.
                media_type = getattr(response, "headers", {}).get("Content-Type", "")
                if media_type.partition(";")[0].strip().lower() in {"text/html", "application/xhtml+xml"}:
                    page = urllib.parse.urlsplit(getattr(response, "url", url))
                    raise urllib.error.URLError(
                        f"Expected an archive but received HTML from {page.hostname}{page.path}. "
                        "Check repository availability and retry later."
                    )
                while True:
                    chunk = response.read(CHUNK_SIZE)
                    if not chunk:
                        break
                    target.write(chunk)
                    digest.update(chunk)
                    byte_count += len(chunk)

            actual_digest = digest.hexdigest().lower()
            if byte_count != expected_size or actual_digest != expected_digest:
                raise ValueError(
                    f"Verification failed for {destination.name}: "
                    f"bytes {byte_count}/{expected_size}, "
                    f"{algorithm} {actual_digest}/{expected_digest}"
                )
            os.replace(temporary_path, destination)
            return "downloaded"
        except urllib.error.HTTPError as exc:
            temporary_path.unlink(missing_ok=True)
            if exc.code not in RETRYABLE_HTTP_CODES or attempt == retries:
                raise
            delay = min(2 ** (attempt - 1), 8)
            sleep_fn(delay)
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as exc:
            temporary_path.unlink(missing_ok=True)
            if attempt == retries:
                raise RuntimeError(
                    f"Could not download {destination.name} after {retries} attempts: {exc}"
                ) from exc
            delay = min(2 ** (attempt - 1), 8)
            sleep_fn(delay)
        except Exception:
            temporary_path.unlink(missing_ok=True)
            raise

    raise RuntimeError(f"Download retries exhausted for {destination.name}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest", type=Path, default=PROJECT_ROOT / "data/dataverse_manifest.csv"
    )
    parser.add_argument("--output-dir", type=Path, default=PROJECT_ROOT / "data/raw")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--retries", type=int, default=3)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.timeout < 1 or args.retries < 1:
        raise SystemExit("--timeout and --retries must be positive")
    rows = load_manifest(args.manifest)
    counts = {"downloaded": 0, "skipped": 0}
    for index, row in enumerate(rows, start=1):
        status = download_file(
            row,
            args.output_dir,
            base_url=args.base_url,
            timeout=args.timeout,
            retries=args.retries,
        )
        counts[status] += 1
        print(f"[{index}/{len(rows)}] {status}: {row['file_name']}")
    print(json.dumps(counts, indent=2))
    print("Next: run analysis/verify_data.py to check all checksums and gzip streams.")


if __name__ == "__main__":
    main()

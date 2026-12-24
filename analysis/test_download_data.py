from __future__ import annotations

import csv
import hashlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from download_data import download_file, load_manifest, verified_file


def manifest_row(name: str, body: bytes, file_id: str = "42") -> dict[str, str]:
    return {
        "file_name": name,
        "file_id": file_id,
        "bytes": str(len(body)),
        "checksum_type": "MD5",
        "checksum": hashlib.md5(body).hexdigest(),
        "dataverse_version": "8.0",
    }


class DownloadDataTests(unittest.TestCase):
    def test_download_verifies_and_atomically_saves_file(self):
        body = b"compressed archive bytes"
        row = manifest_row("Turkey_2023-01.jsons.gz", body)
        with tempfile.TemporaryDirectory() as directory:
            opener = Mock(return_value=io.BytesIO(body))
            result = download_file(
                row,
                Path(directory),
                urlopen_fn=opener,
                sleep_fn=lambda _: None,
            )
            destination = Path(directory) / row["file_name"]
            self.assertEqual(result, "downloaded")
            self.assertEqual(destination.read_bytes(), body)
            self.assertTrue(verified_file(destination, row))
            self.assertIn("/api/access/datafile/42", opener.call_args.args[0].full_url)

    def test_verified_existing_file_is_skipped_without_network(self):
        body = b"already downloaded"
        row = manifest_row("Turkey_2023-01.jsons.gz", body)
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / row["file_name"]
            destination.write_bytes(body)
            opener = Mock()
            self.assertEqual(
                download_file(row, Path(directory), urlopen_fn=opener), "skipped"
            )
            opener.assert_not_called()

    def test_html_redirect_retries_and_preserves_existing_file(self):
        row = manifest_row("Turkey_2023-01.jsons.gz", b"expected")
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / row["file_name"]
            destination.write_bytes(b"previous copy")
            responses = [io.BytesIO(b"<html>Maintenance</html>") for _ in range(2)]
            for response in responses:
                response.headers = {"Content-Type": "text/html; charset=utf-8"}
                response.url = "https://support.example.org/status?token=private"
            delay = Mock()
            with self.assertRaisesRegex(RuntimeError, "HTML from support.example.org/status") as error:
                download_file(row, Path(directory), retries=2,
                              urlopen_fn=Mock(side_effect=responses), sleep_fn=delay)
            delay.assert_called_once_with(1)
            self.assertNotIn("private", str(error.exception))
            self.assertEqual(destination.read_bytes(), b"previous copy")
            self.assertEqual(list(Path(directory).glob("*.part")), [])

    def test_retry_after_temporary_html_page_accepts_verified_archive(self):
        body = b"expected archive"
        row = manifest_row("Turkey_2023-01.jsons.gz", body)
        page = io.BytesIO(b"<html>Try again shortly</html>")
        page.headers = {"Content-Type": "TEXT/HTML"}
        archive = io.BytesIO(body)
        archive.headers = {"Content-Type": "application/octet-stream"}
        with tempfile.TemporaryDirectory() as directory:
            result = download_file(row, Path(directory), retries=2,
                                   urlopen_fn=Mock(side_effect=[page, archive]), sleep_fn=Mock())
            self.assertEqual(result, "downloaded")
            self.assertTrue(verified_file(Path(directory) / row["file_name"], row))

    def test_bad_download_does_not_replace_existing_file(self):
        expected = b"expected"
        row = manifest_row("Turkey_2023-01.jsons.gz", expected)
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / row["file_name"]
            original = b"previous local copy"
            destination.write_bytes(original)
            with self.assertRaisesRegex(ValueError, "Verification failed"):
                download_file(
                    row,
                    Path(directory),
                    urlopen_fn=Mock(return_value=io.BytesIO(b"wrong response")),
                )
            self.assertEqual(destination.read_bytes(), original)
            self.assertEqual(list(Path(directory).glob("*.part")), [])

    def test_manifest_rejects_path_traversal_and_duplicate_ids(self):
        body = b"sample"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.csv"
            columns = list(manifest_row("safe.jsons.gz", body))
            unsafe = manifest_row("../escape.jsons.gz", body)
            with path.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=columns)
                writer.writeheader()
                writer.writerows([unsafe] * 78)
            with self.assertRaisesRegex(ValueError, "Unsafe"):
                load_manifest(path)


if __name__ == "__main__":
    unittest.main()

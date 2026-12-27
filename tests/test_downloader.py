"""Tests for CricsheetDownloader temp directory handling."""

import io
import zipfile
from pathlib import Path

import pytest

from cricketlogic.downloader import CricsheetDownloader

SAMPLE = Path(__file__).parent / "sample_match.yaml"


class FakeResponse:
    def __init__(self, payload: bytes):
        self._payload = payload
        self.headers = {"content-length": str(len(payload))}

    def raise_for_status(self):
        pass

    def iter_content(self, chunk_size=8192):
        yield self._payload


def make_zip() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.write(SAMPLE, arcname="1234.yaml")
    return buffer.getvalue()


def test_caller_temp_dir_files_survive_download(tmp_path, monkeypatch):
    keep = tmp_path / "keep.txt"
    keep.write_text("do not delete")

    downloader = CricsheetDownloader(db_path=str(tmp_path / "test.duckdb"))
    monkeypatch.setattr(
        downloader.session, "get", lambda url, stream=True: FakeResponse(make_zip())
    )

    ingested = downloader._download_and_ingest(
        "https://example.invalid/matches.zip", temp_dir=str(tmp_path)
    )

    assert ingested == 1
    assert keep.read_text() == "do not delete"
    # Only the database and the caller's file remain; the work dir is gone.
    assert sorted(p.name for p in tmp_path.iterdir()) == ["keep.txt", "test.duckdb"]


def test_caller_temp_dir_survives_bad_zip(tmp_path, monkeypatch):
    keep = tmp_path / "keep.txt"
    keep.write_text("do not delete")
    downloader = CricsheetDownloader(db_path=str(tmp_path / "test.duckdb"))
    monkeypatch.setattr(
        downloader.session, "get", lambda url, stream=True: FakeResponse(b"not a ZIP")
    )

    with pytest.raises(zipfile.BadZipFile):
        downloader._download_and_ingest(
            "https://example.invalid/matches.zip", temp_dir=str(tmp_path)
        )

    assert keep.read_text() == "do not delete"
    assert list(tmp_path.iterdir()) == [keep]

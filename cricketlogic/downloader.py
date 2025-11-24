"""
Cricsheet.org downloader module for automatically downloading and updating match data.
"""
import os
import tempfile
import zipfile
from pathlib import Path
from typing import List, Optional
import requests
from cricketlogic.core import CricketDB


BASE_URL = "https://cricsheet.org/downloads"


class CricsheetDownloader:
    """Downloads and processes cricket match data from cricsheet.org."""

    def __init__(self, db_path: str = "cricket.duckdb"):
        self.db_path = db_path
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "CricketLogic/0.1.0 (Cricket Data Warehouse)"
        })

    def download_all_matches(
        self,
        format: str = "yaml",
        temp_dir: Optional[str] = None
    ) -> int:
        """
        Download all available matches and ingest into database.

        Args:
            format: File format to download ('yaml' or 'json')
            temp_dir: Temporary directory for downloads (default: system temp)

        Returns:
            Number of matches ingested
        """
        if format.lower() == "json":
            url = f"{BASE_URL}/all_json.zip"
        elif format.lower() == "yaml":
            url = f"{BASE_URL}/all.zip"
        else:
            raise ValueError(f"Unsupported format: {format}. Use 'yaml' or 'json'.")

        print(f"Downloading all matches from {url}...")
        return self._download_and_ingest(url, temp_dir)

    def download_recent_matches(
        self,
        days: int = 7,
        format: str = "yaml",
        temp_dir: Optional[str] = None
    ) -> int:
        """
        Download recently added matches and ingest into database.

        Args:
            days: Number of days to look back (2, 7, or 30)
            format: File format to download ('yaml' or 'json')
            temp_dir: Temporary directory for downloads (default: system temp)

        Returns:
            Number of matches ingested
        """
        if days not in [2, 7, 30]:
            raise ValueError(f"Days must be 2, 7, or 30. Got: {days}")

        if format.lower() == "json":
            url = f"{BASE_URL}/recently_added_{days}_json.zip"
        elif format.lower() == "yaml":
            url = f"{BASE_URL}/recently_added_{days}.zip"
        else:
            raise ValueError(f"Unsupported format: {format}. Use 'yaml' or 'json'.")

        print(f"Downloading matches from last {days} days from {url}...")
        return self._download_and_ingest(url, temp_dir)

    def download_by_match_type(
        self,
        match_type: str,
        format: str = "yaml",
        temp_dir: Optional[str] = None
    ) -> int:
        """
        Download matches by type (test, odi, t20, etc.) and ingest into database.

        Args:
            match_type: Type of matches ('test', 'odi', 't20', 'itt20', etc.)
            format: File format to download ('yaml' or 'json')
            temp_dir: Temporary directory for downloads (default: system temp)

        Returns:
            Number of matches ingested
        """
        match_type_normalized = match_type.lower().replace(" ", "")

        if format.lower() == "json":
            url = f"{BASE_URL}/{match_type_normalized}_json.zip"
        elif format.lower() == "yaml":
            url = f"{BASE_URL}/{match_type_normalized}.zip"
        else:
            raise ValueError(f"Unsupported format: {format}. Use 'yaml' or 'json'.")

        print(f"Downloading {match_type} matches from {url}...")
        return self._download_and_ingest(url, temp_dir)

    def download_by_competition(
        self,
        competition: str,
        format: str = "yaml",
        temp_dir: Optional[str] = None
    ) -> int:
        """
        Download matches by competition (ipl, bbl, psl, etc.) and ingest into database.

        Args:
            competition: Competition identifier (e.g., 'ipl', 'bbl', 'psl')
            format: File format to download ('yaml' or 'json')
            temp_dir: Temporary directory for downloads (default: system temp)

        Returns:
            Number of matches ingested
        """
        competition_normalized = competition.lower().replace(" ", "_")

        if format.lower() == "json":
            url = f"{BASE_URL}/{competition_normalized}_json.zip"
        elif format.lower() == "yaml":
            url = f"{BASE_URL}/{competition_normalized}.zip"
        else:
            raise ValueError(f"Unsupported format: {format}. Use 'yaml' or 'json'.")

        print(f"Downloading {competition} matches from {url}...")
        return self._download_and_ingest(url, temp_dir)

    def auto_update(
        self,
        days: int = 7,
        format: str = "yaml"
    ) -> int:
        """
        Automatically update the database with recent matches.

        This is the recommended method for keeping your database up to date.
        It downloads only recent matches to minimize bandwidth usage.

        Args:
            days: Number of days to look back (2, 7, or 30, default: 7)
            format: File format to download ('yaml' or 'json')

        Returns:
            Number of new matches ingested
        """
        print(f"Auto-updating database with matches from last {days} days...")
        return self.download_recent_matches(days=days, format=format)

    def _download_and_ingest(
        self,
        url: str,
        temp_dir: Optional[str] = None
    ) -> int:
        """
        Download a ZIP file, extract it, and ingest matches into database.

        Args:
            url: URL to download from
            temp_dir: Temporary directory for extraction

        Returns:
            Number of matches ingested
        """
        # Create temp directory
        if temp_dir is None:
            temp_dir = tempfile.mkdtemp(prefix="cricsheet_")
        else:
            os.makedirs(temp_dir, exist_ok=True)

        temp_path = Path(temp_dir)
        zip_path = temp_path / "download.zip"
        extract_path = temp_path / "extracted"
        extract_path.mkdir(exist_ok=True)

        try:
            # Download the ZIP file
            print("Downloading...")
            response = self.session.get(url, stream=True)
            response.raise_for_status()

            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0

            with open(zip_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            percent = (downloaded / total_size) * 100
                            print(f"  Progress: {percent:.1f}% ({downloaded}/{total_size} bytes)", end='\r')

            print("\nDownload complete!")

            # Extract the ZIP file
            print("Extracting files...")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_path)

            # Count extracted files
            yaml_files = list(extract_path.glob("**/*.yaml"))
            json_files = list(extract_path.glob("**/*.json"))
            total_files = len(yaml_files) + len(json_files)

            print(f"Extracted {total_files} match files")

            # Ingest into database
            print("Ingesting into database...")
            db = CricketDB(self.db_path)
            try:
                matches_before = db.conn.execute("SELECT COUNT(*) FROM matches").fetchone()[0]
                db.ingest_directory(str(extract_path))
                matches_after = db.conn.execute("SELECT COUNT(*) FROM matches").fetchone()[0]
                new_matches = matches_after - matches_before

                print(f"Ingestion complete!")
                print(f"  Total matches in database: {matches_after}")
                print(f"  New matches added: {new_matches}")
                print(f"  Duplicates skipped: {total_files - new_matches}")

                return new_matches
            finally:
                db.close()

        except requests.exceptions.RequestException as e:
            print(f"Error downloading from {url}: {e}")
            raise
        except zipfile.BadZipFile as e:
            print(f"Error extracting ZIP file: {e}")
            raise
        except Exception as e:
            print(f"Error during ingestion: {e}")
            raise
        finally:
            # Cleanup temp files
            import shutil
            if temp_path.exists():
                shutil.rmtree(temp_path, ignore_errors=True)


def download_all_matches(
    db_path: str = "cricket.duckdb",
    format: str = "yaml"
) -> int:
    """
    Convenience function to download all matches.

    Args:
        db_path: Path to DuckDB database file
        format: File format to download ('yaml' or 'json')

    Returns:
        Number of matches ingested
    """
    downloader = CricsheetDownloader(db_path)
    return downloader.download_all_matches(format=format)


def auto_update(
    db_path: str = "cricket.duckdb",
    days: int = 7,
    format: str = "yaml"
) -> int:
    """
    Convenience function to auto-update database with recent matches.

    Args:
        db_path: Path to DuckDB database file
        days: Number of days to look back (2, 7, or 30)
        format: File format to download ('yaml' or 'json')

    Returns:
        Number of new matches ingested
    """
    downloader = CricsheetDownloader(db_path)
    return downloader.auto_update(days=days, format=format)

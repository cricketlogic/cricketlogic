"""
Cricsheet.org downloader module for automatically downloading and updating match data.
"""
import os
import shutil
import tempfile
import zipfile
from pathlib import Path
from typing import Optional

import requests

from cricketlogic.core import CricketDB


BASE_URL = "https://cricsheet.org/downloads"
REGISTRY_BASE_URL = "https://cricsheet.org/register"
ATTRIBUTION_NOTICE = (
    "Data from Cricsheet (https://cricsheet.org/), used under the "
    "Open Data Commons Attribution License. Attribute Cricsheet "
    "in anything you publish from this data."
)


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

    def download_player_registry(self) -> dict:
        """
        Download and ingest player registry data from cricsheet.org.

        Downloads people.csv and names.csv from the player registry and
        ingests them into the database.

        Returns:
            Dictionary with statistics about the ingestion
        """
        print("Downloading player registry from cricsheet.org...")

        temp_dir = tempfile.mkdtemp(prefix="cricsheet_registry_")
        temp_path = Path(temp_dir)

        try:
            # Download people.csv
            people_url = f"{REGISTRY_BASE_URL}/people.csv"
            people_path = temp_path / "people.csv"

            print(f"Downloading {people_url}...")
            response = self.session.get(people_url)
            response.raise_for_status()

            with open(people_path, 'wb') as f:
                f.write(response.content)

            print(f"Downloaded people.csv ({len(response.content)} bytes)")

            # Download names.csv
            names_url = f"{REGISTRY_BASE_URL}/names.csv"
            names_path = temp_path / "names.csv"

            print(f"Downloading {names_url}...")
            response = self.session.get(names_url)
            response.raise_for_status()

            with open(names_path, 'wb') as f:
                f.write(response.content)

            print(f"Downloaded names.csv ({len(response.content)} bytes)")

            # Ingest into database
            db = CricketDB(self.db_path)
            try:
                db.ingest_player_registry(str(people_path), str(names_path))

                # Get stats
                registry_count = db.conn.execute(
                    "SELECT COUNT(*) FROM player_registry"
                ).fetchone()[0]
                names_count = db.conn.execute(
                    "SELECT COUNT(*) FROM player_names"
                ).fetchone()[0]
                matched_count = db.conn.execute(
                    "SELECT COUNT(*) FROM players WHERE registry_identifier IS NOT NULL"
                ).fetchone()[0]
                total_players = db.conn.execute(
                    "SELECT COUNT(*) FROM players"
                ).fetchone()[0]

                print(ATTRIBUTION_NOTICE)
                return {
                    "registry_players": registry_count,
                    "name_variations": names_count,
                    "matched_players": matched_count,
                    "total_players": total_players
                }
            finally:
                db.close()

        except requests.exceptions.RequestException as e:
            print(f"Error downloading registry: {e}")
            raise
        except Exception as e:
            print(f"Error ingesting registry: {e}")
            raise
        finally:
            # Cleanup temp files
            if temp_path.exists():
                shutil.rmtree(temp_path, ignore_errors=True)

    def auto_update(
        self,
        days: int = 7,
        format: str = "yaml",
        include_registry: bool = True
    ) -> int:
        """
        Automatically update the database with recent matches and player registry.

        This is the recommended method for keeping your database up to date.
        It downloads only recent matches to minimize bandwidth usage.

        Args:
            days: Number of days to look back (2, 7, or 30, default: 7)
            format: File format to download ('yaml' or 'json')
            include_registry: Whether to update player registry (default: True)

        Returns:
            Number of new matches ingested
        """
        print(f"Auto-updating database with matches from last {days} days...")
        new_matches = self.download_recent_matches(days=days, format=format)

        if include_registry:
            print("\nUpdating player registry...")
            try:
                stats = self.download_player_registry()
                print(f"Registry updated: {stats['registry_players']} players, "
                      f"{stats['matched_players']}/{stats['total_players']} matched")
            except Exception as e:
                print(f"Warning: Failed to update player registry: {e}")

        return new_matches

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
                print(ATTRIBUTION_NOTICE)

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
            if temp_path.exists():
                shutil.rmtree(temp_path, ignore_errors=True)

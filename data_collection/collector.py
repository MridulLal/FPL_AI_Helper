"""Sample Data Collection Agent for FPL_AI_Helper

This module provides a small, extendable DataCollector that downloads
public Fantasy Premier League (FPL) data (bootstrap/static, fixtures,
player histories) and saves them locally for downstream agents.

It is intentionally simple and robust: requests with retries, JSON
save/load helpers, and a small CLI-friendly runner.
"""

import os
import json
import time
import logging
from typing import Any, Dict, Optional, List

import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    import pandas as pd
except Exception:
    pd = None

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


class DataCollector:
    """Production-ready Data Collector for FPL public endpoints.

    Features:
    - Fetch bootstrap, fixtures, and per-player histories.
    - Concurrent fetching for player histories with a configurable worker pool.
    - Local caching (skips fetching if file exists unless `force=True`).
    - Simple CSV export of players table.

    Contract (small):
    - Inputs: none for top-level endpoints; player_id for individual history fetch
    - Outputs: JSON files under out_dir and optional CSV exports
    - Error modes: network errors are retried per-request; per-player failures are logged and skipped
    """

    BASE_URL = "https://fantasy.premierleague.com/api"

    def __init__(self, out_dir: str = "data/raw", session: Optional[requests.Session] = None) -> None:
        self.out_dir = os.path.abspath(out_dir)
        os.makedirs(self.out_dir, exist_ok=True)
        self.session = session or requests.Session()
        self.session.headers.update({"User-Agent": "FPL_AI_Helper/1.0 (+https://github.com/)"})

    def _get(self, path: str, max_retries: int = 3, backoff: float = 1.0) -> Dict[str, Any]:
        url = f"{self.BASE_URL}{path}"
        last_exc = None
        for attempt in range(1, max_retries + 1):
            try:
                logging.debug("GET %s (attempt %d)", url, attempt)
                r = self.session.get(url, timeout=15)
                r.raise_for_status()
                return r.json()
            except Exception as e:
                last_exc = e
                logging.warning("Request failed for %s (attempt %d): %s", url, attempt, e)
                if attempt == max_retries:
                    logging.error("Max retries reached for %s", url)
                    raise
                time.sleep(backoff * attempt)
        raise last_exc

    def _save_json(self, payload: Any, filename: str) -> str:
        path = os.path.join(self.out_dir, filename)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        logging.info("Saved %s", path)
        return path

    def load_json(self, filename: str) -> Any:
        path = os.path.join(self.out_dir, filename)
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def fetch_bootstrap(self, force: bool = False) -> Dict[str, Any]:
        """Fetch /api/bootstrap-static/ and save as `bootstrap-static.json`.

        If the file exists and `force` is False, load and return the cached file.
        """
        filename = "bootstrap-static.json"
        path = os.path.join(self.out_dir, filename)
        if os.path.exists(path) and not force:
            logging.info("Using cached %s", path)
            return self.load_json(filename)
        data = self._get("/bootstrap-static/")
        self._save_json(data, filename)
        return data

    def fetch_fixtures(self, force: bool = False) -> List[Dict[str, Any]]:
        filename = "fixtures.json"
        path = os.path.join(self.out_dir, filename)
        if os.path.exists(path) and not force:
            logging.info("Using cached %s", path)
            return self.load_json(filename)
        data = self._get("/fixtures/")
        self._save_json(data, filename)
        return data

    def fetch_player_history(self, player_id: int, force: bool = False) -> Optional[Dict[str, Any]]:
        """Fetch /api/element-summary/{id}/ and save as `player_{id}_history.json`.

        If the file exists and `force` is False, return the cached file.
        On network failure, log and return None.
        """
        filename = f"player_{player_id}_history.json"
        path = os.path.join(self.out_dir, filename)
        if os.path.exists(path) and not force:
            logging.debug("Using cached player history %s", path)
            return self.load_json(filename)
        try:
            data = self._get(f"/element-summary/{player_id}/")
            self._save_json(data, filename)
            return data
        except Exception:
            logging.exception("Failed to fetch history for player %s", player_id)
            return None

    def fetch_all_player_histories(self, force: bool = False, max_workers: int = 8, sleep_between: float = 0.05) -> int:
        """Fetch histories for all players listed in bootstrap-static.

        Returns the number of successful fetches.
        """
        bootstrap = self.fetch_bootstrap(force=force)
        elements = bootstrap.get("elements", [])
        player_ids = [int(e.get("id")) for e in elements if e.get("id") is not None]

        success = 0
        logging.info("Fetching %d player histories with %d workers", len(player_ids), max_workers)
        with ThreadPoolExecutor(max_workers=max_workers) as ex:
            futures = {ex.submit(self.fetch_player_history, pid, force): pid for pid in player_ids}
            for fut in as_completed(futures):
                pid = futures[fut]
                try:
                    res = fut.result()
                    if res is not None:
                        success += 1
                except Exception:
                    logging.exception("Unhandled error fetching player %s", pid)
                time.sleep(sleep_between)

        logging.info("Completed fetching player histories: %d/%d succeeded", success, len(player_ids))
        return success

    def export_players_csv(self, csv_path: Optional[str] = None) -> str:
        """Export a flat CSV of players from the saved bootstrap-static.json.

        Requires `pandas`. If pandas is not available, falls back to a simple CSV writer.
        Returns the path to the CSV file.
        """
        bootstrap = self.fetch_bootstrap(force=False)
        players = bootstrap.get("elements", [])
        csv_path = csv_path or os.path.join(self.out_dir, "players.csv")

        if pd is not None:
            df = pd.DataFrame(players)
            # pick common useful fields if present
            cols = [c for c in ["id", "first_name", "second_name", "web_name", "team", "element_type", "now_cost", "total_points"] if c in df.columns]
            df.to_csv(csv_path, columns=cols, index=False)
        else:
            # Simple fallback
            import csv
            if players:
                keys = sorted({k for p in players for k in p.keys()})
            else:
                keys = []
            with open(csv_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                for p in players:
                    writer.writerow(p)

        logging.info("Exported players CSV to %s", csv_path)
        return csv_path


def _parse_args():
    import argparse

    p = argparse.ArgumentParser(description="FPL Data Collector")
    p.add_argument("--out-dir", default="data/raw", help="Directory to save collected JSON files")
    p.add_argument("--force", action="store_true", help="Force refetching even if cached files exist")
    p.add_argument("--workers", type=int, default=8, help="Number of parallel workers for player history fetch")
    p.add_argument("--action", choices=["bootstrap", "fixtures", "players", "players_csv", "all"], default="all", help="Action to perform")
    return p.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    collector = DataCollector(out_dir=args.out_dir)

    try:
        if args.action in ("bootstrap", "all"):
            collector.fetch_bootstrap(force=args.force)
        if args.action in ("fixtures", "all"):
            collector.fetch_fixtures(force=args.force)
        if args.action in ("players", "all"):
            collector.fetch_all_player_histories(force=args.force, max_workers=args.workers)
        if args.action in ("players_csv", "all"):
            collector.export_players_csv()
    except Exception:
        logging.exception("Data collection encountered an error")

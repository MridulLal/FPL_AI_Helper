"""Small runner to demonstrate the DataCollector usage.

Run in PowerShell:
python .\run_collector.py

It will attempt to fetch live data; if offline, use the included sample JSON
under `sample_data/`.
"""

from data_collection.collector import DataCollector
import logging

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    collector = DataCollector(out_dir="data/raw")
    try:
        collector.fetch_bootstrap()
        collector.fetch_fixtures()
        # example: fetch one player's history if you know the id (e.g., 1)
        # collector.fetch_player_history(1)
    except Exception:
        logging.exception("Live collection failed; please check your network or use sample data.")
        print("Failed to fetch live data. See data_collection/sources.md for guidance and data/raw/ for saved files.")

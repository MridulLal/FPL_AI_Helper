FPL_AI_Helper — Sample Data Collection Agent

What I added
- `data_collection/collector.py` — minimal, extendable DataCollector that fetches FPL public endpoints and saves JSON to `data/raw/`.
- `data_collection/sources.md` — documentation of recommended data sources and how they help prediction.
- `run_collector.py` — small runner script.
- `requirements.txt` — minimal dependencies.

How to run (Windows PowerShell)

1. Create a venv and install dependencies:

python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt

2. Run the collector:

python .\run_collector.py

Notes
- The collector uses the public FPL API. If you plan to add scraping or third-party APIs, follow their robots.txt and terms.
- Next steps: add schedulers, incremental delta downloads, a simple feature extractor that saves CSV, and tests that mock network calls.

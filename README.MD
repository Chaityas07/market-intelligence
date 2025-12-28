## Overview
This project collects real-time Indian stock market discussions from Twitter/X
using browser automation. It is designed to be crash-safe, resumable, and
rate-limit aware, producing analytics-ready datasets for downstream analysis.

## Features
- Real-time scraping without paid APIs
- 24-hour rolling data window
- Timestamp-based resume checkpoints
- JSONL write-ahead logging
- Parquet output for analytics
- Graceful handling of rate limits and UI-based failures

## Architecture
The system follows a streaming ingestion model:

Selenium Browser → Scraper → JSONL → Parquet

See docs/architecture.md for details.

## Requirements

- Python **3.11+**
- Google Chrome (latest stable)
- ChromeDriver managed automatically by Selenium

Tested on:
- Python 3.11
- Windows
## Setup & Run

```bash
pip install -r requirements.txt
python main.py

# First run requires manual login to Twitter/X in the opened browser
# with headless mode disabled (HEADLESS = False in utils/constants.py).
# Headless mode can be enabled via configuration after the initial login.


```
Cookies will be saved for subsequent runs.

## Sample Data

Sample output data is included to demonstrate the end-to-end pipeline:

- Raw tweet data (JSONL):
  `data/raw/`

- Processed analytical data (Parquet):
  `data/processed/`

Data is partitioned by hashtag and date, based on the configured hashtags
in `utils/constants.py`.

Only a small subset of records is included for demonstration purposes.


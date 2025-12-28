## Architecture Overview

The system is built as a streaming ingestion pipeline designed for reliability
over raw throughput.

Key design choices:
- Selenium for dynamic content handling
- JSONL as write-ahead log to prevent data loss
- Timestamp-based checkpoints for resume safety
- Parquet for analytical workloads

Failure scenarios such as page crashes, empty timelines,
and rate-limit overlays are handled.

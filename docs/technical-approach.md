## High-Level Approach

The system uses browser automation to simulate normal user behavior,
collecting tweets via the live search interface.

Instead of focusing on raw scraping speed, the design prioritizes:
- Correctness over completeness
- Recoverability over throughput
- Observability over silent failures

A streaming-style ingestion model was chosen, where data is written
incrementally and converted into analytical formats only after successful
collection.



## System Architecture

The pipeline consists of four logical layers:

1. Browser Layer
   - Manages Chrome lifecycle,and session persistence.
   - Using Cookies to maintain logged-in state (first login required).

2. Scraping Layer
   - Navigates Twitter/X search timelines
   - Extracts structured tweet data from dynamic DOM elements
   - Handles UI-based failures (rate-limits, empty timelines, crashes)
   - Implements backoff and exit strategies to preserve account health
   - Ensures correctness by relying on timestamps over tweet IDs
   - Extract data like tweet ID, text, author, timestamp, metrics, etc.

3. Storage Layer
   - JSONL used as a write-ahead log
   - Parquet used for analytical workloads

4. State Management Layer
   - Timestamp-based checkpoints ensure resumability
   - Maintains a 24-hour rolling window of data collection
   - Ensures no data loss or duplication on restarts


## Reliability & Failure Handling

Several real-world failure scenarios were explicitly handled:

- Page crashes and "Something went wrong" overlays (Rate-limiting).
- Empty timelines due to backend throttling
- Network hiccups and partial page hydration
- Manual interruption or process crashes

The system exits gracefully when failures persist, preserving all
previously collected data and allowing clean resume on the next run.


## Rate Limiting & Ethical Scraping

The scraper avoids aggressive retry behavior and stops early when
repeated empty scrolls are detected.

Instead of sleeping for long cooldown periods, the system prioritizes:
- Early exit
- Partial data preservation
- Account safety

This approach minimizes platform impact and reduces the risk of bans.

## Future Improvements
- Multi-account rotation (for higher throughput)
- Kafka-based streaming ingestion
- Docker containerization for easier deployment
- Uploading datasets to cloud storage(S3)
- More robust error handling and alerting mechanisms (CloudWatch, email)


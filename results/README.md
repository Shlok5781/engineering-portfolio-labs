# Recorded validation results

These JSON files are snapshots of local benchmark runs, not guaranteed performance targets.

- `cloudscope.json`: proposal precision, recall, IoU and median runtime across 12 generated frames.
- `docatlas.json`: Recall@3, MRR@3 and latency for 20 authored questions.
- `eventflow.json`: ingestion and aggregation throughput using in-memory SQLite.
- `api-smoke.json`: HTTP interaction checks for all four local services.

Re-run the per-project benchmark commands in the lab READMEs to obtain fresh measurements. For the API checks, use `python api_smoke.py` from the repository root. The isolated smoke test was rerun successfully after the validation script was updated.

# PulseGrid · API reliability lab

A local FastAPI dashboard using asynchronous HTTP checks, concurrency limits, SQLite storage with indexed check history, recent uptime percentages and p95 request latency. The seed data is clearly synthetic. Register owned endpoints and run live checks on demand.

```sh
pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8001
python -m unittest -v
```

The three demo endpoints are served by the same app at port 8001. A cycle is serialized with an asyncio lock; probes inside the cycle run concurrently. Recent uptime is sample success rate, not continuous SLA uptime. Tests use HTTPX mock transport to simulate deterministic success/failure. SQLite is the tested storage, not PostgreSQL or Redis. Future work: secure endpoint allowlisting, persistent job scheduling, PostgreSQL/Redis and load testing. This application is for local use only; do not expose its URL registration endpoints to an untrusted network.

## Request flow

Register a monitor with `POST /api/monitors`, then trigger a probe cycle with `POST /api/check`. Each HTTP response or failure becomes a timestamped sample; `GET /api/monitors` returns recent history and summary statistics. The concurrency limit bounds the number of simultaneous network requests.

To explore failure handling locally, register an unused localhost port, trigger a check, and inspect the failed sample. Then compare the p95 and sample success rate after several cycles. Do not interpret the two metrics as a production SLA.

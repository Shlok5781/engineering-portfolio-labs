# Engineering Portfolio Labs

Four engineering prototypes focused on perception, service reliability, information retrieval and event processing. The implementations use standard open-source libraries and small, reproducible datasets.

| Lab | Focus | Local port | Status |
|---|---|---:|---|
| [CloudScope](cloudscope/) | LiDAR-like point-cloud clustering | 8000 | CPU demo tested |
| [PulseGrid](pulsegrid/) | Concurrent HTTP endpoint checks | 8001 | SQLite baseline tested |
| [DocAtlas](docatlas/) | BM25, latent semantic search, hybrid RRF | 8002 | Retrieval tested; Ollama optional |
| [EventFlow](eventflow/) | Event-time ingestion and aggregation | 8003 | SQLite baseline tested; Kafka/Spark optional |

## Quick start (macOS/Linux)

From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r cloudscope/requirements.txt -r pulsegrid/requirements.txt -r docatlas/requirements.txt -r eventflow/requirements.txt
cd cloudscope
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. For the other labs, change into their directory and use the port in the table. Keep PulseGrid on localhost; it accepts user-specified endpoint URLs and is not a hardened public service.

Run the core tests from the repository root:

```sh
for p in cloudscope pulsegrid docatlas eventflow; do (cd "$p" && python -m unittest -v); done
```

To smoke-test all four HTTP APIs, stop any running demo servers and execute `python api_smoke.py` from the repository root. The script starts isolated copies of the labs on ports 8000–8003; existing local databases remain unchanged.

## Reproducibility

The [results](results/) directory contains one recorded local execution of the benchmarks and API smoke checks. Runtime numbers depend on hardware, dependencies and workload; none are production-scale claims. CloudScope uses generated scenes, DocAtlas uses 10 authored passages and 20 questions, EventFlow benchmarks in-memory SQLite. PulseGrid's initial history is synthetic, while new checks perform real HTTP requests. No public website deployment is required.

## Development and learning notes

The initial implementations were generated with AI assistance from original designs, not copied or renamed from other repositories. Independent review and extension are recommended before representing the work as independently authored.

Before interviews, run each project and explain its architecture, test strategy, limitations and how you would improve it. The initial prototypes do not establish independent authorship or production expertise.

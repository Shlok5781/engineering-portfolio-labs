# EventFlow · event-time processing lab

Original synthetic event stream with idempotent SQLite ingestion, event-time windows, a simple lateness policy, category aggregation and a dashboard. In-memory benchmarks measure ingestion plus window aggregation, not network or disk throughput.

```sh
pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8003
python -m unittest -v
python -c 'from engine import benchmark; print(benchmark())'
```

Optional Kafka/PySpark example in integration/: start a Kafka broker, install integration requirements, use producer.py with KAFKA_BOOTSTRAP/KAFKA_TOPIC and run spark_job.py with the Kafka connector matching your Spark/Scala version (for Spark 3.5.3/Scala 2.12, e.g. spark-sql-kafka-0-10_2.12:3.5.3). The example reads events, validates schema, deduplicates within watermark and writes checkpointed Parquet. This optional integration was not executed here; no PostgreSQL sink is implemented. The local demo is fully independent of Kafka/Spark.

## Processing flow

Each incoming record carries an event ID and timestamp. The pipeline rejects duplicates, applies its event-time lateness policy and aggregates accepted events into fixed windows. Read the current state at `GET /api/summary` after triggering `POST /api/ingest?n=1000`.

For a follow-up experiment, create a fixture containing repeated IDs, out-of-order timestamps and events older than the allowed lateness threshold. Check accepted, duplicate and late counts before measuring throughput. Keep network, disk and in-memory benchmarks separate.

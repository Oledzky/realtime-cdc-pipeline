# Real-Time Data Platform — CDC Streaming Pipeline

An end-to-end, containerized data platform that simulates an e-commerce workload, captures database changes in real time (Change Data Capture), processes them with Apache Spark Structured Streaming, and archives them in a Data Lake in Delta Lake format.

## Architecture

```mermaid
flowchart LR
    GEN["Python Generator<br/>(order simulator)"] --> PG[("PostgreSQL<br/>transactional DB")]
    PG -- "CDC (WAL)" --> DBZ["Debezium<br/>Kafka Connect"]
    DBZ -- "Avro" --> KAFKA["Apache Kafka"]
    SR["Schema Registry"] -.-> DBZ
    SR -.-> SPARK
    KAFKA --> SPARK["Apache Spark<br/>Structured Streaming"]
    SPARK -- "Delta Lake" --> MINIO[("MinIO<br/>S3-compatible storage")]
```

1. **Source** — a Python script simulates live e-commerce transactions written to PostgreSQL.
2. **Ingestion (CDC)** — Debezium (Kafka Connect) captures row-level changes from the Postgres WAL and publishes them to Kafka as Avro messages.
3. **Processing** — Spark Structured Streaming consumes the CDC stream, deserializes Avro, and transforms the data.
4. **Storage** — processed data lands in MinIO (S3-compatible) as Delta Lake tables.

## Tech Stack

Docker & Docker Compose, PostgreSQL, Debezium (CDC), Apache Kafka + Zookeeper, Confluent Schema Registry (Avro), Apache Spark (Structured Streaming), Delta Lake, MinIO, Python.

## Getting Started

### Prerequisites

* Docker + Docker Compose
* Python 3.8+

### 1. Start the infrastructure

The `--build` flag builds a custom Kafka Connect image with the Debezium plugin.

```bash
docker-compose up -d --build
```

> The first run may take a few minutes. Give Kafka and Connect ~60 seconds after startup to become fully ready.

### 2. Set up the Python environment

```bash
pip install -r requirements.txt
```

### 3. Initialize source data

Creates the database tables and seeds them with initial data (CSV → Postgres):

```bash
cd scripts
python create_data.py
```

### 4. Create the MinIO bucket

Spark needs the target bucket to exist before writing.

1. Open `http://localhost:9001`
2. Log in (`minio_admin` / `minio_password` — local dev credentials from `docker-compose.yml`)
3. **Buckets → Create Bucket** → name it `warehouse`

### 5. Register the Debezium connector

Starts CDC tracking on the `users`, `products`, and `orders` tables:

```bash
python register_connector.py
```

### 6. Bootstrap Kafka topics

Run the generator briefly so Debezium creates the CDC topics:

```bash
python generator.py
cd ..
```

Let it run ~10–15 seconds (you'll see new-order messages), then stop it with `Ctrl+C`. This forces creation of the `dbserver1.public.orders` topic.

### 7. Launch the Spark streaming job

```bash
# Copy the job into the container
docker cp spark_jobs/processing.py spark-master:/opt/spark/processing.py

# Submit the job (as root, so dependencies can be downloaded)
docker exec -u 0 -it spark-master /opt/spark/bin/spark-submit \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1,org.apache.spark:spark-avro_2.12:3.5.1,io.delta:delta-spark_2.12:3.1.0,org.apache.hadoop:hadoop-aws:3.3.4 \
  /opt/spark/processing.py
```

### 8. Generate continuous traffic

In a new terminal, feed the running pipeline with live data:

```bash
cd scripts
python generator.py
```

## Verifying the Pipeline

1. Open MinIO at `http://localhost:9001`
2. Browse the `warehouse` bucket
3. You should see an `orders_delta` folder containing `.parquet` files and a `_delta_log` directory — the Delta Lake table produced by the streaming job.

## Project Structure

```
├── docker-compose.yml      # Full infrastructure definition
├── connect/
│   └── Dockerfile          # Kafka Connect image with the Debezium plugin
├── scripts/
│   ├── create_data.py      # Database initialization (CSV seed data)
│   ├── generator.py        # Live order simulator
│   ├── register_connector.py  # Debezium connector setup via REST API
│   ├── avro_consumer.py    # Test Kafka consumer (Avro)
│   └── debug_db.py         # DB connectivity debugging helper
├── spark_jobs/
│   └── processing.py       # Spark Structured Streaming job (Kafka → Delta/MinIO)
└── data/                   # Generated CSV seed files (users, products, orders)
```

## Notes

All credentials in this repository are local development defaults defined in `docker-compose.yml` — nothing here is used outside a local Docker environment.

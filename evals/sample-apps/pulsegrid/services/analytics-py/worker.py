"""Kafka consumer: roll readings into 5-minute buckets, archive the raw stream to S3.

Runs as a single process per partition. Ordering within a device is guaranteed by ingest's
partition key, so a bucket is always closed by readings that arrive after it.
"""

import json
import os
import signal
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import psycopg
from confluent_kafka import Consumer

from transform import bucket_start, summarise
from archive import ParquetArchive

BUCKET_MINUTES = 5
FLUSH_EVERY = int(os.environ.get("FLUSH_EVERY_MESSAGES", "500"))

running = True


def stop(_signum, _frame):
    global running
    running = False


def build_consumer():
    return Consumer(
        {
            "bootstrap.servers": os.environ["KAFKA_BROKERS"],
            "group.id": os.environ.get("KAFKA_GROUP_ID", "analytics"),
            "auto.offset.reset": "earliest",
            # Offsets are committed only after a successful Postgres upsert, so a crash
            # replays at most one flush window rather than losing it.
            "enable.auto.commit": False,
        }
    )


def upsert_rollups(conn, rollups):
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO rollups (device_id, metric, bucket_start, sample_count, min_value,
                                 max_value, avg_value)
            VALUES (%(device_id)s, %(metric)s, %(bucket_start)s, %(sample_count)s,
                    %(min_value)s, %(max_value)s, %(avg_value)s)
            ON CONFLICT (device_id, metric, bucket_start) DO UPDATE SET
                sample_count = EXCLUDED.sample_count,
                min_value = EXCLUDED.min_value,
                max_value = EXCLUDED.max_value,
                avg_value = EXCLUDED.avg_value
            """,
            rollups,
        )
    conn.commit()


def main():
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    consumer = build_consumer()
    consumer.subscribe([os.environ.get("KAFKA_TOPIC_READINGS", "readings.raw")])
    conn = psycopg.connect(os.environ["DATABASE_URL"])
    archive = ParquetArchive()

    pending = defaultdict(list)
    seen = 0

    while running:
        message = consumer.poll(1.0)
        if message is None:
            continue
        if message.error():
            print(f"kafka error: {message.error()}", file=sys.stderr)
            continue

        reading = json.loads(message.value())
        ts = datetime.fromisoformat(reading["ts"].replace("Z", "+00:00"))
        key = (reading["device_id"], reading["metric"], bucket_start(ts, BUCKET_MINUTES))
        pending[key].append(reading["value"])
        archive.add(reading)
        seen += 1

        if seen >= FLUSH_EVERY:
            upsert_rollups(conn, summarise(pending))
            archive.flush()
            consumer.commit(asynchronous=False)
            pending.clear()
            seen = 0

    if pending:
        upsert_rollups(conn, summarise(pending))
        archive.flush()
        consumer.commit(asynchronous=False)

    consumer.close()
    conn.close()


if __name__ == "__main__":
    main()

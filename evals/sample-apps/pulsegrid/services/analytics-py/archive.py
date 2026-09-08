"""Cold storage. Raw readings are written to S3 as parquet, partitioned by UTC date.

Retention is enforced by a bucket lifecycle policy that lives in the cloud account, not in
this repository.
"""

import os
from datetime import datetime, timezone

import boto3
import pyarrow as pa
import pyarrow.parquet as pq


class ParquetArchive:
    def __init__(self):
        self.bucket = os.environ.get("S3_BUCKET", "pulsegrid-cold")
        self.client = boto3.client(
            "s3",
            endpoint_url=os.environ.get("S3_ENDPOINT") or None,
            aws_access_key_id=os.environ.get("S3_ACCESS_KEY"),
            aws_secret_access_key=os.environ.get("S3_SECRET_KEY"),
        )
        self.buffer = []

    def add(self, reading: dict):
        self.buffer.append(reading)

    def flush(self):
        if not self.buffer:
            return
        table = pa.Table.from_pylist(self.buffer)
        day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        key = f"readings/dt={day}/{datetime.now(timezone.utc).timestamp():.0f}.parquet"

        local = f"/tmp/{os.path.basename(key)}"
        pq.write_table(table, local)
        self.client.upload_file(local, self.bucket, key)
        os.remove(local)
        self.buffer.clear()

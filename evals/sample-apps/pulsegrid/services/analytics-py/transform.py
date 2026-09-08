"""Pure functions over readings. Kept free of Kafka and Postgres so they can be tested."""

from datetime import datetime, timedelta


def bucket_start(ts: datetime, minutes: int) -> datetime:
    """Floor a timestamp to the start of its bucket."""
    discard = timedelta(
        minutes=ts.minute % minutes, seconds=ts.second, microseconds=ts.microsecond
    )
    return ts - discard


def summarise(pending: dict) -> list:
    """Turn {(device, metric, bucket): [values]} into rollup rows.

    A bucket that received one reading is still a valid rollup — devices report at wildly
    different cadences and suppressing thin buckets would make sparse sensors look offline.
    """
    rows = []
    for (device_id, metric, start), values in pending.items():
        rows.append(
            {
                "device_id": device_id,
                "metric": metric,
                "bucket_start": start,
                "sample_count": len(values),
                "min_value": min(values),
                "max_value": max(values),
                "avg_value": sum(values) / len(values),
            }
        )
    return rows

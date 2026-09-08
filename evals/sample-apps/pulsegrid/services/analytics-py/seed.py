"""Fill a local database with fake devices and a day of readings. Local use only."""

import os
import random
from datetime import datetime, timedelta, timezone

import psycopg

DEVICES = [f"dev-{i:03d}" for i in range(1, 13)]
METRICS = ["temp_c", "humidity_pct", "battery_v"]


def main():
    conn = psycopg.connect(os.environ["DATABASE_URL"])
    now = datetime.now(timezone.utc).replace(second=0, microsecond=0)

    with conn.cursor() as cur:
        for device in DEVICES:
            cur.execute(
                "INSERT INTO devices (id, label, fleet) VALUES (%s, %s, %s) "
                "ON CONFLICT (id) DO NOTHING",
                (device, f"Sensor {device[-3:]}", "seed"),
            )
        for device in DEVICES:
            for metric in METRICS:
                for step in range(288):
                    bucket = now - timedelta(minutes=5 * step)
                    value = random.uniform(0, 40)
                    cur.execute(
                        "INSERT INTO rollups (device_id, metric, bucket_start, sample_count, "
                        "min_value, max_value, avg_value) VALUES (%s,%s,%s,%s,%s,%s,%s) "
                        "ON CONFLICT DO NOTHING",
                        (device, metric, bucket, 5, value - 1, value + 1, value),
                    )
    conn.commit()
    conn.close()
    print(f"seeded {len(DEVICES)} devices")


if __name__ == "__main__":
    main()

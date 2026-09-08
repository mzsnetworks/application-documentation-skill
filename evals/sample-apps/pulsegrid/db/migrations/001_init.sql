-- Initial schema: rollups only. Devices arrived in 002.

CREATE TABLE rollups (
    device_id     TEXT        NOT NULL,
    metric        TEXT        NOT NULL,
    bucket_start  TIMESTAMPTZ NOT NULL,
    sample_count  INTEGER     NOT NULL,
    min_value     DOUBLE PRECISION NOT NULL,
    max_value     DOUBLE PRECISION NOT NULL,
    avg_value     DOUBLE PRECISION NOT NULL,
    PRIMARY KEY (device_id, metric, bucket_start)
);

CREATE INDEX rollups_bucket_idx ON rollups (bucket_start DESC);

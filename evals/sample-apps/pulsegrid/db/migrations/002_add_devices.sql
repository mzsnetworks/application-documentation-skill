-- Device registry. Ingest does not read this table: an unknown device_id still gets accepted
-- and shows up here only once someone registers it, which is a known wart.

CREATE TABLE devices (
    id            TEXT PRIMARY KEY,
    label         TEXT NOT NULL,
    fleet         TEXT NOT NULL DEFAULT 'default',
    registered_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_seen_at  TIMESTAMPTZ
);

CREATE INDEX devices_fleet_idx ON devices (fleet);

-- last_seen_at is populated by a nightly job that lives in the ops repository.

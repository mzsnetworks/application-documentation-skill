# ADR 0001: Kafka between ingest and analytics

Status: accepted (2025-10-03)

## Context

Ingest has to accept a reading in single-digit milliseconds — devices are on flaky cellular
links and retry aggressively, so a slow ack multiplies traffic. Analytics, meanwhile, wants to
batch: five-minute rollups over tens of thousands of readings, plus a parquet write that is
happier with large chunks.

Those two shapes do not share a database connection pool comfortably. Writing readings straight
to Postgres from ingest put p99 ingest latency at roughly 400ms under load and made every
analytics batch a source of lock contention.

## Decision

Put Kafka between them. Ingest validates, signs off, publishes, and returns. Analytics consumes
at its own pace and controls its own batch sizes.

## Consequences

- Ingest can no longer tell a device that its reading was *stored*, only that it was accepted.
- Replay becomes possible: reprocessing a day is a consumer group reset.
- One more piece of infrastructure to run, and the local compose file grew a broker.
- Exactly-once is not attempted. Analytics upserts on `(device_id, bucket_start)` so a
  duplicate delivery is harmless.

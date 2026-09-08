# PulseGrid

Telemetry pipeline for fleet sensors. Devices POST signed readings, the pipeline rolls them
up, and the dashboard shows them.

```
device -> ingest (Go) -> Kafka -> analytics (Python) -> Postgres -> web (TypeScript)
                                       \-> S3 parquet (cold storage)
```

## Services

| Service | Language | What it does |
|---------|----------|--------------|
| `services/ingest-go` | Go 1.22 | HTTP ingest, signature check, publishes to Kafka |
| `services/analytics-py` | Python 3.12 | Kafka consumer, 5-minute rollups, parquet archive |
| `services/web-ts` | TypeScript / Node 20 | Dashboard API for the frontend |

## Local development

```bash
make up        # docker compose: kafka, postgres, minio, all three services
make migrate   # apply db/migrations in order
make seed      # fake devices and a day of readings
```

The frontend lives in a separate repository (`pulsegrid-ui`) and is not part of this one.

## Deployment

Terraform in `infra/terraform` provisions the cluster and managed Postgres. Apply is run from
CI on merge to `main`; nobody applies from a laptop.

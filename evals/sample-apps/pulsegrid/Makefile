.PHONY: up down migrate seed test fmt

up:
	docker compose up --build -d

down:
	docker compose down -v

migrate:
	@for f in db/migrations/*.sql; do \
		echo "applying $$f"; \
		psql "$$DATABASE_URL" -f "$$f"; \
	done

seed:
	python services/analytics-py/seed.py

test:
	cd services/ingest-go && go test ./...
	cd services/analytics-py && python -m pytest

fmt:
	cd services/ingest-go && gofmt -w .

# LinkStash

Self-hosted URL shortener. A short link resolves through a public redirect endpoint;
everything that creates, lists or removes links sits behind an API key.

LinkStash is a single Node process backed by SQLite. Redis is supported as a faster slug
cache but is entirely optional — with no `REDIS_URL` the service caches in SQLite instead
and behaves the same, just with more disk reads.

## Quick start

```bash
cp .env.example .env
npm install
npm run migrate
npm run keys:create -- "local-dev"   # prints the key once
npm start
```

Then:

```bash
curl -X POST http://localhost:8080/api/links \
  -H "x-api-key: ls_..." \
  -H "content-type: application/json" \
  -d '{"target_url":"https://example.com/some/long/path"}'

# => {"slug":"k7bqm2p","short_url":"http://localhost:8080/k7bqm2p", ...}

curl -i http://localhost:8080/k7bqm2p   # 302 to the target, no auth needed
```

With Docker:

```bash
docker compose up --build          # api + optional redis
docker compose up --build api      # api alone, SQLite cache fallback
```

## API

| Method | Path | Auth | Purpose |
|--------|------|------|---------|
| `GET` | `/healthz` | none | Liveness, active cache backend, link count |
| `POST` | `/api/links` | `x-api-key`, scope `links:write` | Create a link (optional custom slug, optional expiry) |
| `GET` | `/api/links` | `x-api-key`, scope `links:read` | List links, `limit`/`offset` paging |
| `GET` | `/api/links/:slug` | `x-api-key`, scope `links:read` | Fetch one link with its click count |
| `DELETE` | `/api/links/:slug` | `x-api-key`, scope `links:write` | Soft-delete (`is_active = 0`) and evict the cache entry |
| `GET` | `/:slug` | none | Public 302 redirect; 404 unknown, 410 expired |

## Configuration

All settings come from environment variables; see `.env.example` for the full list.

| Variable | Default | Notes |
|----------|---------|-------|
| `PORT` | `8080` | HTTP listen port |
| `BASE_URL` | `http://localhost:8080` | Used to build `short_url` in responses |
| `DATABASE_PATH` | `./data/linkstash.db` | SQLite file; holds links, api_keys, cache_entries |
| `REDIS_URL` | *(empty)* | **Optional.** Unset or unreachable falls back to the SQLite cache |
| `CACHE_TTL_SECONDS` | `300` | TTL for cached slug lookups on either backend |
| `DEFAULT_LINK_TTL_DAYS` | `0` | `0` means links never expire unless `expires_at` is passed |
| `LOG_LEVEL` | `info` | `error`, `warn`, `info`, `debug` |

## Storage

Two tables carry the application data, plus one used only by the cache fallback.

- **`links`** — `id`, `slug` (unique), `target_url`, `created_by` (FK to `api_keys.id`),
  `created_at`, `expires_at`, `click_count`, `is_active`.
- **`api_keys`** — `id`, `name`, `key_hash` (SHA-256 of the key, unique), `scopes`,
  `created_at`, `last_used_at`, `revoked_at`.
- **`cache_entries`** — `key`, `value`, `expires_at`. Written only when Redis is not in use.

The schema is applied on boot by `src/db.js`; `npm run migrate` does the same without
starting the server.

## Security notes

- Keys travel in the `x-api-key` header and are stored hashed. Revoke by setting
  `revoked_at`; there is no key rotation endpoint yet.
- Scopes are a comma-separated string on the key row: `links:read`, `links:write`.
- **The redirect endpoint is an open redirect.** `GET /:slug` sends a 302 to whatever
  `target_url` the creating key stored, with no host allowlist and no interstitial. Anyone
  holding a `links:write` key can therefore issue LinkStash URLs pointing at arbitrary
  external sites, which makes those URLs usable for phishing that borrows your domain's
  reputation. Restricting targets to an allowlist is tracked but not implemented.
- There is no rate limiting on the redirect path.

## Layout

```
src/
  index.js          process entry: db, cache init, listen, signal handling
  app.js            express wiring and route order
  config.js         environment parsing
  db.js             SQLite connection + schema
  cache.js          Redis-or-SQLite cache
  auth.js           x-api-key middleware and key hashing
  shortcode.js      slug generation and validation
  routes/
    health.js       GET /healthz
    links.js        management API
    redirect.js     public GET /:slug
scripts/
  create-key.js     mints an API key, prints it once
```

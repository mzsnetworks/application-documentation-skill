# Sample Apps

Fixture applications used by `evals/evals.json`. Each folder is a small but complete,
fictional application that the `application-documentation` skill is pointed at during an
eval run. The skill reads the fixture and produces a `docs/app-info/` knowledge base,
which the eval assertions then check.

These apps are never run, deployed, or installed — they exist to be *read*. They are
written to contain the specific facts the assertions look for (real tables, optional
dependencies, auth mechanisms, deliberate security gaps).

| Folder | App | Notable facts an eval asserts on |
|--------|-----|----------------------------------|
| `linkstash/` | URL shortener API (Node + Express + SQLite) | `links` and `api_keys` tables; Redis optional with SQLite cache fallback; `x-api-key` auth; public redirect endpoint is an open redirect |

Do not add a lockfile or `node_modules` to a fixture. Keep each one under ~15 files so a
single documentation pass can read all of it.

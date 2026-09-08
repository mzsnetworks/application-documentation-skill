# Sample Apps

Fixture applications used by `evals/evals.json`. Each folder is a small but complete,
fictional application that the `application-documentation` skill is pointed at during an
eval run. The skill reads the fixture and produces a `docs/app-info/` knowledge base,
which the eval assertions then check.

These apps are never run, deployed, or installed — they exist to be *read*. They are written
to contain the specific facts the assertions look for, and to withhold others on purpose:
each fixture plants at least one **unknowable**, a fact the source genuinely does not
contain. Those exist to test the skill's central promise — that gaps land in `## TODO`
instead of being invented.

| Folder | App | Shape | Planted unknowables |
|--------|-----|-------|---------------------|
| `linkstash/` | URL shortener API | Single Node service, SQLite, optional Redis | No lockfile, no author metadata, no CI; post-boot Redis failure mode is not observable from source |
| `chorewheel/` | Household chore rotation | Flask + Jinja templates, server-rendered UI, real CHANGELOG and ROADMAP | `SMTP_URL` is read in `app/config.py` but absent from `.env.example`; the ledger webhook's payload contract lives in a Google Apps Script outside the repo; the Dockerfile runs `gunicorn`, which `requirements.txt` never installs |
| `pulsegrid/` | IoT telemetry pipeline | Polyglot monorepo: Go + Python + TypeScript, Kafka, Postgres, S3, Terraform | `PULSE_SIGNING_KEY` is required by ingest but missing from `.env.example`; the billing API contract belongs to another repository; the private Terraform module's inputs are undocumented; `last_seen_at` is written by a job in an ops repo |

## What each fixture is for

- **linkstash** — the baseline. One language, one service, a README that already tells most of
  the truth. Tests that the fixed file set gets produced at all.
- **chorewheel** — forces the documents that LinkStash legitimately leaves as stubs.
  It has a real UI (`ui-layout.md` must be filled in from templates and CSS, not marked N/A),
  a real release history (`changelog.md`), a real ROADMAP (`roadmap.md`), two roles
  (`users.md`), and a dense rule set in `app/rotation.py` (`business-rules.md`).
- **pulsegrid** — breadth. Three languages, five runtime dependencies, infrastructure as code,
  and an architecture decision record. Nothing here fits in one file, so it tests whether
  `architecture.md`, `tech-stack.md`, `integrations.md` and `deployment.md` stay distinct
  instead of collapsing into one another.

## Adding a fixture

Keep it under ~30 files so a single documentation pass can read all of it. Do not add a
lockfile, a virtualenv, or `node_modules`. Plant at least one unknowable and record it in the
table above, otherwise the honesty assertions have nothing to bite on.

# Chorewheel

A small web app for households that share chores. Members see what they owe this week,
tick things off, and the wheel rotates so the same person doesn't get the bins every time.

Server-rendered Flask + Jinja templates, SQLite storage, session cookie auth. No API, no
JavaScript framework — the whole UI is five pages.

## Running it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
flask --app app init-db
flask --app app run
```

Open http://localhost:5000 and sign in. The first account created in a household becomes its
admin; everyone after that is a member.

## Pages

| Path | Template | Who | What |
|------|----------|-----|------|
| `/login` | `login.html` | anyone | Email + password sign-in |
| `/` | `dashboard.html` | member | This week's assignments, points, streak |
| `/chores` | `chores.html` | member | Full chore list, mark complete, request a swap |
| `/admin` | `admin.html` | admin | Add/edit chores, manage members, set vacation |
| `/admin/rotation` | `admin.html` | admin | Preview and lock next week's rotation |

All pages extend `base.html`, which carries the top nav (Dashboard / Chores / Admin) and the
household switcher. Styling is one hand-written stylesheet, `app/static/css/app.css` — no
Tailwind, no build step.

## How the wheel works

Rotation is round-robin over active members, ordered by `member.joined_at`, skipping anyone on
vacation for that week. Each chore carries a weight; completing it before the due date awards
its full weight in points, completing it late awards half, missing it entirely deducts the
weight. See `app/rotation.py` — that file is the whole business rule set.

Reminders go out by email the evening before a due date.

## Status

Used daily by about a dozen households. See `CHANGELOG.md` for release history and
`ROADMAP.md` for what's planned.

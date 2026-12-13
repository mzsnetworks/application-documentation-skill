# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

Not an application. This repo **is a Claude Code skill** whose job is to document *someone else's
existing application* into an AI-consumable knowledge base under `docs/app-info/`.

No application code and no build or lint step. The deliverable is Markdown. The only code is
the eval grader under `evals/`. `SKILL.md` is the entry point and the
source of truth for the workflow; everything else is a bundled resource it references.

## Repository Structure

| Path | Role |
|------|------|
| `SKILL.md` | **Entry point.** Frontmatter (trigger) + the full documentation workflow |
| `rules/documentation-standards.md` | Hard constraints on every generated file |
| `rules/knowledge-base-structure.md` | Fixed file set to produce + `INDEX.md` spec |
| `templates/DOCUMENT_TEMPLATE.md` | Skeleton (frontmatter + 8 sections) every doc follows |
| `examples/` | Worked example output (fictional app) — copy the shape, not the content |
| `evals/evals.json` | Eval cases and assertions, one per fixture/prompt |
| `evals/grade.py` | Grader: `python3 evals/grade.py <run_dir>...` writes `grading.json` per run |
| `evals/sample-apps/` | Fictional fixture apps (linkstash, chorewheel, pulsegrid), each with planted unknowables |
| `docs/STATUS.md` | Development status, milestones, open decisions |
| `README.md` | Human-facing overview: install, usage, output, evals |

`SKILL.md` and the files under `rules/` are the source of truth. When editing the workflow,
edit `SKILL.md`; keep this file thin and pointed at it rather than restating the rules here.

## Working On This Skill

- To change *what documentation is produced or how*, edit `SKILL.md` and the `rules/` files.
- To iterate/test the skill, use the `skill-creator` skill (draft → eval → improve loop).
- Keep the redundancy low: rules live in `rules/`, workflow lives in `SKILL.md`. Don't fork a
  copy of either into a new file.

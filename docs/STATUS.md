# application-documentation-skill — Status

**Phase:** building
**Milestone:** 3 of 6 — evals against new fixtures
**Next action:** Run evals 2 (chorewheel) and 3 (pulsegrid), with-skill + baseline
**Last updated:** 2026-12-12
**Last commit:** 2026-12-12

## Milestones
- [x] 1. Skill drafted — SKILL.md, rules/, template, worked example
- [x] 2. Eval harness runnable — linkstash fixture, grader, benchmark, viewer
- [ ] 3. Run evals 2 and 3 against chorewheel + pulsegrid  ← current
- [ ] 4. Resolve the verified-vs-TODO status rule
- [ ] 5. Optimize the skill description for triggering
- [ ] 6. Fill in the remaining 15 files of examples/app-info/

## Blockers
_none_

## Notes
Iteration 1 (linkstash, 2 cases): with-skill 13/14, baselines 6/14 and 0/11.
Eval outputs live outside the repo at ../application-documentation-skill-workspace/iteration-1/.

Open decision (milestone 4): 8 documents came out marked `status: verified` while
carrying open TODO items. rules/knowledge-base-structure.md defines `partial` as
"some TODOs", so either the skill must state that rule where the model acts on it,
or `verified` should be redefined to mean "everything knowable was read" with
unknowables still listed. evals/grade.py currently enforces the strict reading.

All eval work is on `main`, pushed to `origin/main` (in sync as of 2026-12-12). The stale
`evals/linkstash-fixture` branch no longer exists.

2026-12-12: README rewritten with badges, Mermaid diagrams, an Evaluation section and the
repo layout; CLAUDE.md structure table now lists evals/ and docs/STATUS.md.

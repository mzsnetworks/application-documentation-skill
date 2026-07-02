---
title: Snippet Vault — Document Routing Manifest
status: verified
source: [rules/knowledge-base-structure.md]
last-reviewed: 2026-07-01
---

# Routing Manifest

Which document feeds which downstream artifact. A human or AI reads this table to select the
relevant docs for a request (e.g. "write marketing copy") without opening every file. Live trust
level is **not** here — check [INDEX.md](INDEX.md) and each doc's `status` frontmatter for that.

| File | Purpose | Used For |
|------|---------|----------|
| `00-overview.md` | What the app is, who it's for | Website copy, exec deck, onboarding |
| `architecture.md` | System design | Diagrams, executive deck, admin guide |
| `tech-stack.md` | Languages, frameworks, infra | Onboarding, training |
| `data-model.md` | Entities and schema | API docs, developer documentation |
| `features.md` | Product capabilities | Marketing, website, sales, user guide |
| `users.md` | Target users and personas | Onboarding, marketing |
| `user-flows.md` | Key journeys / processes | User guides, infographics, training |
| `ui-layout.md` | Interface organization | User guides, onboarding |
| `business-rules.md` | Rules, automations, constraints | Training, support, admin guide |
| `integrations.md` | External services and APIs | API docs, admin guide |
| `configuration.md` | Settings and env vars | Admin guide, deployment |
| `deployment.md` | Build, run, host | Admin guide, onboarding |
| `security.md` | Auth and secrets | Admin guide, security review |
| `roadmap.md` | Planned direction | Exec deck, release planning |
| `changelog.md` | Release history | Release notes |
| `faq-troubleshooting.md` | Common questions and fixes | Support docs, website FAQ |
| `glossary.md` | Domain terms | All uses, consistency |

## TODO

- None. This manifest is generated from the fixed file set; update it if the produced doc set changes.

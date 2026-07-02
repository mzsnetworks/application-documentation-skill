# Knowledge Base Structure

Defines the fixed file set every run produces under `docs/app-info/`. Repeatable structure = downstream AI can rely on it.

## Required Files

Create each file below. If a topic does not apply to the target app, still create the file
with a `## TODO` noting it is N/A and why. Do not invent extra top-level files without reason —
add sub-topics as new files only when one file would break the "one topic per file" rule.

The **Feeds Downstream Use** column is the routing contract: it tells a downstream orchestrator
(e.g. the AI Product Lifecycle Orchestrator skill) which docs to read for which artifact. Keep it
accurate — it is a machine-consumed contract, not decoration. This same mapping is emitted as a
standalone `MANIFEST.md` (see below) so consumers can read the routing table without parsing this
skill.

| File | Topic | Feeds Downstream Use |
|------|-------|----------------------|
| `INDEX.md` | Map of every doc + one-line summary + status table | Navigation, all uses |
| `MANIFEST.md` | Routing table: file → purpose → downstream artifact | Orchestrator document selection |
| `00-overview.md` | What the app is, who it's for, problem it solves | Website copy, exec decks, onboarding |
| `architecture.md` | Components, boundaries, data flow | Admin guide, onboarding, infographics |
| `tech-stack.md` | Languages, frameworks, runtimes, infra | Onboarding, training material |
| `data-model.md` | Entities, relationships, schema | API docs, training |
| `features.md` | User-facing capabilities, one row per feature | User guide, release notes, marketing |
| `users.md` | Target users, personas, roles & permissions | Onboarding, marketing, training |
| `user-flows.md` | Key journeys step by step | User guide, training, social content |
| `ui-layout.md` | Interface structure, navigation, design system | User guide, onboarding, infographics |
| `business-rules.md` | Business rules, automations, constraints | Training, support, admin guide |
| `integrations.md` | External services, APIs, webhooks | API docs, admin guide |
| `configuration.md` | Env vars, settings, feature flags | Admin guide, deployment |
| `deployment.md` | Build, run, host, environments | Admin guide, onboarding |
| `security.md` | Auth, authz, roles, secrets handling | Admin guide, security review |
| `roadmap.md` | Planned direction, upcoming work | Exec decks, release planning |
| `changelog.md` | Version / release history | Release notes |
| `faq-troubleshooting.md` | Common questions + known issues and fixes | Support docs, website FAQ |
| `glossary.md` | Domain and app-specific terms | All uses, consistency |

Some files are commonly N/A for a given app (a CLI has no `ui-layout`; an early project has no
`changelog` or `roadmap` in-repo). Create the file anyway with `status: todo` and a `## TODO`
explaining why — the fixed set is what makes the contract reliable. Downstream consumers skip
`todo`/`partial` docs, so an honest stub costs nothing and a missing file breaks routing.

## INDEX.md

Entry point. Every consumer reads it first. Must contain:

- One-line description of the app.
- A table linking every file above with its current status.
- Status values: `verified` (read from source), `partial` (some TODOs), `todo` (stub only).

```markdown
| Document | Summary | Status |
|----------|---------|--------|
| [Overview](00-overview.md) | ... | verified |
```

Keep `INDEX.md` in sync whenever a document changes status.

## MANIFEST.md

The machine-readable **routing table**. Its job: let a human or a downstream AI decide *which
documents are relevant for a given request* without opening every file or hand-selecting. This is
what turns the knowledge base from a pile of docs into an addressable source for artifact
generators (user guides, marketing, infographics, exec decks…).

It restates the `File → Purpose → Used For` mapping from the table above, scoped to the docs this
run actually produced, using the real generated filenames. Keep the columns exactly:

```markdown
| File | Purpose | Used For |
|------|---------|----------|
| `features.md` | Product capabilities | Marketing, website copy, sales, user guide |
| `user-flows.md` | Key journeys / business processes | User guides, infographics, training |
| `users.md` | Target users and personas | Onboarding, marketing |
| `data-model.md` | Entities and schema | API docs, developer documentation |
| `architecture.md` | System design | Diagrams, executive deck, admin guide |
| `ui-layout.md` | Interface organization | User guides, onboarding |
```

Rules for `MANIFEST.md`:

- **Do not duplicate live status here.** `Used For` is static routing; current trust level lives
  in `INDEX.md` and each doc's `status` frontmatter. A consumer reads MANIFEST to pick candidate
  docs, then checks INDEX/frontmatter to skip `todo`/`partial` ones. Keeping the two separate
  avoids drift (one source of truth per fact).
- List every produced doc, including N/A stubs — but a stub's row may note it is currently N/A so
  a consumer knows not to route to it yet.
- These filenames are the contract the orchestrator depends on; do not rename docs without
  updating both this manifest and the consuming skill.

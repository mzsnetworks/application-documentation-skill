---
name: application-documentation
description: >-
  Document an EXISTING application into an AI-consumable knowledge base under `docs/app-info/`.
  Use this whenever the user wants to document, map, or write up a codebase or running app —
  phrases like "document this app", "create docs for this project", "build a knowledge base",
  "write up how this system works", "onboard docs", or "explain this codebase in docs". Produces
  a fixed, cross-linked set of Markdown files (overview, architecture, data model, features,
  deployment, security, glossary, etc.) fronted by an INDEX. NOT for writing a PRD or spec for a
  new/unbuilt product — this documents what already exists. Trigger even when the user doesn't
  say the word "skill" or name the file set; if they want an existing system documented for later
  reuse (user guides, API docs, onboarding, marketing), use this.
---

# Application Documentation

Turn an existing application into a durable, AI-consumable knowledge base under `docs/app-info/`.

The output isn't docs for humans to skim — it's a **structured source of truth** that downstream
AI runs later expand into user guides, onboarding, API docs, release notes, exec decks, and
marketing. Optimize for factual density, cross-linking, and zero silent gaps.

## Process

Follow in order. Don't skip discovery — writing before reading produces confident fiction.

1. **Inspect.** Read the target app's source, config, README, and any existing docs. Build a
   mental inventory of components, entry points, data stores, external services, and unknowns.
2. **Produce the fixed file set** (below) under `docs/app-info/`. Same structure every run so
   downstream consumers can rely on it.
3. **Fill each document** from verified facts. Anything you can't confirm from source goes in
   that document's `## TODO` — never guess. A TODO is a feature, not a failure.
4. **Maintain `INDEX.md` and `MANIFEST.md`** — `INDEX.md` tracks each document's live status;
   `MANIFEST.md` is the static routing table (which doc feeds which downstream artifact) that lets
   a consumer AI select relevant docs without opening them all.

## Fixed File Set

Create every file under `docs/app-info/`. If a topic is N/A for this app, still create the file
with a `## TODO` explaining why. Full spec (downstream-use mapping + INDEX format) in
[`rules/knowledge-base-structure.md`](rules/knowledge-base-structure.md).

| File | Topic |
|------|-------|
| `INDEX.md` | Map of every doc + one-line summary + status table |
| `MANIFEST.md` | Routing table: file → purpose → downstream artifact it feeds |
| `00-overview.md` | What the app is, who it's for, problem it solves |
| `architecture.md` | Components, boundaries, data flow |
| `tech-stack.md` | Languages, frameworks, runtimes, infra |
| `data-model.md` | Entities, relationships, schema |
| `features.md` | User-facing capabilities (one row per feature) |
| `users.md` | Target users, personas, roles & permissions |
| `user-flows.md` | Key journeys, step by step |
| `ui-layout.md` | Interface structure, navigation, design system |
| `business-rules.md` | Business rules, automations, constraints |
| `integrations.md` | External services, APIs, webhooks |
| `configuration.md` | Env vars, settings, feature flags |
| `deployment.md` | Build, run, host, environments |
| `security.md` | Auth, authz, roles, secrets handling |
| `roadmap.md` | Planned direction, upcoming work |
| `changelog.md` | Version / release history |
| `faq-troubleshooting.md` | Common questions + known issues and fixes |
| `glossary.md` | Domain and app-specific terms |

## Every Document

Open with YAML frontmatter, then the eight fixed sections. Skeleton in
[`templates/DOCUMENT_TEMPLATE.md`](templates/DOCUMENT_TEMPLATE.md):

```
Title → Purpose → Scope → Overview → Detailed Documentation → Diagrams → Related Documents → TODO
```

Frontmatter (`status`, `source`, `last-reviewed`) makes each doc's trustworthiness machine-
checkable — downstream AI knows what's verified vs. stubbed.

## Standards

Full list in [`rules/documentation-standards.md`](rules/documentation-standards.md). The ones
that matter most, and why:

- **One topic per file, no duplication.** Cross-reference instead of repeating — a single source
  of truth per fact means no drift when the app changes.
- **Never invent.** Unknowns go to `## TODO`. Downstream content inherits your facts; a guess
  here becomes a hallucination in ten derivative documents.
- **Explain WHY, not just WHAT.** Rationale is what lets AI write copy, training, and exec decks
  later — those need the reasoning, not just the mechanics.
- **Mermaid diagrams and tables** wherever they carry information more densely than prose.

## Worked Example

[`examples/`](examples/) contains an abridged knowledge base for a fictional app (Snippet Vault)
showing frontmatter, the section template, a Mermaid diagram, status tracking, and honest TODOs.
Copy the shape, not the content.

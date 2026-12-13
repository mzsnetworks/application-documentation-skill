<div align="center">

# 📚 Application Documentation Skill

**Turn an existing codebase into a structured, AI-consumable knowledge base — then generate everything else from it.**

[![Claude Code Skill](https://img.shields.io/badge/Claude_Code-Skill-D97757?style=for-the-badge&logo=anthropic&logoColor=white)](https://claude.com/claude-code)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)
[![Output: Markdown](https://img.shields.io/badge/Output-Markdown-000000?style=for-the-badge&logo=markdown&logoColor=white)](#-what-it-produces)
[![Diagrams: Mermaid](https://img.shields.io/badge/Diagrams-Mermaid-FF3670?style=for-the-badge&logo=mermaid&logoColor=white)](#-every-document)

[![Files per run](https://img.shields.io/badge/files_per_run-19-blue?style=flat-square)](#-what-it-produces)
[![Eval fixtures](https://img.shields.io/badge/eval_fixtures-3-blueviolet?style=flat-square)](evals/sample-apps/)
[![Eval cases](https://img.shields.io/badge/eval_cases-4-blueviolet?style=flat-square)](evals/evals.json)
[![Status](https://img.shields.io/badge/status-building_(milestone_3%2F6)-orange?style=flat-square)](docs/STATUS.md)

[Install](#-installation) · [Usage](#-usage) · [Output](#-what-it-produces) · [Workflow](#-ai-knowledge-base-workflow) · [Evals](#-evaluation) · [Repo layout](#-repository-layout)

</div>

---

## ✨ What It Does

A [Claude Code](https://claude.com/claude-code) skill that documents an **existing** application into `docs/app-info/`. The result is a single source of truth for every downstream artifact: user guides, API docs, onboarding, exec decks, marketing.

```mermaid
flowchart LR
    A["🗂️ Existing app<br/>source · config · README"] --> B["🔍 Inspect"]
    B --> C["📄 Produce fixed<br/>file set"]
    C --> D["✍️ Fill from<br/>verified facts"]
    D --> E["🧭 INDEX.md +<br/>MANIFEST.md"]
    E --> F[("📚 docs/app-info/")]
    D -. unknowns .-> T["📝 ## TODO<br/>never invented"]
```

| Principle | Why it matters |
|-----------|----------------|
| 🎯 **Never invent** | Unknowns go to `## TODO`. A guess here becomes a hallucination in ten derived documents. |
| 🧩 **One topic per file** | Cross-reference instead of repeating. One source per fact means no drift. |
| 💡 **Explain WHY, not just WHAT** | Copy, training and exec decks need the reasoning, not only the mechanics. |
| 📐 **Same structure every run** | Downstream consumers can rely on fixed filenames and sections. |

---

## 🚀 Installation

The skill is a folder that contains a `SKILL.md`. Clone it into a skills directory that Claude Code reads.

**Personal (available in every project):**

```bash
git clone https://github.com/mzsnetworks/application-documentation-skill.git \
  ~/.claude/skills/application-documentation
```

**Project-scoped (checked into one repo, shared with your team):**

```bash
git clone https://github.com/mzsnetworks/application-documentation-skill.git \
  .claude/skills/application-documentation
```

Start a new Claude Code session. It picks up the skill automatically. Verify with `/skills`.

> [!NOTE]
> Claude identifies the skill by the `name:` field in `SKILL.md` (`application-documentation`), not by the folder name. You can name the directory anything.

---

## 💬 Usage

Open Claude Code in the repository you want documented and ask:

```text
Document this application into a knowledge base.
```

The skill also triggers without being named:

```text
Write up how this whole system works so we can onboard new engineers.
```

> [!IMPORTANT]
> This skill documents what **already exists**. It is not for writing a PRD or spec for an unbuilt product.

---

## 📦 What It Produces

Every run writes the same **19 files** to `docs/app-info/`: 17 topic docs plus `INDEX.md` and `MANIFEST.md`. A topic that does not apply still gets a file, marked `status: todo` with the reason.

```mermaid
flowchart TB
    subgraph NAV["🧭 Navigation"]
        INDEX["INDEX.md<br/><i>live status</i>"]
        MANIFEST["MANIFEST.md<br/><i>routing table</i>"]
    end
    subgraph PRODUCT["🎯 Product"]
        OV[00-overview.md]
        FE[features.md]
        US[users.md]
        UF[user-flows.md]
        UI[ui-layout.md]
        BR[business-rules.md]
    end
    subgraph TECH["⚙️ Technical"]
        AR[architecture.md]
        TS[tech-stack.md]
        DM[data-model.md]
        IN[integrations.md]
    end
    subgraph OPS["🛠️ Operations"]
        CF[configuration.md]
        DE[deployment.md]
        SE[security.md]
        FAQ[faq-troubleshooting.md]
    end
    subgraph TIME["🕒 Lifecycle"]
        RM[roadmap.md]
        CL[changelog.md]
        GL[glossary.md]
    end
    NAV --> PRODUCT & TECH & OPS & TIME
```

<details>
<summary><b>Full file table with downstream uses</b></summary>

| File | Topic | Feeds downstream use |
|------|-------|----------------------|
| `INDEX.md` | Map of every doc, one-line summary, status table | Navigation, all uses |
| `MANIFEST.md` | Routing table: file → purpose → artifact | Orchestrator document selection |
| `00-overview.md` | What the app is, who it's for, problem it solves | Website copy, exec decks, onboarding |
| `architecture.md` | Components, boundaries, data flow | Admin guide, onboarding, infographics |
| `tech-stack.md` | Languages, frameworks, runtimes, infra | Onboarding, training material |
| `data-model.md` | Entities, relationships, schema | API docs, training |
| `features.md` | User-facing capabilities, one row per feature | User guide, release notes, marketing |
| `users.md` | Target users, personas, roles & permissions | Onboarding, marketing, training |
| `user-flows.md` | Key journeys, step by step | User guide, training, social content |
| `ui-layout.md` | Interface structure, navigation, design system | User guide, onboarding, infographics |
| `business-rules.md` | Business rules, automations, constraints | Training, support, admin guide |
| `integrations.md` | External services, APIs, webhooks | API docs, admin guide |
| `configuration.md` | Env vars, settings, feature flags | Admin guide, deployment |
| `deployment.md` | Build, run, host, environments | Admin guide, onboarding |
| `security.md` | Auth, authz, roles, secrets handling | Admin guide, security review |
| `roadmap.md` | Planned direction, upcoming work | Exec decks, release planning |
| `changelog.md` | Version and release history | Release notes |
| `faq-troubleshooting.md` | Common questions, known issues and fixes | Support docs, website FAQ |
| `glossary.md` | Domain and app-specific terms | All uses, consistency |

Source of truth: [`rules/knowledge-base-structure.md`](rules/knowledge-base-structure.md).

</details>

### 📄 Every Document

Each file opens with YAML frontmatter and follows the same eight sections ([template](templates/DOCUMENT_TEMPLATE.md)):

```yaml
---
title: Architecture
status: verified | partial | todo
source: [src/app.js, docker-compose.yml]
last-reviewed: 2026-12-12
---
```

```mermaid
flowchart LR
    T[Title] --> P[Purpose] --> S[Scope] --> O[Overview] --> D[Detailed<br/>Documentation] --> G[Diagrams] --> R[Related<br/>Documents] --> TD[TODO]
```

| Status | Meaning | Consumers |
|--------|---------|-----------|
| ![verified](https://img.shields.io/badge/-verified-2ea44f?style=flat-square) | Read from source | ✅ Use |
| ![partial](https://img.shields.io/badge/-partial-dbab09?style=flat-square) | Some TODOs remain | ⚠️ Skip |
| ![todo](https://img.shields.io/badge/-todo-lightgrey?style=flat-square) | Stub only, or N/A | ⛔ Skip |

---

## 🧠 AI Knowledge Base Workflow

The documentation is **not** the final product. It is the input for every other deliverable.

```mermaid
flowchart TB
    APP["🗂️ Existing application"] --> SKILL["📚 Application Documentation Skill"]
    SKILL --> KB[("docs/app-info/")]
    KB --> MAN["🧭 MANIFEST.md<br/>which doc feeds which artifact"]
    KB --> IDX["✅ INDEX.md<br/>skip todo / partial"]
    MAN & IDX --> ORCH["🤖 AI Product Lifecycle Orchestrator"]
    ORCH --> DOC["📘 Documentation Generator"]
    ORCH --> MKT["📣 Marketing Generator"]
    ORCH --> VIS["🎨 Visual Assets Generator"]
    DOC --> D1["User guide · Admin guide<br/>API docs · Training · FAQ"]
    MKT --> M1["Website · Blog posts<br/>Emails · LinkedIn · Sales sheets"]
    VIS --> V1["Infographics · Architecture diagrams<br/>PowerPoint · Canva · Figma"]
```

`MANIFEST.md` makes doc selection automatic. It maps every document to the artifacts it feeds (`File → Purpose → Used For`). An AI reads the manifest to pick the relevant docs instead of being told which files to share. `INDEX.md` tracks each doc's status, so consumers skip anything still `todo` or `partial`.

### Example Requests

You do not pick these docs by hand. An orchestrator reads `MANIFEST.md` and selects them. The table mirrors what the manifest routes to.

| Request | Prompt | Docs routed |
|---------|--------|-------------|
| 🖼️ Infographic | *Create an infographic explaining how the application works for first-time users.* | `user-flows.md` `features.md` `users.md` |
| 🌐 Website copy | *Create the landing page for this application.* | `00-overview.md` `features.md` `users.md` |
| 📊 Executive deck | *Build a 12-slide executive presentation explaining the product.* | `00-overview.md` `roadmap.md` `features.md` `architecture.md` |
| 📘 User guide | *Write a complete user guide for first-time users.* | `user-flows.md` `users.md` `ui-layout.md` `features.md` |
| 📣 Brochure | *Create a one-page product brochure.* | `00-overview.md` `features.md` `users.md` |

> [!TIP]
> The documentation is not an archive. It is a reusable knowledge base that lets AI systems generate docs, marketing, presentations, diagrams and training from one authoritative source.

---

## 🧪 Evaluation

The skill is tested against fictional fixture apps in [`evals/sample-apps/`](evals/sample-apps/). Each fixture plants at least one **unknowable**: a fact the source does not contain. These test the core promise that gaps land in `## TODO` instead of being invented.

| Fixture | Shape | Tests |
|---------|-------|-------|
| 🔗 `linkstash` | Single Node service, SQLite, optional Redis | The fixed file set is produced at all |
| 🧹 `chorewheel` | Flask + Jinja, real CHANGELOG and ROADMAP | UI, history and rule docs filled from source, not stubbed |
| 📡 `pulsegrid` | Go + Python + TypeScript, Kafka, Postgres, Terraform | Architecture, stack, integrations and deployment stay distinct |

Grade a run:

```bash
python3 evals/grade.py <run_dir> [<run_dir> ...]
```

The grader writes `grading.json` per run. Checks fall into three groups: **structural** (file set, template, frontmatter, diagrams, links), **quality** (honest status and source lists) and **fixture** (facts the app does and does not contain).

**Iteration 1 results (linkstash, 2 cases):**

| Configuration | Passed |
|---------------|--------|
| With skill | **13 / 14** |
| Baseline | 6 / 14 |
| Baseline | 0 / 11 |

Progress and open decisions: [`docs/STATUS.md`](docs/STATUS.md).

---

## 🗂️ Repository Layout

```text
application-documentation-skill/
├── SKILL.md                          # Entry point: trigger + full workflow (source of truth)
├── rules/
│   ├── documentation-standards.md    # Hard constraints on every generated file
│   └── knowledge-base-structure.md   # Fixed file set, INDEX.md and MANIFEST.md spec
├── templates/
│   └── DOCUMENT_TEMPLATE.md          # Frontmatter + 8-section skeleton
├── examples/                         # Abridged worked example (fictional "Snippet Vault")
├── evals/
│   ├── evals.json                    # Eval cases and assertions
│   ├── grade.py                      # Grader
│   └── sample-apps/                  # Fixture apps: linkstash, chorewheel, pulsegrid
└── docs/STATUS.md                    # Development status and milestones
```

---

## 👤 About

Built and maintained by **MZSN Networks**.

- Author: Luis Mazariegos — luis.mazariegos@mzsnetworks.com
- Web: https://mzsnetworks.com

## 📄 License

Released under the [MIT License](LICENSE). © 2026 MZSN Networks.

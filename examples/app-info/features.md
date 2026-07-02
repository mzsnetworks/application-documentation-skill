---
title: Features
status: partial
source: [src/routes/, src/components/]
last-reviewed: 2026-07-01
---

# Features

## Purpose

Enumerate user-facing capabilities, one row per feature, as the source for user guides, release
notes, and marketing copy.

## Scope

What the user can do. Excludes internal mechanics (see [Architecture](architecture.md)) and
step-by-step journeys (see [User Flows](user-flows.md)).

## Overview

Snippet Vault centers on four capabilities: create, tag, search, and copy snippets.

## Detailed Documentation

| Feature | What it does | Why it exists |
|---------|--------------|---------------|
| Create snippet | Save code + title + language | Core store action |
| Tag snippet | Attach one or more tags | Enables grouped retrieval |
| Search | Full-text + tag filter | Fast recall is the product's reason to exist |
| Copy to clipboard | One-click copy of snippet body | Removes friction at point of reuse |

## Diagrams

```mermaid
stateDiagram-v2
  [*] --> Draft
  Draft --> Saved: create
  Saved --> Saved: tag / edit
  Saved --> Clipboard: copy
```

## Related Documents

- [User Flows](user-flows.md)
- [Data Model](data-model.md)

## TODO

- Confirm whether snippet sharing / export exists — `src/routes/` hints at an `/export` route
  but no UI was found. Verify against the running app before marking `verified`.

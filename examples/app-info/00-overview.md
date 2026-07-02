---
title: Overview
status: verified
source: [README.md, package.json]
last-reviewed: 2026-07-01
---

# Overview

## Purpose

Describe what Snippet Vault is, who uses it, and the problem it solves — the entry context for
every downstream artifact (website copy, onboarding, exec decks).

## Scope

Covers the product at a high level. Excludes implementation detail (see
[Architecture](architecture.md)) and per-feature behavior (see [Features](features.md)).

## Overview

Snippet Vault is a single-user web app for storing and retrieving code snippets. Developers
accumulate reusable code across projects; Snippet Vault gives one searchable, tagged home for it
instead of scattered gists and text files.

| Attribute | Value |
|-----------|-------|
| Type | Web application (SPA + REST API) |
| Primary user | Individual developer |
| Core value | Fast tag-and-search retrieval of personal code |
| Deployment | Self-hosted, single container |

## Detailed Documentation

The app has two halves: a browser SPA for editing/searching, and a REST API persisting snippets
to a local database. Why single-user: it targets a developer's own machine, so no multi-tenant
auth or sharing complexity — a deliberate scope cut to stay lightweight.

## Diagrams

```mermaid
graph LR
  User -->|browser| SPA[Snippet Vault SPA]
  SPA -->|REST| API[Snippet API]
  API --> DB[(SQLite)]
```

## Related Documents

- [Architecture](architecture.md)
- [Features](features.md)

## TODO

- None. Confirmed against `README.md` and `package.json`.

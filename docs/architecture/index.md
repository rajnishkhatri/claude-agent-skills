---
type: overview
title: Architecture artifacts — claude-agent-sdk
description: Catalog of Architecture Decision Records and related architecture docs for this demos repo.
tags: [architecture, adr, catalog]
---

# Architecture artifacts — claude-agent-sdk

Catalog of this bundle. Newest decisions also appear in [log.md](log.md).

| Doc | Type | Summary |
|---|---|---|
| [0000-template.md](0000-template.md) | template | ADR starter — copy and renumber for each decision |
| [0001-cas-skill-family.md](0001-cas-skill-family.md) | adr (Accepted) | Adopt a portable `cas-*` skill family for Claude Agent SDK apps, bound through `.cas/binding.toml`; `sdd-*` keeps the process gates |
| [0002-cas-eval-owns-seed-task-runner.md](0002-cas-eval-owns-seed-task-runner.md) | adr (Accepted) | `cas-eval` owns the seed-task case format and a code-graded runner until `eval-ship` exists; judges and labels stay with `eval-*` |

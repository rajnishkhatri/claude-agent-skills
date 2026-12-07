---
type: guide
title: OKF conventions — claude-agent-sdk demos
description: >-
  Knowledge-plane rules-of-record for this repo. Seeded from the okf-curator
  skill's conventions reference; adapt as bundles grow.
tags: [okf, conventions]
---

# OKF convention — claude-agent-sdk demos

## The model

- **Concept** — one markdown file with YAML frontmatter. `type` is required; `title`,
  `description`, `tags` are recommended. Body is free-form markdown.
- **Bundle** — a directory of Concepts plus `index.md` (catalog) + `log.md`
  (newest-first history). Reserved filenames: `index.md`, `log.md`, `README.md`.
- **Cross-links** — relative markdown links or `[[name]]`. Broken links are tolerated
  (not-yet-written knowledge) but linted as WARN.

## `type` vocabulary in use

Self-describing strings; consumers tolerate any value. Common ones (reuse
before inventing new ones):

| `type` | For |
|---|---|
| `recipe` | a numbered implementation recipe |
| `runbook` | operational step-by-step (deploy, ops) |
| `specification` / `spec` | a contract / design spec |
| `validation-walkthrough` | manual end-to-end validation procedure |
| `failure-taxonomy` | categorized failure modes (eval) |
| `rubric` | a judging rubric |
| `overview` | conceptual intro to a topic |
| `architecture` | architecture document |
| `analysis` | an analysis / comparison |
| `guide` / `handbook` | how-to / contributor guide |
| `plan` / `roadmap` | a plan or roadmap |
| `style-guide` | a code style guide |
| `reference` / `notes` / `narrative` / `process-guide` | misc authored knowledge |
| `skill` | a `SKILL.md` Concept |

## Declared bundles & the linter

- The set of bundles is `[lint].declared_bundles` in `.okf/binding.toml`.
  To promote a new directory to a bundle: add `index.md` + `log.md`, add `type:`
  frontmatter to its Concepts, and append its path to the binding's list.
- A **bundle-of-bundles** is NOT declared itself — only its sub-bundles are.
- Run the gate: `python scripts/okf_lint.py` (shim → `.claude/skills` or `.cursor/skills` engine)

## Where things go

- **Specs / plans / task lists** → `docs/plan/` (SDD home; promote to a bundle when ready).
- **Architecture Decision Records** → `docs/architecture/` (declared bundle; copy from `0000-template.md`).
- **Recipes** → unused here (`recipes_home = <none>`); file in a topic bundle if needed.
- **Authored research** → unused (`authored_research_home = <none>`).
- **Research evidence** → unused (`evidence_home = <none>`).

## Out of scope (never bundle)

Anything matched by `.okf/binding.toml` `[lint]` evidence rules
(`evidence_segments`, `evidence_suffixes`, `run_dir_pattern`). Also out of
scope: runtime long-term memory, in-app RAG, and per-user content.

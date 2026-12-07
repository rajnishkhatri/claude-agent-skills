---
type: reference
title: 'ADR 0002. cas-eval owns the seed-task case format and runner until eval-ship exists'
description: 'Decision record: the cas-eval skill builds and owns a minimal Agent SDK seed-task runner and its case format now, as a contract the eval-* family''s planned eval-ship takes over; judges, labels and failure lists stay with eval-*.'
tags: [architecture, adr, cas, cas-eval, eval-lifecycle, agent-sdk, skills]
---

# ADR 0002. `cas-eval` owns the seed-task case format and runner until `eval-ship` exists

## Status
Accepted (2026-12-07), when the human approved
[cas-eval.spec.md](../plan/cas-eval.spec.md). Proposed earlier the same day.

## Context
`cas-frame` writes at least 5 seed eval tasks into every agent brief, and
nothing runs them. The router asks `cas-eval` "does it still work after an
upgrade?", which needs those tasks run again before each change and SDK
upgrade.

The `eval-*` family (installed here, not committed) plans that fixed set as
`eval-ship`, its wave 3. It isn't built, and it lives in another repository
(Evalpipeline), so its timing is calendar time this repository doesn't
control. `eval-*` also reads only trace folders; it can't execute an SDK app.

Alternatives (brainstorm
[cas-eval-and-eval-lifecycle.md](../brainstorms/cas-eval-and-eval-lifecycle.md),
D6 and gate E3):
- **E3-b: build `eval-ship` first, in Evalpipeline.** One owner from the
  start, but the seed tasks stay unrun until another repository ships a wave.
- **Two permanent owners.** `cas-eval` and `eval-ship` each keep a suite. The
  two would drift (brainstorm D6).

## Decision
We will have `cas-eval` own the seed-task **case format** and a **minimal
runner** now. `eval-ship` takes both over when it exists.

- **Boundary.** `cas-eval` runs cases and grades them with code only: the
  result subtype, a structured-output schema, side effects, cost against
  budget. It never writes a judge, a label, a rubric or a failure-list row.
  Cases graded by an LLM judge go to `eval-*` (spec EV-2).
- **Contract.** The case format is written once, in `cas-eval`, with no field
  only `cas-eval` can read (spec EV-18). Results record the model, SDK
  version, commit and dirty flag, so before-and-after runs can be matched.
- **Handover.** When `eval-ship` exists, it adopts the case format, and
  `cas-eval` keeps only the SDK execution of a case. That change is recorded
  by superseding this ADR.

**Why (technical):**
- It unblocks `cas-build`'s exit gate and `cas-frame`'s seed tasks now.
- Code-only grading keeps `eval-*`'s rule that a model's verdict is never a
  label.
- One written case format keeps the later handover cheap.

**Why (business):** seed tasks are tested from the first build instead of
after another repository's wave 3.

## Consequences
**Good:**
- Seed tasks run, N times each, under a budget and with isolation from host
  settings.
- One case format for both families.

**Bad:**
- `cas-eval` temporarily owns something `eval-*` plans to own: a handover is
  owed.
- Live runs cost money per repeat. Every live run needs a human yes with a
  stated cost ceiling (spec EV-5), and none is part of an automatic gate.

**Losing options:** E3-b would have given one owner from the start. It was
passed over because of the calendar dependency on another repository.

## Compliance
- **Automated:** the runner's `node:test` suite (stubbed `query()`, no model)
  checks budget refusal, isolation options, repeats and results fields;
  `node scripts/cas_verify.mjs` runs it once `cas-eval` is installed (spec
  EI-2).
- **Manual:** when `eval-ship` lands in the `eval-*` family, review this ADR
  for supersession.

## Notes
Author: drafted by Claude Code for the repository owner during SDD Stage 2
(clarify Q5 of the `cas-eval` spec).
Approved by / date: repository owner, 2026-12-07 (spec approval)
Superseded date: n/a
Last modified / by / what: 2026-12-07, Claude Code, Status set to Accepted at spec approval; earlier the same day, initial draft (Proposed)

---
type: reference
title: 'ADR 0001. Adopt a portable cas-* skill family bound through .cas/binding.toml'
description: 'Decision record for the cas-* skill family for building Claude Agent SDK (TypeScript) apps, its split of duties with sdd-*, and its workspace binding contract.'
tags: [architecture, adr, cas, agent-sdk, skills]
---

# ADR 0001. Adopt a portable `cas-*` skill family bound through `.cas/binding.toml`

## Status
Accepted (2026-12-06), when the human approved the phase 1 plan
([cas-skills-phase1.plan.md](../plan/cas-skills-phase1.plan.md)).
Amended 2026-12-07: routing adds a `CLAUDE.md` pointer (T-29 replan, spec
amendment SA-4).

## Context
Developers building on `@anthropic-ai/claude-agent-sdk` have no guided path
from "should this be an agent?" to a correctly configured agent loop. The
upstream docs are a reference organized by capability. This workspace's demos
show 5 classes of drift from current SDK practice
([brainstorm §3](../brainstorms/agent-sdk-skill-family.md)). The SDK also
changes quickly: the mirrored docs cite 63 version gates within 0.3.x.

Alternatives considered (brainstorm §6, §10):
- **A standalone lifecycle (A1).** It would rebuild SDD's process gates.
  Rejected because of duplication and trigger collisions.
- **An overlay on SDD only (A2).** It gives nothing outside SDD, which is
  exactly where prototypes get the SDK wrong. Rejected.
- **One skill per upstream docs section (D3).** Those sections are not
  stages, and there is no Verify section. Rejected.
- **A reference template app (D6).** It would go stale under SDK churn and
  adds a new package. Rejected.
- **Hard-coded workspace paths (P2) instead of a binding.** Simpler, but not
  portable. The human chose portability (P1).

## Decision
We will add a `cas-*` ("Claude Agent SDK") skill family: a router,
`cas-lifecycle`, plus six stage skills (`cas-frame`, `cas-build`,
`cas-guard`, `cas-eval`, `cas-ship`, `cas-upgrade`). Phase 1 delivers the
router, `cas-frame` and `cas-build`.

- **Split of duties (A3).** `sdd-*` keeps the process gates (brainstorm,
  spec, replan, implement, converge). `cas-*` supplies the SDK content. When
  `sdd-*` is absent, the router falls back to a minimal flow
  (`sdd_skills = <none>`).
- **Grounding.** Every SDK fact cites the verbatim upstream docs mirror found
  through the binding (`sdk_docs_mirror`), never remembered or blog knowledge.
  This follows brainstorm §5d, where two changelog-derived claims turned out
  to be wrong.
- **Portability (P1).** Skill bodies use `{{placeholder}}` tokens defined in
  a binding schema. A skill resolves the values from `.cas/binding.toml`, or
  else runs a first-run flow that requires human confirmation (amended
  2026-12-07, SA-6; this workspace's own scripts also fall back to the
  bundle's `binding.reference.toml`). This is the same pattern as `.sdd/` and
  `.okf/`.
- **Deterministic checks.** Two zero-dependency Node scripts ship with the
  skills: a structural checker in `cas-lifecycle` and an anti-pattern checker
  in `cas-build`. Node is chosen because any TypeScript SDK app already needs
  Node 18.14 or later.
- **Routing (amended 2026-12-07).** The skill descriptions are not enough
  on their own. Claude Code's built-in `claude-api` skill tells the model to
  load it first for any prompt that names Claude or `@anthropic-ai`, so it
  wins Agent SDK prompts. Installing the family therefore includes a short
  routing pointer in the project's `CLAUDE.md` (the bundle's `INSTALL.md`,
  step 1a). The pointer names the three skills, puts them ahead of
  `claude-api` for Agent SDK app work, and asks the model to load the
  matching skill before answering, because SDK facts come from the mirror,
  not memory. Evidence:
  [scenarios §4](../plan/cas-skills-phase1.scenarios.md).

**Why (technical):**
- It closes the gap between the docs and building, by stage.
- It prevents the known drift classes with deterministic rules.
- It inherits SDD's human gates instead of copying them.

**Why (business):**
- Faster time to a correctly configured agent.
- Fewer reruns caused by SDK drift.
- Reusable across repos.

## Consequences
**Good:**
- One authority for SDK facts: the mirror.
- Drift classes are caught deterministically.
- The family works in repos that don't use SDD.

**Bad:**
- A third binding file to maintain, alongside `.sdd/` and `.okf/`.
- The mirror needs periodic refreshing.
- The anti-pattern rules work at the token level, so they are brittle (an
  AST version is deferred to `cas-upgrade`, under its own ADR).
- Phase 1 ships `cas-build` before `cas-eval`, so `cas-build`'s exit check is
  only a typecheck plus the anti-pattern rules.
- Installing the family now touches the project's `CLAUDE.md` (amended
  2026-12-07). A repository that skips the pointer gets only what the
  descriptions alone achieve, measured at 14, 10 and 10 of 20.

**Constraints on future work:**
- New stage skills must reuse this binding schema and add keys to it with
  fill-prompts.
- No skill body may contain a path that exists only in this workspace.

**Losing options, for the record:**
- A1 would have offered standalone completeness.
- D6 would have offered runnable "correctness".
- Both were passed over because of their maintenance cost.

## Compliance
- **Automated:**
  - `node .claude/skills/cas-lifecycle/scripts/cas_check.mjs` (structure,
    placeholders, citations, Cursor mirror identity);
  - `node .claude/skills/cas-build/scripts/cas_ap_check.mjs` (rules AP-1
    to AP-7, with self-checks on each rule's source citation);
  - `node scripts/cas_verify.mjs` (the workspace gate that runs both, plus
    fixture tests and typechecks of the pilot apps).
- **Manual:**
  - check the mirror's `retrieved` dates at each new `cas-*` phase;
  - re-run the trigger evals (spec N-5) whenever a skill description or the
    routing pointer changes, and after a Claude Code upgrade, with all three
    skills installed and the pointer in place (SA-4). The harness is
    `scripts/cas_trigger_eval.py` (SA-5); the command is in the bundle's
    `INSTALL.md` §6.

## Notes
Author: drafted by Claude Code for the repository owner during SDD Stage 2.
Approved by / date: repository owner, 2026-12-06 (plan gate)
Superseded date: n/a
cas-guard added 2026-12-07 (spec [cas-guard.spec.md](../plan/cas-guard.spec.md) §7, GI-1 to GI-4): installed in `.claude/skills/cas-guard/` with its guard checker `scripts/cas_guard_check.mjs` (GR-1 to GR-10); the router row set to available; the `CLAUDE.md` pointer and `INSTALL.md` name it; `cas_verify` step 2c runs the guard checker's tests; trigger sets `docs/plan/evals/cas-guard.trigger.json` and `.trigger.holdout.json` added. No new ADR: this one already decided the skill. Evidence before integration: three skill-creator iterations and one held-out case under `.claude/skill-staging/cas-guard-workspace/`; on the held-out case both configurations scored 8/8, so the skill's measured value is in practice (policy table, honest status, probe), not outcomes, against a baseline that already has `cas-build` and the mirror.
cas-eval spec approved 2026-12-07 ([cas-eval.spec.md](../plan/cas-eval.spec.md)); runner ownership recorded in [ADR-0002](0002-cas-eval-owns-seed-task-runner.md). Installation (EI-1 to EI-5) is still to come.
Last modified / by / what: 2026-12-07, Claude Code for the repository owner, cas-guard integration (GI-1 to GI-4), and earlier the routing amendment (the `CLAUDE.md` pointer) after the T-29 replan, and the trigger-eval harness named in Compliance after the T-31 replan, and the binding resolution order (SA-6) after the Phase F replan. Earlier: 2026-12-06, initial draft, then Status set to Accepted at the plan gate

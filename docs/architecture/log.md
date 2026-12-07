---
type: log
title: Architecture artifacts — claude-agent-sdk — bundle log
---

# Architecture artifacts — claude-agent-sdk — bundle log

Chronological history, newest first (ISO-8601). One bullet per architecturally
significant decision or gate; link the ADR when one exists.

- 2026-12-07 — **ADR-0002 Accepted** with the human's approval of the `cas-eval` spec. Record: [0002-cas-eval-owns-seed-task-runner.md](0002-cas-eval-owns-seed-task-runner.md).
- 2026-12-07 — **ADR-0002 proposed: `cas-eval` owns the seed-task case format and runner until `eval-ship` exists.** From gate E3-a and clarify Q5 of the `cas-eval` spec; becomes Accepted with the spec. Record: [0002-cas-eval-owns-seed-task-runner.md](0002-cas-eval-owns-seed-task-runner.md).
- 2026-12-07 — **ADR-0001 amended: skills resolve the binding as spec F-1 says (SA-6).** A skill reads `.cas/binding.toml`, else runs the first-run flow with human confirmation; it never falls back to the bundle's reference binding, which it can't locate under B-6. Only this workspace's scripts fall back to it. Decided at the Phase F replan (T-57). Record: [0001-cas-skill-family.md](0001-cas-skill-family.md).
- 2026-12-07 — **ADR-0001 amended: routing adds a project `CLAUDE.md` pointer.** The human chose the pointer at the T-29 replan. With it and all three `cas-*` installed, each skill routes 19 of 20 eval prompts (held-out 23/24). Record: [0001-cas-skill-family.md](0001-cas-skill-family.md); evidence in [cas-skills-phase1.scenarios.md](../plan/cas-skills-phase1.scenarios.md) §4.1.
- 2026-12-06 — **Finding against ADR-0001's "rely on descriptions" routing.** The bundled `claude-api` skill pre-empts every Agent SDK prompt, so `cas-*` descriptions alone don't trigger (N-5 missed). A two-line project `CLAUDE.md` pointer fixes it in measurement. Proposed amendment pending `sdd-replan`; evidence in [cas-skills-phase1.scenarios.md](../plan/cas-skills-phase1.scenarios.md) §4.
- 2026-12-06 — **ADR-0001 Accepted** at the phase 1 plan gate. Record: [0001-cas-skill-family.md](0001-cas-skill-family.md).
- 2026-12-06 — **cas-* skill family and `.cas/binding.toml` contract.** Proposed; becomes Accepted at the phase 1 plan gate. Record: [0001-cas-skill-family.md](0001-cas-skill-family.md).
- YYYY-MM-DD — **<Short headline>.** <What was decided, status (Proposed /
  Accepted / Superseded), and where the full record lives.>

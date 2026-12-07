# Plans and specs — bundle index

OKF bundle. Each entry is a typed Concept. See the convention in [CONVENTIONS_OKF.md](../CONVENTIONS_OKF.md).

- [Plan: cas-* skill family, phase 1 (cas-lifecycle, cas-frame, cas-build)](cas-skills-phase1.plan.md) — Architecture, file-level touchpoints, checker designs, rollout order and spec amendments for phase 1 of the cas-* skill family.
- [Spec: cas-* skill family, phase 1 (cas-lifecycle, cas-frame, cas-build)](cas-skills-phase1.spec.md) — EARS acceptance criteria for the first three skills of the portable cas-* family for building Claude Agent SDK (TypeScript) apps: the router, framing, and building.
- [Tasks: cas-* skill family, phase 1](cas-skills-phase1.tasks.md) — Atomic, file-level task list with dependencies, parallel markers and pass/fail checks mapped one-to-one to the phase 1 spec criteria, plus the Stage 4 analysis.
- [Scenarios and results: cas-* skill family, phase 1](cas-skills-phase1.scenarios.md) — Behavior scenarios (T-23) and their results (T-24), plus trigger-eval results (T-26), for the cas-lifecycle, cas-frame and cas-build skills.
- [Spec: cas-guard (S4 Govern) for the cas-* skill family](cas-guard.spec.md) — Short EARS spec for cas-guard: the permission policy table, modes and approvals, guards that fail closed, sandbox, injection exposure, the cas_guard_check rules, and integration after phase 1's sign-off.
- [Spec: cas-eval (S6 Verify) for the cas-* skill family, first slice](cas-eval.spec.md) — Short EARS spec for cas-eval's first slice: a no-model test tier over tool handlers, guards, canUseTool, options and result subtypes; a seed-task case format and runner with code graders; routing judgment to eval-*.
- [Handoff: cas-guard trigger gaps and remaining work](cas-guard.handoff.md) — What is left on cas-guard after integration: two trigger-description gaps, three boundary prompts awaiting a labeling decision, held-out trigger runs, two checker false positives, a probe clean-up rule, and the commit.

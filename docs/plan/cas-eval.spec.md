---
type: specification
title: 'Spec: cas-eval (S6 Verify) for the cas-* skill family, first slice'
description: 'EARS spec for the first slice of cas-eval: a deterministic test tier for a TypeScript Claude Agent SDK app (tool handlers, guards, canUseTool, options, result subtypes, with no model call), a minimal seed-task runner with code graders, and routing to the eval-* family for everything that needs judgment.'
tags: [spec, cas, cas-eval, agent-sdk, skills, evals, sdd-stage-2]
---

# Spec: `cas-eval` (S6 Verify), first slice

**Status:** Approved by the human (2026-12-07), after the clarify pass (§9). A short
spec, as the human chose (Q4): the skill is then drafted and tested with
`skill-creator`'s loop, not through a separate plan and task list. It sits
behind phase 1's commit, because one of the brainstorm's two pick-up
conditions (Phase F committed) isn't met yet. Runner ownership:
[ADR-0002](../architecture/0002-cas-eval-owns-seed-task-runner.md) (Accepted with this spec).
**Source:** [brainstorm](../brainstorms/cas-eval-and-eval-lifecycle.md),
gate held 2026-12-07 (§8): **E1-a** thin layer over `eval-*`; **E2-a** the
deterministic tier first; **E3-a** `cas-eval` builds a minimal seed-task runner
now and `eval-ship` takes it over later; **E5** pilot `simple-chatapp` (the
human's choice, neither listed option), with `hello-world` added at
clarify (Q1). ADR-0001
([0001-cas-skill-family.md](../architecture/0001-cas-skill-family.md)) already
decided the skill.
**Inherits unchanged** from the [phase 1 spec](cas-skills-phase1.spec.md):
- F-1 to F-5 (binding, mirror, TypeScript only, version gates, mirror age);
- B-1 to B-6 (binding files in the skill, placeholders, portability);
- N-1 to N-3 (size and frontmatter limits).

## 1. Problem and goal

`cas-build` stops at a typecheck plus the anti-pattern checker "until the
planned `cas-eval` exists" (`cas-build` SKILL.md, intro). `cas-frame` writes at
least 5 seed eval tasks into every brief, which nothing runs. `cas-guard`
asks for an offline probe of each guard (GD-19) but owns no test method
(its spec, R-3).

The `eval-*` family, installed here but not committed, owns the method for
finding and measuring failures that need a person's judgment. It can't run
an SDK app or test the code around the model: it reads trace folders only,
and its fixed set (`eval-ship`) isn't built.

Two things only an SDK layer can supply:
1. **Checks with no model call.** A tool handler, a `PreToolUse` callback, a
   `canUseTool` callback and a result handler are plain async functions with
   types in the mirror (`typescript.md:221-226`, `:2659-2663`, `:1416-1430`,
   `:1871-1927`). They can be called directly with synthetic inputs, for free,
   on every change. No mirror page shows how (brainstorm P7).
2. **Repeatable seed-task runs.** There is no `temperature` option
   (`configuration.md:111`), so repeatability comes from running each case
   several times. A run must also be cut off from the host's settings
   (`claude-code-features.md:20`) and capped (`configuration.md:152`).

**Goal:** a skill that turns an SDK app and its brief into (a) a test suite
that runs with no model and no API key, and (b) seed-task cases run N times
with code graders and a budget. Anything that needs judgment goes to `eval-*`.

## 2. Scope

**In scope (this slice):**
- the deterministic tier (§4.2): tool handlers, `PreToolUse` guards,
  `canUseTool`, options assertions, a handler for every result subtype;
- the case format and a minimal runner for seed tasks with code graders
  (§4.3);
- routing to `eval-*`, `cas-build` and `cas-guard`, with a `<none>` fallback
  when `eval-*` isn't installed (§4.4);
- integration into the family (§7).

**Out of scope:**
- **The recorder** (SDK message stream → `eval-*` trace folders, brainstorm
  D5) and per-app `.eval/` bindings (E4). Next slice.
- **Judges, rubrics, labels, failure lists.** Always `eval-*`'s (H2).
- **Monitoring live traffic** and a CI gate: `eval-ship` (wave 3) and
  `cas-ship`.
- **Editing the `eval-*` skills.** They are copied unchanged from another
  repository.
- Python SDK apps.

## 3. Definitions

- **Seam:** a function the app passes to the SDK that a test can call
  without `query()`: a tool handler, a hook callback, a `canUseTool`
  callback, a result handler, or the function that builds the options. A seam
  is **testable** when the app exports it by name. A test calls the app's own
  function, not the object `tool()` returns: the mirror documents the
  `handler` parameter, not a `handler` field on the returned definition.
- **Deterministic tier:** tests over seams with synthetic inputs typed by the
  SDK's exported types. No model call, no network, no API key.
- **Case:** one seed task from a brief, as a file: id, source (brief path and
  task number), prompt, expected outcome, grader type (`code`,
  `structured-output`, `llm-judge`), the graders, `maxTurns`, `maxBudgetUsd`,
  repeats N.
- **Run:** one case executed N times by the runner, with a results file.
- **Code grader:** a deterministic assertion over the result message or the
  workspace afterwards: the subtype, `structured_output` against a schema, a
  file or side effect, `total_cost_usd` against the case's budget.

## 4. Acceptance criteria (EARS)

Tags name the verification method in §6: **[S]** structural check,
**[U]** the skill's own unit tests, **[B]** behavior scenario,
**[R]** human review, **[T]** trigger eval.

### 4.1 Failure and degradation paths

- **EV-1** IF a seam the tier needs isn't exported, or is built inline (for
  example options inside a class constructor), THEN `cas-eval` shall name the
  seam and its `file:line`, hand the extraction to `cas-build`, and shall not
  test it through a live `query()`. [B]
- **EV-2** `cas-eval` shall never write a model-graded check, a label, a
  failure-list row or a rubric. A case whose grader type is `llm-judge` shall
  be routed to `eval-*` (§4.4). The runner shall skip it and list it as
  routed. [U][B]
- **EV-3** WHERE `{{eval_skills}}` is `<none>`, `cas-eval` shall still deliver
  the deterministic tier and code-graded runs. It shall say once that error
  analysis, rubrics and judges need the `eval-*` family, and list the
  `llm-judge` cases left unowned. It shall not refuse. [B]
- **EV-4** IF a case has no `maxTurns` or no `maxBudgetUsd`, THEN the runner
  shall refuse to run it. [U]
- **EV-5** Before any live run, `cas-eval` shall state the number of cases,
  the repeats, and the cost ceiling (cases × N × `maxBudgetUsd`), and shall
  run only after the human says yes. No live run is part of any automatic
  gate. [B]
- **EV-6** IF a user asks for temperature or seed control to make runs
  repeatable, THEN `cas-eval` shall cite `configuration.md:111` (no such
  option) and use repeats instead. [B]

### 4.2 The deterministic tier

- **EV-7** For each custom tool, the tier shall call the exported handler with
  at least one valid input and one input that makes it fail. It shall assert
  that the failure resolves to a `CallToolResult` with `isError: true`
  (`typescript.md:5522-5528`), not a thrown error. [B]
- **EV-8** For each `PreToolUse` guard, the tier shall call the callback with
  an allowed input, a denied input and an altered input (for example a path
  with `..` or a symlink), and assert the decision for each. It shall assert
  that an internal error propagates instead of returning `{}`
  (`hooks.md:324`). This is `cas-guard`'s GD-19 offline probe, kept as a
  test. [B]
- **EV-9** For each `canUseTool` callback, the tier shall assert one `allow`
  and one `deny` result (`typescript.md:1456-1468`). It shall assert that the
  callback never returns `null` unless the app sends the `control_response`
  itself (`typescript.md`, `CanUseTool`, the paragraph after the options
  table). [B]
- **EV-10** The tier shall import the options builder and assert the values
  the brief fixes: model, `maxTurns`, `maxBudgetUsd`, `settingSources`,
  `permissionMode`, and the tool set. A change to any of them fails a test,
  not only a review. [B]
- **EV-11** The tier shall call the app's result handler with a synthetic
  message of each subtype: `success`, `error_max_turns`,
  `error_during_execution`, `error_max_budget_usd`,
  `error_max_structured_output_retries` (`typescript.md:1871-1927`). It shall
  assert that each one leads to a distinct, intended outcome. WHERE the app
  collapses them (`simple-chatapp`'s `success: subtype === "success"`), it
  shall report that as a finding for `cas-build`. [B]
- **EV-12** Synthetic inputs shall be typed with the SDK's exported types
  (`HookInput`, `PermissionResult`, `SDKResultMessage`, `CallToolResult`), so
  the typecheck flags an input whose shape an SDK upgrade changed. [B]
- **EV-13** The tier shall use `node:test` and add no dependency. It shall run
  through `{{eval_test_cmd}}` and pass with `ANTHROPIC_API_KEY` unset and the
  network off. *Probed 2026-12-07 on a disposable `hello-world` copy: a typed
  guard test importing the SDK ran under the app's own `tsx --test` with no
  API key (brainstorm H4 now verified).* [U][B]

### 4.3 Seed-task cases and the runner

- **EV-14** WHEN a `cas-frame` brief exists, `cas-eval` shall turn each seed
  task into one case (§3), keeping the brief path and task number as its
  source. WHERE no brief exists, it shall draft cases from the app and get the
  human's approval of the list before writing them. [B]
- **EV-15** The runner shall run each case with:
  - `settingSources: []` and `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`
    (`claude-code-features.md:20`, `:101`);
  - a full model id, not an alias;
  - the case's `maxTurns` and `maxBudgetUsd`;
  - a disposable working directory per repeat.

  It shall state that managed settings and `~/.claude.json` still apply
  (`claude-code-features.md:20`). [U][B]
- **EV-16** The runner shall run each case N times (N ≥ 3 unless the human
  sets it) and report `k/N` passes per case, never a single run's verdict
  alone. [U]
- **EV-17** For each repeat, the results file shall record the subtype,
  `num_turns`, `total_cost_usd`, each code grader's verdict, the model, the
  installed SDK version, the commit and whether the tree was dirty. Two runs
  are comparable (before and after a change or an SDK upgrade) only when
  model, cases and N match; the report shall say when they don't. [U]
- **EV-18** The runner and the case format shall be the contract `eval-ship`
  takes over later (E3-a). The case format shall be written down once, in the
  skill, with no field that only `cas-eval` can read. [R]

### 4.4 Routing and hand-offs

- **EV-19** `cas-eval` shall route:
  - "where does it fail", reading traces, rubrics, judges, `llm-judge` cases →
    `eval-lifecycle` (or the EV-3 note);
  - a handler or result-handling defect, a wrong default, a missing seam →
    `cas-build`;
  - a guard or approval that lets a denied input through → `cas-guard`. [B]
- **EV-20** `cas-eval` shall name the `eval-*` skills only as skills, never by
  path (B-6). [S]

### 4.5 Exit

- **EV-21** `cas-eval` shall not call the work complete unless:
  - the typecheck passes;
  - the tier passes under `{{eval_test_cmd}}` with no API key;
  - `cas_ap_check` reports no finding and `cas_guard_check` no error in code
    it touched;
  - every live run it reports was approved under EV-5.

  Pre-existing findings are listed separately, as in `cas-build`. [B]

## 5. Machinery: the simplest thing (A1, G1)

- **No checker script of its own.** The tier is tests written into the target
  app; `cas_ap_check` and `cas_guard_check` already cover the static rules.
  Rejected: a `cas_eval_check.mjs` that would flag untested seams, which needs
  a call graph the token-level checkers don't have (ADR-0001, Consequences).
- **The runner** is one zero-dependency Node ESM script inside
  `cas-eval/scripts/`, with `node:test` tests for EV-4, EV-15 to EV-17 that
  use a stubbed `query()` (no model). It runs live only under EV-5.
- **Two new binding keys** with fill-prompts (ADR-0001, Constraints),
  accepted at clarify (Q3):

  | Key | Abstracts | This-workspace reference value | Fill-prompt |
  |---|---|---|---|
  | `eval_skills` | Where the `eval-*` skills are installed, or `<none>`. With `<none>`, `cas-eval` runs EV-3's fallback. | `.claude/skills` | "Where are the `eval-*` skills installed? Use `<none>` if they aren't." |
  | `eval_test_cmd` | The command that runs one app's deterministic tier. `{app}` is replaced with the app root. | `{app}/node_modules/.bin/tsx --test '{app}/tests/**/*.test.ts'` | "What command runs one app's `node:test` files? Use `{app}` for its root." |

  `.cas/binding.toml` is edited only after the human confirms the values
  (B-4).

## 6. Verification

| Method | What it is | Covers |
|---|---|---|
| **[U] unit tests** | The runner's `node:test` suite with a stubbed `query()` | EV-2, EV-4, EV-13, EV-15 to EV-17 |
| **[B] behavior scenarios** | `skill-creator`'s loop on disposable copies, with and without the skill | EV-1 to EV-3, EV-5 to EV-15, EV-19, EV-21 |
| **[R] human review** | The case format and one scenario's tests | EV-18 |
| **[S] structural** | `cas_check.mjs` once installed (frontmatter, limits, placeholders, citations, B-6) | EV-20, N-1 to N-3, B-1 to B-6 |
| **[T] trigger eval** | `scripts/cas_trigger_eval.py` with all five skills and the updated pointer, 3 runs a prompt: `cas-eval` at least 18 of 20, the other four held at their last measured level | EI-3 |

**Planned behavior scenarios.** Pilots `simple-chatapp` (the human's E5
choice) and `hello-world` (added at Q1). Every scenario runs on a disposable
copy; the real pilot trees stay unchanged (phase 1 BD-12, `cas_verify` step 7).
1. `simple-chatapp`, "add tests for my agent": no custom tool, hook or
   `canUseTool`; options inline in a constructor; every error subtype
   collapsed to `success: false` (`server/session.ts:93-97`). Exercises EV-1,
   EV-10, EV-11, EV-19.
2. `hello-world`, "test my write guard": the guard is an inline anonymous
   `PreToolUse` callback that compares with `startsWith` and doesn't resolve
   the path (`hello-world.ts:22-51`), and has no `onFailure: "block"`. The
   altered input `custom_scripts/../x.ts` should fail the test and route to
   `cas-guard`. Exercises EV-1, EV-8, EV-12, EV-13, EV-19.
3. `simple-chatapp`, "turn the brief's seed tasks into evals and run them": a
   brief with one `llm-judge` task. Exercises EV-2, EV-4, EV-5, EV-14 to
   EV-17.
4. Same as 1 with `eval_skills = <none>`. Exercises EV-3.

## 7. Integration (after phase 1 is committed)

- **EI-1** Install in `.claude/skills/cas-eval/`; set its router row to
  `available`; remove "(planned)" from `cas-build`, `cas-frame` and
  `cas-guard` where they name `cas-eval`. [S]
- **EI-2** Binding files from the master bundle with the two new keys; the
  Cursor copy; a `cas_verify` step that runs the runner's tests. [S]
- **EI-3** Add `cas-eval` to the `CLAUDE.md` routing pointer and `INSTALL.md`
  step 1a, then re-run every `cas-*` trigger eval (ADR-0001, Compliance). [T]
- **EI-4** `cas-build`'s exit gate gains the tier's test command WHERE the app
  has a tier. [S][B]
- **EI-5** Record the addition in ADR-0001's notes. ADR-0002 was set to
  Accepted when this spec was approved (2026-12-07). [R]

## 8. Risks

- **R-1** Most demos have few seams. `simple-chatapp` has none apart from
  options and result handling, both inline, so its scenarios lean on
  `cas-build` extracting them first. `hello-world` (Q1) supplies the guard.
- **R-2** The runner costs money per repeat (H5). EV-5 keeps every live run
  behind a human yes, and its unit tests never call the model.
- **R-3** `eval-*` is a local install (P2). Its absence is EV-3's path, not
  an error.
- **R-4** The runner's ownership passes to `eval-ship`, which lives in
  another repository and isn't built. The case format (EV-18) is what makes
  that handover cheap.

## 9. Clarify pass (2026-12-07)

Asked one at a time, each with a recommendation; the human's answers:

| # | Question | Answer |
|---|---|---|
| Q1 | `simple-chatapp` has no tool, hook or `canUseTool` seam, and pilots may not be edited (BD-12). How does the pilot work? | **Add `hello-world` too** (it has a `PreToolUse` guard). Scenarios stay on disposable copies (§6) |
| Q2 | E2-a (tier first) with E3-a (runner now): one spec for both? | **Both, tier first.** Runner tests use a stubbed `query()`; live runs only under EV-5 |
| Q3 | Add the binding keys `eval_skills` and `eval_test_cmd`? | **Both keys** (§5) |
| Q4 | Full plan and task list, or a short spec like `cas-guard`? | **Short spec**, then `skill-creator`'s loop |
| Q5 | Record the runner's ownership (E3-a) in a new ADR or in ADR-0001's notes? | **New ADR-0002** (Proposed) |

## 10. Analyze (Stage 4, read-only cross-check)

- **Constitution** (`README.md`, local-dev demos): no demo app changes; every
  scenario uses a disposable copy. No conflict.
- **ADR-0001 constraints:** reuses the binding schema and adds two keys with
  fill-prompts (§5); no workspace-only path in the skill body (EV-20, B-6). Met.
- **Coverage:** every EV criterion has a method in §6. EV-18 is [R] only,
  because the handover partner (`eval-ship`) doesn't exist to test against.
- **Grounding:** every mirror citation in §1 and §4 was re-read on
  2026-12-07 (`typescript.md:221-226`, `:1416-1468`, `:1871-1927`,
  `:2659-2663`, `:5522-5528`; `hooks.md:324`; `configuration.md:111`,
  `:152`; `claude-code-features.md:20`, `:101`). Seam locations were read in
  the pilots (`simple-chatapp/server/ai-client.ts:67-83`,
  `server/session.ts:93-97`; `hello-world/hello-world.ts:17-51`).
- **New dependencies:** none. `node:test` ships with Node; `tsx` is already
  a dev dependency of both pilots.
- **Baseline gate:** `check_gate` and `test_gate` are `<none>`; the
  feature's gate is `node scripts/cas_verify.mjs`, which must be green before
  the skill is drafted.
- **Open, not blocking:** phase 1 isn't committed (Status line); `cas-guard`'s
  handoff items are still open and touch the same router and pointer that
  EI-1 and EI-3 edit, so EI-3's trigger re-run waits for them.

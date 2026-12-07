---
type: specification
title: 'Spec: cas-* skill family, phase 1 (cas-lifecycle, cas-frame, cas-build)'
description: 'EARS acceptance criteria for the first three skills of the portable cas-* family for building Claude Agent SDK (TypeScript) apps: the router, framing, and building.'
tags: [spec, cas, agent-sdk, skills, sdd-stage-2]
---

# Spec: `cas-*` skill family, phase 1

**Status:** Approved (2026-12-06). Amended by SA-1 to SA-3, approved at the plan gate, by SA-4 and SA-5, approved at the T-29 and T-31 replans, and by SA-6 to SA-10, approved at the Phase F replan (all 2026-12-07); tightened by the Stage 3 checklist (§10). Plan: [cas-skills-phase1.plan.md](cas-skills-phase1.plan.md). Tasks: [cas-skills-phase1.tasks.md](cas-skills-phase1.tasks.md).
**Source direction:** [brainstorm §10d and §11](../brainstorms/agent-sdk-skill-family.md).
**Decisions this spec carries:**
- N1: the `cas-*` prefix.
- A3: `cas-*` supplies the SDK content and `sdd-*` keeps the process gates.
- C1: `cas-frame` and `cas-build` come first.
- P1: portable, through a binding file.

**Binding used (`.sdd/binding.toml`):**
- `spec_home` and `plan_home` are `docs/plan/`. No spec template exists, so this document's layout is new.
- `adr_home` is `docs/architecture/`.
- `constitution` is `README.md`.
- `check_gate` and `test_gate` are `<none>`. §6 therefore defines this feature's own verification.

## 1. Problem and goal

Developers building on `@anthropic-ai/claude-agent-sdk` (TypeScript) have
nothing that walks them from "is this an agent?" to a correctly configured
agent loop. In this workspace the demos show **5 classes of drift from
current SDK practice** (brainstorm §3). The upstream docs are a capability
reference: they describe what each feature does, not how to build an app.

**Goal of phase 1:** three portable skills that do the following.
- **`cas-lifecycle`** sends work to the right `cas-*` or `sdd-*` skill.
- **`cas-frame`** turns a problem into an agent brief: whether an agent is
  needed at all, the topology, the loop shape, budgets, and seed eval tasks.
- **`cas-build`** turns a brief into a correctly configured SDK harness: the
  options, tools, I/O and state, and recovery paths.

Every SDK fact in all three skills is grounded in the verbatim upstream docs
mirror, never in remembered or blog knowledge (brainstorm H2, §5d).

## 2. Scope

**In scope**
- Three skills: `cas-lifecycle`, `cas-frame`, `cas-build`, each with
  `SKILL.md`, `references/` where needed, and the binding files.
- The binding contract: the schema, a template, `FIRST_RUN.md`, and a
  resolved `.cas/binding.toml` for this workspace.
- An install bundle at `docs/skills/cas-skills-bundle/`, and a mirror in
  `.cursor/skills/`.
- The verification assets this spec requires (§6).

**Out of scope (phase 1)**
- The bodies of `cas-guard`, `cas-eval`, `cas-ship` and `cas-upgrade`. The
  router lists them as *planned*.
- The Python SDK.
- Changes to the `sdd-*` skills, apart from at most one routing row in
  `sdd-lifecycle`. That row is decided at plan time.
- Changing any demo app. Phase 1 *runs* against the pilot apps, but only in
  disposable copies (BD-12).

## 3. Definitions

| Term | Meaning |
|---|---|
| **Mirror** | The directory at `{{sdk_docs_mirror}}` holding verbatim upstream Agent SDK pages with `source` and `retrieved` frontmatter. In this workspace that is `docs/reference/agent-sdk/` |
| **Target app** | The TypeScript app a skill is working on. It is one of `{{app_roots}}` |
| **Pilot apps** | `{{pilot_apps}}`, primary first. Here: `hello-world` (CLI, hooks) and `simple-chatapp` (UI, streaming, sessions) (Q5) |
| **Brief** | The file `cas-frame` produces, which `cas-build` and `sdd-spec` consume |
| **Options module** | The single typed module per agent that builds the SDK `Options` object |
| **Anti-pattern rules (AP-1…AP-7)** | The §4.6 rule list, derived from the drift found in brainstorm §3 and §5d |
| **Version gate** | A "requires vX.Y.Z" statement in a mirror page |

## 4. Acceptance criteria (EARS)

Failure and degradation paths come first. The tag after each criterion
names its verification method from §6:
- **[S]** structural check (deterministic);
- **[AP]** anti-pattern checker;
- **[T]** trigger eval;
- **[B]** behavior scenario;
- **[R]** human review.

### 4.1 Failure and degradation paths

- **F-1** IF no `.cas/binding.toml` resolves, THEN every `cas-*` skill shall run the first-run flow (inspect, propose, confirm, persist) and shall not run any typecheck, test or app command before the human confirms the binding. [B]
- **F-2** IF `{{sdk_docs_mirror}}` does not resolve to a directory that contains `typescript.md`, THEN the skill shall say that SDK facts can't be verified, shall point to the mirror refresh procedure, and shall not state option names, defaults or version gates from memory. [B]
- **F-3** IF the target app is not a TypeScript project that depends on `@anthropic-ai/claude-agent-sdk` (for example, a Python `claude_agent_sdk` project), THEN `cas-frame` and `cas-build` shall say the family covers TypeScript only, and stop. [B]
- **F-4** IF a skill is about to recommend an option or behavior that carries a version gate, and the target app's installed SDK version is lower than that gate, THEN the skill shall name the gate, the installed version and the mirror page before recommending it. The installed version is read from `node_modules/@anthropic-ai/claude-agent-sdk/package.json`, or else from the `package.json` range. [B]
- **F-5** IF the newest `retrieved` date in the mirror is more than `{{mirror_max_age_days}}` days old, THEN the skill shall warn once per invocation and continue. [B]
- **F-6** IF the request is process work (generating directions, writing a spec, breaking work into tasks, replanning, implementing to a task list, reviewing a diff, converging), THEN `cas-lifecycle` shall route it to the matching `sdd-*` or review skill and shall not perform that process itself. [B][T]
- **F-7** IF the user asks for a stage whose skill isn't installed (`cas-guard`, `cas-eval`, `cas-ship`, `cas-upgrade`), THEN `cas-lifecycle` shall say that skill is planned and shall list that stage's mirror pages. It shall not improvise the stage's method. [B]
- **F-8** IF `cas-frame`'s complexity-ladder assessment finds that a single model call or a deterministic workflow is enough, THEN it shall recommend that option (the Client SDK or plain code) and shall not go on to agent design unless the human overrides. [B]
- **F-9** IF code that `cas-build` produces or edits would match any rule from AP-1 to AP-7, THEN `cas-build` shall not present the work as complete. [AP][B]

### 4.2 Binding and portability (P1)

- **B-1** Each `cas-*` skill directory shall contain `binding.schema.md`, `binding.template.toml` and `FIRST_RUN.md`, so that each skill works on its own. A master copy shall live in `docs/skills/cas-skills-bundle/_cas/`. [S]
- **B-2** Every `{{placeholder}}` in any `cas-*` `SKILL.md` or reference file shall be a key defined in `binding.schema.md`. [S]
- **B-3** The binding schema shall define these keys: `sdk_docs_mirror`, `sdk_docs_index_url`, `mirror_max_age_days`, `app_roots`, `typecheck_cmd`, `pilot_apps`, `brief_home` (defaults to the SDD `spec_home`, Q4), `sdd_skills` (`<none>` when `sdd-*` isn't installed, Q2). Any added key needs a fill-prompt and a this-workspace reference value. [S]
- **B-4** `.cas/binding.toml` for this workspace shall be written only after the human confirms it. [R]
- **B-5** The `SKILL.md` bodies under `.cursor/skills/cas-*` shall be byte-identical to those under `.claude/skills/cas-*`. [S]
- **B-6** No `cas-*` `SKILL.md` or reference file shall contain a path that exists only in this workspace (for example `docs/reference/agent-sdk/` or a demo directory name). Such paths belong only in the binding files and in `binding.reference.toml`. [S]

### 4.3 `cas-lifecycle` (router)

- **L-1** The router shall list all seven `cas-*` skills. For each it gives the stage, the question it answers, its status (`available` or `planned`), and its mirror pages, matching brainstorm §4 and §10d. [S]
- **L-2** WHEN it is invoked without a named stage, the router shall infer the stage from the user's situation and name exactly one next skill. [B]
- **L-3** The router shall carry a table that routes Verify failures back to a stage:
  - missing information → `cas-build` (context) or `cas-frame` (scope);
  - missing check → `cas-eval`;
  - a rule that isn't enforced → `cas-guard`;
  - a wrong default → `cas-build`. [S]
- **L-4** The router shall state the A3 split: `sdd-*` owns process gates, `cas-*` owns SDK content, and the review stage goes to the existing review skill. [S]
- **L-5** The router's description shall trigger on Claude Agent SDK app-building intent: the package name, `query()`, "agent loop", building an agent with the SDK. It shall not trigger on generic feature planning, which goes to `sdd-lifecycle`. [T]
- **L-6** WHERE `{{sdd_skills}}` is `<none>`, the router shall run a minimal built-in flow for process requests: brief (`cas-frame`), then build (`cas-build`), then typecheck plus [AP] check. It shall tell the user once that installing `sdd-*` adds the spec, review and converge gates. It shall not refuse the request (Q2). [B]

### 4.4 `cas-frame`

- **FR-1** WHEN invoked, `cas-frame` shall write a brief to `{{brief_home}}<name>.brief.md` containing these sections:
  - job to be done;
  - **complexity-ladder verdict** (single call, a named workflow pattern, or agent) with the reasoning;
  - **topology**: a single loop, a code-orchestrated pipeline of `query()` calls, or an orchestrator with subagents. It must say which steps code controls and which the model decides (G1);
  - **loop shape**: one-shot `query()`, a streaming-input session, or long-running work with resume;
  - human-in-the-loop points;
  - success criteria;
  - **budgets**: `maxTurns`, `maxBudgetUsd`, latency target;
  - the **five pre-run answers**: what done looks like, how it checks itself, what it may touch, what stops it, who signs off;
  - **seed eval tasks**;
  - open risks. [S][B]
- **FR-2** The brief shall record a choice among the Agent SDK, the Claude Code CLI, the Client SDK and Managed Agents, with a reason. The choice shall cite the comparison in the mirror's `overview.md`. [B]
- **FR-3** Each topology and loop-shape choice shall cite at least one mirror page, such as `agent-loop.md`, `subagents.md` or `streaming-vs-single-mode.md`. [S][B]
- **FR-4** The brief shall contain at least 5 seed eval tasks. Each has an input, an expected outcome and a grader type (code-based, structured-output check, or LLM judge). Every success criterion maps to at least one seed task. [S][B]
- **FR-5** The brief's success criteria shall be phrased so `sdd-spec` can turn them into EARS criteria without rewording them. [R]
- **FR-6** `cas-frame` shall not write or change application code. [B]
- **FR-7** The brief shall carry OKF frontmatter (`type: specification`, tags including `agent-brief`), so that a `{{brief_home}}` that is a declared OKF bundle lints it with no new warnings (Q4). [S]

### 4.5 `cas-build`

- **BD-1** WHEN given a brief, or an existing app plus a requested change, `cas-build` shall produce or update **one options module per agent**, typed with the SDK's exported `Options` type. That covers a new agent built from a brief, and a targeted change to one capability in an existing app (Q1). [B]
- **BD-2** The options module shall set each of these explicitly: `model`, `cwd`, `settingSources`, the `systemPrompt` form, `maxTurns`, `maxBudgetUsd`, `permissionMode`, and the tool rules (`allowedTools` together with `dontAsk`, and/or `tools` and `disallowedTools`). [AP]
- **BD-3** Custom tools shall be defined with `tool()` and `createSdkMcpServer()`, registered at the top level of `mcpServers`, and given Zod schemas of the major version that the installed SDK's peer dependency declares (Zod 4 for SDK 0.3.337; SA-8). Each tool shall declare its MCP annotations (`readOnlyHint`, `destructiveHint`, `idempotentHint`). Each handler shall catch its errors and return `isError: true` with a message that names what failed and what to try instead (mirror `custom-tools.md#handle-errors`). [B]
- **BD-4 (G2)** WHERE the brief's topology is a pipeline, every step boundary shall be a Zod schema used through structured outputs, with an explicit handler for `error_max_structured_output_retries`. [B]
- **BD-5 (G3)** The result handler shall branch on every result `subtype`:
  - `success`;
  - `error_max_turns`;
  - `error_during_execution`;
  - `error_max_budget_usd`;
  - `error_max_structured_output_retries` (mirror `typescript.md:1924-1927`).

  WHERE the loop shape needs resume, it shall persist `session_id`. [AP][B]
- **BD-6** WHERE the brief uses subagents, they shall be defined through the `agents` option with restricted tools. Depth and concurrency caps shall be set explicitly through `env` (mirror `subagents.md`, "Cap subagent depth, concurrency, and spend"). [B]
- **BD-7** WHERE the brief has a UI, the options shall set `includePartialMessages: true`, and the message loop shall render text deltas from `stream_event` messages. WHERE the brief's loop shape is a streaming-input session, the prompt shall be an `AsyncIterable<SDKUserMessage>` (mirror `streaming-output.md`, `streaming-vs-single-mode.md`). [B]
- **BD-8** `cas-build` shall apply a minimum permission baseline: `dontAsk` with explicit allow rules, and PreToolUse guards that return `permissionDecision: "deny"`. It shall state that `cas-guard` (planned) owns the full permission policy. [AP][S]
- **BD-9** WHEN `cas-build` finishes, it shall run `{{typecheck_cmd}}` on the target app and the anti-pattern checker, and report both results. WHERE either fails, it shall not claim the work is complete. [B]
- **BD-10** Every SDK API fact in `cas-build`'s `SKILL.md` and references shall cite a mirror page, as a file plus an anchor or line, and every citation shall resolve. [S]
- **BD-11** WHEN the change is to an existing app, `cas-build` shall limit its edits to the requested capability and the code that capability touches. It shall fix AP violations only in that code. It shall report violations elsewhere as findings, with no edits, and refer them to `cas-upgrade` (Q1). WHERE the app builds its options inline and the change touches them, `cas-build` shall propose extracting an options module and ask before doing it. [B]
- **BD-12** Behavior scenarios shall run against a disposable copy of each pilot app, such as a git worktree or a temporary copy. After a scenario run, the pilot app's working tree shall be byte-identical to its state before the run (Q5). [S]

### 4.6 Anti-pattern rules (enforced by F-9, BD-2, BD-5, BD-8 and BD-9)

| Rule | Pattern that must not appear | Authority (mirror) |
|---|---|---|
| AP-1 | `allowedTools` used as a whitelist, with no `permissionMode: "dontAsk"`, `tools` or `disallowedTools` | `typescript.md:559`, `permissions.md:119` |
| AP-2 | A PreToolUse hook that returns `continue: false` to block one call | `hooks.md:256` |
| AP-3 | Imports of `unstable_v2_*` | `typescript-v2-preview.md:20` |
| AP-4 | An option key that isn't in the current `Options` table (for example `appendSystemPrompt`) | `typescript.md`, `Options` table |
| AP-5 | `TodoWrite` without `CLAUDE_CODE_ENABLE_TASKS=0`, or `'Skill'` in `allowedTools` instead of the `skills` option | `todo-tracking.md:34`, `skills.md:55` |
| AP-6 | `maxTurns` or `maxBudgetUsd` not set | `typescript.md:581` |
| AP-7 | `settingSources` left out, which silently loads user, project and local settings | `claude-code-features.md:20`, `:89` |
| AP-8 | An `Options` root that leaves out `model`, `cwd`, `systemPrompt` or `permissionMode`, or sets none of `allowedTools`, `tools` and `disallowedTools` (SA-7). `maxTurns`, `maxBudgetUsd` and `settingSources` stay with AP-6 and AP-7 | `typescript.md:563`, `:585`, `:590`, `:611` |

### 4.7 Authoring requirements (non-functional)

- **N-1** Each `SKILL.md` shall be at most 500 lines. Detailed material goes in `references/` (Claude Code skills docs, `skills.md:582`, retrieved 2026-12-06). [S]
- **N-2** Each skill's `description` shall be at most **1,024** characters, the Agent Skills spec limit that `skill-creator`'s `quick_validate.py` enforces (SA-1). The description plus `when_to_use` shall stay under the 1,536-character listing cap (`skills.md:427`). The description shall put the key use case first. [S]
- **N-3** The frontmatter `name` shall equal the directory name, be kebab-case and be at most 64 characters. The frontmatter shall carry `type: skill` and a `description`, following the house `sdd-*` convention. [S] re-implements these rules rather than calling `quick_validate.py`, because that script rejects the `type` key (SA-2). [S]
- **N-4** `cas-build/references/` shall split by sub-area (harness, tools, I/O and state, recovery). Each file shall be at most 300 lines. [S]
- **N-5** In trigger evals run with all three `cas-*` skills installed and the routing pointer from the bundle's `INSTALL.md` in the project's `CLAUDE.md` (SA-4), each of the three skills shall route at least 18 of 20 prompts correctly. Each set is 10 prompts that should trigger the skill and 10 near-misses that belong to `sdd-*` or another skill. This tests hypothesis H4. [T]
- **N-6** Adding the family shall introduce no new runtime dependency to any demo app. [S]
- **N-7** The [AP] checker shall ship inside `cas-build` as a zero-dependency Node ESM script that runs on Node 18.14 or later with no `npm install`. It shall work at the token or regular-expression level. For each finding it shall print the rule id, `file:line` and the mirror citation. It shall exit nonzero on any finding and zero when the code is clean (Q3). [S]
- **N-8** Every rule from AP-1 to AP-7 shall have at least one fixture that must be flagged and one that must not, and the checker shall pass all of them. The workspace gate (`scripts/cas_verify.mjs`, not a skill file, per SA-3 and B-6) shall confirm that every real occurrence from brainstorm §3 that still exists in this workspace's demos is flagged. AP-2 has fixtures only, because the F1 cleanup already fixed its real occurrences. [S]

## 5. Hypotheses carried from the brainstorm

| # | Hypothesis | Status coming in | What this spec does with it |
|---|---|---|---|
| H1 | The upstream sections map onto stages, so each skill has a bounded set of pages to cite | Validated | L-1, FR-3, BD-10 |
| H2 | Citing the mirror avoids drift | Validated and strengthened | F-2, BD-10, AP-1 to AP-7 |
| H3 | Efficiency signals cost nothing to collect; correctness needs graders | Partly validated | FR-4 (grader type per seed task), BD-5 |
| H4 | No trigger collision with `sdd-*` | **Not yet tested** | N-5 tests it |
| H5 | TypeScript only is enough here | Validated | F-3 |
| H6 | The four-way diagnosis can route Verify failures | Plausible | L-3 (its table only; it runs once `cas-eval` exists) |

## 6. Verification (the feature's own gate, since `check_gate` and `test_gate` are `<none>`)

| Method | What it is | Criteria it covers |
|---|---|---|
| **[S] structural check** | A deterministic script. It checks file presence, frontmatter, line and character limits, that placeholders belong to the schema, that mirror citations resolve, that the Cursor mirror is byte-identical, and that no workspace-only paths appear | B-1 to B-3, B-5, B-6, L-1, L-3, L-4, FR-1, FR-3, FR-4, FR-7, BD-8, BD-10, BD-12, N-1 to N-4, N-6 |
| **[AP] anti-pattern checker** | The zero-dependency Node script from N-7, run over a target app's source. It stands in for `cas-eval` until that skill exists (R-2). BD-2 is checked through AP-1, AP-6, AP-7 and AP-8 (SA-7) | F-9, BD-2, BD-9, BD-11, N-7, N-8 |
| **[T] trigger eval** | A prompt set run through `scripts/cas_trigger_eval.py` (SA-5), a self-contained derivative of `skill-creator`'s `run_eval.py`, in the SA-4 setup with 3 runs per prompt, each prompt scored by majority | L-5, N-5, F-6 |
| **[B] behavior scenarios** | Scripted runs against disposable copies of `{{pilot_apps}}` (BD-12). `hello-world` covers F-*, BD-1 to BD-3, BD-8, BD-9 and BD-11; `simple-chatapp` covers BD-5 (resume) and BD-7 (streaming and UI). Each is each graded by a deterministic check where one exists (typecheck exit, [AP] clean, brief sections present) and otherwise by review. BD-5 and BD-8 are checked here, not by [AP] (SA-9) | F-1 to F-8, L-2, FR-1, FR-2, FR-4, FR-6, BD-1, BD-3 to BD-9 |
| **[R] human review** | Review at the stage gate | B-4, FR-5 |

**Baseline before implementation (Stage 4):**
- `python scripts/okf_lint.py` exits 0;
- `{{typecheck_cmd}}` on the pilot app exits 0.

Today, `hello-world` typechecks with exit 0 and the OKF lint shows 4 bundles with 0 warnings.

## 7. Ask-first items and ADR triggers

- **New abstraction:** a new skill family and a new binding contract (`.cas/binding.toml`). This needs **ADR-0001** in `docs/architecture/`, raised at plan time.
- **No new dependency.** The [AP] checker is zero-dependency Node (Q3). A TypeScript AST version is deferred to `cas-upgrade`, and it would need its own ADR.
- **Editing the constitution:** none planned. (The F1 cleanup already edited `README.md`; that is not part of this spec.)

## 8. Risks

- **R-1** The mirror goes stale. SDK 0.3.x has had about 200 releases. Mitigated by F-5 and the refresh procedure.
- **R-2** C1 tradeoff: `cas-build` ships before `cas-eval`. Mitigated by BD-9, which uses the deterministic typecheck and [AP] checks as a stand-in exit gate.
- **R-3** Trigger collision with `sdd-*` (H4). Mitigated by N-5, and by the L-5 wording that steers away from generic planning. The built-in `claude-api` skill turned out to be the real collision; the `CLAUDE.md` routing pointer (SA-4) mitigates it.

## 9. Clarify log

*(Filled in during the clarify pass. Each entry records the question, the recommended answer, the human's answer, and the criteria it changed.)*

| # | Question | Recommended | Answer | Criteria changed |
|---|---|---|---|---|
| Q1 | How far `cas-build` goes in existing (brownfield) apps | New apps plus targeted edits; fix AP violations only in touched code | **As recommended** | BD-1, BD-11 (new) |
| Q2 | What happens when `sdd-*` isn't installed (P1) | Fall back to a minimal flow (`sdd_skills = <none>`) and recommend installing `sdd-*` | **As recommended** | B-3, L-6 (new) |
| Q3 | The [AP] checker: build it in phase 1, and in which language | Yes: zero-dependency Node ESM, token or regex level | **As recommended** | N-7, N-8 (new), §6, §7 |
| Q4 | Where `cas-frame` writes the brief | `brief_home`, defaulting to the SDD `spec_home` | **As recommended** | B-3, FR-7 (new) |
| Q5 | Which pilot app(s) the behavior scenarios use | `hello-world` (primary) plus `simple-chatapp` | **As recommended** | §3, B-3 (`pilot_apps`), BD-12 (new), §6 |

## 10. Stage 3 checklist: is every criterion measurable?

The checklist reads each of the 48 criteria as a "unit test for English."
Results:

| Criterion | Finding | Action |
|---|---|---|
| BD-3 | "messages the agent can act on" couldn't be checked | **Tightened.** It now requires `isError: true` plus a message naming the failure and what to try instead |
| BD-7 | "follow the patterns" couldn't be checked | **Tightened.** It now requires `includePartialMessages: true`, rendering `stream_event` deltas, and an `AsyncIterable<SDKUserMessage>` for streaming input |
| N-2, N-3, N-8 | Amended at the plan gate | SA-1, SA-2, SA-3 applied |
| L-2 | "infer the stage" is measurable only with an expected answer | Every L-2 behavior scenario states the one skill it expects (scenarios file) |
| FR-5 | "without rewording" is a judgment call | Stays as [R]. The reviewer checks that each criterion fits one EARS pattern |
| F-4, F-5 | Each needs a triggering condition to test | The scenarios inject them: a copy pinned below a version gate (F-4), and a mirror copy with an old `retrieved` date (F-5) |
| All other criteria | Measurable as written | None |

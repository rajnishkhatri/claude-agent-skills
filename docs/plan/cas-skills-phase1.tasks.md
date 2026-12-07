---
type: plan
title: 'Tasks: cas-* skill family, phase 1'
description: 'Atomic, file-level task list with dependencies, parallel markers and pass/fail checks mapped one-to-one to the phase 1 spec criteria, plus the Stage 4 analysis.'
tags: [plan, tasks, cas, agent-sdk, sdd-stage-3]
---

# Tasks: `cas-*` skill family, phase 1

**Implements:** [spec](cas-skills-phase1.spec.md) (approved, amended) ·
[plan](cas-skills-phase1.plan.md) (approved) ·
[ADR-0001](../architecture/0001-cas-skill-family.md) (Accepted).
**Status:** Ready for `sdd-implement`. The Stage 4 analysis (§4) found no
CRITICAL issues.

**Legend:**
- **[P]** means the task can run in parallel with the other [P] tasks in its phase.
- **⛔** marks a human gate.

**Commands used in the pass/fail checks:**

| Short name | Command |
|---|---|
| `CHECK` | `node .claude/skills/cas-lifecycle/scripts/cas_check.mjs --skills-root .claude/skills --mirror docs/reference/agent-sdk` |
| `APTEST` | `CAS_MIRROR=docs/reference/agent-sdk node --test .claude/skills/cas-build/scripts/cas_ap_check.test.mjs` |
| `STEST` | `node --test .claude/skills/cas-lifecycle/scripts/cas_check.test.mjs` |
| `VERIFY` | `node scripts/cas_verify.mjs` |
| `LINT` | `python scripts/okf_lint.py` |

`APTEST` and `STEST` were amended by T-32 (2026-12-07). They used to pass the `scripts/`
directory, but Node 22 loads a `node --test` argument as a module and fails on a directory,
so each now names its test file. `APTEST` also sets `CAS_MIRROR`, as `VERIFY` does, so it
runs the no-STALE check against the real mirror too.

## 1. Shared rule for every `SKILL.md`

Each `SKILL.md` opens with a **"Before you start"** section that carries:
- **binding resolution** (F-1);
- a **mirror check** (F-2);
- a **mirror-age warning** (F-5);
- a **TypeScript-only check** (F-3), in `cas-frame` and `cas-build`.

The plan's §5 outlines left out F-1 and F-2 for `cas-frame` and `cas-build`.
The Stage 4 analysis caught that (A-2), and this rule closes the gap.

## 2. Tasks

### Phase A: gate infrastructure (TDD)

| ID | Task | Files | Depends on | Pass/fail | Criteria |
|---|---|---|---|---|---|
| T-00 | Snapshot the baseline. Hash every demo `package.json` and lockfile. Record that `LINT` exits 0 and that `tsc` exits 0 for both pilots | `scripts/cas_verify.baseline.json` | none | The file exists. The hashes match the working tree at the moment it is written. Both baseline commands exit 0 | N-6 (baseline) |
| T-01 | Write the master binding files: 8-key schema (key, what it abstracts, reference value, fill-prompt), template, first-run flow, reference values | `docs/skills/cas-skills-bundle/_cas/{binding.schema.md, binding.template.toml, FIRST_RUN.md, binding.reference.toml}` | none | The schema table has exactly the 8 keys of spec B-3, each with a fill-prompt and a value. `FIRST_RUN.md` runs inspect, propose, confirm, persist and says "never run a guessed command" | B-1, B-3, F-1 |
| T-02 [P] | **Red.** Fixtures for the [AP] checker: for each rule, one `flag.ts` (must be flagged) and one `clean.ts` (must not be). Fixtures for exit 2 (no mirror) and for a STALE rule (a mirror copy with one source phrase removed). The test file | `.claude/skills/cas-build/scripts/fixtures/ap-{1..7}/{flag,clean}.ts`, `fixtures/mirror-stale/`, `cas_ap_check.test.mjs` | T-01 | `APTEST` **fails**, because the checker doesn't exist yet | N-8 (fixtures), N-7 |
| T-03 | **Green, part 1.** Checker core: command line, finding the mirror, the tokenizer (strings, template literals, comments, brace and bracket matching), detecting options objects (`query(` … `options:` and `: Options =` / `satisfies Options`), top-level keys and spread detection, exit codes 0, 1 and 2 | `.claude/skills/cas-build/scripts/cas_ap_check.mjs` | T-02 | The tokenizer and extraction tests and the exit-2 test pass | N-7, F-2 |
| T-04 | **Green, part 2.** Rules AP-1 to AP-7. Parse the valid `Options` keys from mirror `typescript.md` (66 keys today). Each rule's `{file, needle}` source citation is resolved at run time to `page:line`, and a missing phrase marks the rule STALE (exit 2). Output format `AP-n file:line msg (mirror: page:line)` | `cas_ap_check.mjs` | T-03 | `APTEST` passes **all** fixtures, including STALE. No dependencies outside Node built-ins (`grep -E "from '(?!node:)"` finds nothing) | N-7, N-8, F-9, BD-2, BD-5, BD-8 |
| T-05 [P] | **Red.** Tests for the structural checker. They build temporary skill trees: one good, and one bad variant per check from plan §4.2 | `.claude/skills/cas-lifecycle/scripts/cas_check.test.mjs` | T-01 | `STEST` **fails**, because the checker doesn't exist yet | the [S] checker's correctness |
| T-06 | **Green.** `cas_check.mjs` with every check from plan §4.2. The B-6 forbidden-path list comes **only** from `sdk_docs_mirror` and the `app_roots` entries, as path tokens (A-4) | `.claude/skills/cas-lifecycle/scripts/cas_check.mjs` | T-05 | `STEST` passes | B-1, B-2, B-3, B-5, B-6, L-1, L-3, L-4, FR-1, FR-3, FR-4, FR-7, BD-8, BD-10, N-1 to N-4 |
| T-07 | The workspace gate script. It runs `CHECK`, `APTEST`, `STEST`, an **expected-findings manifest** for the demos (A-3), the baseline hashes, `tsc` on the pilots, and `LINT`. It prints a pass/fail line per step | `scripts/cas_verify.mjs` | T-00, T-04, T-06 | `VERIFY` runs every step. Until Phase C, the only failures it reports are `CHECK` items about skills that don't exist yet | N-6, N-8 (demo half, SA-3), the baseline |

### Phase B: content

| ID | Task | Files | Depends on | Pass/fail | Criteria |
|---|---|---|---|---|---|
| T-08 [P] | `topology.md`: the complexity ladder (with the stop when no agent is needed); the three topologies, saying which steps code controls and which the model decides; the three loop shapes; the four-way choice among Agent SDK, CLI, Client SDK and Managed Agents. Every claim carries a `mirror:` citation | `.claude/skills/cas-frame/references/topology.md` | T-06 | `CHECK` passes for this file: citations resolve, at most 300 lines, no workspace paths | FR-2, FR-3, F-8 |
| T-09 [P] | `brief-template.md`: every FR-1 section, OKF frontmatter (`type: specification`, tag `agent-brief`), and a seed-task table with at least 5 rows (input, expected outcome, grader type, criterion it covers) | `.claude/skills/cas-frame/references/brief-template.md` | T-06 | `CHECK` brief-template checks pass | FR-1, FR-4, FR-7 |
| T-10 | `cas-frame/SKILL.md`: "Before you start" (§1), the steps, the explicit "no application code" rule, the hand-off to `cas-build` and `sdd-spec` | `.claude/skills/cas-frame/SKILL.md` | T-08, T-09 | `CHECK` passes: at most 500 lines, name and description rules, `type: skill`, placeholders in the schema | FR-1 to FR-7, F-1 to F-3, F-5, F-8, N-1 to N-3 |
| T-11 [P] | `harness.md`: the typed options module (`Options` from the SDK), every key from BD-2 set explicitly, the `settingSources` default trap, `systemPrompt` forms, budgets | `.claude/skills/cas-build/references/harness.md` | T-06 | `CHECK` passes for this file | BD-1, BD-2, BD-10 |
| T-12 [P] | `tools.md`: `tool()` and `createSdkMcpServer()` registered at the top level of `mcpServers`, Zod v4, MCP annotations, `isError: true` error messages, subagents through `agents` with caps set via `env` | `.claude/skills/cas-build/references/tools.md` | T-06 | `CHECK` passes for this file | BD-3, BD-6, BD-10 |
| T-13 [P] | `io-state.md`: `includePartialMessages` with `stream_event` rendering, an `AsyncIterable<SDKUserMessage>` for streaming input, step contracts through `outputFormat` (G2), sessions | `.claude/skills/cas-build/references/io-state.md` | T-06 | `CHECK` passes for this file | BD-4, BD-7, BD-10 |
| T-14 [P] | `recovery.md`: handling for all 5 result subtypes, persisting `session_id` for resume, idempotency (`idempotentHint`), `error_max_structured_output_retries` (G3) | `.claude/skills/cas-build/references/recovery.md` | T-06 | `CHECK` passes for this file | BD-5, BD-10 |
| T-15 [P] | `anti-patterns.md`: AP-1 to AP-7, each with the wrong pattern, the right pattern and a `mirror:` citation, matching the checker's rule IDs | `.claude/skills/cas-build/references/anti-patterns.md` | T-04, T-06 | `CHECK` passes. The rule IDs match the `cas_ap_check.mjs` rule table exactly | F-9, BD-8, BD-10 |
| T-16 | `cas-build/SKILL.md`: "Before you start" (§1) plus reading the installed SDK version (F-4); the two entry modes, new agent or targeted edit; six steps, one per reference file; the minimum permission baseline; exit checks (`typecheck_cmd` and `cas_ap_check`); out-of-scope findings referred to `cas-upgrade` | `.claude/skills/cas-build/SKILL.md` | T-11 to T-15 | `CHECK` passes. Includes `permissionDecision: "deny"` and refers to `cas-guard` | BD-1 to BD-11, F-1 to F-5, F-9, N-1 to N-3 |
| T-17 | `cas-lifecycle/SKILL.md`: "Before you start"; the 7-skill table (status and mirror pages); the rule for inferring the stage; the A3 split; the fallback when `sdd_skills = <none>`; the 4-row table routing Verify failures; "planned" handling | `.claude/skills/cas-lifecycle/SKILL.md` | T-10, T-16 | `CHECK` passes for router checks L-1, L-3 and L-4 | L-1 to L-6, F-1, F-2, F-5 to F-7, N-1 to N-3 |

### Phase C: packaging

| ID | Task | Files | Depends on | Pass/fail | Criteria |
|---|---|---|---|---|---|
| T-18 [P] | Copy the three `_cas/` binding files into each skill | `.claude/skills/cas-{lifecycle,frame,build}/{binding.schema.md, binding.template.toml, FIRST_RUN.md}` | T-01, Phase B | `CHECK` B-1 byte-identity passes | B-1 |
| T-19 [P] | `INSTALL.md`: install steps for Claude Code and Cursor, the `cp` sync loop, how to run `CHECK` and `cas_ap_check` | `docs/skills/cas-skills-bundle/INSTALL.md` | T-01 | Each command in it runs as written on this repo | B-1, B-5 |
| T-20 | Mirror the Cursor copies: `cp -R` the three skill trees | `.cursor/skills/cas-{lifecycle,frame,build}/` | T-18 | `CHECK --cursor-root .cursor/skills` passes the B-5 identity check | B-5 |
| T-21 ⛔ | Propose `.cas/binding.toml` (the reference values), **show it, and wait for the human to confirm**, then write it | `.cas/binding.toml` | T-01 | Written only after an explicit yes in chat. Its contents equal what was confirmed | B-4 |

### Phase D: verification

| ID | Task | Files | Depends on | Pass/fail | Criteria |
|---|---|---|---|---|---|
| T-22 | Gate: `VERIFY` fully green | none | Phase C | `VERIFY` exits 0 | everything [S] and [AP] |
| T-23 | Write the behavior scenarios. Each has: setup (an `rsync` working-tree copy of a pilot, `node_modules` symlinked), the prompt, the **one expected next skill** where L-2 applies, the expected outcome, and the grader. The trigger conditions are injected: no binding (F-1); a moved mirror (F-2); a copy of `research-agent` (F-3); a copy pinned below a version gate (F-4); a mirror copy with an old `retrieved` date (F-5); process requests (F-6, L-6); a planned stage (F-7); a single-call task (F-8) | `docs/plan/cas-skills-phase1.scenarios.md` | Phase B | Every [B] criterion in spec §6 maps to at least one scenario with a deterministic grader or a named reviewer check | the [B] rows, L-2, FR-5 |
| T-24 | Run the scenarios. Before and after each run, record a hash of each pilot's tree. Record each result in the scenarios file | `docs/plan/cas-skills-phase1.scenarios.md` (results) | T-22, T-23 | Every scenario passes. The pilot trees hash the same before and after | F-1 to F-9, L-2, L-6, FR-1, FR-2, FR-4 to FR-6, BD-1, BD-3 to BD-7, BD-9, BD-11, BD-12 |
| T-25 [P] | Trigger eval sets: per skill, 10 prompts that should trigger it and 10 near-misses aimed at `sdd-*` or other skills | `docs/plan/evals/cas-{lifecycle,frame,build}.trigger.json` | Phase B | Each file is valid JSON: exactly 20 `{query, should_trigger}` items, 10 of each | N-5, L-5 |
| T-26 | Run the trigger evals with `skill-creator`'s `run_eval.py` **from a scratch project that has only `sdd-*` installed** (A-5). Below 18/20, run `run_loop.py` description optimization once. Still below → `sdd-replan` | results recorded in the scenarios file | T-25, T-22 | At least 18/20 per skill | N-5, L-5, F-6 |
| T-27 | Close-out: final `VERIFY` and `LINT`, add entries to the plan and ADR logs, hand off to `sdd-converge` | `docs/plan/log.md`, `docs/architecture/log.md` | T-24, T-26 | Both exit 0, and the log entries exist | none |

**Critical path:** T-01 → T-02 → T-03 → T-04 → T-06\* → T-11..T-15 → T-16 → T-17 → T-18 → T-20 → T-22 → T-24 → T-27.
(\*T-05 and T-06 run in parallel with T-02 to T-04, and B-phase content needs T-06.)

**Parallel groups:**
- {T-02 to T-04} ∥ {T-05, T-06};
- {T-08, T-09} ∥ {T-11 to T-15};
- {T-18, T-19};
- {T-23, T-25}, then {T-24, T-26}.

## 3. Coverage matrix (every spec criterion has a task that builds it and a task that checks it)

| Criteria | Built in | Checked in |
|---|---|---|
| F-1 | T-01, T-10, T-16, T-17 | T-24 |
| F-2 | T-03, T-10, T-16, T-17 | T-04 (exit 2), T-24 |
| F-3 | T-10, T-16 | T-24 |
| F-4 | T-16 | T-24 |
| F-5 | T-10, T-16, T-17 | T-24 |
| F-6, F-7 | T-17 | T-24, T-26 |
| F-8 | T-08, T-10 | T-24 |
| F-9 | T-04, T-15, T-16 | T-04, T-24 |
| B-1 | T-01, T-18 | T-22 |
| B-2, B-3, B-6 | T-01, all content tasks | T-22 |
| B-4 | T-21 ⛔ | the human gate |
| B-5 | T-20 | T-22 |
| L-1, L-3, L-4 | T-17 | T-22 |
| L-2, L-6 | T-17 | T-24 |
| L-5 | T-17 | T-26 |
| FR-1, FR-4, FR-7 | T-09, T-10 | T-22, T-24 |
| FR-2, FR-3 | T-08, T-10 | T-22, T-24 |
| FR-5 | T-09 | T-24 (review) |
| FR-6 | T-10 | T-24 |
| BD-1, BD-2 | T-11, T-16 | T-24, and [AP] in T-24 |
| BD-3, BD-6 | T-12, T-16 | T-24 |
| BD-4, BD-7 | T-13, T-16 | T-24 (BD-7 on `simple-chatapp`) |
| BD-5 | T-14, T-16 | T-24 (on `simple-chatapp`) |
| BD-8 | T-15, T-16 | T-22, [AP] |
| BD-9, BD-11 | T-16 | T-24 |
| BD-10 | T-11 to T-16 | T-22 |
| BD-12 | T-23 | T-24 (tree hashes) |
| N-1 to N-4 | all content tasks | T-22 |
| N-5 | T-25 | T-26 |
| N-6 | T-00 | T-07, T-22 |
| N-7, N-8 | T-02 to T-04, T-07 | T-04, T-22 |

The matrix covers all 48 of 48 criteria. None has zero coverage.

## 4. Stage 4 analysis (read-only cross-check: spec ↔ plan ↔ tasks ↔ constitution)

**Severity:**
- **CRITICAL** = an invariant violation, a criterion with zero coverage, or a reference to a file or API that doesn't exist.
- **MEDIUM** = an inconsistency fixed in this task list.
- **LOW** = noted, no action.

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| A-1 | none CRITICAL | Constitution (`README.md`: local demos): no edits, no new service, no new dependency. ADR-0001 is Accepted for the one new abstraction | Pass |
| A-2 | MEDIUM | Plan §5 left F-1 and F-2 out of the `cas-frame` and `cas-build` outlines, although F-1 and F-2 apply to *every* skill | §1 shared rule. T-10 and T-16 now cite F-1 and F-2 |
| A-3 | MEDIUM | Plan §4.3 step 3 said "nothing unexpected in the pilots after a cleanup," but the pilots *still* have real AP-1, AP-6 and AP-7 drift (for example `simple-chatapp/server/ai-client.ts:67-83` has no `permissionMode`, `settingSources` or `maxBudgetUsd`) | T-07 uses an **expected-findings manifest** per demo, which is an exact set for the pilots and a superset check for N-8 |
| A-4 | MEDIUM | B-6 as planned ("any path value in the reference binding") would forbid generic strings such as `.claude/skills` (`sdd_skills`) and `docs/plan/` (`brief_home`), which skills can legitimately mention | T-06 limits the forbidden list to `sdk_docs_mirror` and the `app_roots` entries, as path tokens |
| A-5 | MEDIUM | `run_eval.py` writes a *temporary command file* under `.claude/commands/` and deletes it afterward (`run_eval.py:53-57`, `:181`). If the real `cas-*` skills are installed too, Claude may pick the real one, which counts as a false miss | T-26 runs from a scratch project that has only `sdd-*` installed |
| A-6 | LOW | Spec §6 tags BD-12 as [S], but it is checked during the scenario run (T-24 tree hashes) | The check is still deterministic. No change |
| A-7 | LOW | `parse_skill_md` in `skill-creator` reads only `name` and `description`, so `type: skill` doesn't break `run_eval.py` (`utils.py:7-32`) | Confirms SA-2 |

**Grounding pass.** Every API and file the tasks reference was probed:

| Reference | Evidence |
|---|---|
| `Options` type exported | `hello-world/node_modules/@anthropic-ai/claude-agent-sdk/sdk.d.ts:1701` |
| `tool` and `createSdkMcpServer` exported | `sdk.d.ts`, 3 matching exports |
| Valid option keys | 66 parsed from the mirror `Options` table, including `outputFormat`, `includePartialMessages`, `agents`, `env`, `skills`, `settingSources`, `maxBudgetUsd` and `executable`. `appendSystemPrompt` is absent, as AP-4 expects |
| `isError` | `custom-tools.md:48`, `:434` |
| `stream_event` | `streaming-output.md:73` |
| MCP annotations | `custom-tools.md#add-tool-annotations` (`:334`, `idempotentHint` `:342`) |
| Subagent caps | `subagents.md:635` |
| `skill-creator` scripts | `run_eval.py` and `run_loop.py` exist, and their `--eval-set` and `--skill-path` arguments are confirmed |
| Node | v22.14.0 locally, which meets the 18.14 minimum. `node:test` is built in |

**Baseline** (`check_gate` and `test_gate` are `<none>`, so the feature
baseline from spec §6 applies):
- `LINT` exits 0 (5 bundles, 0 warnings).
- `hello-world` and `simple-chatapp` typecheck with exit 0 (re-checked
  2026-12-06).

**The baseline is green.**

## 5. Phase E: convergence, iteration 1 (append-only, `sdd-converge`)

Classified 2026-12-06 against all 48 spec criteria, using `VERIFY` (8/8), `CHECK` (18/18),
the behavior scenarios (70/70) and the trigger evals in
[cas-skills-phase1.scenarios.md](cas-skills-phase1.scenarios.md). **44 criteria pass.** The 4
still open, and the drift found, became the tasks below. Iteration 1 of at most 3; past that,
the loop stops for human review.

| ID | Task | source-ref | gap-type | Route |
|---|---|---|---|---|
| T-28 ⛔ | Write `.cas/binding.toml` with exactly the values the human confirms (the proposal is the reference binding) | B-4, T-21 | `missing` | human gate, then `sdd-implement` |
| T-29 | Decide how `cas-*` gets chosen over the bundled `claude-api` skill, which pre-empts every Agent SDK prompt. Option (a): add a project `CLAUDE.md` pointer as an INSTALL step, and re-measure N-5 with it and with all three `cas-*` installed together (measured with one skill at a time: 18/14/17 of 20). Option (b): keep N-5 as written and defer | N-5, L-5, T-26 (plain: 14/10/10 of 20) | `partial` | `sdd-replan` |
| T-30 | Human review: can the brief template's success criteria and the s07, s10 and s13 briefs be lifted into EARS without rewording? | FR-5 | `missing` (review) | human |
| T-31 | Spec or de-scope `scripts/cas_trigger_eval.py`, the local fix of skill-creator's `run_eval.py` (it registers commands, not skills, on Claude Code 2.1.185) | T-26 | `unrequested` | `sdd-replan` |
| T-32 | Amend the `APTEST`/`STEST` commands (tasks §2, plan) to pass test **file** paths, because `node --test <dir>` doesn't search a directory on Node 22 | T-02 to T-06 | `contradicts` | `sdd-replan` |
| T-33 | Decide how the skill trees are versioned. `.claude/` is gitignored and `.cursor/` is untracked, so `.claude/skills/cas-*` can't be committed as the plan lays them out. Options: `git add -f`, a `.gitignore` exception, or the bundle as source of truth with a copy step | plan file layout, B-5 | `contradicts` | `sdd-replan` (human decision) |

Recorded deviations that need no task:
- `cas_ap_check.mjs` follows same-file references and spreads with a base/override rule.
  This goes beyond the plan's checker sketch and was needed for N-8 (email-agent builds its
  options by reference).
- BD-3 says "Zod v4"; the mirror says `tool()` accepts Zod 3 and 4. This workspace's installed
  SDK (0.3.337) declares peer `zod ^4.0.0`, and `cas-build` tells the reader to follow the
  installed peer.
- T-26 skipped `run_loop.py`. The reason is in the scenarios file §4.

Status updates (append-only):
- 2026-12-07: **T-28 done.** The human approved the reference values at the gate, and
  `.cas/binding.toml` now holds them unchanged. `node scripts/cas_verify.mjs` passes 8/8
  and reports `binding: .cas/binding.toml`. B-4 passes, so 45 of 48 criteria now pass.

### Replan of T-29 (2026-12-07, `sdd-replan`)

The human chose option (a). It changes how N-5 is measured, so the spec changed first (SA-4,
recorded in plan §8). T-29 splits into these tasks, all done:

| ID | Task | source-ref | Result |
|---|---|---|---|
| T-34 | Spec amendment SA-4: N-5 is measured with all three `cas-*` installed and the `INSTALL.md` routing pointer in `CLAUDE.md`; R-3 updated | T-29, N-5 | done |
| T-35 | `INSTALL.md` step 1a, the routing pointer block. This repository's root `CLAUDE.md` carries the same block, byte for byte | T-29, L-5 | done |
| T-36 | `scripts/cas_trigger_eval.py`: `--with-skill` installs the family in every run, and each result records every run's first tool call | T-29 | done |
| T-37 | Re-measure under SA-4, 3 runs per prompt. Pointer v1: 17/16/18 of 20. Pointer v2, which adds "load the skill before answering" and "TypeScript only": 19/19/19. Held-out set: 23/24 | N-5, L-5 | done; **N-5 and L-5 pass** |
| T-38 | Amend ADR-0001: routing is the descriptions plus the `CLAUDE.md` pointer | T-29 | done |

Status after the replan: **47 of 48 criteria pass.** FR-5 (T-30, human review) is the one
still open. T-31, T-32 and T-33 remain open as drift decisions; for T-31, note that N-5's
measurement now depends on `scripts/cas_trigger_eval.py`.

Status updates (continued):
- 2026-12-07: **T-33 resolved** by the human's choice of a `.gitignore` exception. Line 1
  (`.claude`) became `**/.claude/*`, plus `!/.claude/skills/`, `/.claude/skills/*` and
  `!/.claude/skills/cas-*/`. The only status change is that the 57 files in the three `cas-*`
  folders became committable. The `sdd-*` and `okf-curator` skills, other root `.claude/`
  state and the demos' untracked `.claude/` content stay ignored, and the demos' tracked
  `.claude/` files are unaffected. The plan's file layout now holds as written (B-5).
  `INSTALL.md` §1 notes the exception.
- 2026-12-07: **T-31 resolved** by the human's choice to keep and spec
  `scripts/cas_trigger_eval.py`. Spec amendment SA-5 (plan §8) names it as the [T] method
  in spec §6. The script no longer imports `skill-creator`: its frontmatter parser is
  inlined, and it runs with `python3 -I`. It gained `--claude-md`, and it carries the
  Apache-2.0 notice of the upstream code it derives from
  (`scripts/cas_trigger_eval.LICENSE.txt`). `INSTALL.md` §6 has the N-5 command, which
  scored 18/18/18 when run verbatim. Pooled with the earlier v2 run, the scores are
  19/18/18, so N-5 still passes. Plan §2 lists the new files, and ADR-0001's compliance
  section names the harness.
- 2026-12-07: **T-32 done.** The `APTEST` and `STEST` commands in §2 now name their test
  files. Node 22.14 fails on the old directory form ("Cannot find module …/scripts"). Run
  verbatim, they pass 37/37 and 38/38, and `APTEST`'s real-mirror no-STALE test runs, not
  skipped. Line 1 of `cas_ap_check.test.mjs` said `node --test <this directory>` and now says
  `<path to this file>`; the Cursor copy was re-synced. The plan's wording, "`node --test`
  passes on both `*.test.mjs` files", was already right. That leaves T-30, the human review
  of FR-5, as the only open Phase E item.
- 2026-12-07: **T-30 done: FR-5 passes on human review, with the template tightened.** The
  human reviewed the 24 success criteria in the three briefs `cas-frame` wrote during the
  behavior runs (s07, s09 and s10). T-30 had named s13, but that brief was a test input for
  `cas-build`, so it doesn't count. Every criterion fits an EARS pattern. Four needed small
  rewording: two cited other criteria by ID, one switched subject, and one named a threshold
  with no value. On the human's choice, `brief-template.md` and `cas-frame/SKILL.md` §5 gained
  three rules: one subject, no references by ID, every value inline (with unsettled values
  listed under Open risks). The Cursor copy was re-synced and `CHECK` reports 0 failures. A
  fresh s10 run with the updated skill met all three rules in 16 of 16 criteria, and still
  had all 11 sections, 13 seed tasks, and no application code. **All 48 criteria now pass,
  and Phase E is converged in iteration 1 of 3.**
- 2026-12-07: **Sign-off.** Converged: all 48 criteria pass, and `VERIFY` passes 8/8 and
  `LINT` 0/0. ADR-0001 is amended and logged. Cleanup: the human chose to keep
  `docs/plan/evals/cas-behavior-review.html`, the review viewer.

## 6. Phase F: convergence, iteration 2 (append-only, `sdd-converge`)

Opened 2026-12-07 after three independent read-only reviews: checker and harness code, SDK
facts against the mirror and the installed `sdk.d.ts`, and spec conformance. They were run
before committing, at the human's request. Every finding below was re-checked by the
implementer, by reproducing it or by reading the cited source lines; a finding that couldn't
be confirmed isn't listed. **This withdraws the Phase E sign-off.** N-5's result is in doubt
until T-53 fixes the harness and T-54 re-measures, and the reviews show F-1, F-2, F-4, B-6, BD-2, BD-3, BD-10, N-7
and N-8 met only in part. Iteration 2 of at most 3.

**Skill content: wrong or uncited SDK facts** (route: `sdd-implement`)

| ID | Task | source-ref | gap-type |
|---|---|---|---|
| T-39 | `dontAsk` plus `allowedTools` doesn't deny everything else. Calls that need no approval in `default` mode still run: read-only Bash, `Agent`, reads inside the working directories (permissions.md:130, :302). Correct `cas-build` SKILL.md:142-144, tools.md:138-140, :185-186, anti-patterns.md:29 and harness.md:44. Say that `tools`, or bare-name `disallowedTools`, removes a tool | F-2, BD-2 | `partial` |
| T-40 | The Task tools are the default only on Opus 4.7, Sonnet 4.6, Haiku 4.5 and earlier; on other models nothing is available until the session opts in (todo-tracking.md:26, :40-42). Correct io-state.md §5 and the AP-5 "Why" and "Right" text, and list the opt-in routes | F-2 | `partial` |
| T-41 | On resume, each result's `total_cost_usd` already includes the earlier spend (cost-tracking.md:232). Correct recovery.md:85-87 so it doesn't tell readers to sum results | F-2, BD-5 | `partial` |
| T-42 | Fix the baseline PreToolUse guard (`cas-build` SKILL.md:150-160). Drop the `as any` (the skill bans it at :213); narrow on `hook_event_name`. Resolve the path before comparing it, so `..` can't escape `allowedRoot` | BD-8 | `partial` |
| T-43 | Add `mirror:` citations for the SDK facts in `cas-build/SKILL.md` (lines 57-72, 112-118, 132-148, 150-164); it has 1 today | BD-10 | `partial` |
| T-44 | Fix nine smaller citation and wording issues:<br>• `settingSources: []` isn't fully isolated, since `~/.claude.json` and auto memory still load;<br>• the `default`-mode citation and its v2.1.302 gate;<br>• cite sdk.d.ts:1762 for `'Skill'`;<br>• tool search is on by default;<br>• name the v0.3.327 gate;<br>• a crashed guard goes to the permission flow, and returning nothing counts as failing;<br>• budget overshoot also covers running subagents;<br>• `mirror:typescript-v2-preview.md:20` should cite a heading;<br>• Managed Agents can use a self-hosted sandbox | F-2, BD-10 | `partial` |
| T-45 | Drop `mirror:README.md` from the router table. That README was written in this workspace, so the citation fails against an upstream-only mirror | B-6 | `partial` |
| T-46 | Version gates. `cas-frame` should check the installed SDK against a gate before recommending a gated option (subagent caps: subagents.md:639, v0.3.219). `cas-build`'s gate search (`grep "Requires"`) also misses wording like "This section describes … v0.3.219 … and later" | F-4 | `partial` |

**Checkers, gate and harness** (route: `sdd-implement`, test-first)

| ID | Task | source-ref | gap-type |
|---|---|---|---|
| T-47 | `cas_ap_check`: spread order. `keyOf` lets a spread source beat a later root key, so `{ ...base, permissionMode: "default" }` passes AP-1 with exit 0 (reproduced) | F-9, N-7 | `partial` |
| T-48 | `cas_ap_check`: the tokenizer reads JSX `</b>` as a regex and drops line counts. A line after `<b>…</b>` hides 4 violations (reproduced), and email-agent's AP-5 is reported at line 146 when the code is at line 239 | F-9, N-7, N-8 | `partial` |
| T-49 | `cas_ap_check`: name resolution ignores scope. An unrelated `options = { method, headers }` is flagged as SDK options (reproduced) | F-9 | `partial` |
| T-50 | `cas_ap_check`: AP-5 should accept only `CLAUDE_CODE_ENABLE_TASKS=0`, not any value. Also: exit 2 when the checker crashes or scans no TS/JS file; flag AP-2 only in PreToolUse callbacks, including `HookCallback`; treat a function returning `Options` as a root | N-7, F-9 | `partial` |
| T-51 | `cas_check`: the B-6 regex misses paths that start with `./`, `../` or `/` (reproduced). It also reads only the first line of a plain multi-line description (N-2) | B-6, N-2 | `partial` |
| T-52 | `cas_verify`: the gate breaks on a checkout path with a space, because `URL.pathname` isn't decoded. It matches pilot findings per (rule, file), not per line, and should match per line. N-6 hashes only top-level manifests. A missing `pilot_apps` silently skips the typechecks. `--tree-hash` ignores symlinks and empty directories | N-6, N-8, BD-12 | `partial` |
| T-53 | `cas_trigger_eval.py`: compare the skill exactly. It matches the name anywhere in the tool input, `args` included. Score a run that errors as an error, not as "no trigger". Clean up the temp directories on every path. Parse the output still buffered when `claude` exits | N-5, SA-5 | `partial` |
| T-54 | Re-measure N-5 after T-53: both eval sets and the held-out sets, 3 runs per prompt. Until then, the 19/19/19 and 18/18/18 results can't rule out false hits that came from `args` text | N-5 | `partial` |

**Install docs and housekeeping** (route: `sdd-implement`)

| ID | Task | source-ref | gap-type |
|---|---|---|---|
| T-55 | Fix INSTALL.md §1. It copies from a bundle that has no skill directories, and it has no `mkdir -p`. Copy from a checkout of this repo's `.claude/skills/cas-*` instead | B-1, P1 | `missing` |
| T-56 | Label INSTALL.md's steps 3, 4 and 6 as this repository's values, and guard the `sdd-*` glob there against matching nothing. Align the Node version: 18 or 18.14+. Drop `binding.reference.toml` from FIRST_RUN's list of files inside a skill. Remove `scripts/__pycache__/` and ignore it | B-1, N-7 | `partial` |

**Spec and plan contradictions** (route: `sdd-replan`, human decisions)

| ID | Decision | source-ref | gap-type |
|---|---|---|---|
| T-57 | Binding resolution. F-1 has no reference-binding step, but plan §3, ADR-0001 and the skills do. The order is worded six ways, and the skills can't locate "the install bundle" because B-6 bans naming its path. **Recommended:** the skills follow F-1 (`.cas/binding.toml`, else the first-run flow); the reference binding stays a workspace-tooling fallback for the scripts only. Amend ADR-0001 to match | F-1, B-3 | `contradicts` |
| T-58 | BD-2 is verified by [AP], but no AP rule covers `model`, `cwd`, `systemPrompt` or `permissionMode`. **Recommended:** add AP-8, "an `Options` root is missing one of the BD-2 keys", to spec §4.6 | BD-2, BD-9 | `contradicts` |
| T-59 | BD-3 says "Zod v4", but the skill follows the installed SDK's peer range, which is Zod 4 here; the mirror supports Zod 3 and 4. **Recommended:** amend BD-3 to "the Zod major the installed SDK's peer range declares" | BD-3 | `contradicts` |
| T-60 | Spec §6 maps BD-5 and BD-8 to [AP], but no rule covers either. Plan §2 says `cas_verify` covers BD-12, but it has no BD-12 step. **Recommended:** re-map BD-5 and BD-8 to [B], and give BD-12 an automatic step in the gate | §6, plan §2 | `contradicts` |
| T-61 | Spreads. Plan §4.1 skips AP-6/7 for any spread, but the checker judges a trailing spread "because it can only override", which is wrong: a trailing spread can also add keys. **Recommended:** follow JavaScript order (T-47). Skip missing-key rules (AP-1, AP-6, AP-7, AP-8) whenever an unseen spread could supply the key, with an `info` line. Update the N-8 manifest (email-agent `ai-client.ts:88` would no longer be flagged) | N-8, plan §4.1 | `contradicts` |

### Phase F status (2026-12-07)

All 23 tasks are done. Decisions T-57 to T-61 were taken as recommended (the human's "yes, as
recommended") and recorded as SA-6 to SA-10 in the spec, plan and ADR-0001.

| Tasks | Result | Evidence |
|---|---|---|
| T-39 to T-46 | Done. Every corrected fact was re-read in the mirror before editing. T-42's guard typechecks under `strict` against SDK 0.3.337 and denies `../x`, `sub/../../x` and `/etc/passwd` | `cas_check` citations resolve; files within size limits (largest SKILL.md 243 lines) |
| T-47 to T-52 | Done test-first by a subagent; the implementer re-ran both suites and reproduced spread order (both directions), the JSX line count, scope and the unseen-spread `info` line | `cas_ap_check` tests 74/74 (was 37), `cas_check` 47/47 (was 38) |
| T-53 | Done: exact skill match, errored runs scored as errors, temp cleanup on every path, buffered output parsed | Stub tests, plus the T-54 run (0 errored runs, 0 temp folders left) |
| T-54 | **N-5 holds**: 20/18/19 of 20, held-out 22/24 | scenarios §4.2 |
| T-55, T-56 | Done. The `sdd-*` glob loop was tested in bash and zsh with and without `sdd-*` skills | INSTALL.md §1, the new "Steps 3, 4 and 6" note, §6 |
| T-57 to T-61 | SA-6 to SA-10 | spec status line, plan §8 |

**Gate:** `node scripts/cas_verify.mjs` passes 10/10, binding `.cas/binding.toml` (steps 1, 2a, 2b, 3,
4, 5 ×2, 6, and the new step 7 for BD-12 ×2). The N-8 manifest gained AP-8 on four demos, and
lost email-agent's AP-1 and AP-6 at `ai-client.ts:88`, which SA-10 turns into an `info` line.

**Found while converging, fixed in place:**
- AP-8 contradicted `harness.md`, which listed "Omitted" as a `systemPrompt` form. The form is
  now `systemPrompt: undefined`, written out (it typechecks under `strict`). The known false
  positive under `exactOptionalPropertyTypes` is documented in AP-8.
- `anti-patterns.md` now describes what the checker does: AP-2 only in PreToolUse callbacks,
  AP-5's `=0`, exit 2 for no files or a checker error, ambiguous spreads, what isn't seen.

**Regression on the iteration-1 scenario outputs** (new checker, app code only): the five build
scenarios that wrote harness code (s01, s04, s11, s12, s14) exit 0, with `info` lines only. s07
now exits 1: AP-8 flags its options function, which leaves `systemPrompt` unset on purpose with
a comment. That's the case the `harness.md` fix above covers; the old checker couldn't see it
because the options were returned from a function. The other scenarios didn't edit the pilot,
so they show its known findings.

**Known limits (not gaps against the spec):**
- `cas_ap_check` doesn't see options reached through `require()`, a dynamic `import()` or a
  wrapper's parameters.
- Step 7 hashes `.DS_Store` files too, as BD-12's "byte-identical" asks; opening a pilot folder
  in Finder fails step 7 until `--record-pilots` re-records it.
- Trigger evals: `cas-build` loaded for 2 of 3 runs of an Express-endpoint near-miss in an
  Agent SDK project. A note for phase 2 description work.

**Converged in iteration 2 of 3**, pending the human's sign-off (`sdd-converge` Stage 10).

### Sign-off (2026-12-07): signed

The human signed off phase 1 ("Sign off") on the Phase F state described above.

| Stage 10 item | Answer |
|---|---|
| 1. Converged | Yes, in iteration 2 of 3. All 48 criteria pass; N-5 at 20/18/19 of 20 with the fixed harness (scenarios §4.2) |
| 2. Gates green | `node scripts/cas_verify.mjs`: 10/10 steps pass (binding `.cas/binding.toml`), including both test suites (74/74, 47/47), the N-8 demo findings, N-6, both pilot typechecks, OKF lint and BD-12 |
| 3. ADR records | ADR-0001 amended twice (the `CLAUDE.md` pointer, SA-4; skill binding resolution, SA-6), each with an `index.md`/`log.md` entry |
| 4. Comprehension gates | Each decision was the human's, in their words: the binding (T-21), the pointer (T-29), keeping the harness (T-31), the gitignore exception (T-33), FR-5 (T-30), Phase F "as recommended", this sign-off |
| 5. Eval capture | No eval-capture rule is bound in this workspace. The phase's eval evidence is in `docs/plan/evals/` and the scenarios doc |
| 6. Blast-radius cleanup | Nothing to delete: no backup or scratch files in the repo; the fixture SA-10 turned clean was moved, not copied |

**After this state was verified**, another session integrated `cas-guard` on the human's
instruction ("Move on to integration"; see [cas-guard.handoff.md](cas-guard.handoff.md)). That
change edited `cas-lifecycle`'s description and routing table, the `CLAUDE.md` pointer and
`INSTALL.md`, and it owns its open items. Its four-skill trigger re-measure has `cas-lifecycle`
and `cas-build` at 17 of 20, below the N-5 bar, and on 2026-12-07 at 13:08 the gate was 10/11,
because the `cas-guard` Cursor copies were mid-change. This sign-off covers phase 1 as verified
here, not the integrated tree. Nothing is committed.


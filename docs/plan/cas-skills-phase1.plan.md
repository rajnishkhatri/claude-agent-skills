---
type: plan
title: 'Plan: cas-* skill family, phase 1 (cas-lifecycle, cas-frame, cas-build)'
description: 'Architecture, file-level touchpoints, checker designs, rollout order and spec amendments for phase 1 of the cas-* skill family.'
tags: [plan, cas, agent-sdk, skills, sdd-stage-2]
---

# Plan: `cas-*` skill family, phase 1

**Status:** Draft. **Waiting on the human plan gate.** Tasks are written only after this plan is approved.
**Implements:** [cas-skills-phase1.spec.md](cas-skills-phase1.spec.md) (approved 2026-12-06).
**Decision record:** [ADR-0001](../architecture/0001-cas-skill-family.md) (Proposed; becomes Accepted at this gate).

## 1. Design summary: the simplest thing that meets the spec

- **Mostly markdown.** Three skills, each made of a `SKILL.md`,
  `references/`, and the three binding files.
- **Two zero-dependency Node scripts that ship with the skills:**
  - `cas_check.mjs`, the structural checker, in `cas-lifecycle`;
  - `cas_ap_check.mjs`, the anti-pattern checker, in `cas-build`.

  Tests for both use the built-in `node:test`, which needs no install.
- **One workspace-level script,** `scripts/cas_verify.mjs`. It is this
  feature's gate, because `check_gate` and `test_gate` are `<none>`. It holds
  every check that needs this workspace's paths, which B-6 keeps out of the
  skills.

**Simpler options considered and rejected (the G1 statement):**

| What we're adding | What it buys | Simpler option rejected, and why |
|---|---|---|
| Binding contract (`.cas/binding.toml` plus schema) | Portability across repos (P1) | Hard-coded paths (P2): the human chose P1 |
| A structural checker instead of a sync tool | Drift between the many copies of the binding files and the Cursor mirror fails loudly | A sync or generator tool would be more machinery. The copies are made with a documented `cp` loop, and the checker enforces that they match |
| An anti-pattern checker that works on tokens and braces | A deterministic exit check for `cas-build` before `cas-eval` exists (R-2) | A TypeScript AST library: a new dependency plus an ADR. Pure line regexes: cannot tell top-level options keys from nested ones |
| No edit to `sdd-lifecycle` | Keeps the installed `sdd-*` bundle identical to its upstream source | Adding a routing row. We rely on the `cas-*` descriptions and the N-5 trigger evals instead, and revisit only if N-5 fails |

## 2. File-level touchpoints

All files are **new** unless marked *modified*.

| Path | Purpose | Spec criteria |
|---|---|---|
| `docs/skills/cas-skills-bundle/_cas/binding.schema.md` | **Master** binding vocabulary: 8 keys, a fill-prompt for each, and this workspace's reference value | B-1, B-2, B-3 |
| `docs/skills/cas-skills-bundle/_cas/binding.template.toml` | A template with `<fill>` values for other repos | B-1 |
| `docs/skills/cas-skills-bundle/_cas/FIRST_RUN.md` | The inspect, propose, confirm, persist flow | B-1, F-1 |
| `docs/skills/cas-skills-bundle/_cas/binding.reference.toml` | This workspace's values. Second in the resolution order | B-3, B-6 |
| `docs/skills/cas-skills-bundle/INSTALL.md` | Install steps for Claude Code and Cursor, the `cp` sync loop, how to run the checkers | B-1, B-5 |
| `.claude/skills/cas-lifecycle/SKILL.md` | The router | L-1 to L-6, F-6, F-7 |
| `.claude/skills/cas-lifecycle/scripts/cas_check.mjs` | [S] structural checker (§4.2) | the [S] rows in spec §6 |
| `.claude/skills/cas-lifecycle/scripts/cas_check.test.mjs` | `node:test` tests that run against temporary skill trees | the [S] checker's own correctness |
| `.claude/skills/cas-frame/SKILL.md` | Framing | FR-1 to FR-7, F-3, F-5, F-8 |
| `.claude/skills/cas-frame/references/brief-template.md` | The brief skeleton: all FR-1 sections, OKF frontmatter, a table with at least 5 seed-task rows | FR-1, FR-4, FR-7 |
| `.claude/skills/cas-frame/references/topology.md` | The complexity ladder, the three topologies (G1), the three loop shapes, and the choice among the four SDK alternatives, all with mirror citations | FR-2, FR-3, F-8 |
| `.claude/skills/cas-build/SKILL.md` | Building | BD-1 to BD-12, F-3, F-4, F-9 |
| `.claude/skills/cas-build/references/harness.md` | The options module, `settingSources`, `systemPrompt` forms, budgets, model and `cwd` | BD-1, BD-2 |
| `.claude/skills/cas-build/references/tools.md` | Custom tools, MCP annotations, top-level `mcpServers`, subagents and their caps | BD-3, BD-6 |
| `.claude/skills/cas-build/references/io-state.md` | Streaming input and output, structured outputs as step contracts (G2), sessions | BD-4, BD-7 |
| `.claude/skills/cas-build/references/recovery.md` | Handling each result subtype, resume via `session_id`, idempotency (G3) | BD-5 |
| `.claude/skills/cas-build/references/anti-patterns.md` | Readable versions of AP-1 to AP-8: wrong pattern, right pattern, citation | F-9, BD-8 |
| `.claude/skills/cas-build/scripts/cas_ap_check.mjs` | [AP] anti-pattern checker (§4.1) | N-7, F-9, BD-2, BD-9 |
| `.claude/skills/cas-build/scripts/cas_ap_check.test.mjs` | Tests driven by the fixtures | N-8 |
| `.claude/skills/cas-build/scripts/fixtures/ap-{1..8}/{flag,clean}.ts`, plus `spread/`, `scope/` and `tokenizer/` | One fixture that must be flagged and one that must not, per rule, plus the SA-10 spread, scope and tokenizer cases | N-8 |
| `.claude/skills/cas-{lifecycle,frame,build}/{binding.schema.md,binding.template.toml,FIRST_RUN.md}` | Byte copies of `_cas/` | B-1 |
| `.cursor/skills/cas-{lifecycle,frame,build}/**` | Byte copies of the three `.claude/skills/cas-*` trees | B-5 |
| `.cas/binding.toml` | The resolved binding, written **only after the human confirms it** | B-4 |
| `scripts/cas_verify.mjs` | The workspace gate (§4.3) | N-6, the demo half of N-8, BD-12, baseline |
| `scripts/cas_verify.baseline.json` | Hash snapshot of the demo `package.json` and lockfiles, taken at the start of Phase A | N-6 |
| `docs/plan/cas-skills-phase1.scenarios.md` | Behavior scenario scripts and how each is graded | the [B] rows, BD-12 |
| `docs/plan/evals/cas-{lifecycle,frame,build}.trigger.json` | Trigger eval sets: 3 skills × 20 prompts of the form `{query, should_trigger}` | N-5, L-5 |
| `docs/plan/evals/cas-{lifecycle,frame,build}.trigger.holdout.json` *(added at the T-29 replan)* | Held-out sets, 8 prompts each, never used to tune the pointer | N-5 |
| `docs/plan/evals/results/*.json` *(added at T-26 and the T-29 replan)* | Raw trigger results, each run's first tool call included | N-5 |
| `scripts/cas_trigger_eval.py`, `scripts/cas_trigger_eval.LICENSE.txt` *(added at the T-31 replan)* | The [T] harness (SA-5) and the Apache-2.0 text it is derived under | N-5, L-5, F-6 |
| `CLAUDE.md` *(added at the T-29 replan)* | This repository's copy of the routing pointer, `INSTALL.md` step 1a (SA-4) | N-5, L-5 |
| `.gitignore` *(modified at the T-33 replan)* | Un-ignores only `.claude/skills/cas-*/`, so the skill trees can be committed | B-5 |
| `docs/plan/cas-skills-phase1.tasks.md` | The task list (after this gate) | Stage 3 |
| `docs/architecture/0001-cas-skill-family.md` | ADR | §7 |
| `docs/architecture/index.md`, `log.md` *(modified)* | Register the ADR | n/a |

**Unchanged:** every demo app (N-6), `.sdd/binding.toml`, `.okf/binding.toml`,
`README.md` (the constitution), and every `sdd-*` skill.

## 3. Binding contract (B-3)

**Resolution order (amended by SA-6):**
- **Skills:** `.cas/binding.toml`, else the first-run flow, which needs human
  confirmation (spec F-1). A skill can't find the bundle's reference binding,
  because B-6 forbids naming its path, so it doesn't try.
- **This workspace's scripts** (`cas_check.mjs`, `cas_verify.mjs`):
  `--binding <file>` if given, else `.cas/binding.toml`, else
  `docs/skills/cas-skills-bundle/_cas/binding.reference.toml`.

| Key | Abstracts | This workspace's value | Fill-prompt |
|---|---|---|---|
| `sdk_docs_mirror` | The verbatim upstream docs mirror | `docs/reference/agent-sdk` | "Which directory holds the verbatim Agent SDK doc pages, with `source` and `retrieved` frontmatter?" |
| `sdk_docs_index_url` | Where a refresh downloads from | `https://code.claude.com/docs/llms.txt` | "Which docs index should a mirror refresh read?" |
| `mirror_max_age_days` | Staleness threshold (F-5) | `30` | "After how many days should the skills warn that the mirror is stale?" |
| `app_roots` | The TypeScript SDK apps in scope | the 7 TS demos (`research-agent` excluded: Python) | "Which directories are TypeScript apps that use `@anthropic-ai/claude-agent-sdk`?" |
| `typecheck_cmd` | Typecheck one app; `{app}` is replaced with the app root | `{app}/node_modules/.bin/tsc --noEmit -p {app}` | "What command typechecks one app? Use `{app}` for its root." |
| `pilot_apps` | Apps for behavior scenarios, primary first | `["hello-world", "simple-chatapp"]` | "Which apps should the behavior scenarios run against (as disposable copies)?" |
| `brief_home` | Where briefs go (Q4) | `docs/plan/` (the SDD `spec_home`) | "Where should agent briefs be written? The default is your SDD spec home." |
| `sdd_skills` | Whether `sdd-*` is installed (Q2) | `.claude/skills` (contains `sdd-lifecycle`) | "Where are the `sdd-*` skills installed? Use `<none>` if they aren't." |

## 4. How the checkers work

### 4.1 `cas_ap_check.mjs`: the anti-pattern checker (N-7, N-8)

- **Command line:** `node cas_ap_check.mjs [--mirror DIR] [--binding FILE] <app-root>...`.
  - It scans `*.ts`, `*.tsx`, `*.mts`, `*.mjs` and `*.js` files, skipping
    `node_modules/`, `dist/`, `build/` and `.git/`.
  - Exit codes:
    - **0** when the code is clean;
    - **1** when there are findings;
    - **2** when the checker can't verify (no mirror, or a stale rule source,
      below), matching F-2.
- **Finding the mirror:** `--mirror`, else `sdk_docs_mirror` read from
  `--binding` or `.cas/binding.toml` (a `key = "value"` line regex, so no TOML
  library is needed), else exit 2.
- **Tokenizer** (about 100 lines). It skips strings, template literals and
  comments, and matches braces and brackets. It finds **options objects** at
  two kinds of entry point:
  1. `query(` … `options:` `{` …;
  2. `: Options =` `{`, or `{` … `} satisfies Options`.

  For each options object it records the **top-level** keys (with line
  numbers and raw values) and whether the object contains a `...spread`.
- **Rules.**

  | Rule | Flags when |
  |---|---|
  | AP-1 | An options object has `allowedTools`, but `permissionMode` isn't `"dontAsk"` and it has neither `tools` nor `disallowedTools` |
  | AP-2 | A `continue: false` token appears in a PreToolUse callback, including one typed `HookCallback` (amended in Phase F: the old file-wide test flagged other hooks' kill switches) |
  | AP-3 | An identifier `unstable_v2_*` is imported from `@anthropic-ai/claude-agent-sdk` |
  | AP-4 | A top-level key isn't in the set of valid `Options` keys, **parsed at run time from the mirror's `typescript.md` `Options` table** (so it stays current when the mirror is refreshed) |
  | AP-5 | A `'TodoWrite'` string appears in a file that doesn't set `CLAUDE_CODE_ENABLE_TASKS` to `0`, or a `'Skill'` string appears inside an `allowedTools` array value |
  | AP-6 | `maxTurns` or `maxBudgetUsd` is absent |
  | AP-7 | `settingSources` is absent |
  | AP-8 | `model`, `cwd`, `systemPrompt` or `permissionMode` is absent, or none of `allowedTools`, `tools` and `disallowedTools` is set (SA-7) |

  **Spreads (amended by SA-10).** Keys resolve in JavaScript order: a later
  key or spread wins over an earlier one. A spread of an object literal in the
  same file is followed. A spread the checker can't see, anywhere in the
  object, may supply any key, so the missing-key rules (AP-1's mode check,
  AP-6, AP-7, AP-8) are skipped with an `info` line, and a visible unsafe
  value is still judged unless a later unseen spread could override it.
  Options roots also include a function whose declared return type is
  `Options`, and a name resolves to the nearest enclosing declaration, not
  to any same-named object in the file.
- **Checking each rule's source citation (risk R-1).** Each rule carries
  `{file, needle}`: a short exact phrase from the mirror. At startup the
  checker looks up each needle and prints the *current* line as the citation
  (for example `typescript.md:559`). A missing needle means the rule's source
  changed upstream. The checker then marks that rule **STALE**, skips it, and
  exits 2 after printing any other findings. This is what stops the rules
  from going stale silently.
- **Output:** one line per finding: `AP-n <file>:<line> <message> (mirror: <page>:<line>)`.

### 4.2 `cas_check.mjs`: the structural checker ([S])

**Command line:** `node cas_check.mjs [--skills-root DIR] [--mirror DIR] [--cursor-root DIR] [--binding FILE]`.

**Mirror citation syntax used in skill bodies:**
`mirror:<page>.md#<heading-slug>`. The slug is lowercased, has punctuation
removed and spaces turned into `-`. Citing headings is more stable than
citing line numbers.

| Check | Criteria |
|---|---|
| The three binding files are present in each skill and byte-identical to `_cas/` | B-1 |
| Each `{{placeholder}}` is a key in the schema table | B-2, B-3 |
| The schema has all 8 keys, each with a fill-prompt and a reference value | B-3 |
| `.cursor/skills/cas-*` is byte-identical to `.claude/skills/cas-*` (if present) | B-5 |
| No skill file contains a path value from `binding.reference.toml` | B-6 |
| The router lists 7 skills with a status, has the 4 routing rows, and contains the A3 split phrase | L-1, L-3, L-4 |
| The brief template has the FR-1 sections, at least 5 seed rows, and OKF frontmatter | FR-1, FR-4, FR-7 |
| Each `mirror:` citation resolves to an existing page and heading | FR-3, BD-10 |
| `cas-build` mentions `permissionDecision: "deny"` and refers to `cas-guard` | BD-8 |
| Each `SKILL.md` is at most 500 lines, and each reference file at most 300 lines | N-1, N-4 |
| `name` equals the directory name, is kebab-case and at most 64 characters; `type: skill` is present; the description is at most 1,024 characters (spec amendment SA-1) | N-2, N-3 |

### 4.3 `scripts/cas_verify.mjs`: the workspace gate

1. `node .claude/skills/cas-lifecycle/scripts/cas_check.mjs` exits 0.
2. `node --test` passes on both `*.test.mjs` files.
3. **The demo half of N-8:** `cas_ap_check.mjs` run on the demos reports
   *at least* the brainstorm §3 occurrences that still exist (expected rule
   IDs are listed per demo, for example `hello-world-v2` → AP-3), and nothing
   unexpected in the pilot apps after a cleanup.
4. **N-6:** the SHA-256 of every demo `package.json` and lockfile matches
   `scripts/cas_verify.baseline.json`. That snapshot is taken at the start of
   Phase A. It is **not** compared with `HEAD`, because the pilots carry the
   human's uncommitted SDK upgrades (`^0.1.x` → `^0.3.337`), and a `git diff
   HEAD` check would fail on those.
5. `{typecheck_cmd}` exits 0 for each of `pilot_apps`. An empty or missing
   `pilot_apps` fails the step instead of skipping it.
6. `python scripts/okf_lint.py` exits 0.
7. **BD-12 (added by SA-9):** a tree hash of each pilot app (symlinks and
   empty directories included, `node_modules` excluded) matches the one
   recorded in `scripts/cas_verify.baseline.json`. After an intended edit to
   a pilot, `node scripts/cas_verify.mjs --record-pilots` re-records it.

## 5. Skill content outline

- **`cas-lifecycle`**
  - Binding resolution and F-2 behavior.
  - The 7-row stage table, with status and mirror pages per stage.
  - A rule for inferring the stage from the user's situation (L-2).
  - The A3 split, with process requests routed to named `sdd-*` skills.
  - The fallback flow for `sdd_skills = <none>` (L-6).
  - The table that routes Verify failures back to a stage (L-3).
  - "Planned" handling for skills that aren't installed (F-7).
- **`cas-frame`**
  - Pre-checks: TypeScript-only (F-3) and mirror age (F-5).
  - The complexity ladder, which can stop with a recommendation not to build
    an agent (F-8).
  - Choosing among the four SDK alternatives (FR-2).
  - Topology and loop shape (FR-3, G1).
  - Budgets and the five pre-run questions.
  - Writing seed eval tasks (FR-4).
  - Writing the brief from the template (FR-1, FR-7).
  - An explicit "no application code" rule (FR-6).
- **`cas-build`**
  - Pre-checks: F-3, and reading the installed SDK version for F-4.
  - Two entry modes: a new agent from a brief, or a targeted edit
    (BD-1, BD-11).
  - Six steps, each pointing at one reference file:
    1. options module;
    2. tools;
    3. I/O and state;
    4. recovery;
    5. minimum permission baseline (BD-8);
    6. exit checks: typecheck plus [AP] (BD-9).
  - Findings outside the requested scope go to `cas-upgrade` (BD-11).

## 6. Rollout order (TDD wherever there is code)

| Phase | Steps | Depends on | Can run in parallel? |
|---|---|---|---|
| **A: gate infrastructure** | A1 binding master and reference files. A2 [AP] fixtures and tests (red). A3 `cas_ap_check.mjs` (green). A4 [S] tests (red). A5 `cas_check.mjs` (green) | ADR-0001 accepted | A2–A3 run in parallel with A4–A5 once A1 is done |
| **B: content** | B1 `cas-frame` references and `SKILL.md`. B2 the five `cas-build` reference files and `SKILL.md`. B3 `cas-lifecycle` `SKILL.md` | A1. A5 to self-check | B1 and B2 in parallel; B3 after both, since it lists their status |
| **C: packaging** | C1 copy the binding files into each skill. C2 Cursor mirror. C3 `INSTALL.md`. C4 propose `.cas/binding.toml` and **wait for the human to confirm** (B-4) | B | C1–C3 in parallel; C4 is a human gate |
| **D: verification** | D1 `scripts/cas_verify.mjs` passes. D2 behavior scenarios on **working-tree copies** of the pilots: `rsync` of the current tree, excluding `node_modules`, which is then symlinked. *Not* `git worktree`, which would check out `HEAD`'s 0.1.x SDK pins with no installed packages (BD-12). D3 trigger evals (N-5) | C | D2 and D3 in parallel |

**Calendar and cost note for D3:**
- `skill-creator`'s `run_eval.py` runs `claude -p` 3 times per query by
  default, with a 0.5 trigger threshold.
- 3 skills × 20 queries × 3 runs comes to **180 headless Claude runs**.
- Run it once at Stage 8, then again only when a description changes.

## 7. Constitution and ask-first check

- **Constitution (`README.md`):** these are local demos, and nothing here
  changes that framing or edits the README. **Pass.**
- **New abstraction:** a skill family and a binding contract. **ADR-0001**,
  Proposed.
- **New dependency:** none. Node built-ins only; `node:test` for tests.
  **Pass.**
- **New service:** none. **Pass.**

## 8. Spec amendments the plan proposes (approve them at this gate)

| ID | Change | Why (evidence) |
|---|---|---|
| **SA-1** | N-2 changes from "should ≤ 1,024" to **"shall ≤ 1,024"** description characters | The Agent Skills spec limit is enforced by `skill-creator`'s `quick_validate.py` (line 83: maximum 1024). The 1,536 listing cap is looser |
| **SA-2** | N-3 keeps `type: skill`, but [S] **re-implements** the name and description rules instead of calling `skill-creator`'s `quick_validate.py` | `quick_validate.py:42` allows only `{name, description, license, allowed-tools, metadata, compatibility}`, so it would reject the house `type` key. The `sdd-*` skills already carry `type: skill` and load fine in Claude Code |
| **SA-3** | N-8's check of real demo occurrences moves to `scripts/cas_verify.mjs` | B-6 forbids paths that exist only in this workspace inside the skills, and the demo paths are such paths |
| **SA-4** | N-5 is measured with all three `cas-*` skills installed and the `INSTALL.md` routing pointer in the project's `CLAUDE.md`. Added by `sdd-replan` on 2026-12-07; the human chose T-29 option (a) | Claude Code's built-in `claude-api` skill tells the model to load it first for any prompt naming Claude or `@anthropic-ai`, so descriptions alone scored 14/10/10 of 20. Rewording a description didn't help; the pointer did ([scenarios §4](cas-skills-phase1.scenarios.md)) |
| **SA-5** | The [T] method (spec §6) runs `scripts/cas_trigger_eval.py`, not `skill-creator`'s description loop. Like `scripts/cas_verify.mjs`, it is a workspace script, not a skill file. Added by `sdd-replan` on 2026-12-07; the human chose to keep and spec it (T-31) | `run_eval.py` registers the skill as a `.claude/commands/` file, which Claude Code 2.1.185 never offers the model as a skill (0 of 90 should-trigger runs), and it can't install the whole family for SA-4. The kept copy fixes both, records each run's first tool call, and imports nothing from `skill-creator`. It is Apache-2.0-derived, so its license text ships beside it |
| **SA-6** | Skills resolve the binding as F-1 says: `.cas/binding.toml`, else the first-run flow. The reference binding is a fallback for this workspace's scripts only (§3). Phase F replan, T-57 | The skills told the reader to use "the install bundle's" reference binding, which they can't locate (B-6 forbids naming its path), and F-1 never allowed that step. The order was worded six different ways across the skills, schema, FIRST_RUN, INSTALL and scripts |
| **SA-7** | Spec §4.6 gains AP-8 for the BD-2 keys no other rule covers. T-58 | BD-2 is verified by [AP], but no rule checked `model`, `cwd`, `systemPrompt` or `permissionMode`, so an options module missing all four passed the BD-9 exit gate |
| **SA-8** | BD-3's "Zod v4" becomes the Zod major that the installed SDK's peer dependency declares. T-59 | The mirror says `tool()` supports Zod 3 and Zod 4 (typescript.md:236). The installed 0.3.337 declares `zod ^4.0.0`, so the result here is unchanged |
| **SA-9** | Spec §6 moves BD-5 and BD-8 from [AP] to [B]. The gate gains a BD-12 step (§4.3, step 7). T-60 | No AP rule checks result-subtype handling or a PreToolUse guard. Plan §2 credited the gate with BD-12, but it had only a manual `--tree-hash` mode |
| **SA-10** | Spread handling follows JavaScript order, and any unseen spread suspends the missing-key rules (§4.1). T-61 | The checker let a spread source beat a later key, which let `{ ...base, permissionMode: "default" }` pass AP-1. It also judged objects that end in a spread on the false premise that a trailing spread "can only override" |

## 9. Risks for this plan

- **The tokenizer is brittle,** for example with options built by helper
  functions. Mitigated by the spread or partial `info` lines, by fixtures,
  and by scoping AP-4 to top-level keys.
- **Upstream headings get renamed** and `mirror:` citations stop resolving.
  [S] fails loudly, and the fix is a citation edit.
- **Trigger evals fail N-5.** The next step is the description-optimization
  loop (`run_loop.py`). Only if that also fails do we reopen the
  "no `sdd-lifecycle` edit" decision in §1. (Outcome, 2026-12-07: the
  cause was the built-in `claude-api` skill, not the wording, so the fix is
  the `CLAUDE.md` pointer in SA-4, and `sdd-lifecycle` stays unedited.)
- **The pilots carry the human's uncommitted changes.** These are the SDK
  upgrades and the model switch in `hello-world/hello-world.ts`. Behavior
  scenarios run on working-tree copies, not git worktrees (§6 D2), so the
  originals are never touched, and the copies test the code as it is today.

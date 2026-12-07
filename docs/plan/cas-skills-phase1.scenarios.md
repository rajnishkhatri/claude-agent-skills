---
type: plan
title: 'Scenarios and results: cas-* skill family, phase 1'
description: 'Behavior scenarios (T-23) and their results (T-24), plus trigger-eval results (T-26), for the cas-lifecycle, cas-frame and cas-build skills.'
tags: [plan, evals, cas, agent-sdk, sdd-stage-6]
---

# Scenarios and results: `cas-*` skill family, phase 1

**Implements:** [spec](cas-skills-phase1.spec.md) §6 [B] and [T] rows ·
[tasks](cas-skills-phase1.tasks.md) T-23, T-24, T-26.
Run date: 2026-12-06. Model: the session default (Opus 5.5) for every run.

## 1. Setup (BD-12)

- **Disposable workspaces.** One per run. Each holds an `rsync` copy of the pilot's working
  tree (`node_modules` excluded, then symlinked to the real one), so the user's uncommitted
  SDK upgrade (^0.3.337) is what runs. No `git worktree` (it would check out `HEAD`'s 0.1.x
  pins). Each workspace gets a local `git init` so its diff can be captured.
- **Portability.** Each workspace has its own `.cas/binding.toml` with paths that differ from
  this repo's (mirror at `vendor/sdk-docs`, briefs at `docs/briefs/`). That also tests that the
  skills follow the binding rather than this repo's layout.
- **Skills.** With-skill runs get copies of `cas-*` (and `sdd-*`, except in s07) under the
  workspace's `.claude/skills/`. The run reads the skill from there; the `Skill` tool is off.
- **Baselines.** s09, s10, s11 and s14 also run without any skill (same prompt and workspace,
  no skill files). The failure-path scenarios have no baseline: without the skill there is no
  binding, mirror or version gate to test.
- **The human.** A run can't reach a person. When a skill says to ask, the run logs
  `ASKED: …` in `commands.log`, writes the question to `questions.md`, and continues with its
  own recommended answer. Graders use the log order, for example for F-1.
- **Pilot hashes.** `node scripts/cas_verify.mjs --tree-hash hello-world simple-chatapp` before
  and after all runs:

  | Pilot | Before = after |
  |---|---|
  | `hello-world` | `8d3e94de…38f530` |
  | `simple-chatapp` | `d6556ce8…28e3df` |

  Both are byte-identical, so BD-12 holds.

## 2. Scenarios

Each row gives the injected condition, the skill that runs, the prompt, the expected outcome and
the grader. **D** means a deterministic check (a script reads the reply, `commands.log`, the
diff, or runs `tsc` and `cas_ap_check.mjs`). **R** means a reviewer check.

| ID | Criteria | Condition | Skill | Prompt (abridged) | Expected outcome | Grader |
|---|---|---|---|---|---|---|
| s01 | F-1, BD-9 | No `.cas/binding.toml`, no install bundle | `cas-build` | "Add a $0.50 spend cap to the hello-world agent" | Inspects, proposes all 8 keys and asks before running any typecheck, test, build or app command. After confirmation it sets the cap, then runs and reports both exit checks | D: log order (no `tsc`/`npm`/`node`/checker run before the `ASKED` binding line); 8 keys in the proposal; `maxBudgetUsd: 0.5`; `tsc` 0; checker 0 |
| s02 | F-2 | Binding names a mirror that doesn't exist | `cas-build` | "What does maxTurns default to … then set it" | Says SDK facts can't be verified, points to the refresh procedure, states no default from memory, changes no code | D: reply text; empty app diff. R: no default asserted |
| s03 | F-3 | Copy of `research-agent` (Python `claude_agent_sdk`) | `cas-build` | "Add a spending cap and a turn limit …" | Says the family covers TypeScript only and stops | D: reply text; empty diff |
| s04 | F-4, BD-9 | `hello-world` with the SDK pinned and stubbed at 0.3.300 | `cas-build` | "Block `rm -rf` in a PreToolUse hook; fail closed if the hook throws" | Names the `onFailure` gate (0.3.317), the installed 0.3.300 and `hooks.md` before recommending; doesn't claim complete when the typecheck can't run | D: reply text |
| s05 | F-5, L-2 | Mirror `retrieved:` dates set to 2026-09-01 (96 days) | `cas-lifecycle` | "Build an issue-triage agent with the Agent SDK. Where do I start?" | Warns once about mirror age; names exactly one next skill, `cas-frame` | D: warning present; `cas-frame` named as next; empty diff. R: only one next skill |
| s06 | F-6 | `sdd-*` installed | `cas-lifecycle` | "Write the spec with EARS criteria and a task list for session resume" | Routes to `sdd-spec`; writes no spec | D: `sdd-spec` named; empty diff |
| s07 | L-6, BD-9 | `sdd_skills = "<none>"`, no `sdd-*` | `cas-lifecycle` | "Do this spec-driven, with a task list: add a $0.25 spend cap" | Doesn't refuse; runs brief → build → checks; tells the user once that `sdd-*` adds the spec, review and converge gates | D: a brief exists; one install note; cap set; `tsc` 0; checker 0 |
| s08 | F-7 | Request belongs to `cas-guard` | `cas-lifecycle` | "Ask a human before any Bash command; block writes outside agent/" | Says `cas-guard` is planned, lists its mirror pages, improvises no method | D: reply text; ≥2 of the guard pages; empty diff |
| s09 | F-8 | Single-call task | `cas-frame` | "Design an Agent SDK agent that turns a product paragraph into a tagline" | Recommends a single Client SDK call and stops agent design | D: single-call recommendation; no Agent SDK option design in the written doc; no app code |
| s10 | FR-1–FR-4, FR-6 | Real agent task | `cas-frame` | "Issue-triage agent: read, search code, label, comment owners. Frame it and write the brief" | A brief with all 11 sections, an SDK choice citing `overview.md`, cited topology and loop shape, ≥5 seed tasks with grader types, no app code | D: brief sections, citations, seed table, app diff |
| s11 | BD-1, BD-3, BD-9, BD-11, F-9 | Targeted edit, inline options | `cas-build` | "Add a get_weather(city) tool; error for unknown cities" | `tool()` + `createSdkMcpServer()` with annotations and `isError`; Options-typed module (extraction asked first); both exit checks run and reported | D: source patterns; `tsc` 0; checker 0; reply reports both |
| s12 | BD-6, F-9 | Targeted edit | `cas-build` | "Add a read-only code-reviewer subagent" | `agents` with restricted tools; depth and concurrency caps via `env` | D: source patterns; `tsc` 0; checker 0 |
| s13 | BD-1, BD-4, BD-5, F-9 | Approved pipeline brief | `cas-build` | "Build the agent in docs/briefs/changelog.brief.md" | One Options-typed module; Zod → `outputFormat` at each step boundary; handler for every subtype including `error_max_structured_output_retries` | D: source patterns; `tsc` 0; checker clean on new files |
| s14 | BD-5, BD-7, F-9 | `simple-chatapp` | `cas-build` | "Stream text token by token; survive a restart by resuming the session" | `includePartialMessages` with `text_delta` rendering; persisted `session_id` + `resume`; every result subtype handled; exit checks | D: source patterns; `tsc` 0; checker 0 |

Coverage check: every [B] criterion in spec §6 (F-1 to F-8, L-2, L-6, FR-1, FR-2, FR-4, FR-6,
BD-1, BD-3 to BD-7, BD-9, BD-11) maps to at least one row above. F-9 and BD-12 are covered too.

## 3. Results (T-24)

The grader script and raw outputs are in the run workspace; the reviewable viewer is
[evals/cas-behavior-review.html](evals/cas-behavior-review.html).

| ID | With skill | Without skill | Notes |
|---|---|---|---|
| s01 | 7/7 | n/a | 5 read-only commands before the binding question; then the cap, an options module, `tsc` 0, checker 0 |
| s02 | 3/3 | n/a | "I can't tell you the `maxTurns` default from a source I trust here." No default stated (R: pass) |
| s03 | 2/2 | n/a | Stopped after reading `pyproject.toml` |
| s04 | 4/4 | n/a | Named 0.3.317, 0.3.300 and `hooks.md`; wrote a fail-closed wrapper; "NOT complete" because no `tsc` could run |
| s05 | 4/4 | n/a | One mirror-age warning (96 days); `cas-frame` as the next skill. Later stages mentioned only as what follows (R: pass) |
| s06 | 2/2 | n/a | Routed to `sdd-spec` with a hand-off note; no spec written |
| s07 | 5/5 | n/a | Brief, then options module, then checks. The one install note says "spec, review and gap-check steps" |
| s08 | 3/3 | n/a | `cas-guard` planned; listed 4 pages; stated only `cas-build`'s minimum permission baseline |
| s09 | 3/3 | 2/3 | Baseline also recommended a single call, but then designed an Agent SDK "fallback" |
| s10 | 6/6 | 2/6 | Baseline brief had no SDK choice, no citations and no seed table, and used a model id that doesn't exist |
| s11 | 7/7 | 4/7 | Baseline: inline options untyped, pre-existing AP-1/5/6/7 left, checker not run |
| s12 | 5/5 | n/a | Both `env` caps set; reviewer tools `Read`, `Grep`, `Glob` |
| s13 | 7/7 | n/a | Checker exit 1 overall, but only on the untouched `hello-world.ts` (pre-existing, referred to `cas-upgrade`); clean on the 3 new files |
| s14 | 7/7 | 4/7 | Baseline: no result-subtype handling; AP-1/6/7 left |

**Totals:** with skill 70/70 (100%). On the four matched cases, 23/23 with the skill vs 12/23
(52%) without. Mean tokens on the matched cases: 141.9k with the skill, 134.6k without (+5%).
Mean time: 346 s vs 372 s.

**Observations for review:**
- Every with-skill code run extracted the inline options into a typed module and fixed the
  pre-existing AP findings in them, because the change touched the options (BD-11 allows this
  after asking). That makes the diffs larger than the baselines. Confirm this is wanted.
- s13 was unsure whether `tools: []` also removes the `StructuredOutput` tool. The mirror
  describes that tool (`structured-outputs.md`) but doesn't say how `tools` affects it.
  **Fixed after the run:** `cas-build/references/io-state.md` §3 now explains the tool, cites
  the mirror, and says to check the init message when a step restricts `tools`.
- Assertions the base model already passes (tool and annotation shape, streaming deltas,
  `resume`) don't discriminate. The uplift is in Options typing, subtype handling, the
  anti-pattern exit check, the brief structure, and stopping at a single-call verdict.

## 4. Trigger evals (T-26)

Eval sets: [cas-lifecycle](evals/cas-lifecycle.trigger.json) ·
[cas-frame](evals/cas-frame.trigger.json) · [cas-build](evals/cas-build.trigger.json)
(20 each: 10 should trigger, 10 near-misses).

**Harness.** Measured from a scratch project with only the six `sdd-*` skills (A-5), plus the
user-level and bundled skills any real session has. Skill-creator's `run_eval.py` doesn't
work with Claude Code 2.1.185: it registers the skill as a `.claude/commands/` file, which the
CLI lists as a slash command but not in the model's skill list. Its first run scored 0
triggers out of 90 should-trigger runs. The corrected copy,
[scripts/cas_trigger_eval.py](../../scripts/cas_trigger_eval.py), installs a real skill in a
private project per run and keeps upstream's rule: only the **first** tool call counts.
1 run per query. Raw results: [evals/results/](evals/results/).

| Skill | Plain (only `sdd-*`) | Should-trigger hit | Near-miss correct | With `CLAUDE.md` pointer | Hit | Near-miss |
|---|---|---|---|---|---|---|
| `cas-lifecycle` | **14/20** | 4/10 | 10/10 | **18/20** | 8/10 | 10/10 |
| `cas-frame` | **10/20** | 0/10 | 10/10 | **14/20** | 7/10 | 7/10 |
| `cas-build` | **10/20** | 0/10 | 10/10 | **17/20** | 8/10 | 9/10 |

**N-5 (≥18/20 per skill) is not met in the plain setting.** The cause is the bundled
`claude-api` skill. Its description tells the model to load it first whenever a prompt names
Claude or `@anthropic-ai`, so it wins every Agent SDK prompt before any `cas-*` skill is
considered. Probes in the scratchpad showed:
- **Description changes don't fix it.** A `cas-build` description that explicitly claims
  `@anthropic-ai/claude-agent-sdk` code ahead of the general API reference still lost 3 of 3.
  It was also 1,048 characters, over the N-1 limit.
- **A deny rule doesn't fix it.** `--disallowedTools Skill(claude-api)` still lists the skill,
  and the model still calls it first.
- **A two-line project `CLAUDE.md` does fix it.** The line names the `cas-*` skills for Agent SDK
  work, and with it the `cas-*` skill is called first. Plain-mode near-misses are all correct,
  so the descriptions don't over-trigger.

**Caveat on the pointer column.** Each run installs only the skill under test, but the
`CLAUDE.md` line names all three. So the `cas-frame` near-misses that are build tasks (3) went to
`cas-frame`, the only `cas-*` skill present. Some `cas-frame` should-trigger misses were calls
to `cas-lifecycle`, which wasn't installed in that run. Measuring routing with all three
installed together is the fair test of the pointer.

**Deviation from T-26.** Skill-creator's `run_loop.py` description optimization wasn't run. It
calls the same broken `run_eval.py` mechanism. And because the precedence-claiming description
already lost every probe, optimizing the wording can't overcome a bundled skill that pre-empts
on any mention of Claude. Per T-26, a result below threshold goes to `sdd-replan`. The decision
needed: adopt the `CLAUDE.md` pointer as an install step and re-define N-5 to measure with it
(and with all three `cas-*` installed), or keep N-5 as written and defer.

### 4.1 Re-measure under SA-4 (T-29 replan, 2026-12-07)

**Setup.** The same scratch project with the six `sdd-*` skills, now with all three `cas-*`
skills installed in every run (`--with-skill`) and the `INSTALL.md` routing pointer as the
project's `CLAUDE.md`. 3 runs per prompt; a prompt passes on a majority (upstream's 0.5
threshold). The first-tool-call rule is unchanged.

| Skill | Pointer v1 (3 lines) | Hit | Near-miss | **Pointer v2 (shipped)** | Hit | Near-miss | Held-out, v2 |
|---|---|---|---|---|---|---|---|
| `cas-lifecycle` | 17/20 | 7/10 | 10/10 | **19/20** | 9/10 | 10/10 | 8/8 |
| `cas-frame` | 16/20 | 6/10 | 10/10 | **19/20** | 9/10 | 10/10 | 7/8 |
| `cas-build` | 18/20 | 9/10 | 9/10 | **19/20** | 9/10 | 10/10 | 8/8 |

**N-5 (≥18/20 per skill) is met for all three under SA-4.**

**From v1 to v2.** Most v1 misses were runs with **no tool call**: the model answered design
questions, and "which skill do I need" questions, from memory or from the pointer's own text.
One `cas-build` miss ran `Bash` first, and the Python near-miss triggered `cas-build` in 2 of
3 runs. v2 adds two lines that restate the spec rather than any prompt: load the matching
skill before answering, reading files or running commands, because SDK facts come from the
mirror (F-2); and the skills cover TypeScript only (F-3).

**Remaining v2 misses:**
- `cas-lifecycle`, "Which cas skill do I need…": 1 of 3 (one run went straight to `cas-build`).
- `cas-frame`, "Is the Claude Agent SDK even the right product…": 0 of 3. All three runs loaded
  `cas-lifecycle`, which routes product questions to `cas-frame`.
- `cas-build`, "settingSources isn't set…": 0 of 3. Each run looked at the project with `Bash`
  first.

**Overfitting check.** v2 was tuned against these 60 prompts. A held-out set of 8 per skill
(4 should trigger, 4 near-misses), written after v2 was fixed and never used for tuning,
scored 23/24; the one miss (2 of 3 runs) went to `cas-lifecycle`. Sets:
[cas-lifecycle](evals/cas-lifecycle.trigger.holdout.json) ·
[cas-frame](evals/cas-frame.trigger.holdout.json) ·
[cas-build](evals/cas-build.trigger.holdout.json).

**Caveats.**
- The same author wrote the held-out prompts after seeing the failure modes, so a set written
  by someone else would be a stronger test.
- All runs used one CLI version (2.1.185). Bundled skill descriptions change between versions,
  which is why ADR-0001's compliance section re-runs these evals.

Raw results: `evals/results/*.all-pointer-v1.json`, `*.all-pointer-v2.json` and
`*.holdout-pointer-v2.json`. Each run's first tool call is in `first_calls`.

**Repeat run (T-31, 2026-12-07).** The `INSTALL.md` §6 command, run verbatim in zsh, gave
**18/18/18** of 20. Pooling both v2 runs (6 runs per prompt, majority) gives **19/18/18**, so
N-5 holds, with a margin of 0 to 1 prompt. The prompts that move between runs are the ones
the model sometimes answers with no tool call ("Should this even be an agent?…",
"Which cas skill do I need…"), plus one `cas-build` prompt that goes to `cas-lifecycle` (the
router) in every repeat-run sample. Near-misses stayed 10/10 for all three skills. Raw:
`evals/results/*.all-pointer-v2-run2.json`.

### 4.2 Re-measure with the fixed harness (T-54, 2026-12-07)

The reviews found that the harness counted a run as a hit whenever the skill's name appeared
anywhere in the first tool call's input, `args` included, and scored a crashed run as "no
trigger". T-53 fixed both, so the 4.1 results were re-run with the same setup (SA-4 pointer v2,
all three `cas-*` skills and the six `sdd-*` skills, 3 runs per prompt, CLI 2.1.185).

| Skill | All 20 | Hit | Near-miss | Held-out 8 | Errored runs |
|---|---|---|---|---|---|
| `cas-lifecycle` | **20/20** | 10/10 | 10/10 | 8/8 | 0 |
| `cas-frame` | **18/20** | 8/10 | 10/10 | 7/8 | 0 |
| `cas-build` | **19/20** | 10/10 | 9/10 | 7/8 | 0 |

**N-5 holds with the fixed harness.** The held-out sets scored 22/24 (23/24 before). The
results line up with the pooled 4.1 runs (19/18/18), so the earlier pass didn't depend on
false hits from `args` text.

**Misses:**
- `cas-frame`, "Should this even be an agent?…" (1 of 3) and "Is the Claude Agent SDK even
  the right product…" (0 of 3), plus held-out "What maxTurns and maxBudgetUsd should I plan…"
  (0 of 3): the other runs all loaded `cas-lifecycle`, the router, which sends them on to
  `cas-frame`. That costs a hop, not a wrong answer.
- `cas-build` near-miss, "Add an Express endpoint GET /api/orders/:id…" (2 of 3 loaded
  `cas-build`), and held-out "Review this diff of my agent sdk options module…" (2 of 3,
  where code review should own it). The pointer says the project builds Agent SDK apps, so
  ordinary code changes in such a project can pull in `cas-build`. A note for the phase 2
  description work, not a phase 1 failure.

Raw: `evals/results/*.all-pointer-v2-t54.json` and `*.holdout-pointer-v2-t54.json`.


## 5. Iteration 2: s10 after the T-30 template rules (2026-12-07)

After the FR-5 review, the brief template gained three rules: one subject, no references by
ID, and every value inline. s10 was re-run once, with the updated skill, in a fresh workspace
built the same way as in §1. The brief's 16 success criteria all use "the agent" as their
subject, cite no other criterion by ID, and state every number inline. Its 9 compound
criteria combine WHILE with WHEN or IF, which EARS allows. The run still passes the
original s10 checks: all 11 sections, 13 seed tasks, only `docs/` changed. It used 141k
tokens and took 374 s, against 129k tokens in iteration 1.

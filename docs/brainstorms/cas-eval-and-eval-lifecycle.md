---
type: analysis
title: 'Brainstorm: cas-eval and its relationship to the eval-* (eval-lifecycle) family'
description: 'SDD Stage 1 brainstorm for cas-eval (S6 Verify of the cas-* family), parked then picked up on 2026-12-07. Maps what the installed eval-* family already covers, what only an Agent SDK layer can supply, six directions, validated hypotheses for the lead, and the E1–E5 gate outcome.'
tags: [brainstorm, cas, cas-eval, eval-lifecycle, agent-sdk, skills, sdd-stage-1, backlog]
---

# Brainstorm: `cas-eval` and its relationship to the `eval-*` family

**Stage:** SDD Stage 1 (`sdd-brainstorm`). Directions only, not a spec.
**Date:** 2026-12-07.
**Status: picked up 2026-12-07; gate held** (§8). Parked earlier the same day.
Spec: [cas-eval.spec.md](../plan/cas-eval.spec.md).
**Parent:** [agent-sdk-skill-family.md](agent-sdk-skill-family.md) (§10d names
`cas-eval`; §10e G6 and G7 are its gaps).

## 0. The problem, restated

`cas-eval` is the planned S6 Verify skill of the `cas-*` family. The router
gives it the question "Does it work, at what cost, and does it still work
after an upgrade?" (`.claude/skills/cas-lifecycle/SKILL.md:63`). Two skills
already wait on it:
- `cas-build` uses a typecheck plus the anti-pattern checker as a stand-in
  exit gate "until the planned `cas-eval` exists"
  (`.claude/skills/cas-build/SKILL.md:31`; ADR-0001 consequence at
  [0001-cas-skill-family.md:92](../architecture/0001-cas-skill-family.md);
  spec risk R-2 at [cas-skills-phase1.spec.md:220](../plan/cas-skills-phase1.spec.md)).
- `cas-frame` writes seed eval tasks into every brief, which "`cas-eval`
  (planned) will run" (`.claude/skills/cas-frame/SKILL.md:143-149`).

Separately, this workspace now has the `eval-*` family installed
(`eval-lifecycle`, `eval-analyze`, `eval-improve`, `eval-align`,
`eval-measure`), copied unchanged from the Evalpipeline repository. It is a
full method for finding and measuring an LLM agent's failures.

**The question:** what should `cas-eval` own, given that `eval-*` exists?

## 1. What I read

- The `eval-*` family: the router `.claude/skills/eval-lifecycle/SKILL.md`
  (whole file), its `binding.schema.md`, `references/tracing-checklist.md`, and
  the section outlines of the four stage skills.
- This workspace's `.eval/binding.toml`, `eval/failure-list.md` and
  `eval/traces/README.md`.
- The `cas-*` skills (router, `cas-frame`, `cas-build`), ADR-0001, the phase 1
  spec, and the parent brainstorm (§5c S6 practices, §5e gaps, §10d, §10e).
- The SDK docs mirror (`docs/reference/agent-sdk/`, retrieved 2026-12-06):
  `typescript.md`, `configuration.md`, `claude-code-features.md`,
  `agent-loop.md`, `cost-tracking.md`, `observability.md`, `user-input.md`.
- Evalpipeline's wave 2 brainstorm
  (`Evalpipeline/docs/plan/eval-lifecycle-wave2.brainstorm.md`), only for the
  wave 3 boundary.

## 2. Premise audit

| # | Premise | Status | Evidence |
|---|---|---|---|
| P1 | `eval-*` is built and usable here | **partly verified** | Its router marks loop steps 1 to 3 built (wave 1), steps 4 and 5 "built (wave 2a), not piloted", and steps 6 to 9 not built (`eval-lifecycle/SKILL.md:56-66`). No host has taken a failure through steps 4 and 5 (`:68-69`) |
| P2 | `eval-*` is part of this repository | **refuted** | `.gitignore:5` ignores `/.claude/skills/*`. Only `cas-*` is un-ignored, so the `eval-*` skills are a local install and a fresh clone lacks them. `cas-eval` cannot assume they exist |
| P3 | `eval-*` in this workspace already evaluates SDK apps | **refuted** | `.eval/binding.toml:15` names the agent under test as the "Coding agent using cas-* skills". The binding evaluates the `cas-*` skills, not an SDK app. The ledger has no rows (`eval/failure-list.md`: 0 `[[failure]]` blocks), and the three trace folders are "seeds", "not live agent captures" (`eval/traces/README.md:5-7`) |
| P4 | `eval-*` can read an SDK app's output directly | **refuted** | It reads only "a glob that matches one folder per trace" (`binding.schema.md:84`). The export to canonical JSONL is reserved for a later wave (`:85`). An SDK app emits a message stream, not folders |
| P5 | An SDK eval run can use temperature 0 for repeatability (tracing checklist C11) | **refuted** | "`temperature`, `top_p`, and `max_tokens` have no fields on the options object" (`docs/reference/agent-sdk/configuration.md:111`). Repeatability must come from running each case several times, the checklist's other option (`tracing-checklist.md:27`) |
| P6 | The SDK records what the tracing checklist needs | **verified, mostly** | The init message carries `model`, `tools`, `cwd` and `permissionMode` (`typescript.md:2141-2160`). Results carry the subtypes `error_max_turns`, `error_during_execution` and `error_max_budget_usd` (`typescript.md:1924-1926`) and `total_cost_usd` (`:1907`, `:1969`). Per-step usage is documented (`cost-tracking.md:151`). OTel trace export exists (`observability.md:52`, `:150`) |
| P7 | Anthropic documents how to test tools, hooks or `canUseTool` without a model | **refuted** (as the parent found) | Parent brainstorm §5e item 3 (`agent-sdk-skill-family.md:246`). A grep of the mirror for "mock" finds only an unrelated UI preview (`user-input.md:577`) |
| P8 | A clean SDK eval run can isolate itself from the host's settings | **verified, partially** | `settingSources: []` stops filesystem settings, but managed policy and `~/.claude.json` are still read (`claude-code-features.md:20`). Auto memory needs `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` (`:101`, `:107`) |

**Corrected framing from P2, P3 and P4.** `eval-*` is a method that exists on
this machine, but nothing in this repository connects an SDK app to it. The
missing pieces are the SDK-side ones: getting runs out of an app in the shape
`eval-*` reads, and the checks that need no model at all.

## 3. What `eval-*` covers, and what only an SDK layer can supply

| `cas-eval` need (sources: parent §5c S6, §10e G6/G7; router; `cas-frame`) | `eval-*` today |
|---|---|
| Find where the agent fails: read traces, write notes, build the failure list | **Covered**: `eval-analyze` (traces, open coding, axial coding) |
| Fix a failure a clearer prompt or tool description fixes, and prove the drop | **Mostly covered**: `eval-improve` edits only `prompt_files`. In an SDK app those are TypeScript (the options module's `systemPrompt`, `tool()` descriptions). Adding a missing tool is `cas-build`'s work (annotations, `isError`, AP checks) |
| LLM-as-judge or a code check, with TPR/TNR, a freeze and a corrected rate | **Covered**: `eval-align` + `eval-measure`, with a hard rule that a model's verdict is never a label (`eval-lifecycle/SKILL.md:189-194`) |
| **Deterministic tier**: tool handlers, hooks and `canUseTool` tested with no model (G6) | **Missing**. No upstream method either (P7) |
| **SDK run → trace folder**: map the message stream onto checklist C1 to C15 | **Missing** (P4). C2, C3, C6, C9 and C15 all have SDK sources (P6) |
| **Repeatable runner**: pinned model, `settingSources: []`, auto memory off, `maxTurns`/`maxBudgetUsd`, N repeats | **Missing**. `eval-*` only asks for an `agent_runner` command (`.eval/binding.toml:19`) |
| Result-subtype and cost checks (`error_max_turns`, `error_max_budget_usd`, `total_cost_usd` against the brief's budget) | **Missing**. SDK-specific code checks |
| `cas-frame`'s seed tasks as a regression suite that runs before every change and every SDK upgrade | **Not built**: this is `eval-ship`'s fixed set, wave 3 (`eval-lifecycle/SKILL.md:63`, `:66`; Evalpipeline wave 2 brainstorm `:20`) |

## 4. Six directions

### D1 (follows the repo: the `cas-*`/`sdd-*` split, A3): a thin SDK layer over `eval-*` *(leading)*

`eval-*` owns the method; `cas-eval` owns the SDK seams. This repeats the
split ADR-0001 already made with `sdd-*` ("`sdd-*` owns the process gates;
`cas-*` owns the SDK content"), including the `<none>` fallback when the other
family is absent.

`cas-eval` would own:
1. a trace recorder that writes `eval-*`'s folder layout from SDK messages;
2. an eval runner configuration (isolation per P8, budgets, N repeats per P5);
3. the deterministic tier (G6);
4. SDK code checks over seed tasks (result subtype, schema, side effects, cost);
5. routing: error analysis, rubrics and judges to `eval-*`; code-level fixes
   to `cas-build`; rules that aren't enforced to `cas-guard`.

- **Tradeoffs:** small skill, no duplicated method; but two families must be
  installed for the full loop, and routing between them must be tested.
- **What breaks if chosen:** a repo without `eval-*` (P2) gets only the
  deterministic tier and the code checks, so the fallback must be stated.
- **Stresses:** ADR-0001's constraint that new skills reuse the binding schema
  (needs a new key such as `eval_skills`), and B-6 (no workspace-only paths in
  skill bodies; `eval-*` can be named only as skills, not by path).

### D2 (follows the repo: `cas-build`'s one-reference-per-area layout): a standalone `cas-eval`

`cas-eval` carries its own lighter method: the test pyramid, a seed-task
runner, and simple graders.
- **Tradeoffs:** works anywhere; but it duplicates `eval-analyze` and
  `eval-measure` at lower rigor.
- **What breaks:** any grader it writes is an unmeasured judge. That is what
  `eval-*`'s keystone forbids, and what the parent brainstorm lists as an
  anti-pattern ("agents grading themselves", `agent-sdk-skill-family.md:209`).
- **Stresses:** the same reason ADR-0001 rejected A1 (rebuilding another
  family's gates).

### D3 (follows the repo: `eval-*`'s overlay pattern): no `cas-eval`; an SDK overlay inside `eval-*`

Put the SDK pieces into `eval-lifecycle/references/` as an overlay, like
`overlay-tools.md`, and have `cas-lifecycle` route S6 straight to
`eval-lifecycle`.
- **Tradeoffs:** one eval family; but SDK facts would live outside the
  `cas-*` mirror discipline (every SDK fact cited from the mirror) and outside
  `cas_check`'s citation checks.
- **What breaks:** `eval-*` is agent-neutral by design; an SDK overlay ties it
  to one framework and to the SDK's release churn.

### D4 (exploratory: the cheapest check first): deterministic-first `cas-eval`

`cas-eval` owns only what needs no model call: tool-handler tests, hook and
`canUseTool` tests, options assertions, and result-subtype handling over
recorded messages. Anything that runs the model goes to `eval-*`.
- **Why consider it:** the parent's S6 order is "rules first, then visual,
  then an LLM judge" (`agent-sdk-skill-family.md:189`). These checks cost
  nothing per run and are what `cas-build`'s exit gate needs.
- **What breaks:** the seed-task suite and upgrade regressions stay unowned
  until `eval-ship` exists.
- **Note:** this is D1 with items 1, 2 and 4 deferred, so it can be D1's first
  slice.

### D5 (exploratory: an under-used signal): the recorder first, piloted on runs we already have

Build the SDK-run-to-trace-folder recorder first. Pilot `eval-*` wave 1 on
traces that already exist: phase 1's behavior-scenario runs
([cas-skills-phase1.scenarios.md](../plan/cas-skills-phase1.scenarios.md)),
which the root `.eval/binding.toml` was set up to read (P3), then on one demo
app.
- **Why consider it:** the parent's G7 (production transcripts become eval
  tasks) needs a recorder whatever the pick. A real `eval-*` pilot would also
  answer P1's "not piloted".
- **What breaks:** two agents under test (the `cas-*` skills and an SDK app)
  need two bindings (§6, binding collision).
- **Signal quality:** scenario runs are scripted prompts in disposable
  workspaces, so they cover the planned cases well and real use poorly
  (selection bias toward the author's own prompts).

### D6 (exploratory: a different ownership boundary): one shared fixed-set contract

Define the regression-suite format once: a seed task from a `cas-frame` brief
becomes a fixed-set case. `eval-ship` (wave 3) owns the fixed set, gating and
monitoring; `cas-eval` only supplies the SDK runner that executes a case.
- **Why consider it:** "does it still work after an upgrade" (the router's
  question, and `cas-upgrade`'s need) is exactly the fixed set, and two owners
  of one suite would drift.
- **What breaks:** `cas-eval`'s regression half waits on Evalpipeline's wave 3,
  which is calendar time in another repository.
- **Measurement gate:** a before/after comparison across an SDK upgrade has
  confounds (model drift, mirror changes, flaky tools). It needs matched seeds
  and the same pinned model on both sides, as `eval-improve`'s DR-1 already
  requires (`eval-lifecycle/SKILL.md:111-114`).

## 5. Leading direction and hypotheses

**Lead: D1, delivered in slices**: D4's deterministic tier first, then D5's
recorder, with the regression suite shaped by D6.

| # | Hypothesis | Status | Evidence |
|---|---|---|---|
| H1 | D1 works *because* the split mirrors one already accepted | **verified** | ADR-0001's A3 split and `<none>` fallback (`cas-lifecycle/SKILL.md`, "Split of duties" and "When `sdd-*` isn't installed") |
| H2 | D1 is safe *because* `cas-eval` never writes a judge or a label | **verified as a rule to adopt** | `eval-*` refuses model labels and stand-in readers (`eval-lifecycle/SKILL.md:189-194`); D1 routes all judging there |
| H3 | A recorder can fill most of the tracing checklist from SDK data alone | **plausible** | C2/C3 from assistant and tool messages, C6 from per-step usage (`cost-tracking.md:151`), C9 from the init message (`typescript.md:2144-2157`), C15 from `maxTurns`/`maxBudgetUsd`. C8 (prompt version) and C12 (dirty flag) need git, not the SDK. Needs a probe on one demo |
| H4 | The deterministic tier needs no new dependency | **plausible** | `node:test` ships with Node, and the family already chose zero-dependency Node (ADR-0001, Decision). Calling a `tool()` handler or a hook callback directly needs no model. Not yet tried on a demo |
| H5 | Repeatability is reachable without temperature control | **verified, with a cost** | P5: repeats are the only route, so each seed task costs N runs, priced by `total_cost_usd` |

## 6. Dependencies and costs

- **Sequenced:**
  - phase 1's open Phase F fixes (T-39 to T-61, in progress in another
    session) come before any phase 2 skill;
  - the recorder (D5) comes before any `eval-*` reading of SDK-app runs;
  - the regression suite waits on the D6 ownership decision.
- **Independent:** the deterministic tier (D4) depends only on `cas-build`'s
  conventions.
- **Do regardless of the pick, when picked up:**
  - **Binding collision.** `eval-*` finds `.eval/` by walking up from the
    working directory (`binding.schema.md:11`). An app such as `hello-world/`
    would find the root binding, which evaluates the `cas-*` skills. Each app
    under test needs its own `.eval/`, or every call needs `--binding`.
  - **Routing between the two routers.** `eval-lifecycle` claims "where does my
    agent fail"; `cas-lifecycle` routes "Does it work?, evals" to `cas-eval`
    (`cas-lifecycle/SKILL.md:81`). Add a line to the `CLAUDE.md` routing
    pointer and near-miss trigger evals in both directions. Any pointer change
    means re-running every `cas-*` trigger eval (ADR-0001, Compliance).
  - **Name collision.** `eval-ship` (fixed set, CI gate, monitoring) and
    `cas-ship` (S7) overlap on monitoring; draw the line in one sentence in
    each router.
  - **Portability.** `.eval/binding.toml:14` sets `methodology_source` to an
    absolute path in another repository.
- **Calendar time, not engineering time:** a judge in `eval-measure` needs one
  expert's labels, 100 to 200 for one failure (Evalpipeline wave 2
  brainstorm); live SDK runs cost money per repeat (H5).
- **Ask-first items for the spec stage:** a new binding key (`eval_skills`,
  and maybe a test command), and an ADR if `cas-eval` takes any ownership from
  `eval-ship` (D6).

## 7. Open questions

- Should `eval-*` be committed into this repository (un-ignored, like
  `cas-*`) so P2 stops being a gap here?
- Should the root `.eval/binding.toml` keep evaluating the `cas-*` skills, with
  SDK apps getting per-app bindings?
- Which pilot app: `hello-world` (cheapest) or `email-agent` (an action that
  can't be undone, which also exercises `cas-guard`)?

## 8. Decisions for the human gate (held 2026-12-07)

Each is its own track, with explicit ids:

| Id | Decision | Options | Recommended |
|---|---|---|---|
| **E1** | How `cas-eval` relates to `eval-*` | **E1-a** thin layer over `eval-*` with a `<none>` fallback (D1) · **E1-b** standalone (D2) · **E1-c** no `cas-eval`, SDK overlay in `eval-*` (D3) | E1-a |
| **E2** | First slice | **E2-a** deterministic tier (D4) · **E2-b** recorder plus pilot (D5) · **E2-c** both in one spec | E2-a |
| **E3** | Who owns the regression suite | **E3-a** `cas-eval` builds a minimal SDK seed-task runner now, and `eval-ship` takes it over later (D6 contract) · **E3-b** build `eval-ship` wave 3 first in Evalpipeline | E3-a |
| **E4** | Where per-app eval bindings live | **E4-a** a `.eval/` in each app under test · **E4-b** one root binding, with `--binding` per call | E4-a |
| **E5** | Pilot app | **E5-a** `hello-world` · **E5-b** `email-agent` | E5-a first |

**Gate outcome (the human, 2026-12-07):**
- **E1-a**: thin layer over `eval-*`, with a `<none>` fallback.
- **E2-a**: the first slice is the deterministic tier.
- **E3-a**: `cas-eval` builds a minimal SDK seed-task runner now; `eval-ship`
  takes it over later.
- **E4**: not asked; it applies only once the recorder (D5) is in scope.
- **E5**: neither listed option. The human chose **`simple-chatapp`**.

## 9. Backlog status

**Parked 2026-12-07** by the human: "lets park eval skill in backlog. we will
pick it later."

**Pick it up when:**
- phase 1's Phase F has converged and been committed; and
- `cas-guard` (or whichever phase 2 skill goes first) has a spec, so that
  `cas-eval`'s deterministic tier can test its hooks and `canUseTool`.

**Picked up 2026-12-07** through `/sdd-spec`. Condition 1 was only partly
met: Phase F converged, but nothing is committed and phase 1's sign-off isn't
recorded. Condition 2 was met: `cas-guard` has a spec and is integrated.
Re-check results: P1 to P3 unchanged (`eval-*` still wave 2a; still ignored by
`.gitignore`; the root binding still targets the `cas-*` skills, with 0 ledger
rows). The mirror's newest `retrieved:` is 2026-12-06.

**On pick-up:**
1. Re-check P1 to P3, because `eval-*` may have gained waves and the root
   binding may have changed.
2. Re-check the mirror's `retrieved:` date.
3. Hold the §8 gate.
4. Then go to `sdd-spec`, which would be phase 2 of the `cas-*` family or its
   own `cas-eval` spec.

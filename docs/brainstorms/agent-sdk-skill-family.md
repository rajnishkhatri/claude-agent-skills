---
type: analysis
title: 'Brainstorm: a skill family for building Claude Agent SDK loop apps (TypeScript)'
description: 'SDD Stage 1 brainstorm. Proposes a stage model and six candidate shapes for an agent-sdk skill family, with premises and hypotheses checked against repo evidence and a verbatim upstream docs mirror.'
tags: [brainstorm, agent-sdk, skills, sdd-stage-1]
---

# Brainstorm: a skill family for building Claude Agent SDK loop apps (TypeScript)

**Stage:** SDD Stage 1 (`sdd-brainstorm`). This document proposes *directions*.
It is not a spec. **Date:** 2026-12-06. **Scope you confirmed:** TypeScript
only. Upstream docs are mirrored in a separate folder and curated with
`okf-curator`. This document lives in `docs/brainstorms/`.

## 0. The problem, restated

You want a family of skills that takes a developer through the work of
building an app on `@anthropic-ai/claude-agent-sdk`. You want it modeled on
the `sdd-*` family, which is one router plus one skill per stage. The open
question is **what the stages of an SDK loop app's development actually are**,
and what shape the family should take.

## 1. What I read

| Source | What it gave |
|---|---|
| `.claude/skills/sdd-*` (6 skills), `docs/skills/sdd-skills-bundle/` | The family pattern: a router, stage skills, a portable `{{placeholder}}` binding, `FIRST_RUN.md`, an install bundle, and a Cursor mirror in `.cursor/skills/` |
| `.claude/skills/okf-curator/` | The routine-based single-skill pattern: `SKILL.md` + `references/` + `scripts/` |
| `.sdd/binding.toml`, `.okf/binding.toml`, `README.md` | The constitution (`README.md`, which says local dev only), and the fact that neither gate exists (both `<none>`) |
| `agent-sdk/` (repo root) | 14 plain-English paraphrase pages, written for this workspace |
| The 8 demo apps | How the SDK is actually used here, and where that use has drifted from the current docs |
| **New:** [`docs/reference/agent-sdk/`](../reference/agent-sdk/README.md) | A verbatim mirror of 31 upstream pages (Python reference left out). Bodies are byte-identical to upstream (0 mismatches). It is a declared OKF bundle, and the lint gate exits 0 |
| External research (Anthropic engineering posts, the SDK repo) | The best-practice layer. See §5 |

## 2. Premise audit

| # | Premise | Status | Evidence |
|---|---|---|---|
| P1 | The workspace has "families" with stages to model on | **verified, but only one is staged** | `sdd-*` is the only staged family: its router table is at `.claude/skills/sdd-lifecycle/SKILL.md:33-41`. `okf-curator` is a single skill organized by routines, not stages |
| P2 | `agent-sdk/` holds the SDK documentation | **refuted** | It holds 14 *paraphrases* (`type: overview`), not upstream text. It covers 14 of the 31 TypeScript-scope pages. It is missing **all** of "Control and observability" (permissions, hooks, checkpointing, cost, OTel, todos), **all** of "Deployment", plus overview, quickstart, configuration, examples, custom-tools, troubleshooting, migration, the TS reference and the V2 page (17 pages in all). It is also not a declared bundle: `agent-sdk/index.md:3` links to a `../CONVENTIONS.md` that doesn't exist, and `.okf/binding.toml:26` lists `agent-sdk/` as *code* for drift checks |
| P3 | Limiting to TypeScript covers this workspace | **mostly verified** | 7 of 8 demos are TypeScript. `research-agent/` is Python (`research-agent/pyproject.toml`), so it is explicitly out of scope |
| P4 | The demos are a safe example of current SDK practice | **refuted** | The SDK versions in use range from `^0.1.25` to `^0.3.337`; npm latest is 0.3.337, published 2026-12-04. There are five drift classes across six apps; see §3 |
| P5 | There is a repo gate for a "verify" stage to hook into | **refuted** | `check_gate` and `test_gate` are `<none>` (`.sdd/binding.toml`). Only `email-agent` and `excel-demo` have a `test` script. `email-agent` runs `jest` but has **no test files**. `excel-demo` has one UI test (`src/__tests__/App.test.tsx`). Nothing tests agent behavior |
| P6 | The upstream docs supply a method for every stage | **partially refuted** | The upstream docs are a capability reference grouped into 9 sections. For evaluating agents they give essentially nothing: the only "test" mention in the quickstart is a sample prompt (`quickstart.md:338`). That method has to come from Anthropic's engineering guidance (§5) |
| P7 | The skills should be portable across repos, as SDD and OKF are | **can't tell yet (your decision)** | SDD and OKF are both portable through bindings. Your request doesn't say whether these skills should be. That is question **Q-D** |

### 2a. Corrected framing (from P2, P4, P5 and P6)

- The skills must cite the **verbatim mirror** (`docs/reference/agent-sdk/`).
  They should not cite the demos (P4) or the paraphrase bundle (P2) as the
  authority. The demos are useful as *anti-pattern fixtures*.
- The family **must bring its own verification**, because the workspace has no
  gate (P5) and the docs have no evaluation method (P6). "Verify" is the stage
  with no upstream page, so it needs the most authoring.
- "Similar to other families" means similar to `sdd-*` in **structure**:
  router, stages, binding, bundle. The **content** of the stages is about the
  SDK domain, not about SDD process. How the two families relate is therefore
  a real decision (**Q-A**).

## 3. Drift found in the demos (the evidence a skill must not repeat)

Each row is a *class* of mistake. These classes are the seed rules for an
audit (D4).

| Class | Instances | What the current docs say |
|---|---|---|
| Using `allowedTools` as if it were a whitelist | `hello-world/hello-world.ts:13`, `simple-chatapp/server/ai-client.ts:72`, `email-agent/ccsdk/ai-client.ts:28`, `resume-generator/resume-generator.ts:49`, `excel-demo/src/main/main.ts:191`. None of them pair it with `dontAsk` or `disallowedTools` | "This does not restrict Claude to only these tools" (`docs/reference/agent-sdk/typescript.md:559`). For a locked-down agent, pair it with `permissionMode: "dontAsk"` (`permissions.md:119`). Since Claude Code v2.1.302, a run with no mode set starts in `default` mode, which *denies* unlisted calls that need approval (`permissions.md:157`). So the demos fail closed today, but by accident, and in a way that changed between versions |
| A guard hook that stops the whole agent instead of denying one call | `hello-world/hello-world.ts:45`, `email-agent/ccsdk/ai-client.ts:65` (`continue: false` in a PreToolUse write guard) | `continue` decides whether the agent keeps running (`hooks.md:256`). The documented way to block a call is `permissionDecision: "deny"` |
| Calling an API that has been removed | `hello-world-v2/v2-examples.ts:9-11` (`unstable_v2_*`). `README.md:21-22` still presents it as current | Removed in 0.3.142 (`typescript-v2-preview.md:20`) |
| An option that isn't in the current `Options` table | `email-agent/ccsdk/ai-client.ts:32` (`appendSystemPrompt`, pinned to `^0.1.28`) | The current form is `systemPrompt: { type: 'preset', preset: 'claude_code', append }` (`typescript.md`, `Options` table) |
| Out-of-date tool names and mechanisms | `TodoWrite` in `hello-world/hello-world.ts:15`, `email-agent/ccsdk/ai-client.ts:30`, `excel-demo/src/main/main.ts:201`. `'Skill'` listed in `allowedTools` in `resume-generator/resume-generator.ts:49`, `email-agent/ccsdk/ai-client.ts:30`, `excel-demo/src/main/main.ts:200` | Task tools are the default, and `TodoWrite` only appears with `CLAUDE_CODE_ENABLE_TASKS=0` (`todo-tracking.md:34`). Skills are enabled through the `skills` option, which adds them to `allowedTools` automatically (`skills.md:55`). The changelog deprecated `'Skill'` in `allowedTools` at 0.2.133 [CHLOG] |
| A cost signal used only for display | `email-agent/ccsdk/session.ts:138`, `simple-chatapp/server/session.ts:98` show `total_cost_usd`. No demo sets `maxBudgetUsd` | `maxBudgetUsd` exists (`typescript.md:581`), as do the result subtypes `error_max_turns` and `error_max_budget_usd` (`typescript.md:1924-1926`) |

## 4. The stage model: what the phases of building an SDK loop app actually are

This model comes from three inputs: the upstream section layout, the agent loop
itself (gather context → act → verify → repeat; see §5), and what the demos
show developers actually doing. **All 31 mirrored pages map to a stage; none
are left over.** One stage, Verify, has no dedicated upstream page.

| # | Stage | The question it answers | What it produces | Upstream pages (mirror) |
|---|---|---|---|---|
| S1 | **Frame** | Is this an Agent SDK problem at all, or would the Client SDK, Managed Agents or the CLI fit better? What loop shape does it need: one-shot `query()`, a streaming-input session, or long-running work? Where do humans step in? What does "done" look like? | An agent brief; a rung on the complexity ladder (a single call, a workflow, or an agent [BEA]); the loop shape; the five pre-run answers (what done looks like, how it checks itself, what it may touch, what stops it, who signs off [CCBP]); and 20–50 seed eval tasks drawn from real failures [EVALS] | overview (comparison table at `overview.md:20`), agent-loop, examples |
| S2 | **Configure** | How is the harness put together? Model, `cwd`, `settingSources`, which system prompt (the preset plus `append`, or a custom one), CLAUDE.md, and the caps `maxTurns` and `maxBudgetUsd` | A typed options module that the rest of the app imports | quickstart, configuration, modifying-system-prompts, claude-code-features |
| S3 | **Equip** | Which tools does it get, and how much context do they cost? Custom tools (`createSdkMcpServer`, `tool()`), external MCP servers, tool search, skills, plugins, and subagents used to keep context separate | A tool inventory with descriptions, the MCP config, and a subagent map | custom-tools, mcp, tool-search, skills, plugins, subagents |
| S4 | **Govern** | What can it do without asking? Permission mode, allow and deny rules, `canUseTool`, AskUserQuestion, PreToolUse and PostToolUse hooks, checkpointing | A permission policy written as tests. Guidelines are left to the model; rules with zero exceptions become deny rules or hooks with `onFailure: "block"` (`hooks.md:300`) [CCBP]. Hooks return `deny`, not `continue:false`. Tool output is treated as a prompt-injection channel [CONTAIN] | permissions, hooks, user-input, file-checkpointing |
| S5 | **Integrate** | How does it connect to the app and its state? Output streamed to a UI, streaming input, structured outputs, resuming and forking sessions, external session storage, todo rendering | The I/O adapter, the session strategy and the output schemas | streaming-vs-single-mode, streaming-output, structured-outputs, sessions, session-storage, todo-tracking |
| S6 | **Verify** | Does it work, at what cost, and does it still work after an SDK upgrade? Deterministic tests of tools and hooks, checks against recorded transcripts, and an eval suite graded on result messages (`subtype`, `num_turns`, `total_cost_usd`, `permission_denials`, `structured_output`) | An eval harness: deterministic checks first, then visual checks, then an LLM judge as the last resort [SDKP]. Graders score the outcome, not the path, and use pass@k or pass^k [EVALS]. Transcripts get read before anyone trusts a score. Capability evals are promoted into the regression suite once they pass reliably | **No dedicated upstream page.** cost-tracking and observability cover part of it. The method comes from §5 |
| S7 | **Ship and operate** | How does it run safely in the real world? Hosting (the subprocess architecture, containers), secure deployment (isolation, credentials, network), OTel, cost dashboards, troubleshooting, version upgrades | A deploy recipe; a security checklist (environment isolation as the hard boundary, credentials kept outside the sandbox, per-agent outbound allowlists [SBX][CONTAIN][ENT]); an OTel export; and an **upgrade runbook**: pin the version, read the changelog, rerun evals, and remove harness parts that are no longer needed [HARN2][MGD] | hosting, secure-deployment, observability, cost-tracking, troubleshooting, migration-guide |
| × | **Audit and upgrade** (runs across all stages) | Does an *existing* app still match the current SDK, and is it safe to move to the next release? About 200 releases have shipped in 0.3.x since May 2026, some with default changes along the way [CHLOG] | Findings that cite mirror pages, routed back into S2–S5 | typescript (the reference), typescript-v2-preview |

S2 through S5 are not a strict sequence. Developers move back and forth among
them. S1 comes before them and S6 comes after, and **S6 is what closes each
loop back into S2–S5**. That matches the agent loop itself, where "verify" is
the step that makes the loop work.

## 5. The best-practice layer (external research)

This section adds the *method* layer on top of the mirror. The mirror says
what each option does; these sources say how to build. A research subagent
fetched them on 2026-12-06. Claims I re-checked against the mirror are marked
✓. Claims that conflict with the mirror are listed in §5d and **not used**.

### 5a. Sources (tags used throughout this document)

| Tag | Source |
|---|---|
| SDKP | [Building agents with the Claude Agent SDK](https://claude.com/blog/building-agents-with-the-claude-agent-sdk) (2025-09-29) |
| BEA | [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) (2024-12) |
| CTX | [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) (2025-09-29) |
| TOOLS | [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) (2025-09-11) |
| HARN | [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) (2025-11-26) |
| HARN2 | [Harness design for long-running apps](https://www.anthropic.com/engineering/harness-design-long-running-apps) (2026-03-24, built on the Agent SDK) |
| EVALS | [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) (2026-01-09) |
| SKILLS | [Equipping agents for the real world with Agent Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills) (2025-10-16) |
| SBX | [Claude Code sandboxing](https://www.anthropic.com/engineering/claude-code-sandboxing) (2025-10-20) |
| CMCP | [Code execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp) (2025-11-04) |
| CCBP | [Claude Code best practices](https://code.claude.com/docs/en/best-practices) (current) |
| CONTAIN | [How we contain Claude](https://www.anthropic.com/engineering/how-we-contain-claude) (2026-05-25) |
| ENT | [Enterprise guide to securing coding agents](https://claude.com/blog/enterprise-guide-to-securing-coding-agents) (2026-11-23) |
| VLOOP | [Building verification loops in Claude Code with skills](https://claude.com/blog/building-verification-loops-in-claude-code-with-skills) (2026-07-22) |
| MGD | [Building with Claude Managed Agents](https://claude.com/blog/building-with-claude-managed-agents) (2026-06-10) |
| CHLOG | [claude-agent-sdk-typescript CHANGELOG](https://github.com/anthropics/claude-agent-sdk-typescript/blob/main/CHANGELOG.md) plus the npm registry |

### 5b. The loops the sources describe, and where each one lands

| Loop as the sources describe it | Where it lands in the family |
|---|---|
| The agent's own loop: "gather context → take action → verify work → repeat" [SDKP] | The backbone of the whole stage model. S6 is the "verify" step, applied to the app itself |
| The complexity ladder: one call, then workflows (chaining, routing, parallel, orchestrator-workers, evaluator-optimizer), then an autonomous agent. Measure at each rung [BEA] | **S1 Frame.** The skill must be willing to answer "you don't need an agent" |
| The tool loop: prototype, eval on realistic tasks, read transcripts, let Claude refactor the tools, repeat, with a held-out set [TOOLS] | **S3 Equip ↔ S6 Verify** |
| The prompt and context loop: start minimal on the best model, and add instructions only for failures you actually see [CTX] | **S2 Configure ↔ S6 Verify** |
| Eval-driven development: 20–50 tasks from real failures, clean environment per trial, outcome graders, read transcripts, promote passing capability evals into regression, watch for saturation [EVALS] | **S6 Verify** (the method that D5 relies on) |
| The harness meta-loop: with each new model, re-test the harness and remove parts that no longer carry weight [HARN2] | **S7 + Audit and upgrade** |
| Verification as skills: a manual check becomes a standalone skill, then is embedded or chained [VLOOP] | Precedent for making **Audit (D4) and Verify (D5) skills** rather than prose |
| Diagnosis: a failed session lacked information, lacked a check, needed a rule enforced rather than requested, or had a wrong default [CCBP] | The **routing rule back out of S6**. Each failure class sends you to one stage: missing information → S2 or S3, missing check → S6, rule not enforced → S4, wrong default → S2 |

That last row is the most useful single finding. It gives the family a
principled way to send a Verify failure back to a specific stage, which plays
the role `sdd-replan` plays for SDD.

### 5c. Practices by stage (the content stage skills would carry)

- **S1 Frame.**
  - Use the simplest system that works [BEA].
  - Before anything runs unattended, answer the five pre-run questions [CCBP].
  - Give the agent a computer; folder layout is itself context design [SDKP].
  - Use a separate, skeptical evaluator agent when the task is past what the
    model does reliably, because models praise their own work [HARN2].
- **S2 Configure.**
  - Write the system prompt at the "right altitude" (neither brittle rules nor
    vague guidance), in sections, with a few canonical examples [CTX].
  - Write down only what the agent can't find by reading the code [CCBP].
  - **Set `settingSources` explicitly.** In the current SDK, *omitting* it
    loads user, project and local settings, CLAUDE.md files, and `.claude/`
    skills and agents ✓ (`claude-code-features.md:20`, `:89`). For
    reproducible evals and multi-tenant isolation, pass `settingSources: []`
    and set `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` ✓ (`claude-code-features.md:107`).
- **S3 Equip.**
  - Build a few workflow-level tools, namespaced. Responses should be
    high-signal (readable fields, not UUIDs), have a concise/detailed choice,
    paginate, and return errors the agent can act on [TOOLS].
  - Design parameters so mistakes are hard (absolute paths) [BEA].
  - Mark destructive tools with MCP annotations [TOOLS].
  - Use subagents to keep context separate, not to get smarter answers [CCBP].
  - Skills: the `name` and `description` decide when a skill triggers [SKILLS].
  - TypeScript specifics [CHLOG]:
    - Zod v4 is the only supported peer.
    - Put a `createSdkMcpServer()` server at top level, not nested inside an agent's `mcpServers`.
    - MCP servers connect in the background; use `alwaysLoad: true` for one needed on turn 1.
- **S4 Govern.**
  - Separate guidelines from rules [CCBP].
  - The environment is the hard boundary; credentials stay outside the
    sandbox [SBX][CONTAIN].
  - Least agency: an allowlisted domain is a capability grant, not just a
    filter [ENT].
  - Design approval for a world where people approve about 93% of prompts.
    Approve irreversible actions only, or approval stops meaning anything
    [CONTAIN].
  - A failing hook lets the call through unless the hook sets
    `onFailure: "block"` ✓ (`hooks.md:236`, `hooks.md:300`).
- **S5 Integrate.**
  - Match the technique to the task: compaction, structured notes, or subagents [CTX].
  - Keep state outside the model: a progress file, a feature list where the
    agent may only flip a pass flag, and git [HARN].
  - Use `query()` with an `AsyncIterable<SDKUserMessage>` for multi-turn
    conversations; V2 is gone ✓ (`typescript-v2-preview.md:20`).
- **S6 Verify.**
  - Order checks by robustness: rules first, then visual, then an LLM judge [SDKP].
  - Give the agent a check that returns pass or fail, and enforce it with a Stop hook [CCBP].
  - Grade the outcome, not the path. Allow partial credit. Give each LLM judge
    one dimension and an "Unknown" option [EVALS].
  - Track accuracy, runtime, tool calls, tokens and errors [TOOLS].
  - Community note: the SDK is an ES module, so tracing must import the
    instrumented copy everywhere, or nothing gets logged and nothing errors.
    Second-hand; **unverified**.
- **S7 Ship and operate.**
  - Credentials: short-lived OIDC, separate identities for CI agents [ENT].
  - Observability: export OTel, keep transcripts and outbound-traffic logs, and
    review denials during pilots [ENT][CONTAIN].
  - On every model or SDK upgrade, rerun the evals and remove harness parts
    that no longer earn their place [HARN2][MGD].

**Anti-patterns that become audit rules (D4) or explicit "don'ts" in skills:**

- one tool per endpoint, cryptic IDs, opaque errors [TOOLS];
- long lists of edge-case rules [CTX];
- declaring a feature done after only unit tests or `curl` [HARN];
- agents grading themselves [HARN2];
- eval trials that share state, and graders with bugs (one bug fix took a
  score from 42% to 95%) [EVALS];
- a WebFetch deny rule that doesn't stop `curl` when the sandbox is off [CCBP];
- "loop until done / don't be lazy" prompts [CCBP].

### 5d. Research claims not used

- *"Since 0.1.0 the SDK loads no filesystem settings or CLAUDE.md by
  default"* (from the changelog): **out of date.** The current mirror says
  that omitting `settingSources` reads user, project and local settings, the
  same as the CLI (`claude-code-features.md:20`, `:89`). The default changed
  back at some point after 0.1.0. A skill that learned the changelog fact
  would give advice that is backwards today. **This is direct evidence for
  H2:** cite the mirror, not remembered or blog knowledge.
- *"0.3.217 lowered the nested-subagent depth cap from 5 to 1"* (taken from
  the changelog): **conflicts with the mirror.** The mirror documents a
  default of `3` layers, configurable through
  `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` (`subagents.md:647`). The mirror
  wins. A skill should cite the mirror and read the env var's current value,
  not repeat changelog numbers.
- Anything from "How the Claude Code team thinks about verification"
  (2026-11-16) was only seen through second-hand summaries, so it's
  **unverified** and not used.

### 5e. Gaps: where the family has to invent its own method

The upstream docs and Anthropic's posts leave these open. Each is a cost the
skills will carry.

1. **S1:** no framework for choosing between the SDK, Managed Agents and the
   raw API, and no template for an agent brief or spec.
2. **S5 and S7:** no guidance on multi-tenant session state, concurrency, or
   resuming after a crash for SDK apps. The posts target single-developer
   coding harnesses.
3. **S6:** no Anthropic guidance on unit-testing tools, hooks or `canUseTool`,
   on mocking the model, or on a test pyramid and CI budget. Only community
   material exists. **This is the biggest gap, and it confirms P6.**
4. **S7:** nothing beyond "export OTel" on which spans to record, SLOs or
   alerting.
5. **Audit and upgrade:** about 200 releases in 0.3.x, with default changes
   along the way (for example, the `permissionMode` default ✓
   `permissions.md:157`). The only guidance is "rerun evals". A procedure for
   pinning, reading the changelog and running regression evals has to be
   designed.
6. **S4 for agents that don't write code:** the security guidance assumes
   coding agents. Defending support or finance agents against prompt
   injection, and approval UX inside SDK apps, are barely covered.

## 6. Six directions for the family's shape

Three follow patterns already in this repo (D1–D3). Three are exploratory
(D4–D6). Each says what it would follow, its tradeoffs, what breaks if it's
chosen, and which invariant it puts under strain. The constitution here is
`README.md` ("demos, local only"). The SDD skills assume "8 invariants," but
`README.md` doesn't list any, so the only checks below are the ask-first items
(new dependency, new service, new abstraction). There is no gate to run.

### D0: Hygiene to do regardless of the pick (no ADR, low risk)

The demos only run locally (`README.md:3`), so none of this is a live
production defect and none of it blocks. It is cheap, though, and skills
written later will point to these places.

- **H1.** Make the root `agent-sdk/` bundle real. Declare it, or move it under
  `docs/`. Fix its broken `../CONVENTIONS.md` link, and remove `agent-sdk/`
  from `[drift].code_prefixes`, because it is docs, not code.
- **H2.** Mark `hello-world-v2` as pinned to `@0.2` (removed API) in
  `README.md:21-22`, or port it to `query()` with streaming input.
- **H3.** Change the write-guard hooks to return `permissionDecision: "deny"`
  (`hello-world/hello-world.ts:45`, `email-agent/ccsdk/ai-client.ts:65`).

### D1 (follows the repo): a parallel lifecycle family, `asdk-*`

A router, `asdk-lifecycle`, plus one skill per stage S1–S7 and an `asdk-audit`
skill: 9 skills in all. A portable binding (`.asdk/binding.toml`: mirror path,
per-app typecheck/test commands, pilot app), `FIRST_RUN.md`, an install bundle
in `docs/skills/asdk-skills-bundle/`, and a Cursor mirror.
**Follows:** `.claude/skills/sdd-*` and `docs/skills/sdd-skills-bundle/INSTALL.md`.
- *Tradeoffs:* This is the closest match to "similar to other families." It
  is also a lot of trigger surface: 9 descriptions that each need to be told
  apart from `sdd-*`.
- *What breaks:* There would be two routers, and both would claim "start a new
  feature." If the descriptions aren't sharply scoped to the SDK, the wrong
  one triggers.
- *Strains:* SDD's ownership of stage 6. If `asdk-*` covers "Integrate" and
  `sdd-implement` covers "implement", it isn't clear which one runs.

### D2 (follows the repo): an overlay on SDD with no new lifecycle

Four domain-lens skills that SDD stages call into:
`asdk-design` (Frame, plus SDK-specific EARS criteria in `sdd-spec`),
`asdk-build` (recipes for S2–S5 inside `sdd-implement`), `asdk-verify` (the
stage 8 test gate, which fills `test_gate = <none>`), and `asdk-ship` (the
stage 10 sign-off checklist).
**Follows:** the router rule that routes stages 7 and 8 to existing skills and
says "do not re-author" (`.claude/skills/sdd-lifecycle/SKILL.md:39-40`).
- *Tradeoffs:* Least duplication, and only 4 skills. It inherits SDD's human
  gates for free.
- *What breaks:* You get nothing outside SDD. A quick prototype, which falls
  under SDD's "vibe-coding" exception, gets no SDK guidance, and a prototype is
  exactly where wrong option choices get made.
- *Strains:* The lifecycle's skip rule ("trivial changes skip the runbook").

### D3 (follows the repo): one capability skill per upstream section

Nine skills, one per upstream section. Each `references/` folder points at
`docs/reference/agent-sdk/*.md`. A router puts them in order.
**Follows:** `okf-curator`'s `SKILL.md` + `references/` layout, and the
upstream grouping in [`docs/reference/agent-sdk/README.md`](../reference/agent-sdk/README.md).
- *Tradeoffs:* The easiest to keep in sync with upstream, because the mapping
  is 1:1.
- *What breaks:* A capability is not a stage. It never answers "what do I do
  next," and "Core concepts" and "Input and output" are not things anyone does
  as a step. There is no Verify skill at all, because there is no upstream
  section for it.
- *Strains:* Your request asked for *stages*, which is the framing you confirmed in Q1.

### D4 (exploratory: fix the class, not the instance; cheapest check first): audit before anything else

An `asdk-audit` skill plus a **deterministic checker script**. It flags known
classes of mistake (§3) before any model looks at the code: removed-API
imports, `allowedTools` without `dontAsk` or `disallowedTools`, guard hooks
that set `continue:false`, option names missing from the current `Options`
table, no `maxTurns` or `maxBudgetUsd` cap, and matching only `"Task"` when it
should also match `"Agent"` (`subagents.md:337`). Every finding cites a mirror
page. A model review only covers what the rules can't decide.
- *Tradeoffs:* This fixes a class of mistake, not one occurrence: the demos
  already show 5 drift classes across 6 apps. The checks are
  deterministic and cost nothing to run.
- *What breaks:* Rules written as regular expressions are brittle. An AST
  approach (ts-morph or the TypeScript compiler API) is a **new dependency,
  which needs an ADR first**. The rules also go stale when the mirror is
  refreshed, so a refresh has to re-check them.
- *Strains:* The "new dependency" and "new abstraction" items on the ask-first
  list.

### D5 (exploratory: a signal nobody uses yet): a family driven by evals

Verify (S6) becomes the backbone. Every stage skill ends by running the eval
suite.
- *The signal:* `SDKResultMessage` (`subtype`, `num_turns`, `total_cost_usd`,
  `usage`, `permission_denials`, `structured_output`), plus OTel traces.
  Today it is read only to display cost (§3).
- *How good the signal is:* Coverage is complete, since every run emits one.
  Its *meaning* is limited: it says how the run went, not whether the answer
  was right. That bias is the risk: you end up measuring efficiency instead of
  correctness. It needs graders on top: code-based ones on the structured
  output, and an LLM judge for open-ended answers.
- *A gate for comparing two configs:* Sampling has no seed, so there's no clean
  on/off switch. Compare configs with repeated trials (pass@k) on a **fixed
  task set**, with the same model and SDK version on both sides. Name what can
  skew the comparison: model alias changes (`"sonnet"`), SDK version drift,
  web-tool nondeterminism, and cached prompts.
- *Tradeoffs:* This is the most rigorous option. But the upstream docs give
  nothing to build on, so the method has to be authored (§5). It also costs
  calendar time, because eval tasks must be written for each app before the
  gate means anything, and every eval run costs money.
- *Status:* `gated-on-data: 0 eval tasks exist today`.

### D6 (exploratory: a different architecture): reference app first

Build one hardened TypeScript reference app, `agent-sdk-template/`, that bakes
in every practice: `dontAsk` plus explicit allow rules, deny hooks, structured
output, a session store, OTel, budget caps and an eval harness. The skills then
become "diff your app against the template" and "extend the template."
- *Tradeoffs:* This is the most concrete option. "Correct" becomes code that
  runs, not prose.
- *What breaks:* The template goes stale as the SDK changes. The mirrored
  pages cite **78 distinct "requires vX" version gates, 63 of them in 0.3.x
  alone** (v0.3.144 through v0.3.337), and the V2 API was removed at 0.3.142.
  It also adds a new package to the repo.
- *Strains:* "New service or abstraction" on the ask-first list (**needs an
  ADR**), and the constitution's "demo apps" framing.

## 7. The leading direction, its hypotheses, and how they were checked

**Lead (proposed):** the **D1 stage spine (S1–S7 + Audit) composed with the
D2 rule**. SDD keeps the process gates (brainstorm, spec, implement, converge).
`asdk-*` provides the SDK content for those gates. **D4 is the Audit
skill's engine** and **D5 is the method behind Verify**. When Verify fails,
the four-way diagnosis in §5b routes the failure back to a specific stage,
the way `sdd-replan` does for SDD. D3 and D6 are left out: D3 isn't
stage-shaped, and D6 is a maintenance trap at about 200 releases per 0.3.x
cycle (§5e item 5).

The research shifts the weights in three ways:
- D4 gets stronger: the gap in upgrade guidance, plus the [VLOOP] precedent of
  turning checks into skills.
- D5's method is no longer invented from scratch: [EVALS] supplies it.
- D6 gets weaker: release churn.

| # | Hypothesis | How it was checked | Verdict |
|---|---|---|---|
| H1 | It works *because* the upstream docs already fall into stage-shaped sections, so each stage skill has a bounded set of pages it can cite | All 31 mirrored pages map to S1–S7 or Audit (§4) with none left over | **Validated, with a caveat:** S6 has 0 dedicated pages, so it must be written from §5 |
| H2 | It's safe *because* the skills cite the verbatim mirror, not the demos or the paraphrases, so they can't pick up the demos' drift | 5 drift classes in the demos (§3). Mirror bodies are byte-identical to upstream (0 of 31 mismatched). **2 of the research subagent's changelog-derived claims contradicted the mirror** (the `settingSources` default and the subagent depth cap; §5d). Even fresh secondary knowledge drifts | **Validated, and strengthened.** The remaining risk is the mirror going stale. Mitigated by the `retrieved` field and the refresh procedure in the mirror's README |
| H3 | Verify can be gated on signals the SDK already emits, with no new dependencies | `maxBudgetUsd` and the error subtypes exist (`typescript.md:581`, `typescript.md:1924-1926`). `jest` is already configured in `email-agent/package.json` (0 tests) | **Partially validated.** The efficiency signals are free. Grading correctness needs graders written for each app |
| H4 | It won't collide with `sdd-*` | Not testable from repo files. It depends on how the descriptions trigger | **Unverified.** Plan: scope each description to "Claude Agent SDK / `query()` / `@anthropic-ai/claude-agent-sdk`", add one row for agent apps to the `sdd-lifecycle` table, and run trigger evals (the skill-creator skill can optimize descriptions) |
| H5 | Limiting to TypeScript covers the workspace | 7 of 8 demos are TypeScript (P3) | **Validated.** `research-agent` is excluded on purpose |
| H6 | Verify can route its failures back to stages without a new hub skill | The [CCBP] four-way diagnosis (missing information, missing check, rule not enforced, wrong default) maps onto S2/S3, S6, S4 and S2 respectively (§5b) | **Plausible but not tested.** The mapping comes from a coding-agent source, so whether it carries over to SDK apps is inference (§5e item 6) |

## 8. How the pieces depend on each other

- **Do regardless:** D0 (H1–H3). The three items are independent of each other
  and of whichever direction you pick.
- **Done:** the mirror (`docs/reference/agent-sdk/`). Every option depends on it.
- **In sequence:** the binding and template decision (Q-D) comes before the
  stage skills. The D4 audit rules come from the mirror and §3. The D5 Verify
  harness needs **one pilot demo**. Its slow part is calendar time: eval tasks
  have to be written and baseline runs have to build up before the gate means
  anything.
- **Can run in parallel** once Q-A and Q-D are settled: authoring S1–S5 and S7.
  The long poles are S6 (Verify) and Audit.
- **Two different goals share this work.** Capability means helping someone
  *build* a new SDK app; that's the stage skills. Operational means *auditing
  and upgrading* the 8 existing demos; that's D4. Which goal comes first is the
  real priority call (**Q-C**).

## 9. Decisions for you (the human gate)

Each question has its own option ids, so please answer each one separately.

- **Q-A: How the family relates to SDD**
  **A1** a standalone lifecycle (D1 alone) · **A2** an overlay on SDD stages
  only (D2) · **A3** a hybrid: its own stage spine for SDK content, with SDD
  keeping the process gates *(proposed)*
- **Q-B: The stage model**
  **B1** accept S1 Frame · S2 Configure · S3 Equip · S4 Govern · S5 Integrate ·
  S6 Verify · S7 Ship, plus the cross-cutting Audit *(proposed)* · **B2**
  accept, but merge stages (say what to merge) · **B3** rethink the model
- **Q-C: Which track comes first**
  **C1** capability: write the stage skills S1–S5 first · **C2** operational:
  D4 Audit first, piloted on the demos · **C3** the Verify backbone first (D5),
  piloted on one demo *(proposed: C2 then C3, because Audit's evidence is
  already in hand and Verify has to wait for eval data to build up)*
- **Q-D: Portability**
  **P1** portable, with a `{{placeholder}}` binding like SDD and OKF · **P2**
  specific to this workspace, with the mirror path hard-coded
- **Q-E: Name prefix**
  **N1** `asdk-*` · **N2** `agent-sdk-*` · **N3** something else
- **Q-F: D0 hygiene**
  **F1** do H1–H3 now, in a separate change · **F2** put it off

Next step: once you choose a direction, it goes to **`sdd-spec`** along with
the validated hypotheses H1–H3 and H5. H4 stays open until trigger evals have
run, and H6 stays open until a pilot Verify loop has run.

## 10. Round 2: naming review and lifecycle gaps (2026-12-06)

You proposed `csa-brainstorm`, `csa-design`, `csa-plan`, `csa-implement` and
`csa-eval`, plus "Agentic Driven Development" as an alternative name. This
section is my review of that proposal. It is **pending your pick**.

### 10a. How the proposed names map to the stage model

| Proposed skill | Stage(s) it covers (§4) | Problem |
|---|---|---|
| `csa-brainstorm` | S1, partly | Same verb as `sdd-brainstorm`. Two skills would both trigger on "let's brainstorm" (H4), and the method would be written twice |
| `csa-design` | S1 + parts of S3 and S4 | Reasonable, but it overlaps with `csa-brainstorm` |
| `csa-plan` | none that is SDK-specific | `sdd-spec` already produces plans and task lists. The planning artifacts that *are* specific to agents (eval set, budgets, permission policy) belong in frame, eval and guard |
| `csa-implement` | S2, S3, S4 and S5 together | That's 20 of the 31 mirrored pages in one skill. Nearly all the SDK-specific knowledge would sit in one place, while three skills cover process that SDD already handles |
| `csa-eval` | S6 | It's the right skill, but in the wrong place. Listing it *last* contradicts eval-driven practice [EVALS]: seed tasks come in S1, and evals run at every stage |
| *(missing)* | S4 Govern, S7 Ship, Audit and upgrade | Safety (where the demos showed the most errors, §3), deployment and operations, and keeping up with SDK releases have no owner |

**Verdict:** the names copy SDD's *process* steps. This family's value is the
SDK *domain* content. Process verbs should stay with `sdd-*`; domain verbs
belong here.

### 10b. On "Agentic Driven Development" (ADD)

- **The name is ambiguous.** It reads as *development carried out by agents*,
  which is what Claude Code plus SDD already is. The subject here is
  *development of agentic apps*.
- **The prefix is bad for slash commands.** `/add-eval` reads as "add an
  eval," and `add` collides with the verb in `git add`, `npm add` and so on.
- **It doesn't say what drives the development.** In SDD, the spec drives it.
  For agent apps the behavior is random from run to run, so a written EARS
  criterion can't be checked by a deterministic test. **The executable spec is
  the eval suite.** If you want a method name that sits next to SDD, the
  accurate one is **Eval-Driven Development (EDD)**. It's an established
  phrase and it names the real difference.

### 10c. Prefix options

| Prefix | Pros | Cons |
|---|---|---|
| **`cas-`** (Claude Agent SDK) *(recommended)* | Same word order as the product and the package (`claude-agent-sdk`). The content cites the SDK mirror, so the prefix names what the skills actually cover | Generic as acronyms go, though nothing in this workspace collides with it |
| `edd-` (Eval-Driven Development) | Names the *method*, pairs with `sdd-`, and would carry over to other agent frameworks | Doesn't say "Claude Agent SDK", so slash-command discovery leans on the descriptions |
| `csa-` (your proposal) | Short | "Claude SDK Agent" isn't the product's name, so the word order is flipped. Not a blocker; the prefix is the least important decision here |
| `add-` | n/a | Rejected (§10b) |
| `loop-` | n/a | Rejected: collides with the existing `loop` skill in this environment |

A hybrid is possible: call the *method* EDD in the router's description and
in the docs, and keep `cas-` as the skill prefix.

### 10d. Recommended set (router plus six, the same size as SDD's family)

| Skill | Owns | Replaces from your list |
|---|---|---|
| `cas-lifecycle` | The router. It sends process work to `sdd-*`, and routes Verify failures back to a stage (§5b diagnosis) | n/a (new) |
| `cas-frame` | S1: does this need an agent at all (the complexity ladder)? Topology: a single loop, a code-orchestrated pipeline, or an orchestrator with subagents. Success criteria, budgets, seed eval tasks | `csa-brainstorm` + `csa-design` |
| `cas-build` | S2, S3 and S5: harness options and prompts, tools and MCP, subagents, streaming, sessions, structured outputs. One reference file per sub-area | `csa-implement` (minus safety) |
| `cas-guard` | S4: permission modes and rules, hooks, sandbox, HITL (approval, defer and resume), prompt-injection threat model | *(missing)* |
| `cas-eval` | S6: the test pyramid plus evals, run from S1 onward | `csa-eval` (kept) |
| `cas-ship` | S7: hosting, security hardening, OTel, cost, rollout, multi-tenancy | *(missing)* |
| `cas-upgrade` | Cross-cutting: conformance audit (D4) plus SDK and model upgrades and mirror refresh | *(missing)* |

`csa-plan` is dropped. Task lists stay in `sdd-spec`.

### 10e. Gaps for loop and pipeline apps (including gaps in my own §4 model)

The first three rows were **under-covered in §4**: I had topology only
inside "subagents," and I had no row for recovery or step contracts.

| # | Gap | Why it matters for agentic loop and pipeline apps | Owner |
|---|---|---|---|
| G1 | **Orchestration topology**: where code orchestrates and where the model does | A pipeline of `query()` calls behaves, fails and costs very differently from one autonomous loop [BEA] | `cas-frame` |
| G2 | **Contracts between steps** | Structured-output schemas (Zod) act as the interfaces between pipeline steps. Validation and retry policy for each step | `cas-build` |
| G3 | **Failure and recovery** | `error_max_turns` and `error_max_budget_usd` exits (`typescript.md:1924-1926`); tool idempotency, since a loop can call a tool twice (`idempotentHint`, `custom-tools.md:342`); resuming after a crash; checkpoint rewind | `cas-build` + `cas-ship` |
| G4 | **HITL that outlives the process** | `defer` plus resume from the stored session (`user-input.md:24`). Approval fatigue [CONTAIN] | `cas-guard` |
| G5 | **Threat model** | Tool output, MCP responses and fetched pages are injection channels. Secrets and outbound network access [CONTAIN][ENT] | `cas-guard` |
| G6 | **Test pyramid** | Deterministic tests for tools, hooks and `canUseTool` that need no model, then transcript replay, then live evals. No Anthropic guidance exists (§5e item 3) | `cas-eval` |
| G7 | **Eval data flywheel** | Production transcripts become new eval tasks, and capability evals get promoted into regression [EVALS] | `cas-eval` + `cas-ship` |
| G8 | **Budgets as requirements** | Cost, latency and turn limits set in S1 and enforced through `maxBudgetUsd`. Today no demo sets one (§3) | `cas-frame` → `cas-ship` |
| G9 | **Config versioning and rollout** | Prompt, model and options versioned together with their eval results. Canary releases and rollback. A/B tests have confounds (§6, D5) | `cas-ship` |
| G10 | **Observability spec** | Which spans and metrics to record, transcript retention, `mirror_error` alerts (`hosting.md:231`) | `cas-ship` |
| G11 | **Upgrade discipline** | About 200 0.3.x releases, with defaults changing along the way (§5d, §5e item 5) | `cas-upgrade` |
| G12 | **Multi-tenant isolation** | `settingSources: []` plus disabling auto memory (`claude-code-features.md:107`) | `cas-ship` |

### 10f. Updated decision Q-E

- **N1** `cas-*` with the §10d set *(recommended)*
- **N2** `edd-*` with the same set
- **N3** `csa-*` with the §10d set (your prefix, my stage names)
- **N4** keep your five names as they are, accepting the overlap and gaps in §10a

## 11. Gate outcome

| Decision | Answer | Date |
|---|---|---|
| Q-E: prefix and skill set | **N1**: `cas-*` with the §10d set (`cas-lifecycle`, `cas-frame`, `cas-build`, `cas-guard`, `cas-eval`, `cas-ship`, `cas-upgrade`) | 2026-12-06 |
| Q-B: stage model | Settled by N1. S2, S3 and S5 merge into `cas-build`, and Audit becomes `cas-upgrade`. Effectively **B2** | 2026-12-06 |
| Q-A: relationship to SDD | **A3** hybrid: `cas-*` supplies the SDK content, and `sdd-*` keeps the process gates | 2026-12-06 |
| Q-C: first track | **C1**: `cas-frame` and `cas-build` first. *This differs from my proposal (C2 then C3).* The tradeoff: `cas-build` will be written before `cas-eval` exists, so its exit check falls back to typecheck and manual runs until `cas-eval` lands | 2026-12-06 |
| Q-D: portability | **P1** portable: a `{{placeholder}}` binding in `.cas/binding.toml`, `FIRST_RUN.md`, an install bundle in `docs/skills/`, and a Cursor mirror | 2026-12-06 |
| Q-F: D0 hygiene | **F1**: do H1–H3 now, as a change separate from the `cas-*` work. **Done 2026-12-06, not committed:** H1 in `agent-sdk/index.md`, `agent-sdk/log.md` and `.okf/binding.toml`; H2 in `README.md` and `hello-world-v2/README.md`; H3 in `hello-world/hello-world.ts` and `email-agent/ccsdk/ai-client.ts` | 2026-12-06 |

**Next:** `sdd-spec` for `cas-lifecycle` (the router) plus `cas-frame` and
`cas-build`, carrying the validated hypotheses H1–H3 and H5, and G1–G3 from
§10e as scope inputs.

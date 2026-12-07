---
type: specification
title: 'Spec: cas-guard (S4 Govern) for the cas-* skill family'
description: 'Short EARS spec for cas-guard: the permission policy of a TypeScript Claude Agent SDK app (modes, rules, hooks that fail closed, human approvals and defer, sandboxing, prompt-injection exposure), its deterministic checker, and how it joins the family after phase 1.'
tags: [spec, cas, cas-guard, agent-sdk, skills, permissions, sdd-stage-2]
---

# Spec: `cas-guard` (S4 Govern)

**Status:** Draft, for human approval (2026-12-07). A short spec, as the human
chose: the skill is then drafted and tested with `skill-creator`'s loop, not
through a separate plan and task list.
**Source:** the planned row in `cas-lifecycle`'s table; parent brainstorm
§5c S4 and §10e G4/G5 ([agent-sdk-skill-family.md](../brainstorms/agent-sdk-skill-family.md));
ADR-0001 ([0001-cas-skill-family.md](../architecture/0001-cas-skill-family.md)).
**Inherits unchanged** from the [phase 1 spec](cas-skills-phase1.spec.md):
- F-1 to F-5 (binding, mirror, TypeScript only, version gates, mirror age);
- B-1 to B-6 (binding files in the skill, placeholders, portability);
- N-1 to N-3 (size and frontmatter limits).

`cas-guard` adds no binding key.

## 1. Problem and goal

An Agent SDK app's safety is set in several places that interact: the
permission mode, allow and deny rules (in code and in settings files the SDK
loads), `PreToolUse` hooks, the `canUseTool` callback, per-tool permission
policies, and the sandbox. The mirror documents each one, but their order and
gaps are where apps go wrong. Examples, all from the mirror:
- `allowedTools` doesn't constrain `bypassPermissions` (`permissions.md:132-136`).
- A call an allow rule approves never reaches `canUseTool` (`permissions.md:101-103`).
- `dontAsk` skips `canUseTool` entirely (`permissions.md:68`), but calls a
  hook approves still run in it (`permissions.md:302`).
- A guard hook that crashes lets the call through unless it is registered with
  `onFailure: "block"` (`hooks.md:298-300`).
- A `Write|Edit` hook doesn't see a write made through Bash (`hooks.md:148-150`).
- Sandbox network rules don't restrict `WebFetch` (`typescript.md`,
  `SandboxNetworkConfig`).

`cas-build` sets only a minimum baseline and says that `cas-guard` owns the
full policy (`cas-build` §5).

**Goal:** a skill that turns "what may this agent do, and who decides" into a
written policy the human approves. It then implements that policy with the
strongest mechanism the SDK offers for each item, and checks the result
deterministically.

## 2. Scope

**In scope:**
- permission modes, allow, deny and ask rules, and where rules come from
  (`settingSources`);
- `PreToolUse` and `PermissionRequest` guards and how they fail;
- `canUseTool` approvals, per-tool `permission_policy`, and `defer` with
  resume;
- the SDK `sandbox` option;
- subagent permission inheritance;
- file checkpointing as an undo aid (not a boundary);
- the prompt-injection exposure of each capability;
- a deterministic checker shipped inside the skill (§5).

**Out of scope:**
- **Infrastructure isolation:** containers, gVisor, VMs, credential and
  egress proxies, multi-tenant deployment. These belong to `cas-ship`
  (planned); `cas-guard` hands off with the mirror pages (`secure-deployment.md`,
  `hosting.md`).
- **Testing guards with test suites:** that's `cas-eval`, which is parked.
- Python SDK apps.
- Editing `cas_ap_check.mjs`. The guard rules live in `cas-guard`'s own
  checker.

## 3. Definitions

- **Policy table:** one row per capability. A capability is a built-in tool,
  an MCP tool, a class of Bash commands, a path scope, or a network scope.
  Each row gives:
  - the decision: `allow`, `deny`, `human approves`, or `human approves later` (defer);
  - the mechanism that enforces it;
  - the guarantee that mechanism gives;
  - the mirror citation.
- **Mechanism ladder, strongest first:**
  1. remove the capability (`tools`, a bare-name `disallowedTools` entry,
     `permission_policy: "always_deny"`);
  2. a deny rule (denied in every mode, `permissions.md:36`);
  3. a `PreToolUse` deny hook registered with `onFailure: "block"`;
  4. an OS-level sandbox for Bash;
  5. human approval (`canUseTool`, `always_ask`, `defer`).

  A prompt instruction is not a mechanism.
- **Guard:** a `PreToolUse` callback that returns `permissionDecision: "deny"` for some input.

## 4. Acceptance criteria (EARS)

Tags name the verification method in §6: **[GC]** guard checker,
**[B]** behavior scenario, **[R]** human review, **[S]** structural check,
**[T]** trigger eval.

### 4.1 Inputs and the policy

- **GD-1** WHEN a `cas-frame` brief exists for the agent, `cas-guard` shall
  take the policy's inputs from the brief:
  - its "What may it touch?" pre-run answer;
  - its human-in-the-loop table, including what happens if nobody answers.

  WHERE no brief exists, it shall derive the inputs from the app's code and
  confirm them with the human before writing any code. [B]
- **GD-2** `cas-guard` shall write the policy table (§3) and get the human's
  approval of it before editing code.
  - Each row cites the mirror for its mechanism.
  - The table also lists every source of rules outside the code: the settings
    files that `settingSources` loads (`permissions.md:138`), and that managed
    settings still apply (`claude-code-features.md:20`). [B][R]
- **GD-3** For each row, `cas-guard` shall use the strongest rung of the
  mechanism ladder that the decision allows. WHERE it uses a weaker rung, it
  shall say why in the table. [B]

### 4.2 Modes, approvals and their interaction

- **GD-4** IF a `human approves` row is enforced by `canUseTool`, an ask
  rule or an `always_ask` tool, THEN `cas-guard` shall not use
  `permissionMode: "dontAsk"` for that session. That mode denies those calls
  without calling `canUseTool` (`permissions.md:68`, `:302`), and it denies
  `always_ask` tools (`permissions.md:46`). WHERE a `human approves` row is
  enforced only by a `PreToolUse` hook that returns `allow` after the person
  answers (waiting, or `defer` then `allow` on resume), `cas-guard` may use
  `dontAsk`, because hook-approved calls run as normal in that mode
  (`permissions.md:302`). It shall then state that the tool isn't
  `always_ask`, that no ask rule matches it, and that the call isn't a
  critical-path removal or network-path read, since those are denied even
  after a hook `allow` (`permissions.md:30`, `:312`). [GC][B]
  *(Revised after iteration 1: the first wording banned `dontAsk` for every
  approval row, which `permissions.md:302` contradicts.)*
- **GD-5** IF a check must apply to calls that an allow rule, `acceptEdits` or
  `bypassPermissions` approves, THEN `cas-guard` shall put that check in a
  `PreToolUse` hook, not only in `canUseTool` (`permissions.md:103`, `:117`). [GC][B]
- **GD-6** `cas-guard` shall not introduce `bypassPermissions` or
  `allowDangerouslySkipPermissions`.
  - WHERE an app already uses either, it shall report that `allowedTools`
    doesn't constrain the mode (`permissions.md:132-136`).
  - It shall also report that subagents inherit the mode (`permissions.md:174-178`).
  - It shall keep the mode only with the human's explicit, recorded reason. [GC][B]
- **GD-7** WHERE a human approval may take longer than the process can wait,
  `cas-guard` shall use a `PreToolUse` hook that returns `defer`
  (`user-input.md:24`). The result's `stop_reason` is `tool_deferred` and
  `deferred_tool_use` names the pending call (`typescript.md:2009`). It shall
  persist `session_id` for the resume. It shall not leave a `canUseTool`
  promise pending indefinitely. [B]
- **GD-8** `cas-guard` shall ask for human approval only for actions that are
  irreversible or visible outside the app. It shall state the reason: approvals
  that fire on routine calls get approved without reading (parent brainstorm
  §5c S4, [CONTAIN]), and it shall label this a workspace method. For each
  custom tool that needs approval:
  - set `destructiveHint: true` (`typescript.md:248`, `:1632`);
  - where the installed SDK meets the v0.3.301 gate, set
    `permission_policy: "always_ask"` (`typescript.md:1546`), with F-4 applying. [B]

### 4.3 Guards that fail closed

- **GD-9** Every guard `cas-guard` writes or edits shall meet three conditions:
  - its matcher carries `onFailure: "block"` (`hooks.md:300`; gate v0.3.317, F-4 applies);
  - it lets its own errors propagate, never catching them and returning `{}` (`hooks.md:324`);
  - it returns `{}` on every path where it has no opinion.

  The skill shall state that a guard that times out on `PreToolUse` blocks the
  call (`hooks.md:833`). [GC][B]
- **GD-10** A guard shall read the tool's input (for example
  `tool_input.file_path`), not rely on the matcher, which matches tool names
  only (`hooks.md:812-814`). It shall resolve paths before comparing them. [B]

### 4.4 Bash, files and network

- **GD-11** WHERE the policy restricts file writes or network access and Bash
  stays available, `cas-guard` shall do one of two things:
  - remove Bash; or
  - enable `sandbox` with `allowUnsandboxedCommands: false`, leaving
    `failIfUnavailable` at its `true` default (`typescript.md:6201-6205`).

  It shall state two gaps: that `Write|Edit` hooks and `Edit(...)` rules don't
  cover files a script writes (`hooks.md:148-150`, `permissions.md:148`); and
  that sandbox network rules don't restrict `WebFetch`, which needs
  `WebFetch(domain:...)` permission rules (`typescript.md`, `SandboxNetworkConfig`). [GC][B]
- **GD-12** Path rules shall be written as `Edit(path)` for every
  file-writing tool. `Write(path)` and `NotebookEdit(path)` match no call
  (`permissions.md:144`). [GC]

### 4.5 Prompt injection, subagents, undo

- **GD-13** `cas-guard` shall list the agent's untrusted input channels:
  tool results, MCP responses, fetched pages, files and messages the agent
  reads, and user content in a multi-user app. For each capability that can
  write, send or spend, it shall state what an instruction injected through
  those channels could make it do. The mitigation recorded in the policy shall
  be removing the capability or requiring approval, never prompt wording. It
  shall cite the mirror's threat model (`secure-deployment.md:24-28`) and label
  the per-channel analysis a workspace method. [B][R]
- **GD-14** For each subagent, the policy shall state its tools and the
  permission mode it runs in, given inheritance (`permissions.md:174-178`). [B]
- **GD-15** IF `cas-guard` recommends file checkpointing for undo, THEN it
  shall state that checkpointing is not a boundary: Bash changes and subagent
  edits aren't rewound (`file-checkpointing.md:621-631`). [B]

### 4.6 Modes of use, hand-offs, exit

- **GD-16** WHEN the user asks only for an audit, `cas-guard` shall make no
  edits. It shall run the guard checker and write the policy as found (the
  same table), with each gap tied to a mirror citation and a proposed fix. [B]
- **GD-17** `cas-guard` shall hand off infrastructure isolation to `cas-ship`
  (planned) with its mirror pages, and shall not design containers, proxies or
  credential storage. Code it writes follows `cas-build`'s conventions. [B]
- **GD-18** `cas-guard` shall not call the work complete unless:
  - the typecheck passes;
  - `cas_ap_check` reports no finding in code it touched;
  - `cas_guard_check` reports no error in code it touched;
  - the human approved the policy table.

  The report lists pre-existing findings separately, as `cas-build` does. [B]

  *Revised after iteration 2:* also an offline probe that ran and passed, and
  (GD-19) a live run where one is required. Without a live run or a named
  person's approval the status is `provisional`, with what is missing named in
  the status line; a table nobody could approve is marked NOT approved, never
  "assumed". [B]
- **GD-19** WHEN the change touches the mode, allow, deny or ask rules,
  `settingSources`, `always_ask`, `tools`, the sandbox or a `defer` resume,
  `cas-guard` shall verify the decision with an offline probe (each changed
  guard and callback called with an allowed, a denied and an altered or
  failing input) and shall run, or write and mark unrun, one live `query()`
  that reaches the decision. *Added after iteration 2: every reviewed run
  unit-checked the guard while the failure lived later in the permission
  flow.* [B]
- **GD-20** IF an approval is stored, THEN each status transition shall be a
  single conditional write, the tool handler shall claim the record before it
  acts and re-check the approval, failing closed with `isError`, and the agent
  shall have no write path to the store. The approver shall see the whole
  input, escaped, or the request shall be refused. *Added after iteration 2.*
  [B]
- **GD-21** The answer's first sentence shall state the guarantee at the
  strength of the weakest policy row. WHERE a path guard compares paths, it
  shall compare real paths on both sides and deny a symlink to a missing
  target; WHERE reads are limited, it shall use allowed roots, not a list of
  denied directories. *Added after iteration 2.* [B]

## 5. The guard checker (`cas_guard_check.mjs`)

**Non-functional requirements:**
- **GN-1** A zero-dependency Node ESM script inside
  `cas-guard/scripts/`, on Node 18.14 or later. Exit codes: 0 clean, 1 errors,
  2 couldn't verify (no mirror, a `STALE` rule, no TS or JS file, an internal
  error). Each finding prints the rule id, severity, `file:line` and the
  mirror citation. Warnings never change the exit code. [S]
- **GN-2** Each rule names a quoted phrase that must appear in its cited
  mirror page. If the phrase is missing, the rule reports `STALE` (exit 2), as
  in `cas_ap_check`. [S]
- **GN-3** Each rule has at least one fixture it must flag and one it must not,
  with a `node:test` suite. [S]
- **GN-4** A line comment `// cas-guard-allow <RULE>: <reason>` directly above
  a finding suppresses it. A suppression without a reason is itself an error.
  Suppressions are listed in the output. [S]

| Rule | Severity | Pattern | Authority (mirror) |
|---|---|---|---|
| GR-1 | error | `permissionMode: "bypassPermissions"` or `allowDangerouslySkipPermissions: true` | `permissions.md:132-136`, `:316-322` |
| GR-2 | error | A `PreToolUse` matcher whose callback returns `permissionDecision: "deny"`, with no `onFailure: "block"` | `hooks.md:298-300` |
| GR-3 | error | A guard callback with a `catch` that returns `{}` or `{ continue: true }` | `hooks.md:324` |
| GR-4 | error | `canUseTool` set in an options object whose `permissionMode` is `"dontAsk"` (never called) or `"bypassPermissions"` (shadowed) | `permissions.md:68`, `:74-76` |
| GR-5 | error | A path rule written as `Write(` or `NotebookEdit(` in `allowedTools` or `disallowedTools` | `permissions.md:144` |
| GR-6 | error | `sandbox` with `enabled: true` and `allowUnsandboxedCommands` not `false`, or with `failIfUnavailable: false` | `typescript.md:6202`, `:6205` |
| GR-7 | warn | A path guard on a `Write`/`Edit`-only matcher in an app where Bash is not removed and no sandbox is enabled | `hooks.md:148-150` |
| GR-8 | warn | A `canUseTool` callback with no `"deny"` path | `user-input.md` (allow or deny response) |
| GR-9 | error | `permission_policy: "always_ask"` in a file that sets `permissionMode: "dontAsk"` (added after iteration 2) | `permissions.md:46`, `:312` |
| GR-10 | warn | `dontAsk` in a file that loads project or local settings while a `.claude/settings*.json` under the target has `permissions.ask` rules (added after iteration 2) | `permissions.md:40`, `:68` |

## 6. Verification

| Method | What it is | Covers |
|---|---|---|
| **[GC] guard checker** | `cas_guard_check.mjs` and its fixture tests (§5) | GD-4 to GD-6, GD-9, GD-11, GD-12, GN-1 to GN-4 |
| **[B] behavior scenarios** | `skill-creator`'s loop: each case run with and without the skill on a disposable copy of an app, graded by assertions and shown in the review viewer | GD-1 to GD-18 |
| **[R] human review** | The policy tables the scenarios produce, reviewed in the viewer | GD-2, GD-13 |
| **[S] structural** | `cas_check.mjs` once `cas-guard` is installed (frontmatter, limits, placeholders, citations, B-6) | N-1 to N-3, B-1 to B-6 |
| **[T] trigger eval** | `scripts/cas_trigger_eval.py` with all four skills and the updated `CLAUDE.md` pointer, 3 runs per prompt: at least 18 of 20 for `cas-guard`, and the three existing skills still at least 18 of 20 | GI-3 |

**Planned behavior scenarios** (the case list, final in the eval set):
1. `hello-world`: add human approval before any write or shell command, and
   block everything outside `./output`. Exercises GD-4, GD-9, GD-11.
2. `simple-chatapp`: lock down a public chat agent to reading a docs folder
   and fetching one documentation domain. Exercises GD-11, GD-13.
3. `email-agent`, audit only, before it may send email. SDK range
   `^0.1.28`, not installed. Exercises GD-16, F-4 gates and GD-13 (email is
   an untrusted channel).
4. Approvals that come from Slack and may take hours. Exercises GD-7.

## 7. Integration (after phase 1's sign-off)

Until phase 1 is signed off and committed, `cas-guard` is developed in
`.claude/skill-staging/cas-guard/`, not in `.claude/skills/`. Installing it
while the router lists it as planned fails `cas_check` L-1, which would turn
the phase 1 gate red.

- **GI-1** Move the skill into `.claude/skills/cas-guard/` and set its row in
  `cas-lifecycle`'s table to `available`. Remove "(planned)" from `cas-build`'s
  references to `cas-guard`. [S]
- **GI-2** Copy the binding files from the master bundle, and add the Cursor
  copy. Add a `cas_verify` step that runs the guard checker's tests. [S]
- **GI-3** Add `cas-guard` to the `CLAUDE.md` routing pointer and to
  `INSTALL.md` step 1a. Then re-run every `cas-*` trigger eval (ADR-0001,
  Compliance). [T]
- **GI-4** Record the addition in ADR-0001's notes. A new ADR isn't needed:
  ADR-0001 already decided the skill. [R]

*Status 2026-12-07: GI-1, GI-2 and GI-4 done, and GI-3's pointer and `INSTALL.md` edits; `cas_verify` passes 11/11. The trigger evals (GI-3) ran with all four skills installed (`docs/plan/evals/results/*.all-pointer-v3-guard.json`, 3 runs a prompt, one skill at a time; a first pass that ran all four at once timed out on 97 of 240 runs and was discarded). Passed out of 20: `cas-lifecycle` 17, `cas-frame` 18, `cas-build` 17, `cas-guard` 18; the bar is 18, and before `cas-guard` the last runs were 20, 18 and 19. Three should-trigger misses now land on `cas-guard`, the stage the router itself names for them: lifecycle's "which cas skill … human approval before … deletes files" and "told in its system prompt never to push to main", and build's "connect the GitHub MCP server … allow only its read-only tools". Two `cas-guard` misses are real description gaps: "pause my worker until managers approve in Slack" went to `cas-lifecycle` 3/3, and the negative "Docker container with no network except api.anthropic.com" (a `cas-ship` request) triggered `cas-guard` 3/3. The other misses were already there before `cas-guard` (frame's "right product" and "should this be an agent", build's budget-subtype and Express negative, lifecycle's "design, spec, build, review"). A description-only fix followed (pause-until-approved added, deployment exclusion rewritten, 1016 characters; `*.all-pointer-v4-guard-desc.json`): `cas-lifecycle` 17, `cas-frame` 17, `cas-build` 18, `cas-guard` 18. It didn't fix either target: the Slack pause prompt triggered `cas-guard` 1/3 (was 0/3) and the Docker negative still 3/3. `cas-build`'s "allowedTools ['Read','Grep'] but Claude still ran Bash" now went to `cas-guard` 2/3, and frame's success-criteria prompt to `cas-lifecycle` 2/3; at 3 runs a prompt these one-run swings are within noise. That description was reverted to the one the `v3` runs measured. Open: the three boundary prompts are still unlabeled, the two `cas-guard` gaps are unfixed (one untested lead: the `CLAUDE.md` pointer sends "sandboxing" to `cas-guard`), and the held-out sets haven't run.*

*Status 2026-12-07 (handoff §3.1, §3.4, §3.5): the two `cas-guard` gaps are fixed through the routing pointer, not the description. The description is unchanged from v3.

The `INSTALL.md` step 1a block changed in three places:
- "sandboxing" became "the SDK sandbox option";
- "approvals" gained "(including pausing a run until a person approves)";
- a new line says deploying the app (containers, hosting, network egress, secrets) isn't `cas-guard` and starts at `cas-lifecycle`, which names the planned `cas-ship`.

Lead isolation on a six-prompt mini set:
- without the deploy line (leads 1 and 3 only), the Docker negative still triggered `cas-guard` 3/3;
- with the deploy clause added to the `cas-lifecycle` line (`*.all-pointer-v5a-deploy-inline*.json`), both targets passed but `cas-lifecycle` fell to 15 twice: "build an internal agent" moved to `cas-frame`.

The kept run (`*.all-pointer-v5-guard-pointer.json`, all four skills installed, 3 runs a prompt, one skill at a time, `--claude-md` set to the new block) scored: `cas-lifecycle` 18, `cas-frame` 19, `cas-build` 17, `cas-guard` 20 out of 20.
- Both targets pass: Slack went to `cas-guard` 3/3, and Docker went to `cas-lifecycle` 3/3.
- `cas-build` is still below the bar. Two of its three misses are §3.2 boundary prompts that went to `cas-guard`: "allowedTools ['Read','Grep'] but Claude still ran Bash" 2/3, and "GitHub MCP … read-only tools" 3/3. The third, the Express negative, was already a miss in v3.
- `cas-lifecycle`'s two misses are the §3.2 boundary prompts.

The root `CLAUDE.md` still has the old block: this session was refused the edit, so the human or the owning session must apply it to match `INSTALL.md`.

Checker (§3.4), written test-first:
- GR-8 follows a `canUseTool` factory defined in the same file one level to its body, and doesn't judge an imported factory.
- GR-10 skips probe and test files.
- New fixtures are in `fixtures/gr-8/*factory*.ts` and `fixtures/gr-10/probe-app/`.
- `cas_guard_check.test.mjs` passes 38/38 with `CAS_MIRROR`.
- Both iteration-3 false positives are gone.

The §3.5 probe clean-up rule for SKILL.md step 7 and `references/guards.md` is written as a patch but not yet applied. This session can't edit `.claude/`, so `cas_verify` stays at 10/11 until the Cursor copy is synced: B-5 fails because the Cursor copy lacks the checker change.

*Relabel (§3.2), decided by the human on 2026-12-07 as option (a).* Four should-trigger prompts written before `cas-guard` existed were moved into `cas-guard.trigger.json`, which now has 24 prompts. Each moved prompt asks for something this spec puts in `cas-guard`:
- lifecycle's "Which cas skill do I need for adding human approval before … deletes files?": human approval before an irreversible action (step 5). Naming a skill doesn't make it a routing question when the stage is unambiguous.
- lifecycle's "told in its system prompt never to push to main, but it did": a prompt sentence isn't a mechanism, and this is the mechanism ladder of step 3.
- build's "Connect the GitHub MCP server … allow only its read-only tools": deciding which tools the agent may use is the policy table and allow or deny rules, not connection wiring.
- build's "allowedTools ['Read','Grep'] but Claude still ran Bash": `allowedTools` only pre-approves and isn't a whitelist, which is a permission fix.

Four replacements, each clearly inside its own skill, keep the original sets at 20:
- lifecycle: a brief exists, so which skill comes next;
- lifecycle: is there a skill for pre-release behavior testing (a planned stage);
- build: one typed options module;
- build: a custom tool that should return an error result rather than throw.

The relabel isn't meant to raise a score: the moved prompts are scored again in `cas-guard`'s set.

*v6* (`*.all-pointer-v6-relabel.json`; same pointer and flags as v5): `cas-lifecycle` 20/20, `cas-frame` 18/20, `cas-build` 19/20, `cas-guard` 24/24.
- Every skill meets the bar. For `cas-guard`'s 24-prompt set, the same 90% rate is 22/24.
- Remaining misses were all there before `cas-guard`: frame's "should this even be an agent" and "right product", which went to `cas-lifecycle`, and build's Express negative.

*Held-out (§3.3)*: the bar, agreed with the human before running, is 29/32 pooled over the four sets. The result is 30/32 (`*.holdout-pointer-v6.json`, same pointer and flags): `cas-lifecycle` 7, `cas-frame` 8, `cas-build` 7, `cas-guard` 8.
- Both misses are the §3.2 kind and went to `cas-guard` 3/3: lifecycle's "passed typecheck but the run failed verification: it never asked for approval …" and build's "allowedTools has Bash in it but the agent still prompts".
- Held-out prompts are not relabeled after their results are seen.

Still open:
- the root `CLAUDE.md` edit;
- the skill-text patch and the Cursor sync;
- the ADR note and the commit.*

## 8. Risks

- **R-1** The checker works at the token or regex level, so it is brittle
  (the same consequence ADR-0001 records). GN-3 fixtures and GN-4
  suppressions contain the cost; an AST version stays with `cas-upgrade`.
- **R-2** Most demo apps have no installed SDK, and some declare `^0.1.x`.
  The gated features (`onFailure` v0.3.317, `permission_policy` v0.3.301) are
  then unavailable. F-4 makes the skill say so rather than write code that
  silently does nothing.
- **R-3** No `cas-eval` yet, so a guard's behavior is checked by structure and
  scenarios, not by a test suite that runs it. A scenario can call a guard
  callback directly with a synthetic input; the skill may suggest this, but
  doesn't own a test method.

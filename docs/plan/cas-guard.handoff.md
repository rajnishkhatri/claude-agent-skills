---
type: plan
title: 'Handoff: cas-guard trigger gaps and remaining work'
description: 'What is left on cas-guard after integration: two trigger-description gaps, three boundary prompts awaiting a labeling decision, the held-out trigger runs, two checker false positives, a probe clean-up rule, and the commit. Each item has its evidence, what has been tried, and what done looks like.'
tags: [plan, handoff, cas, cas-guard, agent-sdk, trigger-eval]
---

# Handoff: `cas-guard` trigger gaps and remaining work

**As of:** 2026-12-07. **Spec:** [cas-guard.spec.md](cas-guard.spec.md)
(§7 status note has the running record). **ADR:**
[0001-cas-skill-family.md](../architecture/0001-cas-skill-family.md).

## 1. Where things stand

- The skill is installed at `.claude/skills/cas-guard/`, with a byte-identical
  Cursor copy at `.cursor/skills/cas-guard/`. Router, `cas-build` and
  `cas-frame` no longer call it planned. GI-1, GI-2 and GI-4 are done, and
  GI-3's `CLAUDE.md` and `INSTALL.md` pointer edits are in.
- `node scripts/cas_verify.mjs` passes 11/11 (step 2c runs the guard
  checker's tests).
- Behavior evals (workspace `.claude/skill-staging/cas-guard-workspace/`):
  iteration 3 shows +0.44 over the baseline, all of it on practice assertions
  added after the iteration-2 review (the baseline passed 24/25 of the older
  ones). The held-out case `support-triage-mcp-guard-never-fires` is 8/8 for
  both configurations: the skill changes practice (policy table, honest
  status, probes), not outcomes, against a baseline that has `cas-build` and
  the docs mirror.
- **Nothing is committed.** `.gitignore` un-ignores `.claude/skills/cas-*/`
  (phase 1, T-33), so the skill can be committed; the staging workspace stays
  ignored.
- The phase 1 log's last entry still reads "awaiting human sign-off", while
  spec §7 says integration comes after that sign-off. Integration went ahead
  on the human's instruction "Move on to integration". Record the sign-off,
  or the decision to integrate without it, in [log.md](log.md) before
  committing.

## 2. Trigger evals: the current numbers

Run with all four `cas-*` skills installed and the `CLAUDE.md` pointer,
3 runs a prompt, **one skill at a time** (`INSTALL.md` step 6, now looping
over four skills). Running all four at once timed out on 97 of 240 runs; that
pass was discarded. Bar: 18 of 20 per skill.

| Skill | Before `cas-guard` (`*.all-pointer-v2-t54`) | Now (`*.all-pointer-v3-guard`) |
|---|---|---|
| `cas-lifecycle` | 20 | **17** |
| `cas-frame` | 18 | 18 |
| `cas-build` | 19 | **17** |
| `cas-guard` | — | 18 |

Result files: `docs/plan/evals/results/`. The `*.all-pointer-v4-guard-desc`
files record a description edit that was tried and reverted (§3.1).

At 3 runs a prompt, a single run moving changes a skill's pass or fail on
that prompt. Treat one-point differences as noise unless they repeat.

## 3. Open items

### 3.1 Fix the two `cas-guard` description gaps

Both misses repeated in every valid run:

| Prompt (from `cas-guard.trigger.json`) | Label | What happens |
|---|---|---|
| "Managers approve outgoing emails in Slack and it can take a day. How do I pause my Agent SDK worker until they click approve, then continue?" | should trigger | goes to `cas-lifecycle` 3/3 (v3) |
| "Put my Agent SDK app in a Docker container with no network except api.anthropic.com, and keep the API key out of the container." | should not trigger (it is `cas-ship` work) | triggers `cas-guard` 3/3 |

**Tried, didn't work, reverted.** A description-only edit (v4): added "wants
a person to approve an action first (even if the run must pause a day for
it)", narrowed "blocks a … domain" to "the agent calls", and rewrote the
exclusion as "Do NOT use it to deploy the app (Docker, containers, VMs,
network egress, proxies, secrets: cas-ship)". Result: Slack 1/3, Docker
still 3/3. The description is back to the v3 text (1019 of 1024 characters,
so any addition needs an equal cut).

**Leads, untested:**
1. The `CLAUDE.md` pointer reads "`cas-guard` for permissions, hooks,
   approvals, sandboxing or prompt injection". "Sandboxing" matches the
   Docker prompt. Try "the SDK sandbox option" in `CLAUDE.md` and the same
   block in `docs/skills/cas-skills-bundle/INSTALL.md` (line 65). Keep the
   two identical.
2. `cas-ship` isn't installed, so `cas-guard` may be the nearest installed
   skill for any deployment request. The router (`cas-lifecycle`) handles
   planned stages; its description or the pointer could claim
   deployment/hosting requests explicitly ("deploying, containers, hosting →
   `cas-lifecycle`, which reports `cas-ship` as planned").
3. The Slack prompt reads as a workflow question ("how do I pause … then
   continue"), which `cas-lifecycle`'s "what's next for my agent loop"
   wording attracts. A pointer phrase like "approvals, including pausing a run
   until a person approves" may work better than the description, since the
   pointer is what moved the phase 1 numbers (SA-4).

**Done when:** both prompts pass in a full re-run of all four sets, no other
skill drops below 18, `cas_verify` is 11/11, the Cursor copies match, and the
spec §7 note records the change and the result files.

### 3.2 Decide how to label three boundary prompts (human decision)

These were written before `cas-guard` existed. They now go straight to
`cas-guard`, the stage the router's own table names for them:

| Set | Prompt | Now |
|---|---|---|
| `cas-lifecycle` | "Which cas skill do I need for adding human approval before my Claude Agent SDK agent deletes files?" | `cas-guard` 2–3/3 |
| `cas-lifecycle` | "the agent sdk app in services/reviewer/ is told in its system prompt never to push to main, but it did in yesterday's run anyway. which stage owns fixing that?" | `cas-guard` 3/3 |
| `cas-build` | "Connect the GitHub MCP server to my claude-agent-sdk TypeScript app and allow only its read-only tools." | `cas-guard` 3/3 |

A fourth is drifting the same way: `cas-build`'s "allowedTools: ['Read',
'Grep'] but Claude still ran Bash … Fix it." went to `cas-guard` 2/3 in the
v4 run (it passed in v3).

The human chose "descriptions only" on 2026-12-07, so relabeling was **not**
approved. Don't relabel without asking. The options to put to them:
- (a) accept `cas-guard` as a correct destination for these prompts: move or
  copy them into `cas-guard.trigger.json` and replace them in the original
  sets with prompts that sit clearly inside that skill;
- (b) keep the labels and change routing so the router or `cas-build` wins
  them;
- (c) score a trigger of any skill the router would name as a pass (changes
  the harness, needs a spec amendment).

Relabeling only to raise a score is the trigger-eval version of satisfying a
checker by changing behavior. Write the reason for each relabel in the spec.

### 3.3 Run the held-out trigger sets

`docs/plan/evals/*.trigger.holdout.json`: 8 prompts each, 4 skills, 3 runs a
prompt, 96 `claude -p` runs. Run them after 3.1 and 3.2 settle, one skill at a
time, with the same flags as `INSTALL.md` step 6 but `--eval-set
…/<skill>.trigger.holdout.json`. Phase 1's held-out bar was 22/24 pooled
over three skills ([cas-skills-phase1.scenarios.md](cas-skills-phase1.scenarios.md)
§4.1). Agree a four-skill bar (for example 29/32) before running, not after.

### 3.4 Two checker false positives (`cas_guard_check.mjs`)

Both are warnings, seen in iteration-3 with-skill runs:
- **GR-10** fires on a probe fixture that sets `permissionMode: "dontAsk"` on
  purpose (email case). The checker already accepts a line comment
  `// cas-guard-allow GR-n: <reason>` above a finding, so one fix is to have
  SKILL.md step 7 tell the agent to mark a deliberate probe fixture that way.
  The other is to skip files under a probe or test directory. Either way, add
  a fixture and a test first.
- **GR-8** ("`canUseTool` with no deny path") fires when `canUseTool` is
  built by a factory function (guardrails case). The same factory shape hid a
  missing `onFailure` from GR-2 in iteration 2. Option: follow a local
  function reference one level; otherwise downgrade the finding to "can't
  see the callback" rather than "no deny path".

**Done when:** new fixtures under `.claude/skills/cas-guard/scripts/fixtures/gr-8` and `gr-10` cover
both shapes, `cas_guard_check.test.mjs` passes, and `cas_verify` is 11/11.

### 3.5 Probe clean-up rule (skill text)

SKILL.md step 7 tells the agent to write an offline probe. Add one rule: a
probe deletes only the `mkdtemp` directory it created, and never a path it
didn't create (no clean-up by glob or by a fixed `/tmp` name). Put it in
step 7 and in `references/guards.md` "Proving a guard"; sync the Cursor copy.

### 3.6 Housekeeping

- Stop the eval viewer:
  `kill $(cat /private/tmp/claude-501/s/595332575496/scratchpad/viewer.pid)`
  (scratchpad paths don't survive a reboot; if the file is gone, find the
  process on port 3117).
- Add the final trigger numbers to ADR-0001's cas-guard note, and an entry to
  [log.md](log.md).
- Commit, once the human asks: the skill, the Cursor copy, the checker and
  its tests, the spec, this handoff, the eval sets and result files,
  `CLAUDE.md`, `INSTALL.md`, `scripts/cas_verify.mjs`, the ADR, and the
  edits to `cas-lifecycle`, `cas-build` and `cas-frame`.

## 4. How to run things

```bash
node scripts/cas_verify.mjs
```

```bash
node --test .claude/skills/cas-guard/scripts/cas_guard_check.test.mjs
```

Trigger evals, from the repo root (about a minute a skill when run alone;
run in the background and never start a second batch while one is running):

```bash
R=$PWD; P=$(mktemp -d); mkdir -p "$P/.claude"; WS=(); for d in "$R"/.claude/skills/*; do case "${d##*/}" in cas-*|sdd-*) WS+=(--with-skill "$d");; esac; done; for s in cas-lifecycle cas-frame cas-build cas-guard; do (cd "$P" && REAL_NAME=1 python3 -I "$R/scripts/cas_trigger_eval.py" --eval-set "$R/docs/plan/evals/$s.trigger.json" --skill-path "$R/.claude/skills/$s" --claude-md "$R/CLAUDE.md" "${WS[@]}" --runs-per-query 3 --num-workers 10 --timeout 90 > "$P/$s.json"); python3 -c "import json,sys; print(sys.argv[2], json.load(open(sys.argv[1]))['summary'])" "$P/$s.json" "$s"; done
```

Each result's `results[].first_calls` shows where a miss went. Copy kept runs
to `docs/plan/evals/results/<skill>.<label>.json`.

After editing any `cas-*` skill: copy it to `.cursor/skills/` and re-run
`cas_verify` (step 1 compares the copies byte for byte; N-2 caps a
description at 1024 characters).

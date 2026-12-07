---
type: runbook
title: cas-* skills (Claude Agent SDK, TypeScript), install and keep in sync
description: >-
  How to install the cas-lifecycle, cas-frame, cas-build and cas-guard skills into Claude
  Code and Cursor, keep the copies in sync, and run the two checkers that gate
  them.
tags: [cas, agent-sdk, skills, binding, portability]
---

# `cas-*` skills: install and keep in sync

Four skills for building TypeScript apps on `@anthropic-ai/claude-agent-sdk`.
They supply the SDK content; the `sdd-*` skills (if installed) run the process
gates.

| Skill | Owns |
|---|---|
| `cas-lifecycle` | The router: names the one next skill, routes process requests to `sdd-*` and Verify failures back to a stage. Holds the structural checker `scripts/cas_check.mjs`. |
| `cas-frame` | Stage 1: agent or not, product, topology, loop shape, budgets, an agent brief. Writes no application code. |
| `cas-build` | Stages 2, 3 and 5: the harness (options module, tools, subagents, streaming, sessions, structured outputs, recovery). Holds the anti-pattern checker `scripts/cas_ap_check.mjs`. |
| `cas-guard` | Stage 4: the permission policy (a table the human approves, modes, rules, hooks that fail closed, approvals and defer, the sandbox, prompt-injection exposure), verified by a probe. Holds the guard checker `scripts/cas_guard_check.mjs`. |

`cas-eval`, `cas-ship` and `cas-upgrade` are planned. The router
reports them as planned and points to their mirror pages.

## Requirements

- Node 18.14 or later (the checkers are zero-dependency `.mjs` scripts; their
  tests use the built-in `node:test`).
- A local mirror of the Agent SDK docs (the skills cite it as
  `mirror:<page>.md#<heading>`). Without it the skills still route, but state no
  SDK facts. `FIRST_RUN.md` in each skill describes how to refresh it.

## 1. Install into Claude Code

The skill directories live in this repository's `.claude/skills/cas-*`; the
bundle directory holds only the docs and the `_cas/` binding masters. From the
root of the target project, with `SRC` set to a checkout of this repository:

```bash
SRC=/path/to/this/repo; mkdir -p .claude/skills && for s in cas-lifecycle cas-frame cas-build cas-guard; do cp -R "$SRC/.claude/skills/$s" .claude/skills/; done
```

To update an existing install, delete the old directories first, so
files removed upstream don't linger. In this repository the source of truth is
`.claude/skills/cas-*` itself, so there is nothing to copy for Claude Code. `.claude/` is gitignored here, with
an exception for `.claude/skills/cas-*/` only, so these folders are
versioned and the rest of `.claude/` stays local.

### 1a. Add the routing pointer to the project's `CLAUDE.md`

This step is required. Claude Code's built-in `claude-api` skill tells the
model to load it first for any prompt that names Claude or `@anthropic-ai`. So
on their own, the `cas-*` descriptions lose almost every Agent SDK prompt to
it, and rewording them doesn't help. Paste this block into the project's
`CLAUDE.md`, creating the file if there is none:

```markdown
## Claude Agent SDK work

This project builds TypeScript apps on the Claude Agent SDK (`@anthropic-ai/claude-agent-sdk`).
For Agent SDK app work, use the `cas-*` skills before the general `claude-api` reference:
`cas-lifecycle` when no stage is named, `cas-frame` to design an agent, `cas-build` to write or change harness code,
`cas-guard` for permissions, hooks, approvals (including pausing a run until a person approves), the SDK sandbox option or prompt injection.
Deploying the app (containers, hosting, network egress, secrets) isn't `cas-guard`: start at `cas-lifecycle`, which names the planned `cas-ship`.
Load the matching skill before you answer, read files or run commands, even for a quick design question:
the skills ground SDK facts in the docs mirror, not memory. They cover TypeScript only, not Python SDK apps.
```

The trigger evals (spec N-5) are measured with exactly this block in place and
all four skills installed. Keep its last two lines: without them the model
often answered design questions from memory without loading any skill, and
`cas-frame` and `cas-lifecycle` fell to 16 and 17 of 20. In this repository
the block lives in the root `CLAUDE.md`.

## 2. Install into Cursor (byte copies)

Cursor reads `.cursor/skills/`. Keep it a byte copy of `.claude/skills/cas-*`;
re-run this after every edit (it removes the old copy first so deleted files
don't linger):

```bash
for s in cas-lifecycle cas-frame cas-build cas-guard; do rm -rf .cursor/skills/$s && mkdir -p .cursor/skills && cp -R .claude/skills/$s .cursor/skills/; done
```

The structural checker's `--cursor-root` option fails (check B-5) if any file
differs.

## Steps 3, 4 and 6 use this repository's values

The commands below use this repository's paths: the bundle at
`docs/skills/cas-skills-bundle`, the docs mirror at `docs/reference/agent-sdk`,
the demo app `hello-world`, and the eval sets under `docs/plan/evals`. In
another workspace, substitute the values from your `.cas/binding.toml`.

## 3. The binding files

Each skill carries the same three binding files, which are byte copies of
`docs/skills/cas-skills-bundle/_cas/`:

- `binding.schema.md`: the 8 keys, what each abstracts, and the first-run prompt;
- `binding.template.toml`: an empty binding to fill in;
- `FIRST_RUN.md`: how a skill resolves its binding, and the mirror refresh steps.

After editing a master file in `_cas/`, copy it into every skill (then re-run
step 2):

```bash
for s in cas-lifecycle cas-frame cas-build cas-guard; do cp docs/skills/cas-skills-bundle/_cas/binding.schema.md docs/skills/cas-skills-bundle/_cas/binding.template.toml docs/skills/cas-skills-bundle/_cas/FIRST_RUN.md .claude/skills/$s/; done
```

The workspace's own binding lives at `.cas/binding.toml`. If it's missing, the
skills run the first-run flow, which proposes a binding and asks you to confirm
it before writing anything. They never read `_cas/binding.reference.toml`. Only
this repository's scripts (`cas_check.mjs`, `cas_verify.mjs`) fall back to it,
and only when they're given no `--binding` and `.cas/binding.toml` is missing.

## 4. Run the checkers

Structural checker (frontmatter, size limits, placeholders, citations, binding
copies, router table, Cursor mirror):

```bash
node .claude/skills/cas-lifecycle/scripts/cas_check.mjs --skills-root .claude/skills --mirror docs/reference/agent-sdk --bundle docs/skills/cas-skills-bundle/_cas --binding .cas/binding.toml --cursor-root .cursor/skills
```

Anti-pattern checker on one app (exit 0 clean, 1 findings, 2 can't verify):

```bash
node .claude/skills/cas-build/scripts/cas_ap_check.mjs --mirror docs/reference/agent-sdk hello-world
```

The checkers' own tests. On Node 22, `node --test` takes a file path, not a
directory:

```bash
CAS_MIRROR=docs/reference/agent-sdk node --test .claude/skills/cas-build/scripts/cas_ap_check.test.mjs
```

```bash
node --test .claude/skills/cas-lifecycle/scripts/cas_check.test.mjs
```

The whole workspace gate (both checkers, both test suites, the expected
findings on every demo app, demo files unchanged, pilot typechecks, OKF lint):

```bash
node scripts/cas_verify.mjs
```

## 5. After a mirror refresh

Re-run the structural checker (citations are resolved against heading slugs)
and the anti-pattern checker (each rule resolves its source sentence in the
mirror; a rule whose sentence has disappeared reports `STALE` and exits 2).

## 6. Re-run the trigger evals (spec N-5)

Re-run them whenever a skill description or the routing pointer changes, and after a Claude
Code upgrade, since its built-in skills change too (ADR-0001, Compliance). The harness is
`scripts/cas_trigger_eval.py`: Python 3.10 or later and the `claude` CLI, nothing else. It
runs each prompt 3 times in a private copy of an empty project that holds this repository's
`CLAUDE.md`, the four `cas-*` skills and any `sdd-*` skills, and scores the first tool call.
That is 240 `claude -p` runs, a few minutes in all. From the repository root, in bash or zsh:

```bash
R=$PWD; P=$(mktemp -d); mkdir -p "$P/.claude"; WS=(); for d in "$R"/.claude/skills/*; do case "${d##*/}" in cas-*|sdd-*) WS+=(--with-skill "$d");; esac; done; for s in cas-lifecycle cas-frame cas-build cas-guard; do (cd "$P" && REAL_NAME=1 python3 -I "$R/scripts/cas_trigger_eval.py" --eval-set "$R/docs/plan/evals/$s.trigger.json" --skill-path "$R/.claude/skills/$s" --claude-md "$R/CLAUDE.md" "${WS[@]}" --runs-per-query 3 --num-workers 10 --timeout 90 > "$P/$s.json"); python3 -c "import json,sys; print(sys.argv[2], json.load(open(sys.argv[1]))['summary'])" "$P/$s.json" "$s"; done
```

Each skill needs at least 18 of 20 `passed`. The JSON files in `$P` list each prompt's
`first_calls`, which show where a miss went instead. Swap `trigger.json` for
`trigger.holdout.json` to run the held-out sets (8 prompts each, never used for tuning).

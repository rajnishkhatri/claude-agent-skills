#!/usr/bin/env python3
# cas_trigger_eval.py: the trigger-eval harness for the cas-* skills (spec N-5, SA-4, SA-5).
#
# Derived from scripts/run_eval.py (and parse_skill_md from scripts/utils.py) in Anthropic's
# skill-creator skill, licensed under the Apache License, Version 2.0; the license text is in
# cas_trigger_eval.LICENSE.txt beside this file. Changes from the original are listed below.
# Needs only Python 3.10+ and the `claude` CLI on PATH; it does not import skill-creator.
#
# Run it from an EMPTY scratch project (a directory holding only an empty .claude/), so this
# repository's own skills and CLAUDE.md don't leak in. The N-5 measurement (SA-4) installs the
# routing pointer as CLAUDE.md and the whole family, plus the sdd-* process skills, in every run:
#
#   REAL_NAME=1 python3 <repo>/scripts/cas_trigger_eval.py \
#     --eval-set <repo>/docs/plan/evals/cas-build.trigger.json --skill-path <repo>/.claude/skills/cas-build \
#     --claude-md <repo>/CLAUDE.md --with-skill <repo>/.claude/skills/cas-lifecycle ... \
#     --runs-per-query 3 --num-workers 10 --timeout 90
#
# Change 1: Claude Code 2.1.185 lists .claude/commands/*.md as slash commands but not in the
#           model's skill list, so upstream's command-file mechanism can never trigger. This
#           version installs the description as a real skill (.claude/skills/<name>/SKILL.md).
# Change 2: each run gets a private copy of the scratch project, so parallel workers can't see
#           each other's skill copies. REAL_NAME=1 keeps the skill's real name instead of a
#           random suffix.
# Change 3: --with-skill DIR (repeatable) copies real skill directories into each run's
#           project, so a skill is measured with the whole family installed (use REAL_NAME=1;
#           the tested skill's own directory is skipped). --claude-md FILE installs FILE as the
#           run's CLAUDE.md. Each result records every run's first tool call (first_calls).
# Change 4: parse_skill_md is inlined, so the script is self-contained.
# Change 5 (Phase F, T-53): the first call must load exactly this skill (Skill's `skill`
#           field, or a Read under skills/<name>/), judged once its input has streamed;
#           a name inside `args` no longer counts. A run that fails is an error, never a
#           non-trigger, and a query whose runs all fail can't pass. Temp dirs are always
#           removed, and output still buffered when `claude` exits is parsed.
# Detection semantics are upstream's: a run counts as triggered only if the FIRST tool call
# is Skill/Read naming this skill.
"""Run trigger evaluation for a skill description.

Tests whether a skill's description causes Claude to trigger (read the skill)
for a set of queries. Outputs results as JSON.
"""

import argparse
import json
import os
import select
import subprocess
import sys
import time
import uuid
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path


def parse_skill_md(skill_path: Path) -> tuple[str, str, str]:
    """Parse a SKILL.md file, returning (name, description, full_content).

    Inlined from skill-creator's scripts/utils.py (Apache-2.0), unchanged in behavior.
    """
    content = (skill_path / "SKILL.md").read_text()
    lines = content.split("\n")
    if lines[0].strip() != "---":
        raise ValueError("SKILL.md missing frontmatter (no opening ---)")
    end_idx = None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        raise ValueError("SKILL.md missing frontmatter (no closing ---)")
    name = ""
    description = ""
    frontmatter_lines = lines[1:end_idx]
    i = 0
    while i < len(frontmatter_lines):
        line = frontmatter_lines[i]
        if line.startswith("name:"):
            name = line[len("name:"):].strip().strip('"').strip("'")
        elif line.startswith("description:"):
            value = line[len("description:"):].strip()
            if value in (">", "|", ">-", "|-"):
                continuation_lines: list[str] = []
                i += 1
                while i < len(frontmatter_lines) and (frontmatter_lines[i].startswith("  ") or frontmatter_lines[i].startswith("\t")):
                    continuation_lines.append(frontmatter_lines[i].strip())
                    i += 1
                description = " ".join(continuation_lines)
                continue
            description = value.strip('"').strip("'")
        i += 1
    return name, description, content


def find_project_root() -> Path:
    """Find the project root by walking up from cwd looking for .claude/.

    Mimics how Claude Code discovers its project root, so the command file
    we create ends up where claude -p will look for it.
    """
    current = Path.cwd()
    for parent in [current, *current.parents]:
        if (parent / ".claude").is_dir():
            return parent
    return current


def _names_skill(tool_name: str, tool_input, clean_name: str) -> bool:
    """True only if this tool call loads exactly the named skill."""
    if not isinstance(tool_input, dict):
        return False
    if tool_name == "Skill":
        return tool_input.get("skill") == clean_name
    if tool_name == "Read":
        parts = Path(str(tool_input.get("file_path", ""))).parts
        return any(parts[i] == "skills" and parts[i + 1] == clean_name for i in range(len(parts) - 1))
    return False


def _describe(tool_name: str, tool_input) -> str:
    if isinstance(tool_input, dict) and tool_name == "Skill":
        return f"Skill:{tool_input.get('skill', '?')}"
    if isinstance(tool_input, dict) and tool_name == "Read":
        return f"Read:{tool_input.get('file_path', '?')}"
    return tool_name


def run_single_query(
    query: str,
    skill_name: str,
    skill_description: str,
    timeout: int,
    project_root: str,
    model: str | None = None,
    with_skills: tuple[str, ...] = (),
    claude_md: str | None = None,
) -> tuple[bool | None, str]:
    """Run a single query; return (triggered, the first tool call seen).

    triggered is None when the run itself failed (setup error, crash), so a harness
    failure is never scored as "did not trigger". Only the FIRST tool call counts
    (upstream's rule). It is judged once its input has fully streamed, and the skill
    must match exactly: the name appearing in another call's args doesn't count.
    The skill is installed as a real skill in a private copy of the project.
    """
    import shutil, tempfile
    unique_id = uuid.uuid4().hex[:8]
    clean_name = skill_name if os.environ.get("REAL_NAME") else f"{skill_name}-skill-{unique_id}"
    run_root = Path(tempfile.mkdtemp(prefix="trig-", dir=os.environ.get("TRIGGER_TMP", None)))
    process = None
    try:
        shutil.copytree(Path(project_root) / ".claude", run_root / ".claude")
        if claude_md:
            shutil.copy(claude_md, run_root / "CLAUDE.md")
        elif (Path(project_root) / "CLAUDE.md").exists():
            shutil.copy(Path(project_root) / "CLAUDE.md", run_root / "CLAUDE.md")
        skills_root = run_root / ".claude" / "skills"
        for extra in with_skills:
            name = Path(extra).name
            if name == skill_name:
                continue
            dest = skills_root / name
            if dest.exists():
                shutil.rmtree(dest)  # --with-skill overrides the base project's copy
            shutil.copytree(extra, dest)
        skill_dir = skills_root / clean_name
        skill_dir.mkdir(parents=True, exist_ok=True)
        indented_desc = "\n  ".join(skill_description.split("\n"))
        (skill_dir / "SKILL.md").write_text(
            f"---\nname: {clean_name}\ndescription: |\n  {indented_desc}\n---\n\n"
            f"# {skill_name}\n\nThis skill handles: {skill_description}\n"
        )

        cmd = ["claude", "-p", query, "--output-format", "stream-json", "--verbose",
               "--include-partial-messages"]
        if model:
            cmd.extend(["--model", model])
        # Remove CLAUDECODE so `claude -p` can run nested inside a Claude Code session.
        env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                   cwd=str(run_root), env=env)

        start_time = time.time()
        buffer = ""
        pending_tool = None  # the first tool_use block's name, once it starts
        partial = ""         # that block's streamed input JSON
        exited = False
        while True:
            if not exited and time.time() - start_time >= timeout:
                return False, "(timeout" + (f" during {pending_tool}" if pending_tool else "") + ")"
            if process.poll() is not None:
                rest = process.stdout.read()
                if rest:
                    buffer += rest.decode("utf-8", errors="replace")
                buffer += "\n"  # parse a last line that has no newline
                exited = True
            else:
                ready, _, _ = select.select([process.stdout], [], [], 1.0)
                if ready:
                    chunk = os.read(process.stdout.fileno(), 8192)
                    if chunk:
                        buffer += chunk.decode("utf-8", errors="replace")
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                line = line.strip()
                if not line:
                    continue
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue
                etype = event.get("type")
                if etype == "stream_event":
                    se = event.get("event", {})
                    st = se.get("type", "")
                    if st == "content_block_start" and pending_tool is None:
                        cb = se.get("content_block", {})
                        if cb.get("type") == "tool_use":
                            pending_tool = cb.get("name", "")
                            if pending_tool not in ("Skill", "Read"):
                                return False, pending_tool
                    elif st == "content_block_delta" and pending_tool:
                        delta = se.get("delta", {})
                        if delta.get("type") == "input_json_delta":
                            partial += delta.get("partial_json", "")
                    elif st == "content_block_stop" and pending_tool:
                        try:
                            tool_input = json.loads(partial) if partial else {}
                        except json.JSONDecodeError:
                            tool_input = {}
                        return _names_skill(pending_tool, tool_input, clean_name), _describe(pending_tool, tool_input)
                elif etype == "assistant":
                    # Fallback when partial messages aren't streamed: the full message.
                    for item in event.get("message", {}).get("content", []):
                        if item.get("type") == "tool_use":
                            name, tool_input = item.get("name", ""), item.get("input", {})
                            return _names_skill(name, tool_input, clean_name), _describe(name, tool_input)
                elif etype == "result":
                    return False, "(no tool call)"
            if exited:
                return False, "(exited, no tool call)"
    except Exception as e:  # setup or process failure: an error, not a non-trigger
        return None, f"(error: {type(e).__name__}: {e})"
    finally:
        if process is not None and process.poll() is None:
            process.kill()
            process.wait()
        shutil.rmtree(run_root, ignore_errors=True)


def run_eval(
    eval_set: list[dict],
    skill_name: str,
    description: str,
    num_workers: int,
    timeout: int,
    project_root: Path,
    runs_per_query: int = 1,
    trigger_threshold: float = 0.5,
    model: str | None = None,
    with_skills: tuple[str, ...] = (),
    claude_md: str | None = None,
) -> dict:
    """Run the full eval set and return results."""
    results = []

    with ProcessPoolExecutor(max_workers=num_workers) as executor:
        future_to_info = {}
        for item in eval_set:
            for run_idx in range(runs_per_query):
                future = executor.submit(
                    run_single_query,
                    item["query"],
                    skill_name,
                    description,
                    timeout,
                    str(project_root),
                    model,
                    with_skills,
                    claude_md,
                )
                future_to_info[future] = (item, run_idx)

        query_triggers: dict[str, list[bool]] = {}
        query_firsts: dict[str, list[str]] = {}
        query_items: dict[str, dict] = {}
        for future in as_completed(future_to_info):
            item, _ = future_to_info[future]
            query = item["query"]
            query_items[query] = item
            if query not in query_triggers:
                query_triggers[query] = []
                query_firsts[query] = []
            try:
                hit, first = future.result()
            except Exception as e:
                hit, first = None, f"(error: {e})"
            if hit is None:
                print(f"Warning: run failed: {first}", file=sys.stderr)
            query_triggers[query].append(hit)
            query_firsts[query].append(first)

    for query, all_runs in query_triggers.items():
        item = query_items[query]
        triggers = [t for t in all_runs if t is not None]
        errors = len(all_runs) - len(triggers)
        should_trigger = item["should_trigger"]
        if not triggers:
            trigger_rate, did_pass = None, False  # every run failed: never a pass
        else:
            trigger_rate = sum(triggers) / len(triggers)
            if should_trigger:
                did_pass = trigger_rate >= trigger_threshold
            else:
                did_pass = trigger_rate < trigger_threshold
        results.append({
            "query": query,
            "should_trigger": should_trigger,
            "trigger_rate": trigger_rate,
            "triggers": sum(triggers),
            "runs": len(triggers),
            "errors": errors,
            "pass": did_pass,
            "first_calls": query_firsts[query],
        })

    passed = sum(1 for r in results if r["pass"])
    total = len(results)

    return {
        "skill_name": skill_name,
        "description": description,
        "setup": {
            "with_skills": [Path(x).name for x in with_skills],
            "claude_md": Path(claude_md).name if claude_md else (Path(project_root) / "CLAUDE.md").exists(),
            "runs_per_query": runs_per_query,
        },
        "results": results,
        "summary": {
            "total": total,
            "passed": passed,
            "failed": total - passed,
            "errored_runs": sum(r["errors"] for r in results),
        },
    }


def main():
    parser = argparse.ArgumentParser(description="Run trigger evaluation for a skill description")
    parser.add_argument("--eval-set", required=True, help="Path to eval set JSON file")
    parser.add_argument("--skill-path", required=True, help="Path to skill directory")
    parser.add_argument("--description", default=None, help="Override description to test")
    parser.add_argument("--num-workers", type=int, default=10, help="Number of parallel workers")
    parser.add_argument("--timeout", type=int, default=30, help="Timeout per query in seconds")
    parser.add_argument("--runs-per-query", type=int, default=3, help="Number of runs per query")
    parser.add_argument("--trigger-threshold", type=float, default=0.5, help="Trigger rate threshold")
    parser.add_argument("--model", default=None, help="Model to use for claude -p (default: user's configured model)")
    parser.add_argument("--with-skill", action="append", default=[],
                        help="Real skill directory to install alongside (repeatable)")
    parser.add_argument("--claude-md", default=None,
                        help="File to install as each run's CLAUDE.md (default: the project's own, if any)")
    parser.add_argument("--verbose", action="store_true", help="Print progress to stderr")
    args = parser.parse_args()

    eval_set = json.loads(Path(args.eval_set).read_text())
    skill_path = Path(args.skill_path)

    if not (skill_path / "SKILL.md").exists():
        print(f"Error: No SKILL.md found at {skill_path}", file=sys.stderr)
        sys.exit(1)

    name, original_description, content = parse_skill_md(skill_path)
    description = args.description or original_description
    project_root = find_project_root()
    if not (project_root / ".claude").is_dir():
        print(f"Error: no .claude/ directory in {project_root} or above; run from a scratch "
              "project that has one (see the header)", file=sys.stderr)
        sys.exit(2)

    if args.verbose:
        print(f"Evaluating: {description}", file=sys.stderr)

    output = run_eval(
        eval_set=eval_set,
        skill_name=name,
        description=description,
        num_workers=args.num_workers,
        timeout=args.timeout,
        project_root=project_root,
        runs_per_query=args.runs_per_query,
        trigger_threshold=args.trigger_threshold,
        model=args.model,
        with_skills=tuple(args.with_skill),
        claude_md=args.claude_md,
    )

    if args.verbose:
        summary = output["summary"]
        print(f"Results: {summary['passed']}/{summary['total']} passed", file=sys.stderr)
        for r in output["results"]:
            status = "PASS" if r["pass"] else "FAIL"
            rate_str = f"{r['triggers']}/{r['runs']}"
            print(f"  [{status}] rate={rate_str} expected={r['should_trigger']}: {r['query'][:70]}", file=sys.stderr)

    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()

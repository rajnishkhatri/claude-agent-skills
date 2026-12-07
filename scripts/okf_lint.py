#!/usr/bin/env python3
"""Repo-root OKF lint shim — agent-neutral.

Resolves the bundled engine from whichever skills tree is present:
  1. .claude/skills/okf-curator/  (Claude Code)
  2. .cursor/skills/okf-curator/  (Cursor)

So `.okf/binding.toml` can set a single ``lint_gate`` that works for both.
"""
from __future__ import annotations

import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = (
    ROOT / ".claude" / "skills" / "okf-curator" / "scripts" / "okf_lint.py",
    ROOT / ".cursor" / "skills" / "okf-curator" / "scripts" / "okf_lint.py",
)


def main() -> None:
    for engine in CANDIDATES:
        if engine.is_file():
            sys.argv[0] = str(engine)
            runpy.run_path(str(engine), run_name="__main__")
            return
    paths = "\n  ".join(str(p) for p in CANDIDATES)
    print(
        "okf_lint: bundled engine not found. Install okf-curator under "
        ".claude/skills/ (Claude Code) and/or .cursor/skills/ (Cursor).\n"
        f"Looked for:\n  {paths}",
        file=sys.stderr,
    )
    raise SystemExit(2)


if __name__ == "__main__":
    main()

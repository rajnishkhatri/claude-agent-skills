# Claude Agent SDK docs: upstream mirror (TypeScript)

These are the official Claude Agent SDK documentation pages, downloaded
unchanged except for an added frontmatter block. The rest of this repo uses
them as reference.

- **Source index:** <https://code.claude.com/docs/llms.txt>, section "Agent SDK"
- **Retrieved:** 2026-12-06 (each page's `source` and `retrieved` frontmatter
  fields record where and when it came from)
- **Scope:** TypeScript. The Python reference (`python.md`) was left out on
  purpose. Pages that show code in both languages are kept whole.
- **Edits:** a frontmatter block (`type`, `title`, `description`, `tags`,
  `source`, `retrieved`) was added to the top of each page. Below that block,
  each body matches the upstream file byte for byte. Do not edit the bodies.
  To change a page, download it again.

This folder does not replace the repo-root [`agent-sdk/`](../../../agent-sdk/index.md)
bundle. That bundle holds plain-English *paraphrases* written for this
workspace. This folder holds the *verbatim* upstream text. When the two
disagree, trust this mirror and check the date in `retrieved`.

## Upstream sections

The upstream docs group the pages under these headings. They match the stages
of building an agent.

| Upstream section | Pages |
|---|---|
| Getting started | [overview](overview.md) · [quickstart](quickstart.md) · [migration-guide](migration-guide.md) · [troubleshooting](troubleshooting.md) |
| Build agents | [configuration](configuration.md) · [examples](examples.md) |
| Core concepts | [agent-loop](agent-loop.md) · [claude-code-features](claude-code-features.md) · [sessions](sessions.md) · [session-storage](session-storage.md) |
| Input and output | [streaming-vs-single-mode](streaming-vs-single-mode.md) · [user-input](user-input.md) · [streaming-output](streaming-output.md) · [structured-outputs](structured-outputs.md) |
| Extend with tools | [custom-tools](custom-tools.md) · [mcp](mcp.md) · [tool-search](tool-search.md) · [subagents](subagents.md) |
| Customize behavior | [modifying-system-prompts](modifying-system-prompts.md) · [skills](skills.md) · [plugins](plugins.md) |
| Control and observability | [permissions](permissions.md) · [hooks](hooks.md) · [file-checkpointing](file-checkpointing.md) · [cost-tracking](cost-tracking.md) · [observability](observability.md) · [todo-tracking](todo-tracking.md) |
| Deployment | [hosting](hosting.md) · [secure-deployment](secure-deployment.md) |
| SDK references | [typescript](typescript.md) · [typescript-v2-preview](typescript-v2-preview.md) (the V2 API was removed in 0.3.142) |

## Refresh procedure

1. Download each `source` URL into a new, empty scratch directory. Never
   download straight into this folder.
2. Diff the new bodies against the current ones, ignoring frontmatter, to see
   what changed upstream.
3. Copy the new files over the old ones. Then run
   `python .claude/skills/okf-curator/scripts/add_frontmatter.py docs/reference/agent-sdk --type reference --tag "agent-sdk, upstream-mirror, typescript" --no-recurse`
   and add back the `source` and `retrieved` fields.
4. Rebuild the catalog with
   `python .claude/skills/okf-curator/scripts/make_bundle.py docs/reference/agent-sdk --title "Agent SDK upstream docs (TypeScript)" --note "Refreshed from upstream."`
   This also starts `log.md` over with a single entry, so copy the earlier log
   lines back in under it. The script's docstring mentions an `--append-log`
   flag, but the script doesn't implement one.
5. Run the gate: `python scripts/okf_lint.py`. It should exit 0.

# eval/traces — one folder per run

`trace_source` glob: `eval/traces/run-*`

These first three folders are **seeds** for `.eval` FIRST_RUN (so
`pin.*_at`, `trace.query_at` and `finished_when` can be proposed). They are
not live agent captures. Replace or grow with archived disposable behavior
workspaces from [cas-skills-phase1.scenarios.md](../../docs/plan/cas-skills-phase1.scenarios.md).

| Folder | Scenario | Skill | finished_when |
|---|---|---|---|
| `run-20261207-s01-cas-build` | s01 | cas-build | `finished.json` |
| `run-20261207-s06-cas-lifecycle` | s06 | cas-lifecycle | `finished.json` |
| `run-20261207-s09-cas-frame` | s09 | cas-frame | `finished.json` |

Proposed field map (confirm in FIRST_RUN):

- `pin.agent_at` = `run-meta.json:provenance.agent`
- `pin.model_at` = `run-meta.json:provenance.model`
- `pin.commit_at` = `run-meta.json:provenance.commit`
- `pin.dirty_at` = `run-meta.json:provenance.dirty`
- `trace.query_at` = `run-meta.json:query`
- `trace.finished_when` = `finished.json`
- `trace.tags_at` = `run-meta.json:scenario_id`, `run-meta.json:skill`, `run-meta.json:host_outcome`

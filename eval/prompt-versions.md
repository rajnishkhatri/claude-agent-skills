---
type: reference
version_list_schema: 1
title: 'Prompt versions'
description: 'The labeled version ids of the agent under test: each id, its commits, what changed, and who confirmed it.'
tags: [llm-eval, versions]
---

# Prompt versions

One entry per version id that a clean trace or a recount uses. The id is
computed by `eval_ledger.py version id`; a person gives each entry its label
and confirms it.

```toml
# [[version]] entries. Format: eval-lifecycle references/ledger.schema.md, section 9
```

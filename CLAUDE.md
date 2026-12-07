## Claude Agent SDK work

This project builds TypeScript apps on the Claude Agent SDK (`@anthropic-ai/claude-agent-sdk`).
For Agent SDK app work, use the `cas-*` skills before the general `claude-api` reference:
`cas-lifecycle` when no stage is named, `cas-frame` to design an agent, `cas-build` to write or change harness code,
`cas-guard` for permissions, hooks, approvals, sandboxing or prompt injection.
Load the matching skill before you answer, read files or run commands, even for a quick design question:
the skills ground SDK facts in the docs mirror, not memory. They cover TypeScript only, not Python SDK apps.

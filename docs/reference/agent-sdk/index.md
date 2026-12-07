# Agent SDK upstream docs (TypeScript) — bundle index

OKF bundle. Each entry is a typed Concept. See the convention in [CONVENTIONS_OKF.md](../../CONVENTIONS_OKF.md).

- [How the agent loop works](agent-loop.md) — The Agent SDK lets you embed Claude Code's autonomous agent loop in your own applications.
- [Use Claude Code features in the SDK](claude-code-features.md) — The Agent SDK is built on the same foundation as Claude Code, which means your SDK agents have access to the same filesystem-based features: project instructions (CLAUDE.md and
- [Configure your agent](configuration.md) — An Agent SDK session reads configuration from settings files, environment variables, and the options object you pass when you start it.
- [Track cost and usage](cost-tracking.md) — The Claude Agent SDK provides detailed token usage information for each interaction with Claude.
- [Give Claude custom tools](custom-tools.md) — Custom tools extend the Agent SDK by letting you define your own functions that Claude can call during a conversation.
- [Examples](examples.md) — This page routes you to complete, runnable Agent SDK projects and guided Claude Cookbook recipes.
- [Rewind file changes with checkpointing](file-checkpointing.md) — File checkpointing tracks file modifications made through the Write, Edit, and NotebookEdit tools during an agent session, allowing you to rewind files to any previous state.
- [Intercept and control agent behavior with hooks](hooks.md) — Hooks are callback functions that run your code in response to agent events, like a tool being called or execution stopping.
- [Hosting the Agent SDK](hosting.md) — The Agent SDK spawns and supervises a claude CLI subprocess that owns a shell, a working directory, and session files on disk.
- [Connect to external tools with MCP](mcp.md) — The Model Context Protocol (MCP) is an open standard for connecting AI agents to external tools and data sources.
- [Migrate to Claude Agent SDK](migration-guide.md) — The Claude Code SDK has been renamed to the Claude Agent SDK and its documentation has been reorganized.
- [Modifying system prompts](modifying-system-prompts.md) — System prompts define Claude's behavior, capabilities, and response style.
- [Observability with OpenTelemetry](observability.md) — When you run agents in production, you need visibility into what they did:
- [Agent SDK overview](overview.md) — An agent is an application that completes a task by planning its own steps and calling tools that read files, run commands, or edit code.
- [Configure permissions](permissions.md) — The Claude Agent SDK provides permission controls to manage how Claude uses tools.
- [Plugins in the SDK](plugins.md) — Plugins let you extend Claude Code with custom functionality that can be shared across projects.
- [Quickstart](quickstart.md) — Use the Agent SDK to build an AI agent that reads your code, finds bugs, and fixes them, all without manual intervention.
- [Securely deploying AI agents](secure-deployment.md) — Claude Code and the Agent SDK can execute code, access files, and interact with external services on your behalf.
- [Persist sessions to external storage](session-storage.md) — By default, the SDK writes session transcripts to JSONL files under ~/.claude/projects/ on the local filesystem.
- [Work with sessions](sessions.md) — A session is the conversation history the SDK accumulates while your agent works.
- [Extend agents with skills](skills.md) — Agent Skills extend Claude with specialized capabilities that Claude invokes when relevant.
- [Stream responses in real-time](streaming-output.md) — By default, the Agent SDK yields a complete AssistantMessage for each non-empty content block, such as a text block or a tool call, after Claude finishes generating that block.
- [Send messages to a running agent](streaming-vs-single-mode.md) — Streaming input keeps an Agent SDK session open so your application can send it more than one message while it runs.
- [Get structured output from agents](structured-outputs.md) — Structured outputs let you define the exact shape of data you want back from an agent.
- [Subagents in the SDK](subagents.md) — Subagents are separate agent instances that your main agent can spawn to handle focused subtasks.
- [Track todos](todo-tracking.md) — Claude Code provides the task-tracking tools by default only on the models listed under Model availability.
- [Scale to many tools with tool search](tool-search.md) — Tool search enables your agent to work with hundreds or thousands of tools by dynamically discovering and loading them on demand.
- [Troubleshoot the Agent SDK](troubleshooting.md) — This page covers Agent SDK errors in CLI startup, CLI process exit, large tool calls and results, streaming input, and structured outputs.
- [TypeScript SDK V2 session API (removed)](typescript-v2-preview.md) — V2 was an experimental session API that removed the need for async generators and yield coordination.
- [Agent SDK reference - TypeScript](typescript.md) — When you compile your application into a single-file executable with bun build --compile, the SDK cannot resolve the bundled CLI binary at runtime.
- [Handle approvals and user input](user-input.md) — While working on a task, Claude sometimes needs to check in with users.

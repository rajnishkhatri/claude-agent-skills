# Claude Agent SDK V2 Examples

Examples for the **V2 Session API** (`unstable_v2_*`).

> **Legacy API:** Agent SDK 0.3.142 removed the V2 Session API (`unstable_v2_createSession`, `unstable_v2_resumeSession`, `unstable_v2_prompt`). These examples need an SDK release earlier than 0.3.142. `package.json` pins `^0.1.59`, and 0.2.x was the last release line that included the API. For new code, use `query()` with an `AsyncIterable<SDKUserMessage>` for multi-turn, or `options.resume`. See the [V2 reference page](https://code.claude.com/docs/en/agent-sdk/typescript-v2-preview).

## V1 vs V2

| V1: `query()` | V2: Session API |
|---------------|-----------------|
| Async generator of all messages | Separate `send()` / `stream()` |
| Single prompt flow | Multi-turn conversations |
| `for await (msg of query({prompt}))` | `await session.send()` then `for await (msg of session.stream())` |

## Quick Start

```bash
npm install
npx tsx v2-examples.ts basic       # Basic session
npx tsx v2-examples.ts multi-turn  # Multi-turn conversation
npx tsx v2-examples.ts one-shot    # unstable_v2_prompt()
npx tsx v2-examples.ts resume      # Session persistence
```

## API

```typescript
// Create session (auto-closes with await using)
await using session = unstable_v2_createSession({ model: 'sonnet' });
await session.send('Hello!');
for await (const msg of session.stream()) { /* ... */ }

// Resume session
await using session = unstable_v2_resumeSession(sessionId, { model: 'sonnet' });

// One-shot (returns result directly)
const result = await unstable_v2_prompt('Question?', { model: 'sonnet' });
```

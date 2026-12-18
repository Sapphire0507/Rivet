# @ai-sdk/react · 4.0.208

React hooks for the AI SDK — optional frontend integration for streaming chat, tool calls, and structured outputs.

**Decision** — Use stable IDs for pending operations. Cancel cleanly and retry with the same intent. Offer an explicit control beside gestures.

**Entry points to inspect** — Inspect public entries with `npm view @ai-sdk/react@4.0.208 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @ai-sdk/react@4.0.208`. Check required build scripts separately. Peer constraints: `{"react": "^18 || ~19.0.1 || ~19.1.2 || ^19.2.1"}`. Runtime constraints: `{"node": ">=22"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native inputs and ordered lists. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares Apache-2.0. Package marker Apache-2.0. Repository marker Apache-2.0. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://ai-sdk.dev/docs) · [Distribution](https://registry.npmjs.org/@ai-sdk/react/-/react-4.0.208.tgz) · [Repository terms](https://raw.githubusercontent.com/vercel/ai/main/LICENSE)

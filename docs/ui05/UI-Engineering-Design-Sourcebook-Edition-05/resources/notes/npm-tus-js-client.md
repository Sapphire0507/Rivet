# tus-js-client · 4.3.1

A pure JavaScript client for the tus resumable upload protocol

**Decision** — Use stable IDs for pending operations. Cancel cleanly and retry with the same intent. Offer an explicit control beside gestures.

**Entry points to inspect** — Inspect public entries with `npm view tus-js-client@4.3.1 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact tus-js-client@4.3.1`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">=18"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native inputs and ordered lists. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/tus/tus-js-client) · [Distribution](https://registry.npmjs.org/tus-js-client/-/tus-js-client-4.3.1.tgz) · [Repository terms](https://raw.githubusercontent.com/tus/tus-js-client/main/LICENSE)

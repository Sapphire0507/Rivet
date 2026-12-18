# sanitize-html · 2.19.0

Clean up user-submitted HTML, preserving allowlisted elements and allowlisted attributes on a per-element basis

**Decision** — Keep secrets server-side. Treat cache identity and route scope explicitly. Test hydration, denied access and rollback before rollout.

**Entry points to inspect** — Inspect public entries with `npm view sanitize-html@2.19.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{"node": ">=22.12.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Platform APIs and existing project conventions. See the [local interaction specimen](../../patterns/navigation.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MIT. Package marker MIT. Repository marker unresolved. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/apostrophecms/apostrophe/tree/main/packages/sanitize-html#readme) · [Distribution](https://registry.npmjs.org/sanitize-html/-/sanitize-html-2.19.0.tgz) · Repository terms unresolved.

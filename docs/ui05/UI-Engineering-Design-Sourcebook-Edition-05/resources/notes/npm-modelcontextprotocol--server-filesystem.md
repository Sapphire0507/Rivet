# @modelcontextprotocol/server-filesystem · 2.4.3

MCP server for filesystem access

**Decision** — Limit credentials and folders. Inspect tool descriptions before connecting and treat retrieved text as untrusted data. Record actions and verify patches.

**Entry points to inspect** — Inspect public entries with `npm view @modelcontextprotocol/server-filesystem@2.4.3 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{"node": ">=24"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Read-only local search. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares SEE LICENSE IN LICENSE. Package marker MIT. Repository marker unresolved. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://modelcontextprotocol.io) · [Distribution](https://registry.npmjs.org/@modelcontextprotocol/server-filesystem/-/server-filesystem-2.4.3.tgz) · Repository terms unresolved.

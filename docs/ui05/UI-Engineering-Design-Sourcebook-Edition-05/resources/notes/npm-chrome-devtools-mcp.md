# chrome-devtools-mcp · 1.17.0

MCP server for Chrome DevTools

**Decision** — Limit credentials and folders. Inspect tool descriptions before connecting and treat retrieved text as untrusted data. Record actions and verify patches.

**Entry points to inspect** — Inspect public entries with `npm view chrome-devtools-mcp@1.17.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{"@toon-format/toon": "^4.1.0", "@blackwell-systems/gcf": "^2.2.2"}`. Runtime constraints: `{"node": "^20.19.0 || ^22.12.0 || >=23"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Read-only local search. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares BSD-3-Clause. Package marker BSD family. Repository marker unresolved. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/ChromeDevTools/chrome-devtools-mcp#readme) · [Distribution](https://registry.npmjs.org/chrome-devtools-mcp/-/chrome-devtools-mcp-1.17.0.tgz) · Repository terms unresolved.

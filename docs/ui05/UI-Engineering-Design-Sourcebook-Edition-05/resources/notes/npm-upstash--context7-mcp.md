# @upstash/context7-mcp · 4.9.14

MCP server for Context7

**Decision** — Limit credentials and folders. Inspect tool descriptions before connecting and treat retrieved text as untrusted data. Record actions and verify patches.

**Entry points to inspect** — Inspect public entries with `npm view @upstash/context7-mcp@4.9.14 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @upstash/context7-mcp@4.9.14`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">=20.18.1"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Read-only local search. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/upstash/context7#readme) · [Distribution](https://registry.npmjs.org/@upstash/context7-mcp/-/context7-mcp-4.9.14.tgz) · [Repository terms](https://raw.githubusercontent.com/upstash/context7/master/LICENSE)

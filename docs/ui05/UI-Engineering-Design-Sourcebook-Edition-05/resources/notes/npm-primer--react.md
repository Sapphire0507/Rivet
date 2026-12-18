# @primer/react · 38.50.0

An implementation of GitHub's Primer Design System using React

**Decision** — Map provider theme roles once near the shell. Import one component first and measure emitted CSS before extending the system.

**Entry points to inspect** — Inspect public entries with `npm view @primer/react@38.50.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{"react": "18.x || 19.x", "react-is": "18.x || 19.x", "react-dom": "18.x || 19.x", "@types/react": "18.x || 19.x", "@types/react-is": "18.x || 19.x", "@types/react-dom": "18.x || 19.x"}`. Runtime constraints: `{"npm": ">=7", "node": ">=12"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Semantic tokens plus native controls. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MIT. Package marker unresolved. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/primer/react#readme) · [Distribution](https://registry.npmjs.org/@primer/react/-/react-38.50.0.tgz) · [Repository terms](https://raw.githubusercontent.com/primer/react/main/LICENSE)

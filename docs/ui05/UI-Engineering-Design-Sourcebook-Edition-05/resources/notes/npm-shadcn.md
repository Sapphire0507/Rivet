# shadcn · 4.24.1

Add components to your apps.

**Decision** — Map provider theme roles once near the shell. Import one component first and measure emitted CSS before extending the system.

**Entry points to inspect** — Inspect public entries with `npm view shadcn@4.24.1 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact shadcn@4.24.1`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">=20.18.1"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Semantic tokens plus native controls. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://ui.shadcn.com) · [Distribution](https://registry.npmjs.org/shadcn/-/shadcn-4.24.1.tgz) · [Repository terms](https://raw.githubusercontent.com/shadcn-ui/ui/main/LICENSE.md)

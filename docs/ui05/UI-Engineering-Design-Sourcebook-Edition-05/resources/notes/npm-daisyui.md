# daisyui · 5.8.3

daisyUI 5 - The Tailwind CSS Component Library

**Decision** — Map provider theme roles once near the shell. Import one component first and measure emitted CSS before extending the system.

**Entry points to inspect** — Inspect public entries with `npm view daisyui@5.8.3 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact daisyui@5.8.3`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Semantic tokens plus native controls. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://daisyui.com) · [Distribution](https://registry.npmjs.org/daisyui/-/daisyui-5.8.3.tgz) · [Repository terms](https://raw.githubusercontent.com/saadeghi/daisyui/master/LICENSE)

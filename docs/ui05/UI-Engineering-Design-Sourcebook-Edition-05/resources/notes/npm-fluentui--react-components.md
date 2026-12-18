# @fluentui/react-components · 9.75.3

Suite package for converged React components

**Decision** — Map provider theme roles once near the shell. Import one component first and measure emitted CSS before extending the system.

**Entry points to inspect** — Inspect public entries with `npm view @fluentui/react-components@9.75.3 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @fluentui/react-components@9.75.3`. Check required build scripts separately. Peer constraints: `{"react": ">=16.14.0 <20.0.0", "@types/react": ">=16.14.0 <20.0.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Semantic tokens plus native controls. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/microsoft/fluentui#readme) · [Distribution](https://registry.npmjs.org/@fluentui/react-components/-/react-components-9.75.3.tgz) · [Repository terms](https://raw.githubusercontent.com/microsoft/fluentui/master/LICENSE)

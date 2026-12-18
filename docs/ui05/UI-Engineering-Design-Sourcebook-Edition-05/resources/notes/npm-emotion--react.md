# @emotion/react · 11.14.0

> Simple styling in React.

**Decision** — Compile one representative entry and inspect layer order and output size. Check narrow containers inside wide pages.

**Entry points to inspect** — Inspect public entries with `npm view @emotion/react@11.14.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @emotion/react@11.14.0`. Check required build scripts separately. Peer constraints: `{"react": ">=16.8.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native cascade layers and Grid. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/emotion-js/emotion/tree/main#readme) · [Distribution](https://registry.npmjs.org/@emotion/react/-/react-11.14.0.tgz) · [Repository terms](https://raw.githubusercontent.com/emotion-js/emotion/main/LICENSE)

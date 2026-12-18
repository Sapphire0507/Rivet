# stylelint · 18.2.0

A mighty CSS linter that helps you avoid errors and enforce conventions.

**Decision** — Compile one representative entry and inspect layer order and output size. Check narrow containers inside wide pages.

**Entry points to inspect** — Inspect public entries with `npm view stylelint@18.2.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact stylelint@18.2.0`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": "^22.22.2 || ^24.15.0 || >=26.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native cascade layers and Grid. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://stylelint.io) · [Distribution](https://registry.npmjs.org/stylelint/-/stylelint-18.2.0.tgz) · [Repository terms](https://raw.githubusercontent.com/stylelint/stylelint/main/LICENSE)

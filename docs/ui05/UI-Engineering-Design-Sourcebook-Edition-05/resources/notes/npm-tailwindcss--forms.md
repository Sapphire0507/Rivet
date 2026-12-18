# @tailwindcss/forms · 0.5.11

A plugin that provides a basic reset for form styles that makes form elements easy to override with utilities.

**Decision** — Compile one representative entry and inspect layer order and output size. Check narrow containers inside wide pages.

**Entry points to inspect** — Inspect public entries with `npm view @tailwindcss/forms@0.5.11 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @tailwindcss/forms@0.5.11`. Check required build scripts separately. Peer constraints: `{"tailwindcss": ">=3.0.0 || >= 3.0.0-alpha.1 || >= 4.0.0-alpha.20 || >= 4.0.0-beta.1"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native cascade layers and Grid. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/tailwindlabs/tailwindcss-forms#readme) · [Distribution](https://registry.npmjs.org/@tailwindcss/forms/-/forms-0.5.11.tgz) · [Repository terms](https://raw.githubusercontent.com/tailwindlabs/tailwindcss-forms/main/LICENSE)

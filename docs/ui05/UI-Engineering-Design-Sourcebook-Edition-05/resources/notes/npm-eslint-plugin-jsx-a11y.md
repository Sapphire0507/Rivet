# eslint-plugin-jsx-a11y · 6.10.2

Static AST checker for accessibility rules on JSX elements.

**Decision** — Check computed role, name and focus order in context. Compare automated output with a complete keyboard journey.

**Entry points to inspect** — Inspect public entries with `npm view eslint-plugin-jsx-a11y@6.10.2 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact eslint-plugin-jsx-a11y@6.10.2`. Check required build scripts separately. Peer constraints: `{"eslint": "^3 || ^4 || ^5 || ^6 || ^7 || ^8 || ^9"}`. Runtime constraints: `{"node": ">=4.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native controls and manual inspection. See the [local interaction specimen](../../patterns/dialog.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/jsx-eslint/eslint-plugin-jsx-a11y#readme) · [Distribution](https://registry.npmjs.org/eslint-plugin-jsx-a11y/-/eslint-plugin-jsx-a11y-6.10.2.tgz) · [Repository terms](https://raw.githubusercontent.com/jsx-eslint/eslint-plugin-jsx-a11y/main/LICENSE.md)

# eslint · 10.17.0

An AST-based pattern checker for JavaScript.

**Decision** — Run against a small fixture first. Compare source maps, computed output and generated files. Pin toolchain versions in CI.

**Entry points to inspect** — Inspect public entries with `npm view eslint@10.17.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact eslint@10.17.0`. Check required build scripts separately. Peer constraints: `{"jiti": "*"}`. Runtime constraints: `{"node": "^20.19.0 || ^22.13.0 || >=24"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Existing build pipeline. See the [local interaction specimen](../../patterns/texture.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://eslint.org) · [Distribution](https://registry.npmjs.org/eslint/-/eslint-10.17.0.tgz) · [Repository terms](https://raw.githubusercontent.com/eslint/eslint/main/LICENSE)

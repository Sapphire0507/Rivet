# opentype.js · 2.0.2

OpenType font parser

**Decision** — Measure fallback line wraps and load only the scripts and weights needed. Check shaping, combining marks and reserved font names.

**Entry points to inspect** — Inspect public entries with `npm view opentype.js@2.0.2 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact opentype.js@2.0.2`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — System stack. See the [local interaction specimen](../../patterns/hero.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/opentypejs/opentype.js#readme) · [Distribution](https://registry.npmjs.org/opentype.js/-/opentype.js-2.0.2.tgz) · [Repository terms](https://raw.githubusercontent.com/opentypejs/opentype.js/master/LICENSE)

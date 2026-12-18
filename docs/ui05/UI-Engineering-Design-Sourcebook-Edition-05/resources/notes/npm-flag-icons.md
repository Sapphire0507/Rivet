# flag-icons · 7.9.0

SVG country flags and CSS integration. Check local display rules and avoid using flags as languages.

**Decision** — Reserve the aspect ratio. Keep decorative SVG out of the name computation and inspect every icon or photograph for separate rights.

**Entry points to inspect** — Inspect public entries with `npm view flag-icons@7.9.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact flag-icons@7.9.0`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Original inline SVG. See the [local interaction specimen](../../patterns/gallery.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/lipis/flag-icons#readme) · [Distribution](https://registry.npmjs.org/flag-icons/-/flag-icons-7.9.0.tgz) · [Repository terms](https://raw.githubusercontent.com/lipis/flag-icons/main/LICENSE)

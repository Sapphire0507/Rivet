# @tailwindcss/typography · 0.5.20

A Tailwind CSS plugin for automatically styling plain HTML content with beautiful typographic defaults.

**Decision** — Compile one representative entry and inspect layer order and output size. Check narrow containers inside wide pages.

**Entry points to inspect** — Inspect public entries with `npm view @tailwindcss/typography@0.5.20 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @tailwindcss/typography@0.5.20`. Check required build scripts separately. Peer constraints: `{"tailwindcss": ">=3.0.0 || >=4.0.0 || insiders"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native cascade layers and Grid. See the [local interaction specimen](../../patterns/workspace.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/tailwindlabs/tailwindcss-typography#readme) · [Distribution](https://registry.npmjs.org/@tailwindcss/typography/-/typography-0.5.20.tgz) · [Repository terms](https://raw.githubusercontent.com/tailwindlabs/tailwindcss-typography/main/LICENSE)

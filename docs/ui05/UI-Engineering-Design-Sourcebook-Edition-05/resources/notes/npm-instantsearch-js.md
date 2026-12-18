# instantsearch.js · 5.0.0

InstantSearch.js is a JavaScript library for building performant and instant search experiences with Algolia.

**Decision** — Use stable IDs for pending operations. Cancel cleanly and retry with the same intent. Offer an explicit control beside gestures.

**Entry points to inspect** — Inspect public entries with `npm view instantsearch.js@5.0.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact instantsearch.js@5.0.0`. Check required build scripts separately. Peer constraints: `{"algoliasearch": ">= 4 < 6"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native inputs and ordered lists. See the [local interaction specimen](../../patterns/loading.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://www.algolia.com/doc/guides/building-search-ui/what-is-instantsearch/js/) · [Distribution](https://registry.npmjs.org/instantsearch.js/-/instantsearch.js-5.0.0.tgz) · [Repository terms](https://raw.githubusercontent.com/algolia/instantsearch/master/LICENSE)

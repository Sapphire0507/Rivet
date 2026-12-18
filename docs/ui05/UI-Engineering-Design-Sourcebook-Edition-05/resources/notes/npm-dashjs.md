# dashjs · 5.3.0

A reference client implementation for the playback of MPEG DASH via Javascript and compliant browsers.

**Decision** — Delay decoding until needed. Provide controls, transcripts and a non-autoplay fallback. Check codec, stream and asset rights separately.

**Entry points to inspect** — Inspect public entries with `npm view dashjs@5.3.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{"node": ">=20"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native video, audio or picture. See the [local interaction specimen](../../patterns/gallery.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares BSD-3-Clause. Package marker unresolved. Repository marker unresolved. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/Dash-Industry-Forum/dash.js#readme) · [Distribution](https://registry.npmjs.org/dashjs/-/dashjs-5.3.0.tgz) · Repository terms unresolved.

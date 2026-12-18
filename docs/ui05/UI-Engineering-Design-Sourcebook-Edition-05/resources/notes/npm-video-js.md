# video.js · 10.9.0

Points Video.js installs to @videojs/html and @videojs/react, and throws coded errors for Video.js 8 patterns

**Decision** — Delay decoding until needed. Provide controls, transcripts and a non-autoplay fallback. Check codec, stream and asset rights separately.

**Entry points to inspect** — Inspect public entries with `npm view video.js@10.9.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native video, audio or picture. See the [local interaction specimen](../../patterns/gallery.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares Apache-2.0. Package marker Apache-2.0. Repository marker unresolved. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://videojs.org) · [Distribution](https://registry.npmjs.org/video.js/-/video.js-10.9.0.tgz) · Repository terms unresolved.

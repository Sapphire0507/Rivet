# hls.js · 1.7.5

JavaScript HLS client using MediaSourceExtension

**Decision** — Delay decoding until needed. Provide controls, transcripts and a non-autoplay fallback. Check codec, stream and asset rights separately.

**Entry points to inspect** — Inspect public entries with `npm view hls.js@1.7.5 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native video, audio or picture. See the [local interaction specimen](../../patterns/gallery.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares Apache-2.0. Package marker Apache-2.0. Repository marker unresolved. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/video-dev/hls.js) · [Distribution](https://registry.npmjs.org/hls.js/-/hls.js-1.7.5.tgz) · Repository terms unresolved.

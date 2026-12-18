# photoswipe · 5.4.4

JavaScript gallery

**Decision** — Delay decoding until needed. Provide controls, transcripts and a non-autoplay fallback. Check codec, stream and asset rights separately.

**Entry points to inspect** — Inspect public entries with `npm view photoswipe@5.4.4 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact photoswipe@5.4.4`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">= 0.12.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native video, audio or picture. See the [local interaction specimen](../../patterns/gallery.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://photoswipe.com) · [Distribution](https://registry.npmjs.org/photoswipe/-/photoswipe-5.4.4.tgz) · [Repository terms](https://raw.githubusercontent.com/dimsemenov/Photoswipe/master/LICENSE)

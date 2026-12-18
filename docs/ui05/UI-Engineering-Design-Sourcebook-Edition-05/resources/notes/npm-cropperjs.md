# cropperjs · 2.3.1

JavaScript image cropper.

**Decision** — Delay decoding until needed. Provide controls, transcripts and a non-autoplay fallback. Check codec, stream and asset rights separately.

**Entry points to inspect** — Inspect public entries with `npm view cropperjs@2.3.1 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact cropperjs@2.3.1`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native video, audio or picture. See the [local interaction specimen](../../patterns/gallery.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/fengyuanchen/cropperjs/tree/main/packages/cropperjs/#readme) · [Distribution](https://registry.npmjs.org/cropperjs/-/cropperjs-2.3.1.tgz) · [Repository terms](https://raw.githubusercontent.com/fengyuanchen/cropperjs/main/LICENSE)

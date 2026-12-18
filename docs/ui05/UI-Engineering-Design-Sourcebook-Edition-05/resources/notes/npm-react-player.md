# react-player · 3.4.0

A React component for playing a variety of URLs, including file paths, Mux, YouTube, Vimeo, and Wistia

**Decision** — Delay decoding until needed. Provide controls, transcripts and a non-autoplay fallback. Check codec, stream and asset rights separately.

**Entry points to inspect** — Inspect public entries with `npm view react-player@3.4.0 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact react-player@3.4.0`. Check required build scripts separately. Peer constraints: `{"react": "^17.0.2 || ^18 || ^19", "react-dom": "^17.0.2 || ^18 || ^19", "@types/react": "^17.0.0 || ^18 || ^19"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native video, audio or picture. See the [local interaction specimen](../../patterns/gallery.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/cookpete/react-player) · [Distribution](https://registry.npmjs.org/react-player/-/react-player-3.4.0.tgz) · [Repository terms](https://raw.githubusercontent.com/cookpete/react-player/master/LICENSE.md)

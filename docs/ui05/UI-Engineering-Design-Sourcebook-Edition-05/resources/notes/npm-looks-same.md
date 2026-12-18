# looks-same · 10.0.1

Pure node.js library for comparing PNG-images, taking into account human color perception.

**Decision** — Scope assertions to a deterministic fixture. Fail on missing elements. Save trace and browser version on failure.

**Entry points to inspect** — Inspect public entries with `npm view looks-same@10.0.1 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact looks-same@10.0.1`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">= 18.0.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Browser inspector and a recorded checklist. See the [local interaction specimen](../../patterns/empty.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/gemini-testing/looks-same) · [Distribution](https://registry.npmjs.org/looks-same/-/looks-same-10.0.1.tgz) · [Repository terms](https://raw.githubusercontent.com/gemini-testing/looks-same/master/LICENSE)

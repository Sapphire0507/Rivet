# @headlessui/react · 2.2.10

A set of completely unstyled, fully accessible UI components for React, designed to integrate beautifully with Tailwind CSS.

**Decision** — Compose a trigger and content under one state owner. Check portal target, Escape, focus return and SSR IDs.

**Entry points to inspect** — Inspect public entries with `npm view @headlessui/react@2.2.10 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @headlessui/react@2.2.10`. Check required build scripts separately. Peer constraints: `{"react": "^18 || ^19 || ^19.0.0-rc", "react-dom": "^18 || ^19 || ^19.0.0-rc"}`. Runtime constraints: `{"node": ">=10"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native dialog or details. See the [local interaction specimen](../../patterns/dialog.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/tailwindlabs/headlessui#readme) · [Distribution](https://registry.npmjs.org/@headlessui/react/-/react-2.2.10.tgz) · [Repository terms](https://raw.githubusercontent.com/tailwindlabs/headlessui/main/LICENSE)

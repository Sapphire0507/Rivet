# @storybook/react · 11.0.7

Storybook React renderer

**Decision** — Scope assertions to a deterministic fixture. Fail on missing elements. Save trace and browser version on failure.

**Entry points to inspect** — Inspect public entries with `npm view @storybook/react@11.0.7 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{"react": "^18.0.0 || ^19.0.0", "react-dom": "^18.0.0 || ^19.0.0", "storybook": "^11.0.7", "typescript": "^5.9.0 || ^6.0.0 || ^7.0.0", "@types/react": "^18.0.0 || ^19.0.0", "react-docgen": "^8.0.2", "@types/react-dom": "^18.0.0 || ^19.0.0", "react-docgen-typescript": "^2.2.2"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Browser inspector and a recorded checklist. See the [local interaction specimen](../../patterns/empty.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MIT. Package marker unresolved. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/storybookjs/storybook/tree/next/code/renderers/react) · [Distribution](https://registry.npmjs.org/@storybook/react/-/react-11.0.7.tgz) · [Repository terms](https://raw.githubusercontent.com/storybookjs/storybook/next/LICENSE)

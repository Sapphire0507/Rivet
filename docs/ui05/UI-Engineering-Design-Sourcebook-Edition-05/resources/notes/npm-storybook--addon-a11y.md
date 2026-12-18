# @storybook/addon-a11y · 11.0.7

Storybook Addon A11y: Test UI component compliance with WCAG web accessibility standards

**Decision** — Scope assertions to a deterministic fixture. Fail on missing elements. Save trace and browser version on failure.

**Entry points to inspect** — Inspect public entries with `npm view @storybook/addon-a11y@11.0.7 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{"storybook": "^11.0.7"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Browser inspector and a recorded checklist. See the [local interaction specimen](../../patterns/empty.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MIT. Package marker unresolved. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/storybookjs/storybook/tree/next/code/addons/a11y) · [Distribution](https://registry.npmjs.org/@storybook/addon-a11y/-/addon-a11y-11.0.7.tgz) · [Repository terms](https://raw.githubusercontent.com/storybookjs/storybook/next/LICENSE)

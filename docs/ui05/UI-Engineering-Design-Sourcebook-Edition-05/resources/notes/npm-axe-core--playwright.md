# @axe-core/playwright · 4.14.1

Provides a method to inject and analyze web pages using axe

**Decision** — Check computed role, name and focus order in context. Compare automated output with a complete keyboard journey.

**Entry points to inspect** — AxeBuilder.analyze

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{"playwright-core": ">= 1.0.0"}`. Runtime constraints: `{"node": ">=22.12.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Native controls and manual inspection. See the [local interaction specimen](../../patterns/dialog.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares MPL-2.0. Package marker MPL family. Repository marker MPL family. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://github.com/dequelabs/axe-core-npm#readme) · [Distribution](https://registry.npmjs.org/@axe-core/playwright/-/playwright-4.14.1.tgz) · [Repository terms](https://raw.githubusercontent.com/dequelabs/axe-core-npm/develop/LICENSE)

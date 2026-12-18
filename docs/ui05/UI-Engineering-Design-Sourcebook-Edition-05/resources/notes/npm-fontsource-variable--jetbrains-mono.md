# @fontsource-variable/jetbrains-mono · 5.3.1

Self-host the JetBrains Mono font in a neatly bundled NPM package.

**Decision** — Measure fallback line wraps and load only the scripts and weights needed. Check shaping, combining marks and reserved font names.

**Entry points to inspect** — Inspect public entries with `npm view @fontsource-variable/jetbrains-mono@5.3.1 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — System stack. See the [local interaction specimen](../../patterns/hero.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares OFL-1.1. Package marker OFL family. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://fontsource.org/fonts/jetbrains-mono) · [Distribution](https://registry.npmjs.org/@fontsource-variable/jetbrains-mono/-/jetbrains-mono-5.3.1.tgz) · [Repository terms](https://raw.githubusercontent.com/fontsource/font-files/main/LICENSE)

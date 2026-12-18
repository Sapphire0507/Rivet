# typescript · 7.0.2

TypeScript is a language for application scale JavaScript development

**Decision** — Run against a small fixture first. Compare source maps, computed output and generated files. Pin toolchain versions in CI.

**Entry points to inspect** — tsc --noEmit and createProgram

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{"node": ">=16.20.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Existing build pipeline. See the [local interaction specimen](../../patterns/texture.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares Apache-2.0. Package marker unresolved. Repository marker unresolved. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://www.typescriptlang.org/) · [Distribution](https://registry.npmjs.org/typescript/-/typescript-7.0.2.tgz) · [Repository terms](https://raw.githubusercontent.com/microsoft/TypeScript/main/LICENSE.txt)

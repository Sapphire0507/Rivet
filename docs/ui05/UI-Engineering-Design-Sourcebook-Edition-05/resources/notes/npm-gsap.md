# gsap · 3.15.1

Timeline-based JavaScript animation for coordinated DOM, SVG and object changes. Check the custom license.

**Decision** — Attach the effect after layout. Cancel on disposal and preference change. Never hide initial content waiting for a timeline.

**Entry points to inspect** — gsap.context, timeline and revert

**Integration** — Hold installation until the exact license and compatibility are reviewed. Use the native alternative below. Peer constraints: `{}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — CSS transforms and Web Animations. See the [local interaction specimen](../../patterns/hero.html) for a related browser behavior. It does not import this package.

**Rights** — Reference only · manual review. Manifest declares Standard 'no charge' license: https://gsap.com/standard-license.. Package marker unresolved. Repository marker unresolved. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://gsap.com) · [Distribution](https://registry.npmjs.org/gsap/-/gsap-3.15.1.tgz) · Repository terms unresolved.

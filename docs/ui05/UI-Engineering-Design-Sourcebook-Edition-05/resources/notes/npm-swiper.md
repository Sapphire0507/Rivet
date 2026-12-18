# swiper · 14.5.0

Most modern mobile touch slider and framework with hardware accelerated transitions

**Decision** — Attach the effect after layout. Cancel on disposal and preference change. Never hide initial content waiting for a timeline.

**Entry points to inspect** — Swiper and SwiperSlide from swiper/react

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact swiper@14.5.0`. Check required build scripts separately. Peer constraints: `{}`. Runtime constraints: `{"node": ">= 4.7.0"}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — CSS transforms and Web Animations. See the [local interaction specimen](../../patterns/hero.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://swiperjs.com) · [Distribution](https://registry.npmjs.org/swiper/-/swiper-14.5.0.tgz) · [Repository terms](https://raw.githubusercontent.com/nolimits4web/Swiper/master/LICENSE)

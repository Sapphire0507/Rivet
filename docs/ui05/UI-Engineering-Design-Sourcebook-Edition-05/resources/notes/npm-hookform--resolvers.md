# @hookform/resolvers · 7.0.22

React Hook Form validation resolvers: Yup, Joi, Superstruct, Zod, Vest, Class Validator, io-ts, Nope, computed-types, TypeBox, arktype, Typanion, Effect-TS and VineJS

**Decision** — Parse at the boundary, map server errors by field ID and preserve invalid drafts. Exercise locales and DST for dates.

**Entry points to inspect** — Inspect public entries with `npm view @hookform/resolvers@7.0.22 exports main module bin --json` before choosing a subpath. No symbol-level verification.

**Integration** — After project review in a disposable npm app, use `npm install --ignore-scripts --save-exact @hookform/resolvers@7.0.22`. Check required build scripts separately. Peer constraints: `{"ajv": "^8.12.0", "joi": "^17.0.0 || ^18.0.0", "yup": "^1.0.0", "zod": "^3.25.0 || ^4.0.0", "vest": ">=6.0.0", "fp-ts": "^2.7.0", "io-ts": "^2.0.0", "effect": "^4.0.0", "arktype": "^2.0.0 || ^3.0.0", "typebox": "^1.0.0", "valibot": ">=0.31.0 || ^1.0.0-beta.4 || ^1.0.0-rc", "typanion": "^3.3.2", "ajv-errors": "^3.0.0", "ajv-formats": "^2.1.1 || ^3.0.0", "superstruct": ">=0.12.0", "@vinejs/vine": "^2.0.0 || ^3.0.0 || ^4.0.0", "ata-validator": "^1.23.0", "computed-types": "^1.0.0", "nope-validator": ">=0.12.0", "class-validator": ">=0.12.0", "react-hook-form": "^7.55.0", "class-transformer": ">=0.4.0", "fluentvalidation-ts": "^3.0.0 || ^4.0.0 || ^5.0.0", "@standard-schema/spec": "^1.0.0"}`. Runtime constraints: `{}`. Absence of a declared constraint does not establish compatibility.

**Fallback** — Constraint validation. See the [local interaction specimen](../../patterns/form.html) for a related browser behavior. It does not import this package.

**Rights** — Permissive candidate with notices. Manifest declares MIT. Package marker MIT. Repository marker MIT. Preserve applicable notices. Check transitive terms, media, trademarks, service limits and any exceptions independently.

[Project or package page](https://react-hook-form.com) · [Distribution](https://registry.npmjs.org/@hookform/resolvers/-/resolvers-7.0.22.tgz) · [Repository terms](https://raw.githubusercontent.com/react-hook-form/resolvers/master/LICENSE)

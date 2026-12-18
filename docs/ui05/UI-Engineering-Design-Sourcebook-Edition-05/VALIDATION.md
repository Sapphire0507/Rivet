# Validation ledger · Edition 05

Snapshot dated 17 December 2026 UTC. The checks apply to the supplied fixtures and package structure. They do not certify a future application.

| Check | Result | Evidence | Limit and next action |
|---|---|---|---|
| Source audit | PASS | [50 chapter and recipe comparisons](SOURCE_AUDIT.md), checksums in audit | Literal coverage cannot assess semantic quality on its own |
| Structure and references | PASS | python3 scripts/validate.py checks file presence, headings, local Markdown targets, IDs, JSON, recipe capability references and search results | Rerun after moving files |
| TypeScript and bundles | PASS | TypeScript 5.9 strict project compilation with skipLibCheck, 20 isolated recipe unions and esbuild bundles for both React entries | Dependency declarations themselves excluded from checking. No SSR framework build |
| CSS | PASS | PostCSS parsing of three stylesheets and Tailwind 4 compilation of tokens.css | Feature fallbacks need the target browser matrix |
| State tests | PASS | Four node:test cases in scripts/state.test.mjs | Real payment provider and persistence not connected |
| Gallery and interaction | PASS | 57 Playwright tests in Chromium. 30 HTML pages checked at 390 and 1440 with overflow, script error and critical/serious axe assertions. 20 additional dispatch checks across five widths and two themes. Two React journeys and one mobile state capture test plus four stress and capture tests | Selective interactions. Tab, Escape and focus return covered on dispatch. No claim that every button was exercised |
| Browser evidence | PASS | [Review](evidence/review.md), 10 final example images, six earlier images and seven mobile state captures plus 20 dispatch fold and full-page captures. Dispatch ARIA snapshots stored beside the audit | Inspected scaled screenshots. The five-width browser matrix applies to dispatch. The full five-width fold and page protocol was not run on every screen |
| Stress cases | PASS | 1,000 rows, 320px, mixed scripts, missing media, held request then HTTP 503, retry and five-width captures | Controlled injections into static examples. The first missing-image check failed until the slot moved to a sized wrapper |
| Initial regression | FAIL → PASS | The original single-action native dialog lost containment during Tab tests. The fixture now handles its only focus stop. The rerun passed without changing the assertion | Revisit focus handling if adding controls |
| External references | PARTIAL | 678 of 691 page probes succeeded. See [probe records](resources/endpoint-checks.json) for individual outcomes | HTTP success does not confirm content or current rights. Retry unavailable pages as needed |
| Package identity | PASS | 355 manifests with version, tarball, integrity and declared dependency metadata. Duplicate names, IDs and tarball addresses rejected | Latest metadata snapshot. Recheck the exact version installed |
| License evidence | PARTIAL | 332 package license files located after integrity comparison, 304 repository license texts retrieved, 249 matching permissive marker sets and 106 manual reviews | File and marker checks only. Review custom terms, exact commercial use, transitive notices and bundled assets |
| Maintenance and compatibility | PARTIAL | Repository page or API evidence on 319 records. Last push recorded for 61. Deprecation and archive exclusions listed in resources/excluded.json | API rate limits restricted activity checks. Unknown flags remain null. Peer ranges are declared constraints. Most packages were not installed |
| Case studies | PARTIAL | 13 observed sites, desktop then phone resize. See [method](benchmarks/README.md) | No end-to-end external journeys, lab speed comparison or copied third-party images |
| Cross-browser and assistive technologies | NOT RUN | Chromium only | Run Firefox, WebKit, real touch devices, forced colors, zoom, NVDA or VoiceOver before claiming support |
| Production and performance | NOT RUN | Local fixtures and diagnostic instrumentation only | Measure real service behavior, frame timing, field metrics, rollback and account isolation on the intended deployment |
| Comparative agent rankings | NOT RUN | Eight standardized briefs and visual scoring utility supplied | No agent ranking inferred from handbook tests |

## Reproduction

Follow [setup](README.md). The environment used Node 24, the versions in package-lock.json and Chromium from @sparticuz/chromium 158.0.1 because the system launcher lacked its binary. The included dependency tree is a lockfile only. Browser tests use a local static server. No third-party source trees or external case-study captures are bundled.

For a fresh link probe run python3 scripts/validate_links.py explicitly on a networked machine. A failed probe can reflect rate limits, response size or transport failure. Recheck licenses at the actual revision before adopting any package. Use [the root gate](AGENTS.md) independently for a real release.

The [execution summary](evidence/test-results.txt) lists individual browser tests and unit results. Run python3 scripts/validate.py after extraction to repeat internal integrity checks.

# UI Engineering & Design Sourcebook
**Edition 05 · A field manual for coding agents and frontend teams**

Start with the user’s decision. Choose a composition. Build a complete interaction. Verify the result in a browser.

[Agent contract](AGENTS.md) · [Skills](skills/index.md) · [Screen recipes](recipes/index.md) · [Resources](resources/registry-index.md) · [Patterns](patterns/index.md) · [Examples](examples/index.md) · [Templates](templates/index.md) · [Benchmarks](benchmarks/README.md)

## Quick start

Extract this directory as `docs/ui05/` in a project, keeping its internal structure. The handbook needs no installation. To try a working page immediately, open [Morning dispatch](examples/dispatch.html) in a browser. Compare the [reviewed changes](evidence/review.md).

Merge this pointer into the project's existing instructions. Keep product-specific rules intact.

> For interface work read docs/ui05/AGENTS.md. Classify scope, load the closest skill and screen recipe, inspect the existing implementation and ship a working change. Verify affected states in the browser. Report actual checks, screenshot observations and any untested risks.

For Codex use the repository's applicable AGENTS.md. For Claude Code add the pointer to CLAUDE.md. For Kilo Desktop, Cursor or other agents use the configured project rule or paste the pointer into the task. A nested file may require an explicit pointer. No MCP server is required. If the agent cannot see pixels, describe which browser checks ran and leave visual review open.

## A first task

Ask the agent to improve a deployment landing page. Read skill 01 and B11. Choose a specific release artifact, demonstrate the change and keep the action usable with missing media. Consult skill 02 if the concept is undecided. Add skill 09 only for an identified transition. Use the [visual loop](guides/visual-review.md) before handoff.

From this directory run `python3 scripts/find.py dialog candidate` to find a package, or `python3 scripts/find.py checkout` for a screen. Read [evidence rules](resources/sources-and-licensing.md) before any reuse. The registry holds 355 individual packages across 19 categories. The 103 historical capability IDs are separate.

## Reproduce the development checks

Use a separate working copy with Python 3.11+ and Node 24 with npm. The lockfile is for this laboratory only. Never copy it over an application's dependencies.

```bash
python3 scripts/validate.py
npm ci --ignore-scripts
npm run check
npx playwright install chromium
npm test
```

An installed compatible browser may be selected with `CHROME=/absolute/path/to/chromium npm test` on Linux. The original run used a locally unpacked Chromium binary. The web server binds to loopback on port 4317. The build creates .check with a temporary React fixture. Tests refresh evidence PNGs, so use a copy to preserve the original review. Keep all data synthetic. Review intentional baseline changes independently. Never accept updated snapshots solely to make a test pass.

## Handbook map

- [Architecture](EDITION_05_ARCHITECTURE.md), [token efficiency](TOKEN_EFFICIENCY_GUIDE.md) and [migration](MIGRATION_FROM_EDITION_04.md)
- [Art direction](guides/art-direction.md), [advanced experiences](guides/advanced.md) and [production](guides/production.md)
- [Source audit](SOURCE_AUDIT.md), [changes](CHANGELOG.md), [validation](VALIDATION.md) and [scorecard](benchmarks/scorecard.md)

**Inventory** · 17 skills · 40 recipes · 25 native patterns · 12 template source files · 5 standalone pages · 13 case studies · 8 benchmark briefs. The compiled React test fixture is additional and excluded from the standalone count.

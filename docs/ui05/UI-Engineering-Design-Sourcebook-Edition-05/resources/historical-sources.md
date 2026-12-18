# Historical evidence only · recheck before use

# Registry source and licensing register

Edition 04 | checked against public upstream repository licenses and documentation, 2026-12-11.

`capabilities.json` is a compact array of component/capability candidates, not a mirror, dependency lockfile, quality certification or permission grant. Foundations are alternative bases, not a recommendation to combine all four. Headless engines, hooks and plugins are deliberately indexed alongside components because they enable real workflows. The sourcebook does not contain third-party implementation code. Repository-level licenses and documented catalogue/API entries were checked; **individual exact-version registry payloads, transitive notices, assets and runtime compatibility were not independently audited or compiled**. Some candidate docs are beta; maturity differs. No claim that every item is battle-tested. Verify the exact source before reuse; where uncertain, select a native or verified alternative. IDs are internal stable keys, not install slugs. Do not fabricate URL paths from names.

| Library / scope | License evidence | Official catalogue / API |
|---|---|---|
| shadcn/ui | [MIT](https://github.com/shadcn-ui/ui/blob/main/LICENSE.md) | [Components](https://ui.shadcn.com/docs/components) |
| Radix Primitives | [MIT](https://github.com/radix-ui/primitives/blob/main/LICENSE) | [Composition](https://www.radix-ui.com/primitives/docs/guides/composition) |
| Base UI | [MIT](https://github.com/mui/base-ui/blob/master/LICENSE) | [Composition](https://base-ui.com/react/handbook/composition) |
| React Aria | [Apache-2.0](https://github.com/adobe/react-spectrum/blob/main/LICENSE) | [React Aria](https://react-aria.adobe.com/) |
| TanStack Table | [MIT](https://github.com/TanStack/table/blob/main/LICENSE) | [Table](https://tanstack.com/table/latest/docs/overview) |
| Recharts | [MIT](https://github.com/recharts/recharts/blob/main/LICENSE) | [Repository and docs](https://github.com/recharts/recharts) |
| dnd-kit | [MIT](https://github.com/clauderic/dnd-kit/blob/main/LICENSE) | [React migration](https://dndkit.com/react/guides/migration/) |
| FullCalendar standard | [MIT](https://github.com/fullcalendar/fullcalendar/blob/main/LICENSE.md) | [React v7](https://fullcalendar.io/docs/react), [plugin index](https://fullcalendar.io/docs/plugin-index) |
| Motion | [MIT](https://github.com/motiondivision/motion/blob/main/LICENSE.md) | [React accessibility](https://motion.dev/docs/react-accessibility) |
| GSAP | [Standard License](https://gsap.com/community/standard-license/) | [Plugins](https://gsap.com/docs/v3/Plugins/) |
| Magic UI | [MIT](https://github.com/magicuidesign/magicui/blob/main/LICENSE.md) | [Free catalogue](https://magicui.design/docs/components) |
| Motion Primitives (ibelick) | [MIT](https://github.com/ibelick/motion-primitives/blob/main/LICENCE.md) | [Repository](https://github.com/ibelick/motion-primitives), [Morphing Dialog](https://motion-primitives.com/docs/morphing-dialog) |
| shadcn AI Elements (successor) | [shadcn/ui MIT](https://github.com/shadcn-ui/ui/blob/main/LICENSE.md) | [Migration / current elements](https://ui.shadcn.com/docs/ai-elements) |
| Kokonut UI public repo | [MIT](https://github.com/kokonut-labs/kokonutui/blob/main/LICENSE) | [Docs and registry instructions](https://kokonutui.com/docs) |

## Exclusions and conditional sources

- **React Bits:** [MIT + Commons Clause and project-specific restrictions](https://github.com/DavidHDev/react-bits/blob/main/LICENSE.md). Conditional, not plain MIT. Free app use is not unrestricted sale, component resale or competing-kit rights. Read exact clause and revision; do not copy into a redistributable kit without rights.
- **Animate UI:** [MIT + Commons Clause](https://github.com/imskyleen/animate-ui/blob/main/LICENSE.md). Conditional; do not resell or redistribute the components as a library without permission under the actual terms. Excluded from default registry.
- **Aceternity UI:** [custom item license](https://ui.aceternity.com/licence). Custom; review free vs paid item terms and marketplace/redistribution restrictions. Public preview is inspiration only absent explicit rights.
- **GSAP:** custom Standard License, free commercial usage subject to prohibited-use restrictions (including certain competing visual animation tools); verify intended distribution. Do not describe it as MIT or universally unrestricted. Older releases may have different terms.
- **FullCalendar Premium:** [separate license](https://github.com/fullcalendar/fullcalendar-workspace/blob/main/premium/LICENSE.md), not standard MIT. No resource/timeline Premium default.
- **Legacy Vercel AI Elements:** [Apache-2.0](https://github.com/vercel/ai-elements/blob/main/LICENSE); [legacy documentation](https://elements.ai-sdk.dev/) announces the move to shadcn/ui and deprecation at end of November 2026. The successor lives in a different repo; preserve notices for actual imported code.
- **Magic UI Pro, Kokonut Pro, Motion+ and paid/private examples:** excluded; do not infer rights from similarly named public packages.
- **Earlier Edition 02 collections:** Animata, Cult UI, Glint UI, itsjwill Motion Primitives (distinct from ibelick), Magic React, Okay Babe Shaders, React Three Examples, Codrops. Not included in default registry; assess individually only when needed. Codrops demos have item-specific code/assets; never assume all demos share a license. Visual references are not implementation rights.

## Integration procedure

1. Search by task/category and select one compatible source; consider native CSS/HTML first. Inspect project manifest and lockfile.
2. Open actual source/registry file, verify exact revision and license plus notices, assets, fonts, nested dependencies and install scripts. Record provenance and constraints; never run an opaque remote installer.
3. Pin package version or commit, inspect diff and minimize imports. Retain license and notices when required. If restricted, seek permission or use an original implementation instead.
4. Test keyboard, touch, long content, reduced motion, rendering performance, SSR/hydration and cleanup. Never promote a registry hint to a tested integration until verified in target repo.



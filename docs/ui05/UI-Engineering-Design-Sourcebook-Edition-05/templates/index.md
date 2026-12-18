# Integration map

| Files | Ownership and test |
|---|---|
| [Tokens](tokens.css) and [theme](theme.ts) | Tailwind 4 semantic roles, responsive breakpoints and explicit or system selection. Choose a single root theme owner. Call dispose on teardown. Test storage denial and prepaint behavior |
| [Shell](workspace-shell.css) and [React patterns](react-patterns.tsx) | React 19, Motion, Radix and Base UI comparison. Retain only one primitive family in a product. Hoist drafts before changing drawers |
| [Route](route.tsx) and [lazy child](detail.tsx) | Pair these files. Supply a stable client reader that validates server data. Mount with route and account IDs. Confirm retry and delayed navigation |
| [Modern CSS](modern.css) | Use after tokens. Base stack, focus-within and solid surface survive unsupported container queries, :has, color-mix and scroll timelines |
| [Motion](motion.ts) | Browser-only reorder and gesture functions. Apply swipe class to an isolated drag surface. In React measure around committed layout, outside render. Retain buttons |
| [Transaction](transaction.mjs) | Client illustration for uncertain writes. Server reconciliation is still required. Run the unit suite |
| [Metrics](metrics.ts) | Local observer for raw entries. It does not calculate field percentiles or CLS |
| [Audit](qa-audit.spec.ts) and [capture](capture.ts) | Playwright plus axe. Set QA_ROUTES, QA_BASE_URL and QA_DIALOG_REQUIRED_ROUTES explicitly for an external fixture. Label captures by state, theme and width. Review new snapshots before approval |

These are 12 source files. The snapshot directory holds generated test evidence. All examples use local synthetic values. No external images or typefaces are needed by the five standalone pages.

---
name: 15-visual-diagnosis
description: Use to inspect screenshots and correct visual defects.
---
# Visual diagnosis

Load to inspect screenshots and correct visual defects. Start with the closest existing screen and its current behavior.

## Field exercise
Hold route, permissions, zoom, copy, data and theme constant. Compare whole silhouettes at 25%, then inspect edges at native size. Change one cause, such as a shared grid track, before compensating with local margins. Recapture both neighboring breakpoints.

## 27 — Visual QA using screenshots

A coding agent must inspect the result it actually produced. A successful compile proves almost nothing about design quality.

### Implementation procedure

Start the app with the project's command. Capture route screenshots at 1440×900 and 390×844, plus any critical intermediate viewport. Use realistic fixtures and stable clock/font conditions for visual regression. Inspect actual images with vision if available, compare to design direction, list issues, fix and recapture. Capture key interaction and error states.

### Worked example

A dashboard screenshot exposes 5 equal KPI cards competing with the current task; redesign the hierarchy and recapture. A mobile screenshot exposes clipped time labels; switch to an agenda layout.

### Decision and implementation details

Use a visual defect taxonomy: hierarchy, alignment, typography, spacing, contrast, density, clipping, responsiveness, state mismatch and motion continuity. For each screenshot record a concrete observation, not a vague aesthetic complaint. Example: “Primary button and tertiary link have identical weight; shift tertiary to quiet text.” Re-capture after change at same viewport and fixture. Inspect actual rendered pixels if tools permit.

### Common failure and repair

Failure pattern: the agent marks UI polished because `npm run build` passed. Repair by running app, capturing evidence, comparing against chosen direction and iterating; distinguish screenshots captured from screenshots inspected.

### Acceptance criteria

No claim of visual inspection if the agent cannot see images. A screenshot diff detects change, not quality. Check console, overflow, focus and core journeys separately.

## Programmatic versus visual QA
Use `../../templates/qa-audit.spec.ts`: axe critical/serious, ARIA snapshot, document overflow, explicit text clipping, focus restoration. Review snapshot before accepting baseline; snapshots are structural, not visual approval. Verify keyboard, zoom/reflow, reduced motion, errors, long content, theme and primary journeys; run existing typecheck/lint/build/tests. Use a real screenshot at same fixture/viewport before and after. Report actual observations or CAPTURED / NOT INSPECTED. Do not infer full WCAG compliance from axe.

References: [WCAG 2.2](https://www.w3.org/TR/WCAG22/), [ARIA APG](https://www.w3.org/WAI/ARIA/apg/), [Web Vitals](https://web.dev/articles/vitals), [Playwright ARIA snapshots](https://playwright.dev/docs/aria-snapshots), [Playwright accessibility](https://playwright.dev/docs/accessibility-testing), [NN/g heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/).

## Apply and verify
Use [B11](../../recipes/B11.md) as a worked screen and [Inspection protocol](../../guides/visual-review.md) for implementation. Record the observed result of the field exercise or its closest product equivalent. Use the [root gate](../../AGENTS.md) when reporting readiness.

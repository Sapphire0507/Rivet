---
name: 04-type-and-content
description: Use to choose type, images, icons or write interface copy.
---
# Type and content

Load to choose type, images, icons or write interface copy. Start with the closest existing screen and its current behavior.

## Field exercise
Measure the widest real value in the loaded and fallback fonts. Try a Devanagari name, a mixed Arabic and Latin ID in bdi and a 200% text setting. Account for ascenders in badges. For an irreversible action put the object and consequence beside the verb.

## 07 — Typography as architecture

Typography should express role and reading rhythm. Use type before decoration to establish contrast.

### Implementation procedure

Choose a body face for readability, optional display face for titles, mono only for code or aligned machine values. Define roles instead of arbitrary font sizes: body, supporting, label, heading, display, numeric. Use 1.4–1.6 line height for body as a starting point. Use tabular-nums for changing numbers; avoid all caps for long strings. Inspect actual fonts and fallback metrics.

### Worked example

Product: 14–16px body, 12–13px metadata, 20–28px section/page heading, 36–44px focal number. Editorial hero: fluid display type with clamp(), readable subhead and a short measure. JetBrains Mono can work for telemetry, not automatically for all body text.

### Decision and implementation details

Pair display and text faces only when they add distinct roles. Check numeral widths, x-height, punctuation and weight contrast with actual labels; avoid using a font just because it is fashionable. For marketing try a strong display scale, then reduce title length rather than squeezing type. For dashboards use stable, quieter title weights and consistent numeric alignment. Preload only necessary font files and choose fallback metrics to minimize layout shift.

### Common failure and repair

Failure pattern: body uses 11px low-contrast mono text and all headings use uppercase. Repair with a readable body face and size, limited mono telemetry and a clear hierarchy of weight/size.

### Acceptance criteria

Check 320px width, 200% zoom, long names, accented glyphs, loading fallback and variable font weights. Ensure no label is clipped or unnecessarily faint.

## 10 — Iconography and imagery

Images and icons should carry information or establish a deliberate visual voice. They should not be a substitute for content.

### Implementation procedure

Select one icon family with consistent stroke/optical sizes. Pair unfamiliar symbols with text; use aria-hidden on decorative icons and accessible names on icon-only controls. Use original or appropriately licensed visuals; record asset author, license and attribution. Reserve dimensions, specify crops and prepare fallbacks.

### Worked example

A study dashboard uses subject glyphs only as scanning cues; it does not assign arbitrary colorful emojis to every tile. A product landing page uses a purposeful diagram or a real product render with accurate proportions.

### Decision and implementation details

Separate visual assets into informational, atmospheric and decorative. Informational images require meaning and alt; atmospheric images can support brand; decorative images should not add noise to a functional view. For icons, establish one set, two or three optical sizes and consistent baseline alignment. Use actual product assets rather than generated placeholders when accuracy is required.

### Common failure and repair

Failure pattern: use different emoji, outlined and filled icons across adjacent rows. Repair with a unified icon family, text labels, and a small subset of semantic colors. Replace gratuitous imagery with useful diagrams or whitespace.

### Acceptance criteria

Verify labels remain meaningful when icons fail to load; decorative images have empty alt; informative images describe the information conveyed. Test slow loading and missing asset.

## 11 — Content design and microcopy

Specific text makes interfaces feel real. Generic filler is a design defect, not a harmless placeholder.

### Implementation procedure

Write labels as actions or objects. Start with realistic data, meaningful units and real constraints; distinguish unknown values from zeros. Use plain language for errors, explain what happened and give the next step. Keep sample data explicitly labeled. Define empty, loading, success, error, partial and offline text.

### Worked example

Replace 'Optimize your productivity' with 'Start Operating Systems revision' and 'No data' with 'No sessions recorded this week. Start a session to see your study time.'

### Decision and implementation details

Use real content stress fixtures: very long names, no items, one item, many items, partial data, and conflicting labels. Avoid writing strings that imply more functionality than exists. Use sentence case by default, localized formatting for dates and currency, explicit units for measurements, and relative time only when the exact date remains discoverable.

### Common failure and repair

Failure pattern: 100% progress appears before any activity is logged; button says “Optimize” with no clear result. Repair by deriving status from data and renaming the action to its specific effect.

### Acceptance criteria

Every empty screen provides an appropriate action or explanation. No lorem ipsum, invented testimonials, fake progress or placeholders presented as completed features.

## Real-data stress fixtures
Use separate, deterministic fixtures for zero, missing/unknown, one, many, long multilingual names, 200-character titles, unbroken URLs, negative/large values, localized currency/number/date, RTL if supported, slow or failed assets, missing image and user-generated content. Never seed these as real personal records. Use tabular numerals only where digits align; choose font fallback and reserve dimensions. Every icon-only actionable control has an accessible name. Ensure copy describes action, object and result, not internal jargon. Use truthful skeleton dimensions and explicit stale/unknown text. Test 200% zoom and 320 CSS px reflow as applicable.

## Apply and verify
Use [B10](../../recipes/B10.md) as a worked screen and [Pattern atlas](../../patterns/index.md) for implementation. Record the observed result of the field exercise or its closest product equivalent. Use the [root gate](../../AGENTS.md) when reporting readiness.

# Fieldwork review · Chromium

Compared reduced-motion full-page captures at 390×900 light and 1440×900 dark. Matched each before/after pair within its viewport and theme. The links below show representative pairs. All six prior images are in the before directory. Review used scaled screenshot sheets, so fine native-resolution typography and timing remain outside the result.

| Issue and screenshots | Observation and severity | Cause and proposed repair | Implemented and checked |
|---|---|---|---|
| Dispatch 390 [before](before/dispatch.html-390.png) / [after](dispatch.html-390.png) | P2. The reading action was outlined like a secondary control | Shared button treatment. Give the principal action a solid fill | Applied primary class. The dark action stands out above artwork. Open and Escape return focus |
| Directory 1440 [before](before/directory.html-1440.png) / [after](directory.html-1440.png) | P2. Counts floated mid-table and caption detached from the filter | Left-aligned cells and centered caption. Align numbers to a shared end edge | Right-aligned header and values, bounded search width and regrouped caption. Filter interaction passes |
| Motion 390 [before](before/motion.html-390.png) / [after](motion.html-390.png) | P2. Tiny chevrons read as disclosure controls | Generic text glyphs. Replace with recognizable silhouettes | Original scalable wing paths and accent ink. Shapes remain separated, toggle reports pressed state |

Each row completed CAPTURED → INSPECTED → CORRECTION IMPLEMENTED → RECAPTURED → VERIFIED for the listed issue only. Reviewed the edition and queue layouts at both sizes. The additional phone captures show open navigation, a named modal with a visible close control and distinct loading, empty, error, offline and populated messages. The queue uses a deliberate fixture switch. No network persistence is implied.

A separate P1 focus failure occurred with the only dialog button. Added a single-control Tab loop for that specific fixture and reran forward Tab, reverse Tab and Escape. Replace this logic if adding focusable children. The separate React tests use the focus management of the chosen primitive.

## Dispatch matrix

Inspected scaled sheets for 20 additional fold and full-page captures in captures/. At 390px the entry action precedes the landscape, followed by the kit checklist. At 768px the two regions share a row. At 1024px the first fold ends within the checklist while the full image includes the footer. At 1440 and 1920px the reading frame stays bounded. The accent and illustration invert on dark paper. The capture manifest records acquisition alone. This review documents inspection separately.

The missing-image stress fixture initially collapsed to a single line of alternative text, about 26px high. Moving the aspect ratio to a containing frame and sizing the image to fill it preserved the slot after the simulated request failure. The test retained its original greater-than-100px assertion.

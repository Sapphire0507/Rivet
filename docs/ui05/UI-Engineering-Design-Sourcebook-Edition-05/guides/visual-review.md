# Screenshot review loop

## Evidence states

Use a traceable record for every issue. CAPTURED means an image exists. INSPECTED requires a person or vision-capable model to describe visible evidence. CORRECTION IMPLEMENTED identifies the actual change. RECAPTURED requires a second image under the same conditions. VERIFIED requires a second inspection plus the affected behavior check. When a new defect appears, reopen the issue. A capture without a viewer stays CAPTURED / NOT INSPECTED. A viewport measurement alone never advances that status.

1. Pin route, fixture version, query, auth scope, browser, scale factor, theme, locale, time and scroll position. Use sanitized fixtures and a separate browser context for every competing run. Confirm URL and heading immediately before capture.
2. Wait for an application-ready signal, loaded fonts and the relevant image decodes. Avoid guessing readiness from elapsed time. Freeze clocks and replace live data at its boundary. Capture loading separately using a held response. Disable incidental motion for comparison and record a separate real-motion journey.
3. Capture the fold and full page at 390×844, 768×1024, 1024×768, 1440×900 and 1920×1080. Repeat the affected state in each supported theme. Include mobile navigation, dialog, validation, loading, empty, failure, offline, long content, populated data and completion. Also inspect 320px, zoom and each side of a suspected breakpoint.
4. Inspect at thumbnail scale for rhythm and focal mass, then native resolution for clipping, baselines, crops and edge conditions. Compare a focused control with its default state. Check overlay stacking around sticky headers, scroll locks, consent notices and the virtual keyboard.
5. Inspect the DOM only after describing what looks wrong. Record bounding rectangles, active layout constraints, computed font, line height, scroll dimensions, z-index contexts and ancestor clipping. Change the smallest shared cause. Repeat the same image and keyboard path, then one adjacent width and the opposite theme.

## Defect map

| Symptom | Isolate | First correction | Verify |
|---|---|---|---|
| Weak hero | Blur text and identify the loudest shape | Replace unrelated decoration with one legible outcome and one action | Reader predicts destination |
| Equal visual weight | Compare heading and body size, weight and measure | Separate heading scale and reduce secondary ink | Read headings alone |
| Dead space or crowding | Mark group boundaries and inherited padding | Allocate local and section gaps separately | Long and empty fixtures |
| Repetitive sections | Outline containers without content | Use one demonstration, one comparison and a closing decision | Scan full-page thumbnail |
| Poor data density | Count visible tasks and compare value alignment | Remove per-row chrome and align units | Scan smallest and largest values |
| Misalignment | Overlay shared container edges | Remove nested double gutters and use one track definition | Both adjacent breakpoints |
| Weak imagery | Inspect crop and intrinsic size | Use a purposeful subject and art-directed mobile source | Subject survives narrow view |
| Generic identity | Remove logo and decorative gradients | Repeat a domain-specific mark only where meaningful | Identify the job from silhouette |
| Mobile overflow | Compare scrollWidth, grid minima and nowrap ancestors | Use minmax(0,1fr) and wrap long values. Isolate genuinely wide regions | No hidden action at zoom |
| Cut-off glow | Toggle overflow on each ancestor | Place decoration on an outer isolated layer, clip only the image | No horizontal document scroll |
| Distracting movement | Disable effects and compare comprehension | Remove idle loops and unify timing by purpose | Interrupt halfway and enable reduced motion |
| Baseline drift | Compare loaded and fallback metrics | Adjust line-height, font fallback and control alignment | Inspect marks and descenders |

Use the [scorecard](../benchmarks/scorecard.md) for aesthetics and [release gate](../AGENTS.md) for readiness. See the [completed review](../evidence/review.md).

## Reusable issue record

Copy one record per issue. Keep the original screenshot immutable. Append a dated event for each transition. A null field means unknown. This example shows the first event only.

```json
{
  "route": "/examples/dispatch.html",
  "fixture": "fieldwork",
  "viewport": [390, 900],
  "theme": "light",
  "screenshot": "evidence/before/dispatch.html-390.png",
  "status": "CAPTURED",
  "observedDefect": null,
  "severity": null,
  "probableCause": null,
  "proposedCorrection": null,
  "implementedCorrection": null,
  "recapture": null,
  "verificationResult": null
}
```

Escalate any blocked task or inaccessible control to the root gate. P2 denotes a noticeable quality issue with a usable path. P3 denotes a minor inconsistency. A high aesthetic rating cannot waive either a blocking defect or a missing essential check.

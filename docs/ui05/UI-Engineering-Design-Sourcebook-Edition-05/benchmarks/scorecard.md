# Visual quality scorecard

Record one rating, screenshot or recording reference, observation and next correction per dimension. Use 0 for absent or actively harmful, 1 for major weakness, 2 for uneven execution, 3 for coherent execution, 4 for strong deliberate choices and 5 for exceptional task-specific resolution across states. Use UNSEEN for missing evidence, N/A only with a reason. Do not publish a complete score with unseen dimensions. Average applicable ratings equally and retain the breakdown. A still cannot establish timing.

| Dimension | What earns a high mark |
|---|---|
| Distinctiveness | A product-specific artifact remains recognizable without branding |
| Art direction | Type, imagery, tone and interaction honor one defensible concept |
| Composition | Intentional mass, axes and empty space guide page traversal |
| Visual hierarchy | The primary decision remains obvious with noisy data |
| Typography | Role contrast, measure, wrapping and number alignment survive real content |
| Spacing and rhythm | Group boundaries are legible and section cadence reflects purpose |
| Color and surfaces | Depth and emphasis remain deliberate in every supported theme |
| Content presentation | Labels and evidence fit the actual choice, including uncertainty |
| Imagery | Crops, quality, scale and framing serve the task |
| Motion | Timing and interruption express causality with a quiet alternative |
| Responsive quality | Priorities survive recomposition at intermediate widths |
| Interaction quality | Visible feedback, selected, pending and recovery states feel connected |

Keep task completion, security, accessibility and performance in separate evidence tables. Do not add points for tests passing or subtract points for tool limitations. A release-blocking defect remains a blocker regardless of the visual mean.

For a machine-readable check run `python3 scripts/score.py review.json` from the root. Supply a JSON array with each exact dimension once. An example row is `{"dimension":"Composition","score":3,"evidence":"home-390.png","observation":"Action precedes the product crop, but the caption is detached."}`. Use a numeric integer, "UNSEEN" or "N/A". Provide a reason for every exclusion. The script refuses an incomplete visual mean.

# Source audit
Edition 03 has 2536 body paragraphs, 123 first-level headings and 747 unique hyperlink relationship targets. Edition 04 contains 36 files. Both supplied files were parsed locally. The ratio below compares whitespace-normalized body paragraphs longer than 65 characters against all Edition 04 Markdown. It measures literal retention. Changed wording requires a semantic check. The last column gives the Edition 05 skill number or screen.

| Source chapter | Literal hits | Route |
|---|---|---|
| The design contract | 6/7 | 1 |
| Research before building | 6/7 | 1 |
| Three competing directions | 6/7 | 2 |
| Art direction and signature | 6/7 | 2 |
| Composition and visual hierarchy | 6/7 | 3 |
| Grid, alignment and density | 6/7 | 3 |
| Typography as architecture | 6/7 | 4 |
| Color and contrast | 6/7 | 5 |
| Surfaces, depth and shape | 6/7 | 5 |
| Iconography and imagery | 6/7 | 4 |
| Content design and microcopy | 6/7 | 4 |
| Responsive design as recomposition | 6/7 | 3 |
| State design and genuine data | 6/7 | 8 |
| Navigation and information architecture | 6/7 | 8 |
| Component system and tokens | 6/7 | 7 |
| Motion direction and timing | 6/7 | 9 |
| Microinteractions and feedback | 6/7 | 9 |
| Spatial continuity and overlays | 6/7 | 7 |
| Scroll and narrative choreography | 6/7 | 10 |
| 3D, shaders and progressive enhancement | 6/7 | 10 |
| Data visualization and information design | 5/6 | 8 |
| Forms, validation and onboarding | 6/7 | 8 |
| Inclusive design and accessibility | 6/7 | 12 |
| Performance and visual stability | 6/7 | 13 |
| Frontend architecture and resilience | 6/7 | 6 |
| Source licensing and integration | 6/7 | 14 |
| Visual QA using screenshots | 6/7 | 15 |
| Testing, evaluation and benchmark | 5/7 | 17 |
| Redesign existing interfaces | 5/7 | 16 |
| Agent workflow and handoff | 4/7 | 17 |
| Personal command center | 5/7 | B01 |
| Weekly calendar and planner | 5/7 | B02 |
| Kanban project workspace | 5/7 | B03 |
| Academic course tracker | 5/6 | B04 |
| Focus session screen | 5/6 | B05 |
| Analytics report | 5/6 | B06 |
| Dense data table | 5/6 | B07 |
| Settings and preferences | 5/6 | B08 |
| AI chat and tool workspace | 5/7 | B09 |
| Research or document workspace | 5/6 | B10 |
| SaaS marketing landing page | 5/7 | B11 |
| High-end product storytelling | 5/7 | B12 |
| Portfolio and case study | 6/6 | B13 |
| E-commerce catalogue and checkout | 5/6 | B14 |
| Onboarding and setup wizard | 5/6 | B15 |
| Fitness and habit tracker | 5/6 | B16 |
| File browser and upload center | 5/6 | B17 |
| Notifications and activity feed | 5/6 | B18 |
| Admin permissions and review | 5/6 | B19 |
| Empty, failure and offline screens | 6/7 | B20 |

## Decisions from the comparison
- The long manual includes a second set of agent instructions after the LifeOS brief and an older visual catalogue. The short edition removed that duplicate workflow, the dense component vocabulary and much of the standalone collection guidance. Keep one scoped contract, recover the [visual vocabulary](guides/visual-vocabulary.md) and [LifeOS direction](guides/lifeos.md) outside the default context, and replace install claims with package evidence.
- B01 preserved the clock boundary and added explicit domain and network unions. B07 preserved data density while making sorting and selection testable. B09 needs a distinction between proposed tool use and a recorded result. B14 needs a dedicated recovery path during uncertain payment. See B27 for payment reconciliation. The 20 existing blueprints now include a tablet decision, record ownership, keyboard and motion behavior.
- Edition 04 indexes 103 capabilities. Multiple components share a source. Never count those as 103 independent projects. Keep their IDs for old prompts in resources/capabilities.json. Treat older AI Elements paths, dnd-kit generations, calendar plugins and free versus premium animation catalogues as revision-sensitive. Repository rights do not settle those questions.
- Edition 04 transpiled JSX and QA code without resolving installed packages. Its CSS parser could not expand Tailwind. There was no rendered baseline. Edition 05 supplies a locked test project, standalone fixtures and before/after evidence. The original 03 static examples receive no retroactive execution claim.
- Both lacked an independently scored visual loop with captured corrections, directly runnable state switches and repeatable blind comparisons across multiple briefs. Separate visual review from the release gate. Expand cancellation, account changes, stale responses, font fallback and scene teardown into testable cases.

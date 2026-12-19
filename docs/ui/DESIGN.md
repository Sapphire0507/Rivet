# Rivet Desktop · implementation plan

Initial design contract · Edition 05 tier 3 · [reference atlas](RESOURCEBOOK_INDEX.md)

## Product decisions

The primary decision is what work to run in this checkout, then whether the evidence supports the next operation. Choose a desktop workbench with a persistent session navigator, central task surface, companion execution inspector and bottom output drawer. A gallery of metric cards would obscure the current run. The idle workbench should expose the active project, a useful task launcher, previous work and current execution readiness. Use a custom machined R mark and fine drafting lines to make the empty state recognizable. Keep functional text on solid surfaces.

The [Codex app](https://developers.openai.com/codex/app/features) motivates a project and session hierarchy. [Claude Code desktop](https://code.claude.com/docs/en/desktop) motivates review and command visibility. [Cursor’s Agents Window](https://cursor.com/blog/cursor-3) motivates a dedicated change-review surface and keyboard navigation. Keep one active run per desktop process to preserve CLI approval sequencing. No claims of cloud scheduling, Git isolation or parallel execution.

## Reference to implementation and test matrix

| Surface | Edition 05 references | Adaptation and acceptance |
|---|---|---|
| Shell and navigation | 02–05, B09, workspace-shell.css, palette, navigation | Fixed project rail, fluid middle and optional inspector. Switch routes and open command search by keyboard. Preserve draft, selection and running work. |
| Agent | 06–09, B09, B20, route.tsx, queue | Keep run ownership above pages. Anchor composer and show honest idle, retry, active, incomplete and verified states. Exercise send, cancel, stop and resume. |
| Execution and output | B18, B37, svg, loading, 13 | Connect timeline nodes to reported events, actions and plans. Batch high-volume text outside shell. Bound visible rows. Verify rapid output and empty logs. |
| Files and changes | B17, B19, directory, dialog | Read through Root, label file path and numbered lines, gate Git commands through approval. Check long lines and forbidden paths. |
| Sessions and usage | B06, B07, table, chart, 08 | Search actual history. Derive token totals by profile from reported measurements. Distinguish unavailable usage. Check no sessions and long titles. |
| Settings and models | B08, form, 12, 14, production | Provider discovery, masked key entry, forget, model selection, effective policies and usage. No secret values in responses or browser storage. Check rejected key and loss of provider. |
| Accessibility and motion | 09, 12, 15, 17, transition, visual-review | Native controls, visible focus, named regions, dialog dismissal, text plus status icons. Test Tab, Escape, zoom, mobile, reduced motion, long content, interrupted work. |

## Architecture

React + TypeScript on Vite. Tailwind 4 utilities and semantic CSS tokens share one stylesheet. Motion for React owns brief page entry only. Use Tauri 2 local IPC and a Python process using existing Runtime, Gateway, Registry, Root, Store, discovery and credential functions. No general shell command exposed to the webview. Treat model and file contents as untrusted text. Validate approval IDs, deny on disconnect and retain original Python CLI. Keep provider work in Python. Session ID owns selection. Split stream, output and task events into separate subscriptions. Coalesce bursts, render only visible code/log lines and keep editing independent of background work.

## Visual contract

Graphite canvas #101216, raised charcoal #191c21, quiet separators #30343b, off-white #edf0f4, muted #a1a8b3, copper #ff9965 for action, mint #75dbb3 for confirmed success. Humanist sans for the work surface, monospace for paths, code and aligned measurements. Use 4px rhythm, 32–40px controls, 12–14px data, 24–32px work heading. Use borders for pane divisions and elevation solely for dialogs. Collapse the right rail before reducing usable editor width. Single pane at phone sizes. Keep navigation reachable without hovering. Use stable in-flow feedback. Preserve user focus on incoming events.

## Verification plan

Check Python regressions, bridge protocol and cancellation, TypeScript build, native prerequisites and compilation. Capture the actual frontend at wide and narrow sizes. Verify workbench, settings, usage, keyboard, consent and high-volume text. Record gaps separately. No sourcebook files copied into the runtime.

## Verification

The [Linux WebKit preview](evidence/native.png) shows the native shell before the wallet change. The browser journey used a local provider fixture and simulated Tauri transport with the Python bridge. It covered approvals, cancellation, session resume, usage, streaming and file navigation at desktop and narrow widths. A 50,000-line fixture rendered fewer than 100 rows. Automated accessibility checks covered Workbench and Settings. Full screen-reader behavior, live hosted calls and standalone installation remain unverified.

The credential revision makes wallet access explicit. Settings defaults to session-only entry. The regression test rejects wallet access during repeated discovery and CLI model listing. The native preview was not relaunched after this change.

## Interaction revision

React Motion Edition 02 sections 06, 09, 11 and 14 inform a low-contrast blueprint sweep, short page entrances, action-specific cursor and press responses, and an execution indicator. UI Engineering Edition 03 guidance on context menus, keyboard focus, inputs and state transitions informs a shared anchored menu, focus return, dual color palettes and consistent text editing. Retain the native text context menu for clipboard and IME support. Bind agent states to work, tool activity, retry, consent and actual terminal outcomes. Keep explicit text when motion is reduced. Test light and dark, menu dismissal, keyboard activation and small viewports.

The updated browser journey verified the custom cursor, background animation, click response, model menu, context actions, reasoning toggle and simulated agent failure. Axe reported zero violations for the tested WCAG rules on both Workbench palettes and dark Settings. Captures include [daylight](evidence/interaction/light.png), [active](evidence/interaction/running.png) and [error](evidence/interaction/error.png). Browser tests used the fixture and simulated IPC.

## Conversation and permissions

Use neutral black surfaces, left-aligned agent messages, right-aligned personal messages and one continuous scroll anchor. Keep streamed content on the reply side. Follow Edition 03's explicit state guidance for the approval scope, with visible revocation during the current run. Preserve separate consent for networking, commands and destructive actions.

The [black workbench](evidence/black/done.png) and [approval dialog](evidence/black/approval.png) were exercised with the temporary Python provider fixture. The journey asserts a black body, opposite alignment and a single approval for two file writes. The same automation checks the light theme.

## Agent context experiments

[The Complexity Trap](https://arxiv.org/abs/2508.21433) motivated masking older successful observations without an extra model request. [SWE-Pruner](https://arxiv.org/abs/2601.16746) motivated retaining task-relevant lines. Rivet uses lexical overlap with the request, without a learned pruning model. The two newest exchanges retain existing budgets. Earlier successful local results use up to 512 bytes plus omission markers. The saved session remains intact. [SWE-agent](https://arxiv.org/abs/2405.15793) informed explicit tool interfaces with concrete recovery instructions.

The five-exchange synthetic example in tests/test_extensions.py projected 8,140 bytes of tool content with the targeted symbol retained, compared with 12,518 bytes using the previous split head/tail policy at 2,048 history and 4,096 recent bytes. This measures prompt material only. Inference latency and task success depend on the model and workload.

## Runtime inspection

Apply B09 and B37 through a bounded Activity filter, visible recovery feedback and explicit unknown measurements. Load trusted runtime metadata only when requested. Keep Settings and Models as the existing navigation targets. Use the sourcebook's React leaf components and native details controls for keyboard access, avoid prompt bodies in diagnostics and keep event updates independent of the page tree.

# Advanced experience selector

Build the accessible document first. Each row is an enhancement plan. Prefer the first technology that expresses the job. Load scene code on intent or intersection. Avoid owning both scroll position and gesture navigation. Every input must still work when the renderer disappears.

| Goal and appropriate use | Construction | Budget and failure probe | Accessible phone alternative |
|---|---|---|---|
| Cinematic launch with a clear reveal | Size a poster with aspect-ratio, then play a muted optional shot on request | Do not preload the reel with the largest poster. Test blocked autoplay | Static keyframe plus transcript and skip link |
| Atmospheric WebGL background | Try a CSS radial field first. If perspective matters, render one low-resolution quad behind the text | Clamp resolution, pause while hidden, test context loss | Solid background with identical text contrast |
| Product inspection | Offer multiple photos first. Import model-viewer or Three only on Explore, fit camera to measured bounds | Inspect compressed texture size and decode stall. Avoid loading all variants | Named view buttons, dimensions and poster |
| Shader refraction | Use an SVG mask for fixed geometry. For live distortion, sample a texture with bounded UV offsets | Clamp UVs, compile once, check precision bands and low-end thermal cost | Unmodified source and separate text layer |
| Particle flow | Use a small SVG sample, then typed arrays and a single point draw call for large counts | Cap delta after resume, seed positions and recycle particles | Static dots plus text direction if informative |
| Interactive type | Animate a supported font axis on a short heading via CSS | Avoid axes that rewrap lines. Compare fallback face before load | Stable weight and plain heading, no split-letter reading |
| Scroll-linked scene | Start with document sections. Enhance decorative layers with view timelines behind feature queries | Avoid layout reads per scroll. Check reverse travel and deep links | Normal in-flow chapters |
| Horizontal story | Use a named horizontal overflow region with snap proximity and explicit next and previous | Test trackpads and keyboard focus. Do not convert vertical wheel events | Vertical chapters with fragment links |
| Sticky comparison | Place a self-aligned sticky figure beside the flow within the parent | Ancestor overflow changes the sticky container. Disable when taller than available height | Interleave detail and image |
| Animated diagram | Render labeled SVG nodes and animate a pathLength-normalized stroke | Draw once. Verify text remains when the stroke is hidden | Ordered explanation and static diagram |
| Product showcase | Use real variant buttons and replace one dimensioned picture after decode | Guard against late response replacing the current selection | Text options plus stable image and availability |
| Dynamic gallery | Use picture sources and an explicit load-more control. Preserve anchor on return | Lazy-load below fold and cap decoded neighbors. Verify broken assets | Captioned single column and manual paging |
| Complex navigation | Use a list of links with disclosure buttons. Persist current branch by URL | Escape dismisses and restores focus. Hover delay cannot be required | Hierarchical drill-down with Back |
| Interactive map | Start with a location list, add vector tiles and cluster by zoom | Bound the visible feature set and respect provider quotas and attribution | Searchable addresses and direction links |
| Data-rich exploration | Use HTML tables, SVG for moderate marks, canvas for dense points | Aggregate by visible scale. Validate that extrema survive sampling | Summary, source data and equivalent filters |
| Portfolio | Use dimensioned posters and opt-in media previews | Stop the previous player, cancel prefetch after navigation | Titled static case list with role and outcome |
| Immersive editorial | Link chapters to matching figures via IntersectionObserver | Multiple intersections need a stable winner. Never steal reading focus | In-flow captions, footnote backlinks and print layout |

## Frame discipline

Measure the same device with and without the effect. At 60 Hz a whole frame has roughly 16.7 ms including browser work. At 120 Hz it has 8.3 ms. Budget from traces. Double both canvas dimensions and pixel count quadruples. First reduce postprocessing passes and pixel ratio, then lower geometry or switch to a poster. Use WebGPU only after adapter and device acquisition succeed and a fallback is tested.

For a simulation, accumulate a bounded time delta, perform fixed steps with a catch-up ceiling and interpolate the previous and current poses for display. Release animation callbacks, observers, pointer capture, controls, textures, buffers and render targets on teardown. Shared caches need an owner and reference counts. Test 20 mount/unmount cycles and inspect memory and outstanding callbacks. Compare controls before and after a lost context.

Try [scroll](../patterns/scroll.html), [crop](../patterns/demo.html), [texture](../patterns/texture.html) and [path](../patterns/svg.html) before importing a renderer.

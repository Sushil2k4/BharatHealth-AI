# Publication measurements

## Phase 10R.2

FastAPI served the production build over loopback in Windows. Each run used one headless Edge process and six fresh contexts in alternating order, starting with the large viewport. The first large sample includes browser startup effects. Viewports were 1440 × 900 and 390 × 842 at 1×, with no artificial CPU or network throttling. The machine had other applications open. Load varied. Run `python scripts/edition_performance.py` to reproduce. It observes the page through 2.2 seconds after the pause control appears.

| Run and viewport | LCP observations in ms | Highest shift sum | Longest main thread task |
|---|---|---|---|
| [First](../reports/edition_performance10r2.json) 1440 | 2036, 1068, 1876 | 0.0589 | 886 ms |
| First 390 | 1256, 1688, 1576 | 0.0756 | 612 ms |
| [Repeat](../reports/edition_performance10r2-repeat.json) 1440 | 2552, 584, 616 | 0.0440 | 608 ms |
| Repeat 390 | 584, 552, 488 | 0.0763 | 254 ms |
| [Final](../reports/edition_performance10r2-final.json) 1440 | 2260, 688, 600 | 0.0588 | 507 ms |
| Final 390 | 616, 520, 548 | 0.0766 | 244 ms |

LCP is the last observed largest contentful paint. Shift sums exclude recent input and do not implement the field CLS session window. Worker time is outside the page long-task observer. Empty page WebGL arrays are expected with offscreen rendering. The browser regression separately checks the live worker, camera, pause, resume and fallback.

The first two runs used the same rendering logic. Their spread makes a speedup claim unjustified. After tracing long frames on startup, the final build caches the view position between scroll and resize events, draws the closest leaves first and slows the highlight while idle. Long tasks still occur, including a 507 ms task on first load. Most samples were slower than the historical 10R measurements. These local samples cannot isolate a cause or predict sustained frame rate on a physical phone.

In the [100-turn Edge check](../reports/retention10r2-100.json), time from submission to reply insertion had a median of 206.20 ms, nearest-rank p95 of 1907.85 ms and maximum of 3571.59 ms. This short-text-heavy sample includes greetings, condition changes, context switches and emergency escalation. All 100 turns exported in order. The run kept the normal rate limit and excluded inter-batch waits from response times. Run `python scripts/long8.py` without BH_RETENTION_CHECK to repeat.

## Phase 10R

Production Vite build served by FastAPI at 127.0.0.1:8000 on the local Windows workstation. Desktop Edge in headless mode. No network or CPU throttling. A single browser process opened six fresh contexts, alternating 1440 × 900 and 390 × 842 CSS pixels at 1×. The latter simulates viewport size only. The first desktop visit includes cold browser costs. Run python scripts/edition_performance.py to repeat. [Captured samples](../reports/edition_performance.json).

| Size | LCP in order, ms | Maximum shift sum | Longest main-thread task |
|---|---|---|---|
| 1440 | 1708, 224, 180 | 0.0192 | 83 ms |
| 390 | 184, 172, 172 | 0.0535 | 68 ms |

PerformanceObserver captured the latest largest contentful paint, all shifts excluding recent input and long tasks up to 2.2 seconds after the motion control appeared. The shift sum is a conservative bound on windowed CLS. An empty webgl array means the main document made no measured context calls. Worker activity is outside this observer. This is a local sample, not a field percentile, device benchmark or a measure of model loading.

An earlier desktop run reached 2760 ms LCP. In a separate diagnostic visit the synchronous context call alone took 1383 ms. WebGL creation and drawing now run on a worker with SVG visible until the first frame. The drawing buffer is bounded and the renderer clips covered fragments. Moving route entrances to CSS brought entry JS from 391.43 kB to 268.04 kB (86.83 kB gzip). The five-print WebP is 752588 bytes. The chart bundle stays on research routes.

The [100-turn run](../reports/retention10r-100.json) on the first integrated reading desk had a median browser send-to-render of 86.5 ms, p95 of 322.08 ms and max of 1926.85 ms. It includes many short acknowledgements. The hundred turns and exported records matched. Heap samples are observations only.

## Previous edition archive

# Phase 10 browser performance

## Living Spectrum

Production build on the local FastAPI worker. The entry is 399.27 kB minified and 132.07 kB gzip. The separate renderer remains 526.97 kB and 130.61 kB gzip. Vite flags its size. The report module is 22.92 kB and 7.76 kB gzip. Recharts and markdown still have substantial shared costs. The homepage can request the renderer during startup.

Headless Edge at 1440 × 900 on loopback measured first contentful paint at 128 ms with Escape and 272 ms in the final full opening run. The latter recorded a 272.8 ms load event and 1,726,137 bytes of resource transfers at sampling. An earlier run during simultaneous testing reached 2,040 ms. These timings include the early HTML shell and depend on host load and caching. They do not measure retrieval readiness or establish a speedup, field Core Web Vitals or frame rate.

The [longer browser test](../reports/spectrum100.json) passed 100 synthetic turns, 100 matching chat requests, ordered export of all turns, in-tab navigation, empty local/session storage and reset. Median elapsed time through reply insertion was 346.77 ms, p95 1,422.29 ms and maximum 4,406.59 ms. Deliberate rate-window waits between batches are outside these measurements. Many turns were brief acknowledgements. Heap samples ranged from 7.26 MB at turn 1 to 12.00 MB at turn 100 with a higher sample at turn 80. Browser heap estimates do not establish absence of leaks.

## Earlier Phase 10 measurements

Production build served by FastAPI on loopback. Measurements are single Windows Edge observations. There was no successful pre-redesign Edge baseline. Phase 9's entry file was 378,609 bytes.

| Production JavaScript | kB | gzip kB |
| --- | ---: | ---: |
| Entry | 391.70 | 129.23 |
| Rendering | 526.97 | 130.61 |
| Charts | 380.40 | 112.02 |
| Markdown | 129.01 | 40.02 |

Narrowing Three.js exports reduced the rendering chunk from 765.06 kB. Vite still warns above 500 kB. The homepage can request rendering during the opening sequence. Charts load separately. The portrait limits pixel density, reduces points on small screens and stops offscreen. Users can pause it. A projected canvas covers unavailable WebGL or reduced motion.

## Startup

| Edge run | First paint ms | First contentful paint ms | Load event end ms | Resource transfer bytes sampled |
| --- | ---: | ---: | ---: | ---: |
| scripts/phase10.py before HTML shell | 1480 | 4900 | 2390 | 1,613,122 |
| scripts/entry10.py with shell and Escape | 216 | 216 | 299 | 1,613,122 |

The shell exposes the brand and urgent contact during module startup. Paint includes the shell. Neither timing measures assistant readiness. Transfer sums resource timing entries at sampling, excluding the navigation document. Cache, system load and test flows differed. A speedup estimate would require repeated matched runs. Frame rate and sustained physical mobile performance remain unmeasured.

## Conversation

The [22-turn run](../reports/retention10.json) measured the interval through reply insertion. Median 118.72 ms, nearest-rank p95 3206.04 ms, maximum 3210.64 ms. All 22 replies exported in order. Heap samples rose from 7.35 MB at turn 1 to 12.50 MB at turn 20 with the transcript retained. This short sample cannot establish long-session stability. Run scripts/long8.py with BH_RETENTION_CHECK=compact in an isolated rate window to repeat.

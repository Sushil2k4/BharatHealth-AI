# Phase 10 browser performance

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

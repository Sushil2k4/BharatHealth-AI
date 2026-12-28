# Phase 11 measurements

Windows build 26300, i5-12500H, 16 logical CPUs, 16 GB RAM, Python 3.11.15, Node 26.12.1, Edge 159.0.4402.78. Milliseconds except heap in bytes. Nearest-rank P95. [Raw samples](../reports/release11/) include minimum, maximum, population SD and n. P95 equals the maximum at n=5. Workstation load, file caches and run order vary.

## Direct Python

One first call separately then 20 warm samples each. Same private synthetic fixtures and cached model. Baseline 3c5e395 vs backend b7a6f82. These timings exclude HTTP and UI. Model initialization increased from 20.65 s to 40.59 s with concurrent loading. Cold emergency path before initialization took 4.91 then 6.61 ms. No causal model speedup inferred.

| Scenario | Baseline median / P95 | Final median / P95 |
|---|---:|---:|
| hello | 0.090 / 0.150 | 0.095 / 0.220 |
| definition | 1500.055 / 2773.480 | 735.680 / 1926.200 |
| retrieval | 1835.485 / 3479.870 | 695.360 / 1560.300 |
| pair | 0.985 / 1.350 | 1.055 / 3.450 |
| context | 48.455 / 300.650 | 9.620 / 96.810 |
| hindi | 0.760 / 8.000 | 0.800 / 2.880 |
| hinglish | 0.675 / 31.050 | 0.780 / 12.640 |
| tamil | 22.835 / 172.040 | 8.020 / 98.610 |
| transform | 17.315 / 113.070 | 8.105 / 38.070 |
| outside | 0.535 / 7.560 | 0.320 / 0.780 |
| dosage | 0.310 / 0.650 | 0.275 / 0.540 |
| emergency | 0.160 / 1.220 | 0.145 / 0.700 |

## Matched UI replay

Fresh pages 1280×850 with reduced motion, five repetitions per build, baseline first. Local Playwright asset interception using the two production builds, identical chat captures, driver time through two animation frames. No real inference. Turn 2 is a comparison. Heap is browser-reported JS memory, not total RAM. Warm home follows 100 turns and a mobile resize.

| Scenario | Baseline median / P95 | Final median / P95 |
|---|---:|---:|
| home | 366.120 / 610.660 | 691.470 / 1526812.710 |
| assistant | 50.340 / 182.760 | 207.090 / 397.220 |
| turn1 | 74.410 / 138.030 | 147.570 / 299.100 |
| heap1 | 7379494.000 / 7410075.000 | 6715808.000 / 6731575.000 |
| turn2 | 88.800 / 155.490 | 147.770 / 235.980 |
| heap2 | 6992440.000 / 7024889.000 | 6208211.000 / 6247591.000 |
| inspector | 87.710 / 97.260 | 110.190 / 223.690 |
| turn10 | 47.210 / 75.810 | 86.560 / 259.760 |
| heap10 | 9218048.000 / 9271072.000 | 8169055.000 / 8428498.000 |
| turn50 | 82.810 / 84.470 | 91.990 / 285.760 |
| heap50 | 9721180.000 / 12482684.000 | 10417170.000 / 11649043.000 |
| turn100 | 75.260 / 91.730 | 103.310 / 230.990 |
| heap100 | 10937714.000 / 15470226.000 | 9475703.000 / 14627596.000 |
| navigator | 109.710 / 161.740 | 260.680 / 405.590 |
| theme | 81.880 / 85.860 | 104.840 / 399.040 |
| mobile | 82.920 / 85.390 | 118.340 / 298.170 |
| scroll | 34.590 / 37.280 | 46.020 / 49.940 |
| warm_home | 81.220 / 82.590 | 165.640 / 449.600 |

The third final homepage observation spanned a workstation interruption (1,526,812.71 ms). Retained for transparency. This invalidates the tail comparison. The paired sample also has slower final medians throughout. No performance parity claim. Repeat on stable, uninterrupted hardware with interleaved order, fixed power and thermal state and separate browser and backend workers before attributing the changes. An earlier exploratory isolated run stopped at turn 45 of repetition five. It is excluded from the complete series.

The ordinary loopback browser runs are ui11-before, ui11-after and ui11-final. Fresh-page home medians varied from 1779.04 to 1860.68 to 277.95 ms. Opening instrumentation at desktop and mobile recorded LCP 1760 and 324 ms, CLS 0.043 and 0.075, blocking 557 and 71 ms. These single runs cannot establish field performance.

## End to end and size

The first live comparison during overlapping worker initialization reached the HTTP response in 54,206 ms and two frames in 54,828 ms. The first harness stopped on an absent optional source-only trace field. The earlier successful warm six-turn run took 182–1025 ms to response and 247–1468 ms through two frames including automation. The final rerun in six.json measured 21–109 and 56–469 ms respectively. The live 18-turn median was 617.5 ms with emergency at 607 ms including driver time. This is a material bottleneck compared with direct emergency dispatch. Keep model loading lazy and warm explicitly for demonstrations. Do not weaken emergency routing, evidence checks or motion controls to improve a score.

The complete build fell from 2,456,071 to 2,322,550 bytes (sum of independent gzip estimates 1,796,161 to 1,757,760). This includes lazy assets. The charts chunk remains 389 kB raw and the entry grew from 278 to 281 kB despite removing the separate Markdown chunk. Distribution inventory in final-assets.json supersedes the earlier snapshot in bench11-after.

## Replay

Build 3c5e395 frontend with its reports directory in an isolated folder, then build the current checkout. Use the same private synthetic trace, Python environment, local server and Edge for both. Run python -m scripts.measure11 LABEL separately for each backend. Run python -m scripts.browser11 LABEL DIST_PATH for each build, omitting DIST_PATH for ordinary loopback. Outputs stay under .local until reviewed. Only the paired variant included warm return navigation here.

## Repeat after interruption

The same final distribution was replayed for five more complete sessions. Median / P95 in ms from [repeat data](../reports/release11/ui11-repeat-final.json) follow.

- home 2805.88 / 3908.15
- assistant 330.05 / 516.12
- turn2 266.55 / 355.06
- inspector 319.08 / 439.79
- navigator 317.50 / 584.32
- turn100 277.02 / 464.83
- warm_home 319.91 / 835.11

Timing remained variable. The repeat cannot repair a missing simultaneous control. Do not use the outlier or repeat as a service level estimate.

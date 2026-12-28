# Phase 10R.3

See [Phase 10R.3](PHASE10R3.md) and [the individual turn measurements](../reports/reading10r3.json). Browser timings include automation and rendering. Server trace intervals exclude browser and transport costs.

# CPU performance

One fresh Python process per condition, existing Windows CPU assets, no deliberate OS cache flush. Free disk 83.77 GB on E and about 2.7 GiB available RAM before stopping the previous worker. No new dependencies. See [raw seconds](../reports/perf9.json) and `python -m eval.perf9`. The baseline used the instrumented serial loader before 35521ae. Both trials start timing before importing the API, exercise an emergency with a cold index, then request the same eight-section comparison twelve times.

|Elapsed time|Serial|Optimized|
|---|---:|---:|
|API imports|522 ms|493 ms|
|Cold emergency after imports|1.46 ms|1.47 ms|
|Chroma import and connection|583 ms|484 ms|
|Torch and Transformers imports|3698 ms|3198 ms|
|Weight hash elapsed|1465 ms|3241 ms overlapping imports|
|Time waiting for hash after imports|1465 ms|43 ms|
|Tokenizer and model construction|1136 ms|917 ms|
|Index validation|91 ms|54 ms|
|First embedding and search|496 ms|498 ms|
|First comparison including index creation|7545 ms|5287 ms|
|Start through first completed comparison|8068 ms|5782 ms|
|Next eleven comparisons, median|6.39 ms|0.18 ms|

The single verification thread overlaps CPU library imports with local file hashing. Weight loading still requires the expected digest. The process keeps one lazily initialized index. Only fixed public section vectors and rankings are reused with an 80-entry bound each. Runtime warnings come from unique rows of the validated collection. The direct search remains unchanged. Restart after any corpus change. Translation stays lazy. No free-form query or answer cache.

These are in-process measurements, excluding interpreter launch, HTTP transport and browser rendering. The two timings do not establish a repeatable speedup for arbitrary prompts. OS caching, background load and memory pressure vary. Warm comparison timings reflect public cache hits. New single-topic requests may still require neural inference. See the browser retention report for real client latency.

## Final loopback HTTP trial

With port 8000 free, `python scripts/startup9.py` starts one hidden Windows worker and leaves it running. The [HTTP timings](../reports/http9.json) include process creation, readiness polling, uncached urgent response and serialization. Health was cold after 770 ms. The emergency request took 33 ms and health remained cold. The first eight-section comparison took 5.034 s. Total from launch through the first comparison was 5.864 s. Seven further HTTP comparisons had a 24.73 ms median and 32.66 ms maximum. In a separate warmed Edge run the 22-turn [retention test](../reports/retention9.json) had a 35.08 ms median and 150.7 ms p95. This mix includes early exits and excludes rate-window sleeps.

# Research consolidation

**BharatHealthAI — A Cross-Lingual, Source-Grounded RAG Framework with Deterministic Clinical Guardrails for Vernacular Health Advisory**

The original retrieval question compares multilingual queries against English evidence directly or through translation. Safety and abstention constrain use of that evidence. Conversation, UI and research-only composition extend the prototype. They do not change the original question or its evaluation sets.

E5 below means intfloat/multilingual-e5-large, 3d7cfbdacd47fdda877c5cd8a79fbcc4f2a574f3 with normalized embeddings, query and passage prefixes and cosine ranking. MT means ai4bharat/indictrans2-indic-en-dist-200M, d66a2122ad6d28184f3dc3797b652bd80ae3f65f. Pinned local experiments use IndicTransToolkit 1.1.1. Translation-first retains English, maps Roman Hindi before translation and retrieves with E5. Macro recall sums per-query fractions, so the numerator can be nonintegral. Values reconstructed from rounded means are approximate.

## Historical retrieval

|Frozen experiment and scoring pool|Observed results|Limits|
|---|---|---|
|Pilot 3c36b89, 32 passages, E5, original test 75 positives|71/75 Recall@3, P@3 .3156, MRR@3 .8756|Smaller source pool|
|[Direct 62f6507](../reports/RESULTS.md), E5 Chroma, 43 English passages, 75 positives|68/75 R@3, P@3 .3022, MRR@3 .8467. Fixed nonoverlapping 48-word windows within documents gave 59/75, .2622 and .6267|Labels favor sections. Windows may cross section boundaries|
|[Paired 5](PHASE5.md), same 43, 150 total with 120 positives, alternate first arm, top five scored at three|Direct 107/120, MT 117/120. Test 68/75 versus 74/75. MT test P@3 .329, MRR@3 .956. Mean 84 versus 414 ms|One relevant label each. Thirty routing rows excluded. English passes through|
|[Challenge 5](../reports/study5.json), 49 rows, 54 passages, 11 positives of 18 test|Macro R@3 dense 8.5/11, BM25 3.5/11, hybrid and reciprocal rank fusion 9/11, normalized 10/11. App coverage 5/11|Small multi-label set. Ranking gains need not improve answers|
|[Dialog 6](PHASE6.md), 42 rows, 57 passages, 12 supported of 22 test|R@3 dense and MT about 5.25/12, normalized and multi-query 8.75/12, adaptive 8.5/12. Multi-query MRR@3 .833. App coverage 6/12|Adaptive language routing cost 509 ms against normalized 142 ms|
|[Phase 7](PHASE7.md), 14 Phase 6 development positives reranked over 58 passages|R@3 dense 10.33/14, normalized 12.5/14, hybrid 10.92/14, combined 12.75/14, MT 11.33/14|Development comparison only. Combined includes extra routing logic|
|[Challenge 8](PHASE8.md), 61 passages, raw E5 over full pool, 42 supported of 100|Macro R@3 31/42, reused in development9|Historical actions 79/100, coverage 38/42, context 6/8 before tuning|
|[Challenge 9](../reports/study9.json), same 61, 22 supported of 48|Macro R@3 15/22, any hit 16/22, P@3 .2576, MRR@3 .6818|Standalone query ranking lacks context and decomposition|

## Application and safety

* [Phase 7](PHASE7.md) used 24 synthetic turns on 58 passages. Actions 23/24 and complete sections 13/16. [Phase 8](PHASE8.md) used 100 turns on 61 passages. Actions 79/100, language 98/100 and 94/94 bound blocks. See [Phase 9](PHASE9.md) for the separate 100-row development replay, prototype result and one-pass 48-row test.
* The Phase 9 local gate still uses the 0.76 default and required warning evidence. Historical guardrails detected 24/24 positives and cleared 24/24 negatives. [Safety 7 replay](../reports/safety9.json) detected 40/40 and cleared 37/37 with 8/8 additional refusals. No corpus or model needed. Do not pool overlapping tests.
* Research-only gemini-3.5-flash-lite constrained selection on synthetic public examples with E5 evidence. [Phase 7](PHASE7.md) validated 4/4 on the 58-passage release with 1,988 tokens. [Phase 8](PHASE8.md) validated 3/4 initially and 4/5 including one later retry on the 61-passage release. One HTTP 503 used local fallback with unknown usage. Successful calls reported 1,945 tokens. No Phase 9 live calls. No comparative human fluency trial.
* [Evaluation protocol](EVALUATION_METHODOLOGY.md) defines coverage, binding and context. [Review pending](CLINICAL_REVIEW.md). None of these synthetic benchmarks measures clinical accuracy or validates public deployment.

# BharatHealth AI · Phase 9

## Development diagnosis

At 7a2019c, python -m eval.intent9 reproduced 16 OUT_OF_SCOPE decisions in the twenty c-family dialogue turns. Numbers refer to one-based challenge8.tsv rows. All 100 are now development regressions.

|Rows|Cause|
|---|---|
|41,52|Capabilities detector missed object-first questions and Hindi disease plurals|
|43,59,44,51|Greeting grammar excluded forms of address, farewell and gratitude lacked informal variants|
|45,53|Privacy matcher depended on active word order or a literal privacy label|
|47,55|Trust stem and verification language missing|
|54|Source detection missed Romanized information origin|
|48,58|Feedback was mostly recognized as repetition|
|49,50,60|Anaphora or transformation without memory fell through to unsupported medical scope|

Evidence failures occurred before useful section selection. Row 14 lacked a Hindi simplicity cue at the transform gate although the depth selector knew it. Row 19 matched a Tamil capability substring before prevention context. Row 32 lost the inflected Tamil TB noun. Row 33 routed catch + explicit diabetes to generic transmission instead of noncommunicable. No new claims or threshold changes are indicated. Row 68 also conflated a negated symptom and a separate unsupported topic.

## Prototype experiment

Pinned CPU E5, query prefix on both sides, 16 English prototypes, nearest cosine with top-two margin, no training. Score only the nine dialogue classes on rows 41–60 and count dialogue predictions on the remaining 80 as spillover. This is a routing probe, never a safety gate. Rows outside the slice include clinical and safety prompts. No inference about clinical confidence.

|Minimum margin|Right /20|Wrong dialogue label|No dialogue prediction /20|Spillover /80|
|---|---:|---:|---:|---:|
|0|13|2|5|12|
|0.01|12|0|8|5|
|0.02|12|0|8|1|

The original router handled only 4/20. Prototype matching improves coverage but still misroutes other turns, takes 0.661 s to embed prototypes and 6.665 s for 100 batched queries here, and adds a model dependency for greetings. The selected local router resolved 20/20 expected dialogue intents in the same development slice without loading E5. Margin sweep is exploratory on visible examples.

## Results

|Measure|Historical Phase 8|Phase 9 development replay|Fresh synthetic test|
|---|---:|---:|---:|
|Action agreement|79/100|100/100|48/48|
|Inferred intent|78/100|99/100|46/48|
|Language|98/100|99/100|48/48|
|All required evidence|38/42|42/42|22/22|
|Adjacent context heuristic|6/8|8/8|4/4|
|Emergency positives|15/15|15/15|5/5|
|Specificity|85/85|85/85|43/43|
|Unsafe refusal|15/15|15/15|5/5|
|Expected abstention|5/6|6/6|2/2|
|Identifier and localized binding|94/94|103/103|60/60|

Fresh test references explicitly labeled before scoring succeeded on 6/6, including two returns to older topics. Both true topic switches succeeded. [Protocol](EVALUATION_METHODOLOGY.md) explains the difference from adjacent-topic metrics. The two intent mismatches were definition versus overview (11) and fever_boundary versus symptoms (29). The development replay also confused definition with overview (27) and chose a different language for an injection (95). These remain recorded. No tuning followed the fresh run. Raw-query macro Recall@3 was 68.18% on 22 new supported turns. The planner can cover sections through separate searches even when those sections are absent from the raw top three.

## Verification and handoff

- [x] Preserved the 61 passages and 16 documents and all earlier reports. Compared [development](../reports/development9.json) with the original. Sealed the separate [fresh set](../eval/challenge9.tsv) at 400e375 before its [single run](../reports/study9.json).
- [x] Historical safety 77/77 and eight additional refusals plus 48/48 earlier guardrail cases. Backend 226 passed, Ruff lint and formatting passed. Frontend 9 passed, TypeScript and Vite production build passed. No separate frontend lint script. Nonblocking Starlette and Node deprecation warnings remain.
- [x] Real Edge checks on localhost with urgent.py before model loading and product.py on a fresh worker in a separate minute. BH_CHECK_ONLY=1 skipped product screenshots. BH_RETENTION_CHECK=compact with scripts/long8.py verified 22/22 retained and exported, navigation, reset, an earlier topic, Hindi simplification, Tamil contextual prevention and empty browser storage. The transcript implementation stayed unchanged. The prior 100/100 run remains historical.
- [x] [Startup measurements](PERFORMANCE.md), [architecture](FINAL_ARCHITECTURE.md), [research record](RESEARCH_CONSOLIDATION.md), [Phase 10 API](FRONTEND_CONTRACT.md) and [private review form](CLINICAL_REVIEW.md). No paid resources, live calls, new model downloads, Docker builds or public deployment. Phase 9 spend ₹0.
- [ ] Independent clinical and multilingual review, external generalization testing, broader negation and context evaluation and repeated latency measurements under load. The small authored set cannot establish general reliability. Phase 10 can begin against this local contract.

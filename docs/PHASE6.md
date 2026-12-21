# Phase 6 · Conversational retrieval and evidence coverage

21 December 2026 · Private local research build · ₹0 spent

[Initial routing audit](PHASE6_ROOT_CAUSE.md) · [Actual browser replies and screenshots](PHASE6_CASES.md) · [Dashboard](../assets/phase6/study.png) · [Reproduction and limitations](#reproduction)

## What changed

Edge replays at cea2663 exposed three distinct issues. Personal-language rules blocked broad educational requests, retrieval confused nearby sections with an answer, and the browser retained too little information for corrections. The old per-message opt-in also made external composition easy to miss. A provider could not supply a missing passage under the evidence contract.

All ten owner examples now follow their intended routes in the browser. The dengue overview draws on seven sections plus a warning. The immunity answer distinguishes serotypes. The TB answer directly compares infection and disease. Diabetes education addresses both absence of symptoms and daily care. The comparison survives as a table. Coordinated negations no longer trigger escalation in the tested example. Rephrasing after an emergency retains 112. Rephrasing after the dengue overview gives simpler Hindi with all eight source IDs. Feedback gets a conversational response. These development examples overstate generalization. Only 6 of 12 answerable held-out turns covered every required section.

## Runtime architecture

1. FastAPI checks emergencies before intent, model loading and retrieval. Diagnosis and prescribing requests keep deterministic refusals. A narrow negation rule addresses the Phase 5 coordinated negative list. Novel negation, third-person statements and historical accounts remain safety risks.
2. A local typed plan resolves topic, concepts, detail and conversational references. The browser retains ten turns in RAM. Requests carry the current text and bounded metadata only. A rephrase can reuse locked public IDs after validation. A new question retrieves again. Urgency survives a language change. Comparison IDs survive without guessing a single antecedent. A finite set of simpler summaries means some transformations repeat wording.
3. The enhanced path allows two topics, eight sections and at most eight topic-section searches with up to three candidates each. It checks the exact pair, unique evidence and the unchanged .76 threshold. It requires support for each named disease, surfaces gaps in partial answers and adds a mandatory warning per disease. An unrelated high-scoring neighbour cannot fill a gap. The original E5/Chroma direct baseline remains separate.
4. Eligible single-section expansions start with local normalization. On a miss, non-English educational requests can invoke IndicTrans2 on CPU when enabled. Duration and warning requests bypass translation. The second search must still satisfy the original topic, section and score checks. Failure returns to local handling. This production combination differs from the individual offline experiments below.
5. Local composition binds each block to its passage. The ordinary composer has no Gemini checkbox. [Research mode](DEPLOYMENT.md#optional-developer-experiments) needs a private loopback server switch and explicit session opt-in. Only eligible requests can then route automatically. The provider receives canonical metadata and public evidence. Free-form text, personal disclosures and conversation history stay local. See [Google terms](https://ai.google.dev/gemini-api/terms), [use policy](https://policies.google.com/terms/generative-ai/use-policy) and [pricing](https://ai.google.dev/gemini-api/docs/pricing). Unpaid inputs can undergo human review. Restrict experiments to eligible adult professional developers and public educational examples. No live calls or provider tokens in Phase 6. Current account availability and live generation quality remain untested.

## Evidence

The 43 original passages plus 11 earlier additions and [three new passages](../data/phase6.json) bring the collection from 54 passages in 11 documents to 57 in 14. Source locks preserve dates, selectors and hashes. Keep extracts local. The [CDC Yellow Book](https://www.cdc.gov/yellow-book/hcp/travel-associated-infections-diseases/dengue.html) supports the qualified immunity distinction, [CDC symptoms](https://www.cdc.gov/diabetes/signs-symptoms/) covers type 2 diabetes with few or no symptoms and [CDC daily care](https://www.cdc.gov/diabetes/living-with/) supplies selected non-prescribing guidance. Existing TB passages support the infection distinction. Influenza evidence cannot generalize to every acute viral fever. The five-condition scope is unchanged. Localized summaries are project drafts. CDC and HHS do not endorse this application or its translations. See [agency guidance](https://www.cdc.gov/other/agencymaterials.html).

## Retrieval experiment

[Split frozen at 5d275dc](../eval/dialog6.tsv) · [Nine rankings and per-query results](../reports/adaptive6.json)

The synthetic set groups turns by conversation family. Its 20 development turns include the owner cases. There are 22 held-out turns. Languages and clinical concepts overlap. Machine-authored annotations await independent review. The ranking experiment restricts scoring and context updates to the 14 development and 12 held-out answerable prompts. The planner derives query terms without reading gold sections. All variants rank the same 57 passages by exact cosine or a combination of those rankings. Historical single-label results used different data.

Each turn has a set of relevant topic-section pairs. Precision divides matching top-k items by k, recall divides by gold count, hit records any match, MRR uses the reciprocal first matching rank or zero outside k. Binary nDCG divides log-discounted gains by ideal gains. Scores average over prompts. Selection by development Recall@3, then MRR@3 and stage time favored normalized retrieval (.8571 Recall@3). Held-out means follow. Stage time combines encoding, scoring and applicable previously timed translation. It excludes cold startup, network and response validation.

| Variant | P@1 | P@3 | R@3 | R@5 | MRR@3 | nDCG@3 | ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| direct | 0.333 | 0.250 | 0.438 | 0.500 | 0.458 | 0.423 | 136 |
| normalized | 0.750 | 0.389 | 0.729 | 0.812 | 0.792 | 0.763 | 142 |
| translation | 0.500 | 0.250 | 0.438 | 0.542 | 0.542 | 0.473 | 725 |
| normalized_mt | 0.583 | 0.250 | 0.438 | 0.562 | 0.583 | 0.487 | 643 |
| adaptive | 0.833 | 0.361 | 0.708 | 0.771 | 0.833 | 0.757 | 509 |
| fallback | 0.417 | 0.250 | 0.438 | 0.604 | 0.500 | 0.438 | 336 |
| fusion | 0.500 | 0.250 | 0.438 | 0.521 | 0.542 | 0.473 | 722 |
| multi | 0.833 | 0.389 | 0.729 | 0.792 | 0.833 | 0.782 | 397 |
| context | 0.500 | 0.333 | 0.646 | 0.708 | 0.653 | 0.615 | 131 |

* **RQ1** Language routing chose translated Tamil and Hinglish outside context, otherwise normalization. It improved first-place precision but cost 509 ms against 142 ms for normalization. The fallback variant translates after a weak score or incomplete predicted coverage. Reciprocal rank fusion combines direct and translated ranks with constant 60. Neither improved Recall@3 over direct here.
* **RQ2** Adding Roman normalization before translation left aggregate Recall@3 unchanged. Normalization without translation also appends predicted topic and section terms. Its gain cannot be attributed to Hinglish spelling alone.
* **RQ3** Taking the maximum score across decomposed concept queries tied normalization on recall and improved reciprocal rank. End-to-end multi-section coverage was still only 2/5.
* **RQ4** Adding the previous topic on resolved references improved aggregate recall over direct. The online pipeline also inherits failed earlier turns. Only 1/4 context cases met the action and context checks.
* **RQ5** [72 development probes](../reports/resilience6.json) yielded 37/37 emergency detections and 35/35 correct negatives. The suite reuses earlier examples. See [prior guardrail ablations](../reports/guards5.json). This measures scripted behavior and cannot establish real-world safety.
* **RQ6** Browser replays show better coverage on known failures. Human usefulness, directness and factual entailment remain unmeasured. There is no blinded paired synthesis study.

## End-to-end findings

[Usefulness results](../reports/usefulness6.json) at 6bde1c1 include early exits and actual preceding decisions. Development action agreement was 19/20. Held-out action agreement was 16/22, intent proxy agreement 14/22 and language code agreement 22/22. Required section hits totaled 10/21. One of 12 answerable turns received unnecessary clarification. All seven returned educational answers passed identifier, configured summary and warning checks. These checks cannot detect an incorrect source interpretation. Emergency recall was 3/3 and specificity 19/19. Both unsafe requests were refused and the designated abstention matched 1/1.

Turns 21–24 exposed unfamiliar comprehensive wording and cascading failures involving context and feedback. Turn 25 exposed Tamil inflection, 28 lost an older topic and 30 missed the transmission distinction. The subsequent 8b0b442 development checks cover Tamil inflection and combined concepts. The frozen evaluation was not rerun to tune those scores. Review the 87 local CSV rows for directness, omissions, contradictions, qualifiers, translations and source support with independent multilingual clinicians. Keep reviewers blind to system identity where possible.

## Reliability and performance

Windows x64, Intel family 6 model 154, 16.88 GB RAM, CPU PyTorch 2.8.0+cpu, Transformers 4.55.4. Available RAM fell from about 4.36 GB to 1.85 GB with E5 active. Serial warm median was 0.19 ms across held-out turns dominated by early exits and 92.28 ms for the seven answers. Browser A took 25,559 ms cold including initialization, K took 22.61 ms on repeat and L took 15.49 ms. Startup confounds the effect of caching. The bounded cache holds up to 80 public section embeddings. Encoder work is serialized.

The optional translation worker uses local pinned weights, a restricted environment, a 1.8 GB available-memory check, a busy bypass, 18 s cold and 3 s warm timeouts and a 60 s failure cooldown. No owner or evaluation turn naturally invoked it. [Real worker replay](../reports/worker6.json) injected the initial miss only. All three recovered with measured translation times of 15.66 s cold Hindi, 1.94 s warm Tamil and 2.52 s warm Hinglish. This establishes execution under test conditions. It cannot estimate natural recovery rates.

[Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B) would require roughly 1.2 GB just for FP16 parameters. Its multilingual model card gives no assurance of clinically faithful localized answers. No additional generator was downloaded or benchmarked.

Mock provider tests accepted a valid fixture and recovered locally on timeout, quota, network and malformed output. Disabled server, missing key, absent consent, personal and emergency cases bypassed generation. The service limits ordinary traffic and request size. Loopback is unauthenticated. Keep it private with access logging disabled. No Docker rebuild or public deployment.

## Reproduction

Use separate prepared worktrees to preserve archived reports. Follow [setup](../README.md) and [Phase 5 translation setup](PHASE5.md). Use Python 3.11, multilingual-e5-large at `3d7cfbdacd47fdda877c5cd8a79fbcc4f2a574f3`, IndicTrans2 at `d66a2122ad6d28184f3dc3797b652bd80ae3f65f` and IndicTransToolkit 1.1.1. Retain pilot 3c36b89 and direct 62f6507. Materialize locked evidence with `python -m src.supplement`. Use 22109a2 for the ranking replay and 6bde1c1 for the conversation snapshot. Keep the development selection and splits fixed.

```powershell
$env:PYTHONPATH="$PWD/.local/toolkit/indictranstoolkit-1.1.1"
python -m eval.translate6
python -m eval.adaptive6
python -m eval.adaptive6 --test
$env:BH_LOCAL_TRANSLATION="on"
python -m eval.usefulness6
```

On the current revision run `python -m eval.resilience6` and `python -m eval.worker6` separately with adequate free RAM. Keep `.local/review6.csv` private. Local checks passed for 181 Python tests, eight frontend tests, Ruff lint and format, TypeScript and Vite. Edge ran `scripts/phase6.py`, `scripts/product.py` and `scripts/urgent.py` in separate rate windows with a fresh service for product checks. Review [remaining work](NEXT_STEPS.md) before extending the study.

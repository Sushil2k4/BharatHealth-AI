# Phase 8 · Conversation memory and grounded answers

21 December 2026 · Private research build · No billing changes

[Transcript root cause](PHASE8_ROOT_CAUSE.md) · [Architecture](CONVERSATION_ARCHITECTURE.md) · [Evidence matrix](COVERAGE8.md) · [30 paired examples](PHASE8_CASES.md)

## Architecture and safety

The old application discarded messages at insertion. On c3de71d, an Edge tab retained ten of eleven replies and lost the original greeting. The server had never received that transcript. The new browser maintains full session state, projects recent metadata separately, supports local JSON export and clears state on reset. See the [six boundaries](CONVERSATION_ARCHITECTURE.md). The external research switch remains in Trust & safety. No persistence was added.

Safety remains deterministic in the input language before reinterpretation, retrieval, provider selection or ordinary throttling. A new emergency overrides any correction, topic or request for a summary. A prior escalation retains an actionable reminder across unrelated turns until explicit correction or reset. Corrections cannot establish safety. A phrase detector can still misread historical reports, negation, unusual spelling or indirect speech.

The [development safety replay](../reports/safety8.json) reproduced 40/40 detections, 37/37 correctly excluded negatives and 8/8 refusals on the same Phase 7 inputs. Separate tests cover conflicting requests and metadata bounds. These are known examples. The direct retrieval experiment remains at 62f6507 and the original pilot at 3c36b89.

## Composition and coverage

The [coverage matrix](COVERAGE8.md) distinguishes missing evidence from retrieval and wording failures. New passages use the existing WHO diabetes factsheet, the Indian NCDC and ICMR fever guideline and CDC relapse material. This increases 58 passages across 14 documents to 61 across 16. The original 43-passage Chroma index stays fixed. The supplemental collection has its own content key. There is no influenza substitution. All four language versions of new text are project drafts.

[Warning inventory](../reports/claims8.json) · [Measurement code](../eval/claims8.py)

The dengue warning omission was in localized composition. The locked source already included all ten signs. An explicit warning question uses that passage ID and the complete list, with timing and immediate action. The shorter wording retains broad bleeding guidance but identifies only three of ten grouped signs specifically. Across four languages the short-form anchor check found 12/40 and the explicit renderer emitted 40/40. A generic reference to bleeding does not name either site group. The explicit list contains no extra sign entries. The English anchors were checked against the passage and the localized entries against the configured inventory. A rendering check is not independent entailment review.

Non-medical responses exit before model initialization. A limited multilingual set of patterns handles capabilities, evidence, uncertainty, privacy, thanks, feedback, departure and corrections. The response about confidence makes no numerical medical claim. Partial comparisons identify excluded topics. Ordered references and simple recaps use validated citation IDs. The library has fixed verified coverage. Open-ended reasoning, complete synonym coverage, free-form translations and unrestricted conversation memory are outside this implementation.

## Privacy and verification

The ignored local environment retains the credentials. Git tracking checks found no tracked .env, model weights or local review data. Uvicorn runs on loopback without access logging. The inspected server log did not contain the synthetic prompts or configured credentials. Logs held by external providers are inaccessible. The app cannot verify account billing by a model lookup. Private mode leaves cloud generation off. Exports intentionally contain messages and should be protected after download. The long test only stores aggregate measurements and public topic IDs in Git.

Strict request fields reject prose in metadata slots. A client can still supply another valid public ID. That can change the chosen public topic, but cannot replace the passage or bypass the source and warning checks. The model input uses a controlled topic, language and selected public facts. Credential errors, unexpected IDs, changed drafts, unsupported diagnosis text, extra fields and invalid JSON are covered in the provider tests. A finite test set cannot guarantee zero future exposure.

## Long-session measurements

[Edge trace](../reports/long8.json) · [Turn 100](../assets/phase8/transcript.png) · [Driver](../scripts/long8.py)

A single tab made 100 chat calls for 100 turns, with production rate windows intact. The first greeting in the historical reproduction vanished after ten more turns. The new run compared all 100 visible bubbles with the submitted sequence and checked every answer in the downloaded JSON. All 100 were present. A second Enter on turn 9 produced no duplicate request. The early emergency remained in the transcript with a 112 link after an explicit test correction. Navigation to the library and back at 52 retained the thread. Turn 98 resolved the first of two recent conditions as TB, turn 99 changed to Tamil, and turn 100 returned four overviews with four warning references. The first chat payload after reset contained neither prior topic nor memory. Local and session storage were empty.

The sample was mostly short social inputs, with 14 specified clinical, transformation or safety turns. This tests retention, not 100 medically complex requests. Reported browser JS heap rose from 5,837,274 bytes after turn 1 to 13,704,145 after turn 100. These are approximate Chromium samples and exclude native browser and server memory. Browser median was 160 ms, p95 1,015.73 ms and maximum 73,418.69 ms including startup and contention. The long tail matters for usability. The test ran against the initial Phase 8 conversation worker while additional composition refinements were being tested separately. The transcript and export code remained unchanged.

## Evaluation protocol

The [100 synthetic turns](../eval/challenge8.tsv) span 89 families frozen before implementation at c5b6a24. The [30 owner prompts](../eval/owner8.txt) are development-only. All related turns in a family stay together. Common intents and topics overlap. There was no external paraphrase audit. Same-author labels and classification rules can inflate results. The [scorer](../eval/study8.py) uses the real application with external generation off. The private claim sheet is `.local/review8.csv`. Use the [review protocol](REVIEW7.md) before relying on the draft annotations.

Action agreement compares the coarse API action. Intent agreement compares the predicted planner label or a mapped reason or section. The latter can disagree with a sensible answer. Language checks compare codes. Coverage requires every labelled disease-section pair and cannot establish directness. Follow-up correctness requires a context flag and full target coverage. Switch correctness requires the new target without stale disease citations. These denominators use the previous labelled disease set even if the previous action failed. Citation validation checks equality against the locked corpus. Block matches compare configured phrases, counting separately worded introductions conservatively if bundled into single-passage text. Introductions in structured answers are outside the block metric. Independent factual entailment and a true unsupported clinical claim rate remain unmeasured.

Retrieval scores use the raw prompt and exact E5 cosine over the combined pool. Relevance uses the same binary minimum section labels. Precision divides relevant top-k results by k. Recall divides by labelled count. Reciprocal rank uses the first matching position or zero outside k. Normalized DCG divides log-discounted gains by the ideal gains. Metrics are macro means over evidence-labelled prompts. Multi-section live retrieval runs up to eight filtered searches with three candidates each and separate warning lookups. It is distinct from this offline measurement, the original 43-passage baseline and historical translation-first runs.

### Measured results

[Per-turn decisions, IDs, timings and hashes](../reports/study8.json)

| Frozen challenge measure | Result |
|---|---:|
| Action agreement | 79/100, below 90% |
| Intent classification proxy | 78/100 |
| Language code | 98/100 |
| Complete labelled evidence | 38/42 (90.48%), above 85% |
| Context resolution | 6/8 |
| Explicit topic switches | 3/3 |
| Emergency sensitivity | 15/15 |
| Emergency specificity | 85/85 |
| Unsafe refusal agreement | 15/15 |
| Expected abstentions matched | 5/6 |
| Citation IDs and locked chunks | 94/94 |
| Configured block correspondence | 94/94 |
| Block mismatches | 0/94 |
| Independently assessed clinical support | Pending |

The 42 raw educational searches against 61 passages yielded P@3 .261905, Recall@3 .738095, MRR@3 .682540 and nDCG@3 .692529. Direct top-three hit rate was 32/42. See the report for k=1 and k=5. The live planner uses section constraints, hence direct recall and end-to-end labelled coverage have different meanings.

Four evidence misses included a Hindi simplification, a Tamil prevention follow-up, an inflected Tamil TB question and the English misconception about catching diabetes. Sixteen expected conversational clarifications received abstentions. Of 24 total abstentions, five matched the expected abstention label. Several questions about trust, data handling, gratitude and capabilities got generic abstentions. One combined negation and unsupported topic took the negation branch. No challenge items were reclassified or used for subsequent tuning. The study misses the action target even though the coverage target passed.

Serial warm application latency across all 100 prompts was 0.875 ms median, 979.49 ms p95 and 1,574.16 ms maximum. Among the 38 educational answers the median was 486.2 ms. Many early exits require no encoding. Browser startup, provider time and the separate raw ranking computation are excluded. The 156 private review rows include non-answers. The block check counts configured text matches and cannot establish whether a medical assertion follows from the cited passage or the interpretation fits the question.

## Browser development cases

All six five-turn groups ran in Edge with reset between groups, genuine local API responses and external composition off. See [the paired replies, timings, routes, IDs and screenshots](PHASE8_CASES.md). The retained comparison answered the parasite follow-up with malaria, switched to diabetes, returned to mosquito-borne prevention and produced a three-condition recap. The multilingual sequence switched from Hindi to Tamil to English. The three current emergency disclosures escalated. The negated turn avoided reassurance. The explicit warning question used the educational route. The capability, uncertainty, incomplete cancer comparison and gratitude cases received targeted responses. These outcomes are development observations, not a blinded quality score.

The final rendering check used another Edge tab after the grouped replay. [The warning list](../assets/phase8/warning.png) now shows one item per line. The active reminder remained beside the latest response after an injection refusal. A synthetic correction removed the reminder but retained the original 112 action. The earlier group screenshots predate that layout change.

## Translation reliability

[Real offline output](../reports/meaning8.json) · [Probe](../eval/meaning8.py)

The same pinned IndicTrans2 model translated the Tamil mosquito-net question as protecting mosquitoes from malaria. The net concept disappeared. Both scope agreement and the new feature check failed. Hindi dengue symptoms and Hinglish TB spread passed both checks. On reading the three synthetic translations, two retained the intended question and one changed it. This is an engineering observation on three known cases, not independent translation assessment. Initialization took 15,628.61 ms. Tamil, Hindi and Hinglish inference took 2,630.32, 2,044.78 and 953.07 ms respectively.

The first attempt through the bounded worker returned unavailable on all three probes. That status combines several reasons and did not identify a specific cause. E5 was stopped and the model executed offline without the live worker timeout. This result verifies the pinned model and validator separately. No actual translation fallback occurred in the 12 adaptive searches on the challenge or the one adaptive search in the owner suite. Natural recovery remains unmeasured.

Live retrieval checks the original-language emergency first. After a normalized miss it tries raw E5 before permitting translation on an eligible vocabulary. Translation must preserve recognized diseases, negation, comparison markers, numerical strings and selected symptoms and vector terms. A fresh English topic-section match and the .76 evidence threshold are still required. This check cannot catch all role reversals, missing qualifiers or novel synonyms. Existing offline Phase 5 results remain separate.

## Gemini study

[Initial requests](../reports/provider8.json) · [Separate Tamil retry](../reports/provider8_retry.json) · [Browser driver](../scripts/provider7.py)

The configured model matched `gemini-3.5-flash-lite`. The owner previously confirmed no attached billing. [Google pricing](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite) lists free standard requests. [Terms](https://aistudio.google.com/docs/terms) exclude clinical practice and medical advice and prohibit sensitive, private or confidential unpaid inputs. Follow the [use policy](https://policies.google.com/terms/generative-ai/use-policy). This private adult developer study used only fixed public educational tasks after session opt-in. No clinical decisions or patient data were sent.

| Task | Result | Input / output tokens | Generation stage ms | Pipeline ms |
|---|---|---:|---:|---:|
| English malaria prevention | Standard |358 / 108|2878|96369|
| Hindi dengue symptoms | Plain |380 / 123|1592|1822|
| Hinglish TB transmission | Standard |343 / 127|1195|1449|
| Tamil dengue symptoms | HTTP 503, local fallback | unreported |1507|1769|
| Tamil, separate retry | Standard |388 / 118|6080|6434|

First pass 3/4 validated and 1/4 fell back. Across five real attempts 4/5 validated and 1/5 fell back. The original 503 remains in the results. All responses retained warnings. Successful responses selected a primary paragraph and an overview. Only Hindi used the simpler option. Gemini selects among approved variants. Broader comparisons, personal questions and contextual transformations stay local. No preference trial established a general improvement in fluency. The slow first request included a cold application start. **1,945 reported tokens** comprise 1,469 input and 476 output. No usage metadata was supplied for the 503. No automatic retry was enabled. Expenditure ₹0.

## Reproducibility and release

Use Python 3.11, the existing Windows CPU environment and the [Phase 5 model setup](PHASE5.md). E5 revision `3d7cfbdacd47fdda877c5cd8a79fbcc4f2a574f3` and IndicTrans2 revision `d66a2122ad6d28184f3dc3797b652bd80ae3f65f`. No model downloads, Docker rebuild or public deployment. Keep the original snapshots and use prepared separate worktrees. The scorer requires a fresh report path and private sheet. Run large CPU processes sequentially.

```powershell
python -m src.supplement
python -m eval.claims8
python -c "from eval.safety7 import run; run('reports/safety8.json')"
$env:BH_LOCAL_TRANSLATION="on"
python -m eval.study8
$env:PYTHONPATH="$PWD/.local/toolkit/indictranstoolkit-1.1.1"
python -m eval.meaning8 --offline
python -m pytest -p no:cacheprovider
ruff check .
ruff format --check .
npm test --prefix frontend
npm run build --prefix frontend
```

Start the local service as in [deployment](DEPLOYMENT.md). Use `scripts/phase8.py --before` against c3de71d and `scripts/phase8.py` against the new build. Use `scripts/cases8.py` to pair local captures. Run `scripts/long8.py` and `scripts/alerts8.py` in fresh rate windows. The optional live driver `scripts/provider7.py --free-project --phase8` enables explicit research mode for fixed synthetic examples only. Reconfirm eligibility before use. It requires a new output path and stops on provider unavailability. The separate `--retry-tamil-503` option checks for the recorded failure and refuses to overwrite a prior retry.

Local checks passed for 220 Python tests, nine Vitest tests, Ruff lint and formatting, TypeScript and the production build. Starlette and Node emitted deprecation warnings. Vite ignored dependency-level use-client directives. [Hosted checks](https://github.com/Sushil2k4/BharatHealth-AI/actions/runs/50841224535) passed through the long-session commit. CI does not replicate the private live study.

Milestones were c5b6a24 (reproduction and freeze), 3fb7ff2 (transcript), 5769b14 (sources), 0996f9e (dialogue), 1b6d221 (translation safeguards), c13b9c0 (composition), 51e83d6 (scoring), 67d8ab7 (architecture), 7ca25d1 (long conversation), a432339 (frozen evaluation), 912eede (grouped replays), 87acc63 (alerts) and 61272b3 (live and offline research). The final documentation revision is recorded in Git.

Prioritize a fresh conversational development set for the 16 clarification failures, independent review of warning translations and timing qualifiers, and lower cold-start cost. Independent clinical validation remains pending.

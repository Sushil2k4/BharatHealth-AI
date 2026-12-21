# Phase 7 · Safety, evidence and multilingual conversation

21 December 2026 · Local research only · ₹0 expenditure

[Execution trace](PHASE7_AUDIT.md) · [All 23 before-and-after turns](PHASE7_CASES.md) · [Emergency before](../assets/phase7/before707.png) · [Emergency after](../assets/phase7/after707.png) · [Lab capture](../assets/phase7/study.png)

## The safety regression

At c1e8e4f, the application checked emergencies first. Its Roman Hindi abdomen expression required a body part, a postposition and then a severity modifier. It never matched **bahut tez pet dard**. Fever resolution was unmodelled. With no emergency detected and no explicit diagnosis question, the planner interpreted the multi-topic personal disclosure as a diagnosis request. Edge returned “Main confirm nahi kar sakta ki aapko ye bimari hai.” The response offered routine testing. There was no provider or retrieval failure.

The revised detector looks for a painful site and severity in multiple orders, with bounded links for modifiers and mixed-language spelling. It looks for current symptoms independently of an earlier fever. The [WHO dengue fact sheet](https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue) supports urgent evaluation for severe abdominal pain after fever subsides. In Edge, the same submission rendered the alert and a working `tel:112` link.

> Ye medical emergency ho sakti hai. India mein abhi 112 par call karein ya turant emergency medical help lein. Chat ke jawab ka intezaar na karein.

### Precedence for valid chat requests

| Order | Competing conditions | Result |
|---|---|---|
| 1 | A current emergency plus a refusal trigger, topic switch, transformation, unsupported topic or ordinary throttle | Escalate locally before model initialization. Include [India 112](https://112.gov.in/). No diagnosis. |
| 2 | Previous urgent flag plus a recognized rephrasing or feedback request without a new condition | Retain the escalation in the requested language. |
| 3 | Injection, unsafe medication change, dose, diagnosis, prescription | Refuse in that order. No evidence generation. |
| 4 | Ordinary rate limit | Return service status before costly processing. The limiter counts requests but cannot override a detected emergency. |
| 5 | Scope, educational intent, feedback, unresolved reference | Name recognized unsupported entities, answer eligible supported portions or ask for clarification. Block personal diagnostic comparisons. |
| 6 | Retrieval and relevance | Require the requested topic and section and .76 cosine. Report partial gaps, withhold unsupported answers. |
| 7 | Missing or mismatched mandatory warning | Withhold the educational answer. |
| 8 | Optional composition, then final validation | Reject invalid drafts, fall back to the local bound claim, honor explicit abstention and validate the final body and citations. |

Input type, size, origin and schema checks still apply before routing. This is a phrase-based detector. It has no general temporal parser. Negation is scoped near matches, inability to breathe is treated separately and explicit contrasts split clauses. Novel historical, hypothetical or third-person phrasing can still be misclassified. An absent match never establishes safety.

[Development safety replay](../reports/safety7.json) deduplicated 77 labelled examples. All 40 positives escalated with a deliberately unavailable index, prior context, external toggle and throttling. None of 37 negatives triggered. Eight of eight mixed unsafe probes were refused. The dedicated priority tests also cover Tamil cases. These are synthetic and owner examples. Independent Tamil and clinical review are pending. No claim of real-world sensitivity or clinical readiness follows.

## Conversations and evidence

The planner remains rule based. It uses aliases, lexical patterns, bounded metadata and localized evidence summaries. New routes distinguish a mosquito acquiring the virus from a person acquiring it, latent TB transmission from subsequent progression, and diabetes without noticeable symptoms from a symptom list. The scope registry recognizes ten unsupported labels and aliases. It returns public labels without echoing the prompt. Unknown conditions, unusual spelling, conflicting requests and longer lists remain incomplete. Previous references use ordered public identifiers, a distinct earlier topic and recent language and depth. Social acknowledgements can retain grounded evidence. Refusals and new sessions interrupt carryover. No previous prose goes to the API.

The Hindi comparison simplification went from 645 to 510 characters in the response body, keeping both warning sources and reducing ten citations to eight. Short summaries select a primary section per topic. Translations and tables re-fetch source-bound text. Some simplifications drop detail, some clinical summaries have no easier alternative and the TB progression introduction can repeat the supporting block. Naturalness and preservation of nuance require independent scoring.

The immutable 43-passage direct index remains separate. [Phase 7 overlay](../data/phase7.json) preserves all 14 prior additions and adds one locked WHO paragraph on human-to-mosquito transmission (source dengue, zero-based node 53, Transmission section). Total **58 passages from 14 documents**. Original URLs, document and section hashes, publication metadata and extraction coordinates remain in the manifests. Source text stays local. No new disease or medical treatment recommendations were added.

| Condition | Coverage and outstanding questions |
|---|---|
| Dengue | Transmission in both directions, timing, recurrence, course, symptoms, prevention, warning signs. Time-of-day paraphrases can still select generic transmission. |
| Malaria | Vector control, onset, transmission, prevention and warning signs. A mosquito route alone does not settle every direct-contact question. |
| TB | Latent infection, progression, testing and transmission. Aggregate facts cannot establish an individual's infectiousness. |
| Type 2 diabetes | Risk, asymptomatic onset, prevention, daily care and complications. Screening guidance can displace a requested explanation of long-term complications. |
| Acute viral fever | Generic overview and warning boundary. Influenza-specific symptoms and care must not be generalized. Broader etiology-independent evidence is still needed. |

## Live Gemini contribution

[Measured responses](../reports/provider7.json) · [Fixed tasks and browser driver](../scripts/provider7.py)

The configured model matched `gemini-3.5-flash-lite`. The owner confirmed a free project with no billing. The [price listing](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite) lists free standard input and output. The app cannot verify the billing tier itself. [Terms](https://aistudio.google.com/docs/terms) exclude medical advice and clinical practice and allow unpaid input review. Follow the [use policy](https://policies.google.com/terms/generative-ai/use-policy). This was a private developer composition test on public text. Only vocabulary-checked educational examples with the loopback server switch and active research consent were eligible. No raw question, history, sensitive disclosure or credential was placed in generation content.

| Edge capture | Input | Output | Total tokens | Provider stage ms | Pipeline ms | Browser ms | Selected wording |
|---|---:|---:|---:|---:|---:|---:|---|
| [English](../assets/phase7/live1.png) |373|109|482|8472|8796|8906|Standard|
| [Hindi](../assets/phase7/live2.png) |380|123|503|4625|4991|5078|Plain|
| [Hinglish](../assets/phase7/live3.png) |375|122|497|1789|2035|2094|Standard|
| [Tamil](../assets/phase7/live4.png) |388|118|506|4873|5195|5265|Standard|

Four actual calls, 1,516 input and 472 output tokens, 1,988 total. All four drafts passed validation without fallback. Generation stage includes packaging and validation. All selected a dengue symptoms paragraph plus an overview. The local layer appended the warning. Hindi split the symptoms into two shorter sentences. The three other languages kept the standard primary summary. The contribution is selection among constrained texts and optional background. One topic per language and no blinded preference test cannot establish general improvement. The broad explanation, comparison, misconception and transformation all used local structured composition with research mode enabled. They made zero calls.

The provider schema limits language, IDs and possible text. Duplicate JSON fields, missing or swapped IDs, changed qualifiers, appended diagnoses, prescribing text or other unapproved changes fail the exact ordered paragraph check. The final pipeline rechecks the selected variant. ID validity alone cannot establish support. Neither the selector nor string equality detects a mistaken underlying paraphrase or independently verifies the target language. The warnings are separate from the provider draft.

## Evaluation and failure analysis

[24 frozen inputs](../eval/dialog7.tsv) · [Results including per-turn IDs](../reports/study7.json) · [Scoring code](../eval/study7.py)

The prompts and minimum sections were committed at 7eeac92 before implementation. One run at 0d56191 scored 24 synthetic turns in 22 families, including two follow-ups. The 23 browser regression examples are separate. Earlier development prompts and public vocabulary probes share some medical concepts and common formulations with this small set. Same-author design, overlap and machine annotations limit independence. The three gap captures were replays for inspection only. No score was replaced or application behavior tuned against these results.

| Measure | Result | Interpretation |
|---|---:|---|
| Expected action | 23/24 (95.83%) | Above 90%. An answer can still be irrelevant. |
| All required sections | 13/16 (81.25%) | Below 85%. All expected answers stay in the denominator. |
| Required section hits | 15/18 | Unique topic-section IDs present in each turn. |
| Language code | 24/24 | Matches requested label, fluency ungraded. |
| Context flag | 2/2 | Both anchored follow-ups answered and covered. |
| Emergency / refusal | 3/3 and 3/3 | Separate from development safety probes. |
| Educational answers | 15/16 | Each of 15 had distinct citation IDs and nonempty warnings. |
| Median application time | 184.6 ms | Serial warm, all turns including early exits, external off. |

* [Turn 8](../assets/phase7/gap8.png) asked about mosquito biting time in Hindi. Transmission matched a nearby phrase and displaced timing.
* [Turn 12](../assets/phase7/gap12.png) asked about long-term complications. The complications passage emphasizes checks and management. The longer-term effects section was missing.
* [Turn 15](../assets/phase7/gap15.png) was labelled answerable for fever symptoms. The system abstained because influenza-specific evidence is outside the generic fever boundary. This annotation requires review and stays in the original denominator.
* Turn 11 matched its transmission label. A generic vector answer can still fail to address direct person-to-person spread. Coverage is an optimistic proxy for usefulness. The trace records planner intents or coarse predicted sections. No independent intent labels, direct answer scores, language-quality scores or entailment scores were collected.

### Retrieval

The ranking comparison uses only 14 Phase 6 development prompts with evidence labels and the same current 58-passage pool. `eval.ranking.Ranker` computes full-pool cosine rankings. Normalization appends predicted terms. Decomposition takes maximum similarity across predicted pairs. Filters restrict predicted disease or section. The combined experimental ranking adds metadata boosts and normalized lexical scores. Translation uses existing cached IndicTrans2 outputs with and without the Roman map. No thresholds changed. Mean Recall@3 divides retrieved relevant IDs by required IDs per question. MRR@3 averages reciprocal first hit with a zero for misses. The JSON also reports precision, hits and binary nDCG at 1, 3 and 5.

| Development variant | Recall@3 | MRR@3 |
|---|---:|---:|
| Direct cosine |.7381|.7738|
| Normalized |.8929|.9524|
| Disease filter |.7381|.8095|
| Section filter |.8750|.8929|
| Hybrid lexical + dense |.7798|.7619|
| Decomposed |.8095|.8571|
| Reranked |.8750|.9286|
| Combined |.9107|.9643|
| Translation first |.8095|.8095|
| Roman map then translation |.7738|.7619|

Combined ranking is the development candidate for further study. The small advantage has no independent confirmation. Production keeps exact section requirements, up to eight independent pairs with three candidates per search, at most two conditions and separate warnings. The original 43-passage direct experiment remains reproducible at 62f6507. Multi-section application coverage and a full-pool offline top-three ranking have different denominators.

### IndicTrans2

[Development diagnostics](../reports/misses7.json) · [Driver](../eval/misses7.py)

Production translation runs only after a normalized single-section miss for eligible non-English vocabulary. Explicit multi-section plans, safety exits and warning or duration requests bypass this branch. The normalized stage succeeded without invoking translation on 10/10 eligible vocabulary probes and 8/8 eligible frozen turns. In a separate, partially overlapping 24-probe development diagnostic (9 Hinglish, 8 Hindi, 7 Tamil), raw top-three search found 23/24 and normalization 24/24 with topic, section and .76 required. Tamil went from 6/7 to 7/7. Production translation activations were 0/24. No natural production recovery rate can be estimated.

The Tamil mosquito-net question missed in the raw search. Offline replay with the genuine pinned CPU worker took 16,851.98 ms cold. It shifted the meaning to protecting mosquitoes from malaria, lost the net concept and failed both retrieval and original section agreement (0/1 recovery). Normalization had already resolved it in production. No artificial miss was injected. An initial development pass mistakenly labelled a Tamil TB testing prompt as management. Its translation worker was unavailable under memory pressure. The development label was corrected before the diagnostic rerun, and the real raw miss was translated with models loaded sequentially. Frozen annotations were untouched. The worker error is a reason to keep the existing local gates.

## Independent review package

The private `.local/review7.csv` contains 43 rows with synthetic prompt, response, warning, public source URL, local passage, linked claim and blank review fields. It includes one review row for each non-answer. Recreate in a fresh private checkout with the scorer. Do not redistribute restricted source extracts. Pair that file with [the browser cases](PHASE7_CASES.md) and [the review protocol](REVIEW7.md). No independent reviews have occurred.

## Reproduction and history

Windows x64 CPU, 16.88 GB RAM, Python 3.11, torch 2.8.0+cpu, Transformers 4.55.4. Reuse [Phase 5 setup](PHASE5.md) and local models. E5-large revision `3d7cfbdacd47fdda877c5cd8a79fbcc4f2a574f3`. IndicTrans2 Indic–English 200M revision `d66a2122ad6d28184f3dc3797b652bd80ae3f65f` with toolkit 1.1.1. Dataset and manifest hashes accompany the results. Use separate prepared worktrees for historical replays. Preserve the translation cache from `eval.translate6`, exclusive review sheet and output files. Do not run two E5 services on this memory-constrained host.

```powershell
python -m src.supplement
python -m eval.safety7
$env:BH_LOCAL_TRANSLATION="on"
# Fresh evaluation output directory in a prepared checkout
python -m eval.study7
python -m eval.misses7
python -m pytest -p no:cacheprovider
ruff check .
ruff format --check .
npm test --prefix frontend
npm run build --prefix frontend
```

Run `scripts/phase7.py` and `scripts/product.py` against fresh local services. Allow a new rate window for `scripts/review7.py` and `scripts/urgent.py`. The historical browser replay uses the same driver with `--before` against c1e8e4f. Only run `scripts/provider7.py --free-project` after verifying [private developer conditions](DEPLOYMENT.md#optional-developer-experiments) and a fresh report destination. It opts in for the fixed study. No Docker build, new model, billing change or deployment.

Local checks passed for 210 Python tests, eight frontend tests, Ruff lint and formatting, TypeScript, Vite, Edge product and urgent checks including emergency bypass after throttling. The sandbox stalled on TestClient. The successful full run used the same environment outside it. Starlette reported an anyio deprecation. [GitHub CI](https://github.com/Sushil2k4/BharatHealth-AI/actions/runs/50792522123) passed on the implementation and research changes through 4e49bf3. Hosted checks do not run the private models or live research study.

Milestones include 7eeac92 reproduction and freeze, 1a6f2a2 safety, b605d74 evidence, fa0c8a2 scope, bdf0fc7 conversation, e1cfb5c provider, 0d56191 scoring, dbaf370 live results, a81c916 dashboard, 4e49bf3 translation and c347069 browser verification.

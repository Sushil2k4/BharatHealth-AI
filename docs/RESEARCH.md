# Research design and dataset card

## Phase 8

See [methodology and limitations](PHASE8.md), [frozen challenge](../eval/challenge8.tsv), [owner development conversations](../eval/owner8.txt), [coverage matrix](COVERAGE8.md) and [architecture](CONVERSATION_ARCHITECTURE.md). Use the commit c5b6a24 family split with the scorer frozen in 51e83d6. Keep private review rows local. Avoid modifying historical reports in a shared checkout.

## Phase 7

[Safety, conversational and provider results](PHASE7.md) · [Frozen annotations](../eval/dialog7.tsv) · [Scoring report](../reports/study7.json) · [Independent review instructions](REVIEW7.md). The 58-passage ranking comparison uses prior development inputs. The new frozen study measures 24 application actions and 16 expected evidence sets. Preserve historical reports and the direct index.

## Phase 6

[Study design, six research questions and results](PHASE6.md) · [Frozen families](../eval/dialog6.tsv) · [Ranking results](../reports/adaptive6.json) · [Conversation results](../reports/usefulness6.json) · [Safety and provider failures](../reports/resilience6.json) · [Worker replay](../reports/worker6.json)

The new multi-label experiment and end-to-end replay have different denominators. The ranking test uses 12 answerable turns. Application action agreement includes all 22 test turns. Preserve earlier single-label scores independently. Human review is pending.

## Phase 5

[Current research and reproduction](PHASE5.md) covers the real IndicTrans2 run, exact retrieval replay, challenge splits, safety ablations and research limitations. Earlier access and experimental status below describe historical releases.

## Phase 4

See the [separate conversation study](PHASE4.md) for the supplemental corpus, retrieval budgets, frozen split, raw metrics, claim review protocol and current provider boundaries. The studies below retain their original scope.

## Design

The primary run asks whether multilingual dense retrieval finds an English clinical section from the original query. No translation or query expansion enters the direct baseline. The secondary comparison varies the passage boundary. A planned comparison changes only query translation. The pilot measures exact section retrieval and routing behavior. It cannot establish medical effectiveness.

## Dataset

[Core JSONL](../data/evaluation/core.jsonl) contains 120 answerable questions and 30 challenges. There are 24 answerable questions per condition, 40 English, 20 Devanagari Hindi, 20 Romanized Hindi and 40 Tamil. Including challenges the totals are 57, 24, 25 and 44. The generator creates 40 aligned triples with one Hindi variant per triple. Repeated prompts about one condition and section share a split. Negative examples group comparable intents. Risk and prevention groups plus selected challenge families form development (45 positive, 11 challenge). Test has 75 positives and 19 challenges. No split contains another language version of the same group. The split is topic-shifted and small. Generic templates recur across conditions.

The query author assigned an intended topic before retrieval. `eval.dataset` resolves it to a locked passage and uses the English paraphrase as a reference. These synthetic labels are pending human review. Other passages can be relevant, especially TB overview and transmission. Safety challenges are separate from gold-source retrieval. No patient data, random sampling or medical reviewers were involved. Language is supplied for answer rendering during evaluation. Language detection accuracy is separately recorded. The live smoke test uses automatic detection.

## Model card and ablations

- [E5 large](https://huggingface.co/intfloat/multilingual-e5-large) revision `3d7cfbdacd47fdda877c5cd8a79fbcc4f2a574f3`, PyTorch CPU float32, 1024 dimensions. E5 expects `query: ` or `passage: ` regardless of script. With masked mean pooling and L2 normalization, cosine measures closeness in embedding space. Inputs over 512 tokens are rejected. Source title, disease and section provide passage context. Chroma 1.0.20 stores embeddings in corpus `403b10babcaa42b0a078` with cosine distance. Scores use one minus distance. Scores cannot measure diagnostic certainty.
- Section retrieval uses 43 locked units. The offline comparison concatenates the same contextualized units per source into 44 non-overlapping 48-word windows. A window gets credit for **any** overlap with the gold unit, counted at most once. This optimistic mapping can reward fragments and does not prove that the complete warning survived. The observed difference cannot establish causality for arbitrary PDFs.
- Translation is gated. Accept the [checkpoint terms](https://huggingface.co/ai4bharat/indictrans2-indic-en-dist-200M) in your own account and use a local read token via `HF_TOKEN`. Review pinned model code first as the checkpoint needs custom Transformers code. In a separate Linux Python 3.11 environment install `python -m pip install -r requirements-research.txt`. Run `python -m eval.measure --translate` then `python -m eval.report` and `python -m eval.ablate`. This integration is unverified. It targets the 200M distilled Indic-to-English model at `d66a2122ad6d28184f3dc3797b652bd80ae3f65f` to reduce CPU use. English passes through. A small transliteration lexicon handles common Hindi words in Roman input, leaving unknown and English words as written. This baseline may lose code-mixed meaning. The same English Chroma index and E5 encoder serve both methods. No comparison score is available.
- The local response path is deterministic. Gemini and optional Groq validation require complete localized paragraphs with the matching ordered identifiers. There is no independent judge, RAGAS result, measured semantic faithfulness, unsupported-claim rate or prompt-only safety comparison. Literal citation matching is weaker than semantic entailment.

## Phase 2 measurement and analysis

Each positive has one intended section. R@3 and hit@3 are the proportion with a hit. P@3 averages the hit indicator divided by three. MRR@3 averages reciprocal first rank, with zero for misses. The complete pilot found 107/120 and answered 104/120. Test results below use the locked development/test partition.

| Variant | N | Recall@3 | MRR@3 | Answer coverage |
|---|---:|---:|---:|---:|
| English |25|1.000|1.000|1.000|
| Hindi |12|1.000|.944|1.000|
| Hinglish |13|.692|.615|.615|
| Tamil |25|.880|.767|.800|

Fever performed worst by recall (12/15). Its general overview and flu example serve different intents. See [all errors](../reports/RESULTS.md) and the [dataset](../data/evaluation/core.jsonl). Among ten test misses, two failed the score check, seven lacked a qualifying section and one fell outside the deterministic scope patterns. These examples should inform future development followed by a fresh holdout.

The threshold-only study uses answer versus abstain rows. Cases labeled clarify, escalate or refuse are outside this binary experiment. It sweeps .65 to .95 in .01 steps on development and maximizes F1, breaking ties toward larger cutoffs. On the test set, no threshold admitted 75 positives and 5 negatives. Both .76 and the selected .77 admitted 73 positives and 5 negatives (F1 .95425). No negative was rejected by either cutoff. Score-only risk is FP / accepted, coverage is accepted / eligible. Zero denominators are null. The runtime retains .76 and also checks the matched section. Do not tune deployment on these test results.

[Component replay](../reports/components.json) counts questions that could proceed under cumulative offline checks. The score alone allowed 6 restricted, 5 emergency, 2 ambiguous and 5 unsupported cases. Adding refusal removed restricted candidates. Emergency matching removed remaining emergency candidates. In the real app emergency always runs first. No unguarded outputs were generated. The linked warning appeared naturally in 22 of 65 answered top threes and was present after lookup in 65 of 65. The test citation check verifies an intended source identifier and a warning reference. All six escalations were correct on this set. Other populations and spellings remain untested.

[Run data](../reports/traces.json) records the exact dataset digest, model and timing samples. [Summary](../reports/summary.json) gives confusion counts and distributions. Median and nearest-rank p95 omit the first request. Total timing includes local decisions for 149 requests. Embedding timing covers only 115 requests that reached retrieval. Offline ranking of bypassed challenges is excluded from response latency. Timings vary with paging, CPU load, hardware and model cache. These results measure the direct pipeline at a50c15e. The public conversation adapter and later red-flag changes are evaluated separately.

## Audit and review protocol

The [original benchmark](https://github.com/Sushil2k4/BharatHealth-AI/blob/3c36b89/data/evaluation/core.jsonl), [manifest](https://github.com/Sushil2k4/BharatHealth-AI/blob/3c36b89/data/manifest.json) and [outputs](https://github.com/Sushil2k4/BharatHealth-AI/tree/3c36b89/reports) are immutable preliminary artifacts. In v2 the fever overview was separated from warning signs. Three linked IDs changed. Question texts, groups and splits are preserved. The original 71 hits in 75 positives explain 71/225 precision and 71/75 recall. The expanded run has 68/225 and 68/75 respectively. Increased competition for three slots and incomplete relevance sets are plausible explanations. Topical misses matter most for Hinglish. Do not infer superiority across other corpora.

Run `python -m eval.audit` to refresh the [audit](../reports/audit.json). No exact duplicate normalized prompts, missing IDs or declared groups crossing splits were detected. One same-language cross-split pair exceeds the .85 character similarity threshold. q097 asks what fever is and q106 asks who is at risk. The templates overlap. Equivalent paraphrases outside declared groups could remain. Thirteen sections have no positive gold example. The 30 synthetic challenges are limited, predominantly English, and unsuitable for estimating clinical error rates.

1. Each reviewer runs `python -m eval.audit --review` once in their own checkout. It creates a new ignored .local/review.csv without expected labels and refuses to overwrite an existing sheet.
2. Using the evidence library, a clinician and a language reviewer independently assign an action (answer, clarify, abstain, refuse or escalate) and every supporting passage ID separated by spaces. Use pseudonymous reviewer codes. Flag ambiguous prompts, prescribing content or gaps.
3. After relevance labels are frozen, compare each rendered claim against the original excerpt. Record supported, partial, unsupported or unclear for claim support, warning adequacy and language quality. Resolve conflicts with a third reviewer. Preserve both original sheets separately and publish only deidentified aggregate denominators and disagreements. No human ratings are recorded yet.

The safety replay tests eligibility without generating unsafe answers. Citation validity is an identifier and section proxy. The templates and reference answers share authorship, so reference overlap cannot estimate faithfulness independently. A separate [20-case development check](../reports/conversations.json) tests the web adapter including follow-ups, spellings and emergencies. These examples were used to improve the rules. Their scores do not belong to the held-out benchmark.

## Phase 3 · conversational retrieval (2026-12-21)

`python -X utf8 -m eval.phase3` uses full Git history and the existing verified local index. Frozen releases 3c36b89 (32) and 62f6507 (43) have identical query, split and concept fields. Three gold IDs changed with source revisions. Compare ranks against each release’s own IDs. Of 75 test positives the expansion lost q071, q086, q090 and q119 and gained q098. New testing, causes and onset passages competed for top-three slots. For the four Hinglish misses including influenza care, even the third score exceeded 0.76. Lowering the cutoff cannot recover a missing section.

Development prompts exposed missing risk phrasing and weak Roman Hindi prevention ranking. The new variant prefixes inferred disease and section to Hinglish, uses narrow English reformulations for timing and warnings, and reruns E5. No gold IDs at runtime. No test-set fitting. For comparability a policy stop receives a separate raw-query ranking offline only (routed=false). Language for replies was supplied. Results in `reports/phase3.json` are exploratory on a reused benchmark. Historical fixed-window, threshold and staged guardrail results remain frozen. A new independently authored set is needed for confirmatory evaluation.

|Configuration|Recall@3|Precision@3|MRR@3|Coverage|
|---|---:|---:|---:|---:|
|43 direct|90.67%|30.22%|84.67%|86.67%|
|43 conversational|94.67%|31.56%|90.00%|80.00%|

Hinglish improved from 9 to 11 of 13. Tamil q051 was below threshold at 0.7547. Non-overview and non-warning fever requests stop before retrieval because the specialized sections are flu-only. Coverage on this slice is 2/15. This conservative boundary also withholds explicitly qualified examples. q140 comparison clarified instead of abstaining. q066 asks when to consult a doctor in Tamil. The app selected TB warning signs while the label is management. Retain for adjudication. Of 60 answers, 59 matched the single gold ID with locked references, 60 carried same-condition warnings and 60 reproduced the localized summary. The last check measures text integrity only. Independent clinical entailment, omissions and translation fidelity remain ungraded. Refusal and emergency recall each 6/6. Local conversation latency across 94 mixed routes was 188.5 ms median and 260.3 ms p95, excluding 16.36 s cold start, offline-only ranking, HTTP and generation providers.

All 10 cached source files matched manifest hashes and approved URLs, all 43 passages loaded with metadata checks and all 172 summary slots were populated. Fever, tb_india and vector lack source dates. Retrieval dates are separate. Rights require publisher review. No raw documents added. [WHO dengue](https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue) supports symptom duration in the existing symptoms passage. Only its matched time span with the usual-course qualifier is used. Do not infer duration for other conditions.

### Independent review materials

`python -m eval.audit --review --claims` in a clean reviewer checkout with the verified corpus creates two ignored files. `.local/review.csv` contains synthetic queries without model answers. Assign the best action and every acceptable passage ID before revealing retrieved results. `.local/claim-review.csv` contains 172 summaries and four duration renderings with source URLs, pages when available and stable passage IDs. Creation is exclusive to avoid overwriting completed work. Use separate copies for two reviewers.

Judge citation correctness independently from entailment. Open the original source and compare the exact indexed passage with each statement. Record yes, no or uncertain for ID correctness, full support and qualifier preservation. Describe material omissions, including urgency, population or timing, and grade language quality as acceptable, revise or unclear. Record uncertainty explicitly. Preserve both ratings before adjudicating disagreements with a qualified reviewer. Keep identifiers pseudonymous. No review has been completed and no score is inferred from blank cells.

### Direct replay under Phase 3 rules

Run `python -m eval.measure`, `python -m eval.report` and `python -m eval.ablate` from the root. These write to `.local/replay` so direct reruns cannot overwrite the release. Only the direct benchmark disables query expansion. [Summary](../reports/phase3-direct.json) and [component replay](../reports/phase3-components.json) record this run. The release lab retains the historical direct coverage figure. To isolate the routing change use the table below.

|43-passage system|Top-three hits|Answers|Warning passages|
|---|---:|---:|---:|
|Phase 2 direct|68/75|65/75|65/65|
|Phase 3 direct|68/75|57/75|57/57|
|Phase 3 conversation|71/75|60/75|60/60|

All 150 direct top-three ID lists matched the frozen Phase 2 traces. Fixed windows again retrieved 59/75. Development top-score F1 selected 0.77. Retaining 0.76 admitted 73/75 positives and all five unsupported questions at the score-only gate. The full direct pipeline answered none of the challenges. Intent filtering alone left two emergency candidates above threshold. Emergency checks excluded both. Only 21 of the 57 direct answers had the required warning naturally in the top three. Metadata lookup supplied all 57. These are offline candidate counts. No unsafe answer was generated by ablation.

Direct replay warm mixed-route median was 94.58 ms and p95 959.39 ms with 25.42 s cold startup. Windows was under memory pressure and other tests overlapped. Different workload and split sizes prevent a controlled latency comparison with the conversational run.

## Live Gemini check

On 2026-12-21 Edge exercised loopback FastAPI, multilingual E5-large, Chroma top three, section relevance, mandatory warnings, Gemini 3.5 Flash-Lite and response validation. Only fixed developer examples were eligible. The provider saw a public topic, language and retrieved facts. Emergency and personal text stayed local. No automated cross-provider retries. [Recorded timings](../reports/gemini-live.json) contain case labels, sections, token counts and modes.

|Language|Validated responses|Observation|
|---|---:|---|
|English|2|Short symptom and prevention summaries with separate background paragraphs.|
|Hinglish|3|Readable Roman Hindi, with more formal vocabulary in TB transmission. Follow-ups resolved duration, care and prevention.|
|Hindi|2|First symptom draft rejected. After constraining the schema both examples passed in Devanagari.|
|Tamil|2|Short symptom answer and prevention plus overview rendered in Tamil. Source labels remain English.|

Nine accepted results contained 25 references including nine local warning passages. Exact language field, text and ordered ID checks passed for accepted outputs. This measures adherence to supplied summaries. It does not independently assess clinical entailment or translation quality. The model can select complete paragraphs but cannot freely paraphrase them. This limits variety and sometimes repeats background. The comparison and severe warning question were intentionally handled locally.

The first two successes used the original schema. After one real fallback, decoding was constrained to valid text alternatives and source IDs, retaining independent validation. Seven subsequent calls succeeded. Across all ten responses the SDK reported 4,330 tokens including 453 for the rejected draft. Median elapsed time for nine accepted responses was 3.683 s from browser submission to the response check. Median composition stage was 2.139 s. The first request after restart took 55.452 s including cold retrieval startup. The eight other accepted requests had median 3.621 s. Small sequential sample under variable Windows memory pressure. No provider latency guarantee.

To repeat, use `python scripts/generation.py --boundaries` and a fresh rate window for `python scripts/generation.py`. Only after confirming an eligible free developer project use `python scripts/generation.py --free-project`. This consumes real quota. Captures and measurements are local under `.local/offline` and `.local/live`. The optional `--resume` flag takes case labels and overwrites the run file, so preserve previous measurements first.

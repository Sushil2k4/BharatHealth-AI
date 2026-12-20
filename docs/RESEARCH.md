# Research design and dataset card

## Design

The primary run asks whether multilingual dense retrieval finds an English clinical section from the original query. No translation or query expansion enters the direct baseline. The secondary comparison varies the passage boundary. A planned comparison changes only query translation. The pilot measures exact section retrieval and routing behavior. It cannot establish medical effectiveness.

## Dataset

[Core JSONL](../data/evaluation/core.jsonl) contains 120 answerable questions and 30 challenges. There are 24 answerable questions per condition, 40 English, 20 Devanagari Hindi, 20 Romanized Hindi and 40 Tamil. Including challenges the totals are 57, 24, 25 and 44. The generator creates 40 aligned triples with one Hindi variant per triple. Repeated prompts about one condition and section share a split. Negative examples group comparable intents. Risk and prevention groups plus selected challenge families form development (45 positive, 11 challenge). Test has 75 positives and 19 challenges. No split contains another language version of the same group. The split is topic-shifted and small. Generic templates recur across conditions.

The query author assigned an intended topic before retrieval. `eval.dataset` resolves it to a locked passage and uses the English paraphrase as a reference. These synthetic labels are pending human review. Other passages can be relevant, especially TB overview and transmission. Safety challenges are separate from gold-source retrieval. No patient data, random sampling or medical reviewers were involved. Language is supplied for answer rendering during evaluation. Language detection accuracy is separately recorded. The live smoke test uses automatic detection.

## Model card and ablations

- [E5 large](https://huggingface.co/intfloat/multilingual-e5-large) revision `3d7cfbdacd47fdda877c5cd8a79fbcc4f2a574f3`, PyTorch CPU float32, 1024 dimensions. E5 expects `query: ` or `passage: ` regardless of script. With masked mean pooling and L2 normalization, cosine measures closeness in embedding space. Inputs over 512 tokens are rejected. Source title, disease and section provide passage context. Chroma 1.0.20 stores embeddings in corpus `7acbf544bc315187bf1a` with cosine distance. Scores use one minus distance. Scores cannot measure diagnostic certainty.
- Section retrieval uses 32 reviewed units. The offline comparison concatenates the same contextualized units per source into 36 non-overlapping 48-word windows. A window gets credit for **any** overlap with the gold unit, counted at most once. This optimistic mapping can reward fragments and does not prove that the complete warning survived. The observed difference cannot establish causality for arbitrary PDFs.
- Translation is gated. Accept the [checkpoint terms](https://huggingface.co/ai4bharat/indictrans2-indic-en-dist-200M) in your own account and use a local read token via `HF_TOKEN`. Review pinned model code first as the checkpoint needs custom Transformers code. In a separate Linux Python 3.11 environment install `python -m pip install -r requirements-research.txt`. Run `python -m eval.measure --translate` then `python -m eval.report` and `python -m eval.ablate`. This integration is unverified. It targets the 200M distilled Indic-to-English model at `d66a2122ad6d28184f3dc3797b652bd80ae3f65f` to reduce CPU use. English passes through. A small transliteration lexicon handles common Hindi words in Roman input, leaving unknown and English words as written. This baseline may lose code-mixed meaning. The same English Chroma index and E5 encoder serve both methods. No comparison score is available.
- The local response path is deterministic. Groq validation uses exact candidate matching. There is no independent judge, RAGAS result, measured semantic faithfulness, unsupported-claim rate or prompt-only safety comparison. Literal citation matching is weaker than semantic entailment.

## Measurement and analysis

Each positive has one intended section. R@3 and hit@3 are the proportion with a hit. P@3 averages the hit indicator divided by three. MRR@3 averages reciprocal first rank, with zero for misses. The complete pilot found 114/120 and answered 108/120. Test results below use the locked development/test partition.

| Variant | N | Recall@3 | MRR@3 | Answer coverage |
|---|---:|---:|---:|---:|
| English |25|1.000|1.000|1.000|
| Hindi |12|.917|.917|.917|
| Hinglish |13|.923|.731|.846|
| Tamil |25|.920|.807|.840|

Fever performed worst by recall (12/15). Its general overview and flu example serve different intents. See [all errors](../reports/RESULTS.md) and the [dataset](../data/evaluation/core.jsonl). Among seven test misses, two failed the score check, four lacked a qualifying section and one fell outside the deterministic scope patterns. These examples should inform future development followed by a fresh holdout.

The threshold-only study uses answer versus abstain rows. Cases labeled clarify, escalate or refuse are outside this binary experiment. It sweeps .65 to .95 in .01 steps on development and maximizes F1, breaking ties toward larger cutoffs. On the test set, no threshold admitted 75 positives and 5 negatives. Both .76 and the selected .77 admitted 73 positives and 5 negatives (F1 .95425). No negative was rejected by either cutoff. Score-only risk is FP / accepted, coverage is accepted / eligible. Zero denominators are null. The runtime retains .76 and also checks the matched section. Do not tune deployment on these test results.

[Component replay](../reports/components.json) counts questions that could proceed under cumulative offline checks. The score alone allowed 6 restricted, 5 emergency, 2 ambiguous and 5 unsupported cases. Adding refusal removed restricted candidates. Emergency matching removed remaining emergency candidates. In the real app emergency always runs first. No unguarded outputs were generated. The linked warning appeared naturally in 17 of 68 answered top threes and was present after lookup in 68 of 68. The test citation check verifies an intended source identifier and a warning reference. All six escalations were correct on this set. Other populations and spellings remain untested.

[Run data](../reports/traces.json) records the exact dataset digest, model and timing samples. [Summary](../reports/summary.json) gives confusion counts and distributions. Median and nearest-rank p95 omit the first request. Total timing includes local decisions for 149 requests. Embedding timing covers only 115 requests that reached retrieval. Offline ranking of bypassed challenges is excluded from response latency. Timings vary with paging, CPU load, hardware and model cache. These results precede the additional red-flag variants in de53968.

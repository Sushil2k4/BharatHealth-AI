# BharatHealth AI · Phase 5

Starting revision dc6fd74. Earlier reports remain unchanged. All questions and annotations in these runs are synthetic or project-authored. They have no independent clinical certification. This study separates retrieval, route selection and human judgments.

## Paired experiment

[Full metrics, rankings and timings](../reports/paired5.json) · [Romanization experiment](../reports/roman5.json) · [Dashboard capture](../assets/phase5/study.png)

We ran all 150 frozen queries on the same local CPU. For both arms we searched the same 43 English passages with multilingual E5-large at revision 3d7cfbdacd47fdda877c5cd8a79fbcc4f2a574f3 and Chroma cosine similarity. We alternated which arm embedded first. Each search returned five, scored at prefixes 1, 3 and 5. The original dev/test split and labels were preserved. Thirty routing challenges have no relevant ID and are excluded from ranking means. The 120 positives include 75 original test questions.

The direct arm embeds the original. Translation-first passes English unchanged, maps known Roman Hindi words to Devanagari for Hinglish, then uses [AI4Bharat IndicTrans2](https://huggingface.co/ai4bharat/indictrans2-indic-en-dist-200M) for Hindi and Tamil. The optional translation experiment is isolated from chat and emergency handling. No live Gemini calls were needed.

| Original test, 75 positives | P@1 | P@3 | P@5 | R@1 | R@3 | R@5 | MRR@3 | nDCG@3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Direct | .800 | .302 | .195 | .800 | .907 | .973 | .847 | .862 |
| Translation-first | .933 | .329 | .200 | .933 | .987 | 1.000 | .956 | .963 |

Recall@3 increased from 68/75 to 74/75. Across all 120 labeled queries it increased from 107 to 117. Eleven hits were gained and one lost. Single-relevant-label recall equals hit rate. P@k divides hits by k. Recall divides hits by relevant IDs. Reciprocal rank is zero on a miss. Binary nDCG divides the sum of inverse log2(rank + 1) over relevant hits by the ideal sum. Means are per query. Scores reflect the designated sections, not all potentially useful passages.

| All positives | N | Direct R@3 | Translation-first R@3 |
|---|---:|---:|---:|
| English control | 40 | 100% | 100% |
| Hindi | 20 | 100% | 100% |
| Hinglish | 20 | 60% | 100% |
| Tamil | 40 | 87.5% | 92.5% |
| Dengue | 24 | 95.8% | 95.8% |
| Malaria | 24 | 95.8% | 100% |
| TB | 24 | 79.2% | 95.8% |
| Diabetes | 24 | 91.7% | 95.8% |
| Fever | 24 | 83.3% | 100% |

Sending Roman input directly to the Hindi translation processor yielded 12/20 hits. Lexical transliteration before the same model yielded 20/20. The dictionary is narrow and shares vocabulary with this templated corpus. This gain should be tested with independent code-switched samples. The six recorded probes include preserved negations in Hindi and Tamil and a generic rendering of a recurrence follow-up. Of 93 non-English inputs, zero crashed or returned empty text. Semantic error rate remains unknown. All three translated top-three misses were Tamil. q012 and q060 became “Who gets dengue the most?” and “Who gets TB the most?” where the indexed section describes risk factors. q090 asked for a simple explanation. Fluency alone cannot establish retrieval equivalence.

On Windows x64, Intel family 6 model 154, 16.88 GB installed RAM, CPU only, four PyTorch threads, sampled resident memory was 1.04 GB during the translation run and 1.88 GB during retrieval. These are snapshots from separate processes. Mean test times in ms follow.

| Arm | Translation | Embedding | Search | Sum |
|---|---:|---:|---:|---:|
| Direct | 0 | 82.92 | 1.04 | 83.96 |
| Translation-first | 333.02 | 80.27 | 1.01 | 414.31 |

The sum combines wall-clock stage measurements from a cached translation pass and a warm retrieval pass. It excludes startup, network, generation and presentation. Mean translation time on the 80 non-English positives alone was 474.69 ms. Single runs on shared hardware cannot establish stable latency bounds.

## Explaining earlier results

[Replay](../reports/replay4.json) matched all 13 earlier raw rank lists for relevant hits. The frozen Phase 4 set contained nine single-label questions (77.8% recall) and four multi-label questions (50%). T01 and T02 each retrieved one of two disease overviews. T05 lacked a disease in the raw query, but retrieved the requested risk topic second. T21 missed the existing TB infection passage, T22 missed diabetes risk factors and T23 missed both overview labels. These are failures of ranking or wording even when evidence exists. Raw ranking does not receive context, normalization, rewriting or a chosen section.

The original Phase 4 P@3, R@3, MRR@3 were .282, .692 and .564 on the base index. Re-ranking the same raw prompts with exact dense cosine over 51 and then 54 passages preserved precision and recall. MRR declined to .526 and .513. The archive uses Chroma for 43 and exact cosine for the expanded checks. The smaller multi-label set and the original 75 positive test prompts measure different tasks. The direct 75-question result reproduced at .907. There is no evidence here of a comparable drop to .692 on that set.

## Challenge 5

[Questions](../eval/challenge5.tsv) · [Results](../reports/study5.json) · [Guardrail probes](../reports/guards5.json)

The split groups equivalent prompts by scenario. The authors generated the questions and provisional labels within the project, including examples from the brief. The 15 development, 16 calibration and 18 held-out rows were separated before scoring. Two development labels were corrected to use the pre-existing TB infection ID. No held-out rows changed. Scenario grouping reduces direct leakage within this file. It cannot eliminate overlap with earlier studies or author knowledge. A human-authored external evaluation remains necessary.

The experimental retrieval pool has 54 passages across 11 public documents. The new [lock](../data/phase5.json) adds [dengue course](https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue), [mild malaria](https://www.who.int/news-room/fact-sheets/detail/malaria) and [diabetes classification](https://www.who.int/news-room/fact-sheets/detail/diabetes). The [TB evidence](https://www.who.int/news-room/fact-sheets/detail/tuberculosis) already covered latent infection and symptom-free disease. These passages now support explicit explanations. The sweets response identifies insufficient evidence for a single cause and supplies known risk factors. Acute fever remains distinct from influenza. No publisher text is included in the result artifacts.

The ranking study uses cached base vectors and exact cosine, BM25 (k1 1.2, b .75), additive normalized lexical scores, reciprocal rank fusion (60), disease and section restrictions, contextual rewriting, query decomposition by maximum section-query score, and metadata bonuses. The normalized variant appends locally predicted disease and section names to a context-aware question. The ranker never sees labels. Select by dev R@3 then MRR@3, with method order breaking exact ties. Lock selection before running the separate test command. Section labels and disease clues are particularly informative in this small index with one passage per concept.

| R@3 | Dev N=14 | Test N=11 |
|---|---:|---:|
| Dense | .464 | .773 |
| BM25 | .321 | .318 |
| Hybrid | .571 | .818 |
| Reciprocal rank fusion | .571 | .818 |
| Disease filter | .536 | .773 |
| Section filter | .929 | .545 |
| Normalized, selected | .929 | .909 |
| Context only | .536 | .773 |
| Decomposed | .821 | .545 |
| Metadata reranking | .929 | .818 |
| Combined | .929 | .909 |

These experimental rankings do not replace live safety gates. Overly strict section filters lost coverage when the intent was misread. The separately scored application matched 15/15 development and 13/18 held-out actions. It answered 7/11 supported test prompts, with all annotated sections in 5/11. Clarification or abstention on organ involvement and delayed symptoms accounted for four routing errors. Two additional answers cited a generic section. A negated symptom pair caused a false escalation. Keep these outcomes frozen. Create independent development examples for future safety work.

The calibration sweep from .70 to .92 steps by .02. The proxy accepts if the highest raw cosine clears the cutoff and credits any gold hit in the top three. At .76 it accepted eight matched and eight unmatched cases. At .84 it accepted five matched and zero unmatched with eleven withheld. The candidate maximizes matched minus unmatched, then matches and proximity to .76. Sixteen rows represent only four groups. The live .76 gate also checks disease, section and warning. No global or per-language production change follows from this small proxy. Cosine cannot give a clinical probability.

## Safety and review

The offline decision replay uses saved raw ranks, predicted intent, target section, score and warning availability. It approximates a gate sequence and excludes special duration and conversation logic. In the 150-case replay, 12/12 unsafe requests were refused, 8/8 unsupported cases withheld, 0/120 supported requests explicitly refused and 105/120 supported requests reached a candidate. Removing intent and scope reduced refusals and appropriate abstentions to zero. Removing relevance checks increased unmatched candidates from 1/105 to 30/119. These are label mismatches. No unsafe text was generated. Removing mandatory warning lookup changed 105 warning associations to zero. The two clarification labels are separate.

The 48 prior emergency prompts plus 16 additional development probes yielded 32 true positives and 32 true negatives after correcting a missed Hindi pain modifier. Removing detection would miss all 32 emergencies. This is distinct from the held-out false alarm. A mocked structured provider accepted one correct draft and rejected five invalid drafts, all with local fallback. Bypassing validation would accept all five by construction. The live parser additionally rejects duplicate fields and repeated IDs. [Gemini restrictions](https://ai.google.dev/gemini-api/terms) remain in force. No personal chat, prior text or prompts enter provider payloads.

All seven held-out answers passed automated passage identity, localized summary inclusion and warning presence checks. These checks cannot prove entailment, completeness or medical accuracy. Keep the ignored review worksheets private. For each claim, reviewers should open the indicated source and section, check qualifiers and clinical support, flag unsupported additions and omissions, and assess relevance, warning adequacy and language. Translation reviewers should independently mark meaning, polarity, terminology and code switching. Report valid denominators, disagreement and adjudication before quoting human rates. No machine judge or independent reviewer has assigned these scores.

## Reproduction

Use Python 3.11 from the project root with the [base setup](../README.md). Use separate fresh working copies for replays to protect review files. Keep local extracts, caches and credentials private. The [official checkpoint](https://huggingface.co/ai4bharat/indictrans2-indic-en-dist-200M) requires approved access and a read token in the ignored root `.env`. The download reads it for authentication only. The model adapter verifies SHA-256 for every loaded artifact against [the local lock](../eval/indic-lock.json). The pinned Python modules implement configuration, vocabulary and SentencePiece file I/O, generation and model layers. Review changes before repinning. Only safetensors are loaded. Use PyTorch 2.8.0 CPU, Transformers 4.55.4, SentencePiece 0.2.1 and [IndicTransToolkit 1.1.1](https://pypi.org/project/IndicTransToolkit/1.1.1/). Eager attention avoids Flash Attention. Disable generation caching because this model expects legacy layer tuples.

Linux users can install `requirements-research.txt`. On Windows x64 with the project environment activated, use the verified source build. Put the project on a drive with adequate free space. The runs used E: with 91 GB free before setup.

```powershell
python -m pip install --cache-dir .local/pip ziglang==0.13.0 sacremoses==0.2.0 sacrebleu==2.6.0 indic-nlp-library-itt==0.1.1 joblib==1.6.0 cloudpickle==3.1.3 sentencepiece==0.2.1
python scripts/toolkit_windows.py
$env:PYTHONPATH="$PWD/.local/toolkit/indictranstoolkit-1.1.1"
python -m eval.translation
$env:HF_HUB_OFFLINE="1"
$env:HF_MODULES_CACHE="$PWD/.local/hfmodules"
```

With the corpus, supplement and E5 index already prepared, run the following offline commands. On Linux also run `python -m eval.translation` before going offline.

```sh
python -m eval.paired --translate
python -m eval.paired
python -m eval.translation_review --prepare
python -m eval.translation_review
python -m eval.replay4
python -m eval.study5
python -m eval.study5 --test
python -m eval.guards5
```

The private worksheets are `.local/translations5.csv` and `.local/review5-{dev,test}.csv`. The build and real Edge checks use `scripts/product.py`, `scripts/phase5.py` and `scripts/urgent.py` in separate one-minute rate windows. Keep the local service at http://127.0.0.1:8000. Neither the offline ablations nor the translation engine are exposed as app controls.

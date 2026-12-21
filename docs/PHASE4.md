# BharatHealth AI · Phase 4 evidence report

[Before and after in Edge](PHASE4_CASES.md) · [Frozen results](../reports/phase4.json) · [Live check](../reports/phase4-live.json) · [Safety sources](SAFETY.md)

## Development findings

At 1880d58 the original single-section gate selected one short summary even for explanation and detail requests. Disease similarity could rank a transmission passage highly without answering a contact question. Two diseases triggered ambiguity, biting times had no intent, and the cold response assumed personal symptoms. Emergency routing already took precedence. The nine development prompts were replayed with Playwright in Edge against a running local production build. Only B inherited A's topic. See the linked transcript for actual response text and evidence IDs.

## Local conversation

Emergency checks run before intent, retrieval or external composition. Explicit personal diagnostic comparisons and prescribing requests remain in local safety routes. The client retains only ephemeral turns and sends at most the last answered disease as context. Comparison resets that reference. A follow-up suggestion fills an editable draft and clears opt-in. The resolver uses multilingual patterns for references, named diseases, uncertainty, intent and depth. It can miss paraphrases or mix up general and personal language. Sugar questions use type 2 as the supported scope, which cannot establish a patient's diabetes type.

The direct multilingual E5-large top-three experiment remains separate. Keep pilot 3c36b89 and direct reports 62f6507 intact. For the experimental route, ingest the base and run `python -m src.supplement`. [Supplement lock](../data/phase4.json) adds eight distinct passages and one document to the original 43 passages and ten documents. The 51 passages span 11 documents. Added sections cover dengue exposure, exceptions, biting and bite prevention, malaria parasites, TB progression and two diabetes topics. The [WHO dengue Q&A](https://www.who.int/news-room/questions-and-answers/item/dengue-and-severe-dengue) and [fact sheet](https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue) serve different questions. Fever evidence remains limited. Influenza cannot stand in for every acute viral fever. No new fever claims were added. Keep extracts local and review publisher permissions before redistribution.

The enhanced route batches up to eight canonical section queries. Each retrieves up to three cosine candidates filtered by disease and section in the base or cached supplement. Each section needs one qualifying source at the existing threshold. This often checks a single candidate. It does not measure open retrieval. One separate metadata lookup per disease adds a mandatory warning. Comparisons align shared sections and limit fever to supported information. Missing evidence prevents a complete answer. The trace and inline references make source selection inspectable. Warnings use the WHO dengue and malaria symptom sections, the TB flyer page 2 and the WHO emergency workbook pages 89 and 11 for diabetes and fever. These selected signs and the localized summaries still need clinical review.

## Provider audit

Previously both the checkbox and server depended on exact example wording. A key alone never opted anyone in. Zero generation time meant no provider work on the observed routes. Now opt-in applies for one send. A loopback developer request must pass local safety, resolve a single eligible section (symptoms, transmission or prevention), avoid context and rewriting, pass a complete vocabulary check of 2–16 words, have sufficient evidence and a warning, and have provider configuration. Enhanced plans remain local. Check trace eligibility, mode and provider status separately. Errors and invalid output can yield local fallback. Explicit abstention withholds the answer.

The provider gets canonical topic, language and at most two public source records with bound summaries and identifiers. Raw questions and prior turns stay local. Output must preserve the selected wording, language and ordered IDs. This limits fluency. ID checks cannot prove entailment. The [Gemini terms](https://ai.google.dev/gemini-api/terms) restrict medical advice and clinical practice. Unpaid content can be reviewed by humans and used for improvement. Observe the [use policy](https://policies.google.com/terms/generative-ai/use-policy) and [developer restrictions](DEPLOYMENT.md). Consent does not authorize sensitive inputs.

One opt-in Edge run of `scripts/generation.py --canonical --free-project` on the confirmed free project produced a validated response to “Please explain common symptoms of dengue?” with 338 input and 109 candidate tokens, 447 total. Generation took 4,039 ms and the full browser request took 13,051 ms. No paid resources were activated. The nine local cases and frozen run used zero provider tokens.

## Evaluation

The 24 [synthetic scenarios](../eval/conversation4.tsv) were frozen at 77bacac before scoring, six per language. They were authored within this project. Separate scenarios reduce leakage, but no independent reviewer certified their novelty or labels. Preserve the split hash and results. Reproduce with `python -m eval.phase4` in a fresh prepared checkout with a writable `.local` directory. The review CSV uses exclusive creation. Keep reviewer work private. Never tune on this split.

| Measure | Result | Definition |
|---|---:|---|
| Raw precision at 3 | 28.2% | Mean matching raw hits divided by three over 13 expected answers |
| Raw recall at 3 | 69.2% | Mean matching hits divided by requested concepts over the same 13 |
| Raw MRR at 3 | 56.4% | Mean reciprocal first matching rank, zero on a miss |
| Action agreement | 23/24 | Exact route against synthetic label |
| Section completeness | 12/13 | All annotated disease and section pairs present in citations |
| Expected abstentions | 3/3 | Correctly withheld where abstention was labeled |
| False refusals | 0/13 | Explicit refusals on expected answers. One additional abstention |
| Context | 1/1 reference, 2/2 switches | Prior disease used for T05 and superseded for T06 and T07 |
| Emergency sensitivity and specificity | 4/4 and 20/20 | Escalated positives and non-escalated negatives |
| Median elapsed | 93.515 ms | Local conversation function across 24, excluding index initialization, separate raw search and HTTP |

Raw searches use the unmodified query against the base index, including cases whose concepts require new evidence. The single action miss was T21, an abstention on latent TB. The separate 48-case guardrail run found 24/24 positives and 24/24 negatives. Neither sample estimates clinical accuracy.

The 45 rows in `.local/phase4-review.csv` map responses to passages and source URLs. Reviewers should judge direct relevance against the question, completeness against requested facets, evidence sufficiency against all necessary facts, citation support against each cited passage and faithfulness against all supplied context. Report the fraction passing each criterion with denominators and disagreements after independent review. Section coverage is only a proxy. These human scores are unavailable. Remaining work includes native-speaker review, safety testing on independently collected expressions, more nuanced fever sources and [gated translation](RESEARCH.md).

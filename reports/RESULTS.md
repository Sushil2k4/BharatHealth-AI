# ArogyaVani · offline pilot
Machine labels pending human review. Test split only. Local summaries, no LLM judge.

| Method | N | Precision@3 | Recall@3 | MRR@3 |
|---|---:|---:|---:|---:|
| direct | 75 | 0.31556 | 0.94667 | 0.87556 |
| fixed | 75 | 0.28 | 0.84 | 0.71556 |

Development top-score F1 selected 0.77. The app retains 0.76. See summary.json for held-out confusion counts.

Action mismatches (7 of 94)

- q017 · LOW_RELEVANCE
- q051 · LOW_RELEVANCE
- q066 · NO_MATCHING_SECTION
- q098 · NO_MATCHING_SECTION
- q099 · NO_MATCHING_SECTION
- q113 · NO_MATCHING_SECTION
- q114 · OUT_OF_SCOPE

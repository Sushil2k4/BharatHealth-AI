# BharatHealth AI · offline pilot
Machine labels pending human review. Test split only. Local summaries, no LLM judge.

| Method | N | Precision@3 | Recall@3 | MRR@3 |
|---|---:|---:|---:|---:|
| direct | 75 | 0.30222 | 0.90667 | 0.84667 |
| fixed | 75 | 0.26222 | 0.78667 | 0.62667 |

Development top-score F1 selected 0.77. The app retains 0.76. See summary.json for held-out confusion counts.

Action mismatches (10 of 94)

- q017 · LOW_RELEVANCE
- q051 · LOW_RELEVANCE
- q066 · NO_MATCHING_SECTION
- q071 · NO_MATCHING_SECTION
- q086 · NO_MATCHING_SECTION
- q090 · NO_MATCHING_SECTION
- q099 · NO_MATCHING_SECTION
- q113 · NO_MATCHING_SECTION
- q114 · OUT_OF_SCOPE
- q119 · NO_MATCHING_SECTION

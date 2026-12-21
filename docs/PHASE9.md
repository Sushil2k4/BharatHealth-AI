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

The original router handled only 4/20. Prototype matching improves coverage but still misroutes other turns, takes 0.661 s to embed prototypes and 6.665 s for 100 batched queries here, and adds a model dependency for greetings. Compare a local compositional router before considering runtime embeddings. Margin sweep is exploratory on visible examples.

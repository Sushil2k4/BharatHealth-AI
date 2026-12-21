# Phase 8 evidence coverage matrix

The [original manifest](../data/manifest.json) and [current overlay](../data/phase8.json) identify 61 passages in 16 documents. This is a qualitative inventory. **S** means dedicated evidence, **P** means partial or qualified coverage, and **—** indicates no verified general answer in the current scope. A covered passage does not guarantee that every paraphrase retrieves it.

| Topic | Dengue | Malaria | TB | Type 2 diabetes | Acute viral fever |
|---|---|---|---|---|---|
| Definition | S | S | S | S | P |
| Causes | P | S | P | S | P |
| Transmission | S | S | S | S (noncommunicable) | — |
| Symptoms | S | S | S | S | P (acute fever) |
| Prevention | S | S | S | S | — |
| Risk factors | S | S | S | S | — |
| Complications | P | P | P | S | — |
| Warning signs | S | S | S | S | P |
| General management | P | P | P | S | — |
| Recovery | S | — | — | — | — |
| Recurrence or reinfection | S | P (relapse) | P (progression only) | — | — |
| Misconceptions | P | P | P | P | P |
| Tests and clinical evaluation | P | P | S | P | P |

## Resolved gaps and residual limits

* The [WHO dengue Q&A](https://www.who.int/news-room/questions-and-answers/item/dengue-and-severe-dengue) already covered daytime peaks. A Hindi time question was captured by the transmission verb. The timing planner now checks the mosquito and time concepts. Daytime peaks cannot establish a categorical exclusion of other times.
* The [WHO diabetes fact sheet](https://www.who.int/news-room/fact-sheets/detail/diabetes) already identified damage over time. The previous complications label could return screening and care instead. The plan pairs long-term effects with a new passage covering outcomes, nodes 21–24. It does not predict a person's outcome or guarantee a causal effect from missing a management step.
* The generic fever boundary was appropriate given the previous influenza-specific passages. The [NCDC and ICMR guideline](https://ncdc.mohfw.gov.in/uploads/pdf/amr17.pdf#page=33), version 2.0, November 2025, physical page 33, describes acute febrile syndrome and multiple possible causes. Only the introductory non-prescribing sentences are selected. Acute fever symptoms cannot distinguish a viral cause from bacterial or other causes. Specific influenza facts remain excluded.
* [CDC malaria clinical features](https://www.cdc.gov/malaria/hcp/clinical-features/index.html), 20 March 2024, node 89, supports relapse after some infections. Dormant parasites reactivating are distinct from a new infection. No prediction of individual recurrence is supported.
* [WHO severe dengue information](https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue) already contained ten grouped signs. A short localized string omitted several groups. The detailed rendering checks the exact locked passage ID, uses the complete sign inventory and preserves urgent action. The short version remains for proportionate routine warnings.

Dates, URLs, raw and selected hashes are recorded in the overlay. Source files and the extracted corpus remain local. Project paraphrases require clinical and language review. CDC, WHO and government agencies do not endorse the application.

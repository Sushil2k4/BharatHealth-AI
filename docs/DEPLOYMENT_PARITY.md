# Deployment parity

| Capability | Local research | Phase 12 archive | Live public 12.1 |
| --- | --- | --- | --- |
| React, opening, themes, artwork, knowledge, research and architecture | Shared | Shared | Shared |
| Assistant | Free text on loopback | Guided recordings | Typed education with a bounded vocabulary |
| Languages | English, Hindi, Hinglish, Tamil | Selected examples | Same four, with narrower phrasings |
| Comparisons, simplification and topic changes | Live | Fixed path | Live when resolved, including plural follow-ups |
| Memory and navigation | Tab, structured references, reset, export | Scenario steps | Tab, structured references, reset, export |
| API | Local FastAPI | None | Same-origin FastAPI on Vercel |
| Retrieval | Direct multilingual E5 and Chroma plus experimental routes | None at runtime | Offline E5 section and summary vectors, runtime cosine ranking |
| Evidence | Local English excerpts, provenance, warning passages | Public summaries and links | Retrieved public summaries, citations, official links, traces |
| Safety | Server guardrails before retrieval | Recorded examples | Browser screens before networking, server guardrails before retrieval |
| Translation | IndicTrans2 offline experiment | Captured examples | Localized authored text, no translation model |
| External generation | Restricted opt-in developer route | None | None |
| Deployment | Private research machine | Static rollback | Hosted independently of developer machine |

The live function resolves the current request with the shared conversation pipeline and selects up to eight disease and section pairs. Each query uses a precomputed normalized vector. Rank the disease's eligible summaries at request time by dot product, keep three candidates and apply evidence, section and citation checks. There is no live neural encoding of arbitrary text. The model never trains on visitor input. A request can be refused, clarified, answered only for the supported part or declined for missing evidence.

The five topics remain dengue, malaria, tuberculosis, type 2 diabetes and acute fever. Fever alone cannot establish a viral cause. The public artifact uses 61 authored summaries with public IDs, attribution and official links. Five influenza records are excluded from live ranking. Licensed interface assets and source restrictions follow [asset decisions](ASSET_LICENSES.md). No raw restricted excerpts, private annotations, gated weights or local databases ship. Fixed illustrations elsewhere on the site do not supply answers to the composer.

The direct research benchmarks apply only to their documented configurations. The [live checks](PHASE12_1.md) measure engineering behavior. Independent clinical and multilingual review remains pending.

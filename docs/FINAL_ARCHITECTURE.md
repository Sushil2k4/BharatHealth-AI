# BharatHealth AI · Phase 9 architecture

The original framework studies cross-lingual retrieval over official English sources, direct versus translation-first search, deterministic safety and relevance gating. The application adds conversational planning, structured comparisons, bounded memory, evidence-bound localization and optional developer composition. See [experiments](RESEARCH_CONSOLIDATION.md) and [contract](FRONTEND_CONTRACT.md).

```mermaid
flowchart TD
 A[React tab] --> B[FastAPI validation and rate accounting]
 B --> C{Original language emergency}
 C -->|yes| D[Immediate local escalation]
 C -->|no| E[Urgent reminder and refusal checks]
 E --> F[Dialogue and scope]
 F --> G[Local clarification or abstention]
 F --> H[Resolve bounded context and plan]
 H --> I[Single section pipeline]
 H --> J[Multi-section education]
 I --> K[Direct or normalized E5 with guarded local translation fallback]
 J --> L[Fixed section queries against base and overlay]
 K --> M[Evidence gate]
 L --> M
 M -->|insufficient| G
 M -->|eligible single section| N[Opt-in research composition]
 N --> O[Validate IDs and approved wording or fallback]
 M --> P[Local evidence blocks]
 P --> Q[Mandatory warning and source checks]
 O --> Q
 Q --> R[Response or fail closed]
```

## Boundaries

* src/api.py validates schemas, accounts for ordinary rate limits, restricts external requests to opted-in loopback research and initializes one index under a lock. src/conversation.py invokes src/safety.py before planner, limiter enforcement, translation and generation. Current emergencies override competing instructions. Urgent memory can preserve escalation on follow-ups. A correction never certifies safety. Dosage, prescription, diagnosis and injection refusals remain deterministic. Detection still has linguistic blind spots.
* src/interaction.py recognizes social and trust intents locally. src/dialog.py resolves transformations, anchored references, comparisons and feedback. src/understanding.py produces bounded topic and section plans. Explicit diseases override old references. An earlier topic needs an anchor for the new earlier-condition route. Anchors alone cannot reproduce an earlier full answer. Unresolved references clarify. Ordinary ambiguous requests with a known condition get subtopic choices. [Prototype experiment](PHASE9.md) stayed offline because it made extra errors and required loading E5.
* src/search.py retains top-three cosine search on the original 43 passages. Enhanced education uses up to eight canonical pairs with three candidates per pair and the 18-passage overlay when applicable. Locks in data/manifest.json and data/phase8.json identify the source material. Check [scope](COVERAGE8.md) for limitations. On startup collection IDs, metadata and vector shape are verified on the base. Runtime reuses public rankings only. Restart after changing the locks. The default 0.76 cutoff, topic and section checks and per-condition warning validation still apply. Missing evidence can yield a limited response with disclosed gaps or abstention. Warning selection never relies on model-generated prose.
* src/localmt.py is conditional on an expanded runtime search in a non-English language excluding duration and warning sections. First look for a unique acceptable same-condition section in normalized top three. With BH_LOCAL_TRANSLATION=on and eligible educational vocabulary, check original top three before trying pinned local IndicTrans2. Reject mismatched concepts, polarity, numbers or changed scope. Require the same relevance gate. On failure revert to the original retrieval formulation. The Tamil mosquito-net question previously became a question about protecting mosquitoes. The guard rejected it. Phase 9 tested that rejection with fixtures. Earlier evaluations saw no natural fallback success. No forced model calls.
* src/providers.py receives locked evidence and approved facts only. Single-section symptoms, prevention or transmission must meet the positive vocabulary gate, authorization, configuration and evidence checks. No history, user text, client IP or session ID enters the provider prompt. Developer examples only under [deployment restrictions](DEPLOYMENT.md). Eligibility was unchanged. Gemini has one attempt with a ten-second SDK timeout. Concurrent identical public payloads fall back immediately within the process. Slots clear on success or exception. No automatic replay after timeouts, 429 or 503. Provider abstention can yield insufficient evidence. Invalid JSON, duplicate keys, unapproved wording, mismatched ordered citations or network failures fall back locally. Only validated selections can be labeled live. Usage and status are optional, never infer zero usage from missing metadata.
* src/education.py and src/pipeline.py bind evidence to localized responses and warnings. A valid ID establishes identity. Text binding establishes that an approved string was used. Neither measures truth or translation quality.

## Focused audit

Safety normalization intentionally differs from retrieval normalization. Reusing translated text as the safety input would lose original cues. The intent and scope modules still overlap, especially around legacy single-topic follow-ups. The Hindi transform gate now recognizes a depth cue it previously omitted and an overlapping duplicate cue was removed. Repeated warning lookups and identical filtered searches were avoidable. See [performance](PERFORMANCE.md). No package changes or eager model initialization. The large planner and legacy social templates remain maintenance risks. No conclusive evidence justified removing dependencies, late imports or historical paths.

Targeted checks covered strict request schemas, forged IDs, bounded metadata, synthetic private inputs, injection, invalid drafts, error redaction, local emergency operation and browser reset. Tracked filename and token-pattern scans found only the environment example and no matching live token patterns. No raw HTML injection API or persistent browser storage use was found in frontend/src. These checks cannot rule out all leaks or adversarial phrasing. Run privately with access logging disabled. No independent security assessment.

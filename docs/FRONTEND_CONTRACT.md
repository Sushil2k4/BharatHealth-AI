# Phase 10 integration contract

Use same-origin JSON. Keep frontend/src/api.ts projections and src/api.py models synchronized. Preserve accessible urgent contact links, source inspection and language controls through redesign.

|Endpoint|Contract|
|---|---|
|GET /api/health|status, loaded boolean, retrieval cold/loading/ready, provider name or null, developer boolean. Configured does not mean reachable. Cold also applies after failed initialization.|
|POST /api/chat|Question to Answer below. Only the current text crosses the local API boundary.|
|GET /api/library|sources keyed by source ID plus passages with id, chunk and localized summary map.|
|GET /api/report/{filename}|Historical allowlist in src/api.py. New offline evaluation and reviewer files are outside this route.|

## Question

```json
{"text":"Explain in Hindi","language":null,"previous":"tb","external":false}
```

Text has 1–600 characters and requires non-whitespace. Language is null for auto or en, hi, ta, hinglish. Explicit in-text preference can override selection. Previous is optional tb, malaria, dengue, diabetes or fever. Optional memory carries ids (up to ten), anchors (up to five), older topic, urgent, language, duration and depth (standard, short, detailed, table, simple). Use public IDs only. No prior text fields. Unknown properties fail validation. The tab keeps all turns separately from the ten-turn projection and five condition anchors. Emergency reminders persist until correction or reset. Never infer personal history from metadata.

## Answer

* action is answer, clarify, abstain, refuse or escalate. reason is machine-readable. language, text, warning, heading and mode are strings. Render text as plain text. For escalation show text immediately in an alert with the existing tel:112 action, without waiting for sources or model readiness. Never convert routine warnings into an emergency state.
* citations contain id, chunk and nullable score. Chunk includes disease, section, source_id, source_url, source_title, organization, publication_date, page, text and provenance fields. blocks contain disease, section, text and one-based source index. Preserve source order and inspect the matching English excerpt. Use plain text if blocks are empty. Do not duplicate warnings already shown in blocks.
* mode distinguishes local, provider, fallback, service and action-specific responses. trace fields depend on the route. Preserve detected, intent, depth, introduction, context_used, duration, reformulated, retrieval_route, translation, eligibility, provider, provider_status, provider_error, stages, threshold, top3, cached_sections, cached_rankings and available millisecond timings as optional diagnostics. Check the actual mode before displaying provider attribution. Collapse technical details by default.
* Application outcomes generally return HTTP 200, including RATE_LIMIT and EVIDENCE_UNAVAILABLE. The rolling limit is twelve ordinary requests per IP per minute. Emergency checks precede enforcement. Handle cross-site 403, missing or excessive length 413 (8192 bytes), non-JSON 415, validation 422 and unavailable 503 without reflecting sensitive input.

React owns one active submission, cancellation and a 120-second browser timeout. A pending turn has no reply. Stop waiting cancels browser work and cannot guarantee upstream cancellation. Retrying is explicit. Do not replay automatically. Tab navigation retains the conversation. Reset and reload clear it. Export is an explicit local JSON download containing turn number, question, answer, warning, language, mode, error and source IDs/URLs where available. Files can contain sensitive material. Do not add analytics, persistence or external rendering. Long threads currently mount all cards. Virtualization would require separate checks for keyboard focus, emergency visibility, navigation, full export and screen-reader access.

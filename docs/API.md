# Web architecture and API

The [Phase 7 precedence and architecture notes](PHASE7.md) cover scope notices, ordered references, conditional CPU translation and variant validation. The React single page app is built by Vite. FastAPI serves the distribution and JSON on one origin. Tailwind and semantic CSS variables define light and dark themes. Radix provides the mobile dialog. Motion respects reduced motion. The research view lazy-loads Recharts. The keyboard-accessible branch inspector reads only the last response trace. Missing stages show as skipped when a real trace exists. New conversation removes the trace.

`src/api.py` owns Pydantic contracts and uses synchronous endpoints with an initialization lock. A single process reuses one CPU encoder, which serializes inference. `src/conversation.py` runs emergency and refusal checks before conversational adjustments. The last answered disease is optional. Safe short anaphora can reuse it, while explicit changes and unresolved references cannot inherit it automatically. A small normalization layer handles informal TB wording, Roman Hindi, sugar and care questions. It can still misinterpret novel terms. `src/pipeline.py` rechecks safety and validates the retrieved topic, warning and exact claim. Direct offline experiments call the underlying pipeline without conversation rewriting.

| Method and path | Contract |
|---|---|
| GET /api/health | Process status, index loaded flag and configured provider name or null. No inference or key disclosure. |
| POST /api/chat | JSON with text (1–600 characters), optional language (en, hi, hinglish, ta), optional previous (dengue, malaria, tb, diabetes, fever), optional memory, external boolean default false. |
| GET /api/library | Release sources and locked passages with translated summaries. |
| GET /api/report/{filename} | Allowlisted offline results, including study7.json, provider7.json, safety7.json, adaptive6.json, usefulness6.json, paired5.json, study5.json, guards5.json, phase3.json, emergency.json, summary.json, traces.json, cases.csv, components.json, audit.json and RESULTS.md. |
| GET /openapi.json | Generated service schemas. |

```json
{"text":"Aur ye kaise failta hai?","previous":"dengue","language":"hinglish","external":false}
```

Optional `memory` accepts up to ten public passage `ids`, an `older` distinct disease, `urgent` and `duration` flags, `language` and `depth` (standard, short, detailed, table or simple). Extra fields are rejected. Prior text is never submitted. See [runtime routing](PHASE6.md#runtime-architecture). Health includes a `developer` flag indicating server enablement. Provider configuration alone does not imply generation.

The chat response includes action, reason, language, text, warning, heading, mode, citations and a sanitized trace. Each citation has a stable ID, chunk metadata and optional score. Local and fallback identify deterministic summaries. Gemini and Groq indicate validated composition. A provider error code in the trace distinguishes fallback causes. Only loopback requests with the developer server switch enabled, external set to true and an eligible educational question qualify. Bind directly to loopback without a forwarding proxy. The server enforces a bounded vocabulary and allowed sections. [Enhanced responses](PHASE4.md) can include blocks with disease, section, text and a one-based source index into citations. Trace fields can include intent, depth, eligibility and query count. Comparison source IDs support reformulation without selecting a single previous disease. Optional background and final warning references follow the primary one. Refusal, clarification, abstention and escalation return no invented sources. Missing index or throttling produces a service status. Intake rejects invalid JSON fields with 422, large or unbounded bodies with 413, other media with 415 and explicit cross-site POSTs with 403. API failures show a retry control. No CORS origins are opened. The Vite development proxy routes /api locally.

The client stops waiting when cancelled. CPU inference already in progress can finish server-side. The memory-only limiter admits 12 ordinary requests per peer per minute, retaining up to 2,048 peers. Emergency detection and refusals take precedence. The UI sends no earlier raw messages and limits retained turns to ten. Per-peer limiting is unsuitable alone for public abuse protection. Run without access logs. No patient data belongs in experiments.

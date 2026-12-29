# Phase 12.1 · Live educational retrieval

[Public site](https://bharathealth-ai.vercel.app/) · [Ask a question](https://bharathealth-ai.vercel.app/#assistant) · [API status](https://bharathealth-ai.vercel.app/api/chat) · [Operations](LIVE_DEPLOYMENT.md) · [Parity](DEPLOYMENT_PARITY.md)

The previous portfolio build deliberately selected a recording adapter and omitted the composer. The hosted build restores the existing composer, conversational navigation and source reader. A separate Vercel Hobby function now runs the shared FastAPI conversation logic with summary retrieval. The developer computer can be offline. ₹0 incurred, no trial, no billing change, no external model calls or new model downloads.

Production deployment dpl_85P85C5Go21ZD8AuR8zv16bvohHo used the same staged release as protected preview dpl_HQgN4J6NAwbLWLLAQp4cCSiSQw4E. CLI releaseCommit was d6975966ee5c387759b068834c3650b07094c159. Later tests, screenshots and documentation do not change deployed files. Phase 12 remains the [rollback target](LIVE_DEPLOYMENT.md#rollback).

## Anonymous production verification

[Composer](../assets/121/assistant.jpg) · [Comparison](../assets/121/answer4.jpg) · [Follow-up](../assets/121/answer6.jpg) · [Tamil](../assets/121/answer11.jpg) · [Timing and action rows](../reports/live121.json)

Edge exercised the [24 synthetic turns](../scripts/live121.py) in one conversation on preview and again on production. Production returned 17 answers with 54 citation occurrences and two informational clarifications over 19 actual HTTPS requests. The browser handled three refusals, one private-input abstention and one emergency locally. No calls were placed. The comparison continued into the parasite question, prevention table and source follow-up. Hindi simplification, Tamil rendering, English summary and Hinglish prevention worked. Cancer versus diabetes returned only supported material. Questions outside the allowed vocabulary can stop before retrieval.

Checked source IDs against the inspector, external links, turn navigation, JSON download, reset, empty browser storage, desktop and emulated mobile, both themes and no unexpected browser errors. [Resilience checks](../scripts/resilience121.py) kept two anonymous sessions separate through identical pronoun follow-ups. Paired browser requests completed in 1,737 and 836 ms on the passing run. One earlier full-load refresh exceeded 15 seconds. Rechecking DOM readiness with a 45 second ceiling confirmed empty history. After loading, simulated offline failure exposed Retry, reconnection recovered and emergency guidance worked offline. This does not establish offline startup or load capacity.

All 27 public files matched 2,781,037 bytes locally. Eight routes passed at 1440 and 390 CSS pixels including animated opening, WebGL, knowledge, evidence, research, architecture, privacy and About. Production GET /api/chat returned HTTP 200 and private, no-store. See [security scope](SECURITY_AUDIT.md).

## Measurements and limits

The first worker-marked request took 884.46 ms from Enter to rendered result including 9.904 ms in the handler. It asked about capabilities. The first actual search took 338.66 ms including 31.117 ms in the handler. Platform boot, hosted index initialization alone and peak hosted RSS were unavailable. The staged index initialized locally in 95.474 ms. There is no hosted neural model to initialize. For 18 subsequent worker-warm requests, browser median was 353.31 ms and nearest-rank P95 was 978.54 ms. Handler median was 3.883 ms and P95 was 31.117 ms. Zero failures among 19 network turns. Small single-client sample, P95 equals the maximum. See [resource evidence](DEPLOYMENT_FEASIBILITY.md).

Staged self-queries located all 56 eligible summaries in the top three above the 0.76 gate, 54 first. These use known section keys and cannot measure free-text generalization. The staged API checked 64 emergency labels before loading the index, malformed requests, invalid references, isolation and rate limits. Local checks included 230 backend and 22 frontend tests, Ruff, TypeScript, research and hosted builds. The 77-row safety suite and separate 48-row guardrail suite had no misses or false alarms, plus eight refusal checks passed. Suites can overlap.

The existing local server passed the 18-turn reading with 46 references. A private replay of the 40-turn context suite agreed on all 40 actions, 34 expected topic and completeness checks and 143 reference IDs. Historical reports were preserved. Citation ID agreement is a structural check. Clinical support, language quality and deployment-specific generalization require independent review.

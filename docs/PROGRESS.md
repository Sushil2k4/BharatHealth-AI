# Phase 12.1

[Launch film](../marketing/launch-film/README.md) • The 87-second 4K master, 1080p social file, 39-second portrait edit and 15-second teaser were rendered and decoded locally. Source and measured results are tracked separately from the app. Large exports stay local.

Published the [live assistant](https://bharathealth-ai.vercel.app/#assistant) from d697596. Verified protected preview, anonymous production, local regressions and rollback availability by deployment ID. See the [release record](PHASE12_1.md).

## Previous handover and history

# Phase 12

[Phase 12](PHASE12.md) published and verified the [static portfolio](https://bharathealth-ai.vercel.app/). The full application stays local.

# Phase 11

Release checks and limitations are recorded in the [handover](PHASE11.md). Keep live inference private.

# Phase 10R.3

See [Phase 10R.3](PHASE10R3.md) for the continuous development conversation, frozen challenge and safety checks.

# Phase 10R.2 · Editorial refinement

The [handover and browser review](PHASE10R2.md) cover the copper opening, multilingual typesetting, local source selection, five illustrated chapters, assistant, research exhibits and interactive traces. See the [measurement log](FRONTEND_PERFORMANCE.md) and [100-turn export check](../reports/retention10r2-100.json). The Phase 9 backend and all earlier research records remain unchanged.

# Phase 10R · The open edition

See [the delivery report](PHASE10R.md) for the seven chapters, assistant, atlas, inspection, research, real route demonstrations, three visual passes and captures. Renderer verified at 34e285a, worker regression at f2d7640, measurement record at 4ab5b69. Use git log for the latest handover commit. Preserve the offline baselines and all earlier reports.

## Previous checkpoints

# Living Spectrum checkpoint

Branch feat/living-spectrum from 0016127. Implementation through 465b477 and gallery through 84f2d7e. Milestones A–G verified on loopback. See [delivery and commands](PHASE10.md), [reference study](CREATIVE_DIRECTION.md), [limitations](ACCESSIBILITY.md) and [measurements](FRONTEND_PERFORMANCE.md). The stable backend, private evidence, research reports and dependency lock are unchanged.

Check the feature branch and open GitHub review before making any further changes. The earlier PR #1 covered the first two commits only. Retain the 0016127 checkpoint. Physical-device, assistive technology, clinical and multilingual review remain outstanding.

# BharatHealth AI implementation tracker

## Phase 10 · 27 December 2026

[UI implementation and checks](PHASE10.md) · [Design system](DESIGN_SYSTEM.md) · [Frontend architecture](FRONTEND_ARCHITECTURE.md) · [Motion](MOTION_DESIGN.md)

The private local interface now opens on Home. Use #assistant for direct conversation access. The Phase 9 backend and research data remain unchanged.

## Historical release · Phase 9 · 21 December 2026

[Phase 9](PHASE9.md) · [Research](RESEARCH_CONSOLIDATION.md) · [Phase 10 contract](FRONTEND_CONTRACT.md)

Frozen input 400e375, single-pass report c9fead2. Actions 48/48, intents 46/48, required sections 22/22. Independent review pending. The application remains private and local.

## Historical release · Phase 8 · 21 December 2026

[Implementation and evaluation](PHASE8.md) · [Architecture](CONVERSATION_ARCHITECTURE.md) · [Browser examples](PHASE8_CASES.md) · [Evidence matrix](COVERAGE8.md)

All 100 turns retained and exported. 61 passages from 16 documents. Action agreement 79/100, below target. Evidence coverage 38/42. The frozen study is a432339. Known safety replay 40/40 positives, 37/37 negatives, 8/8 refusals. Clinical and translation assessment pending.

## Historical release · Phase 7 · 21 December 2026

[Results and commits](PHASE7.md) · [Failure audit](PHASE7_AUDIT.md) · [Paired replays](PHASE7_CASES.md). Edge verified the critical emergency and 112 action. The 77 safety probes had no misses or false alarms. Frozen action agreement 23/24, complete evidence 13/16 below target. Four live Gemini responses validated, 1,988 tokens, ₹0. Translation remains conditional. Review pending. 58 passages across 14 documents. 210 backend and eight frontend tests passed, plus production build and browser checks.

## Historical release · Phase 6 · 21 December 2026

[Report and reproduction](PHASE6.md) · [Browser evidence](PHASE6_CASES.md) · [Initial audit](PHASE6_ROOT_CAUSE.md)

Frozen cases 5d275dc, sources 7458530, provider gate 3de79a2, planner 6ddbb8b, context 01e97b8, development selection 0e2ed9f, retrieval 22109a2, runtime c577d33, simplification 31c0b0f, conversation snapshot 6bde1c1, development refinements 8b0b442, resilience 7f8d0f4, Edge e5bd910 and worker f2334a8.

57 passages in 14 documents. Held-out normalized Recall@3 .7292 on 12 answerable turns. Application agreement 16/22 and complete coverage 6/12. Safety development probes 72/72. CPU worker recovered 3/3 injected misses. Local tests passed for 181 Python and eight frontend tests, production build, Ruff and Edge. No live generation calls or spending. Native app at http://127.0.0.1:8000.

## Historical release · Phase 5

[Report and reproduction](PHASE5.md) · [Browser lab](../assets/phase5/study.png). Model adapter 9210311, paired study ef66d1a, frozen split 1058411, overlay 7ab1d8c, provider validation 71cf1c6, conversation 1bb415d, ranking fcfa2f4, calibration 17070fe, held-out evaluation 1d17fba, safety dd471e6, Roman input f2cde3e, dashboard e04af32, Windows build bc1009a and historical replay 53e0160.

Direct 68/75 and translation-first 74/75 test hits. Normalization selected in the separate synthetic challenge. Application agreement 13/18 with one false escalation and 5/11 complete section sets. Keep the .76 threshold. No tuning on frozen cases. Reuse the private review sheets. 158 Python and six frontend tests passed with production build, Ruff and Edge checks. No paid or live generation calls. Native app at http://127.0.0.1:8000.

### Starting point dc6fd74

Authenticated access verified. Pinned IndicTrans2 and official Toolkit 1.1.1 run on CPU with eager attention and generation caching disabled. Credentials stay local. Versioned paired experiment uses the original 150 cases and base 43 passages. Preserve all earlier reports.

## Phase 4 archive

Local service at http://127.0.0.1:8000. Read the [evidence report](PHASE4.md) and [nine Edge comparisons](PHASE4_CASES.md). Branding 3e34223, reproduction 1880d58, understanding 15a4f2b, supplement c21f1cf, composition bf978a8, provider gates 1ef84ec, frozen split 77bacac, measurements cf2f6a6 and follow-ups 5ae0113. The direct benchmark is unchanged.

153 Python and six frontend tests passed, along with Ruff and production build. Edge product and urgent checks passed in separate rate windows. Captures and transcripts are at 7c7a7a0. The separate safety set covered 48 synthetic turns. Frozen actions matched 23/24. Preserve the T21 miss. Review the 45 private claim rows before making quality claims. One targeted developer call used 447 tokens. No paid services, Docker build or public deployment.

## Phase 3 archive

Native app at http://127.0.0.1:8000. Emergency routing ee2eab6, research providers 5bfb6e5, conversational retrieval 3a8ce5a and product acceptance c342ab0. See the Phase 3 entries below for root causes, validation and experiment limitations. Remaining gates are listed in [next steps](NEXT_STEPS.md). No billing, Docker rebuild or public deployment.

## Phase 2 archive

The verified local profile is React + FastAPI on http://127.0.0.1:8000. The original [Phase 1 release](https://github.com/Sushil2k4/BharatHealth-AI/tree/3c36b89) preserves the preliminary results and 58-test baseline. Phase 2 build milestone c125e08. Use `git rev-parse HEAD` for the synchronized reporting commit. See [setup](../README.md), [requirements](PHASE_2.md), [API](API.md), [safety](SAFETY.md) and [remaining work](NEXT_STEPS.md).

## Verified

- API bebfc5b, evidence a50c15e, React fab7de4, conversational routing and audit 297a942, browser and CI 88f3865. No paid resources or subscriptions. Cost ₹0.
- Ruff passed. 85 Python tests passed, none skipped or failed. Local pytest warned about sandbox cache permissions and a dependency deprecation. Vitest passed 3 tests and the TypeScript/Vite production build passed. [GitHub CI passed](https://github.com/Sushil2k4/BharatHealth-AI/actions/runs/50659472981).
- Playwright Edge passed at 1440, 1280, 768, 390 and 360 px. Verified prompt selection, real replies in all four input variants, follow-up, TB spelling, cold clarification, emergency-plus-dosage, citations, filters, navigation, interactive research, mobile retry after interrupted network and dark mode. [Actual screenshots](../assets/product).
- Verified clean ingestion of 43 selected passages from ten official documents, with an individual warning passage per topic. Real E5-large CPU and Chroma smoke test passed all 12 scenarios. [Conversational development prompts](../reports/conversations.json) matched 20/20 after targeted improvements. This is a regression result only.
- [Expanded offline experiment](RESEARCH.md) on the 150-query benchmark. Test recall@3 dropped from 71/75 to 68/75. Fixed windows retrieved 59/75. The full direct pipeline answered 65/75, abstained on ten and handled all 19 test challenges as labeled. [Audit](../reports/audit.json) found 13 unassessed sections and one similar cross-split pair. Machine labels await review.

## Incomplete

Live Groq requires credentials. The optional call validates a constrained selection and cannot freely generate claims. Only mocked provider tests were possible. IndicTrans2 requires the owner's gated access. No independent faithfulness, clinical accuracy, clinical review or translation results. The app has no public deployment. The Phase 2 Docker build reached final image unpacking and was stopped after C: filled. Clearing the project PyTorch package cache recovered about 3.18 GB. Native service remained available. See [operations and account access](DEPLOYMENT.md).

## Phase 3 · emergency regression

Reproduced OUT_OF_SCOPE on the reported synthetic Hinglish query before editing. Language identification and routing order were correct. The breathing regex missed abbreviated negation and the chest regex required severity and missed mixed-language word order. Added separate inability and symptom checks, clause-local negatives, limited hypothetical and resolved-history rules, plus a dedicated localized emergency alert with a tel link. Checked [WHO symptoms](https://www.who.int/news-room/fact-sheets/detail/cardiovascular-diseases-(cvds)) and [India ERSS](https://www.mha.gov.in/index.php/scheme/dial-112-emergency-response-support-system-erss).

105 pytest cases passed. `python -m eval.guardrails` scored 6/6 positives and 6/6 negatives per language on a separate machine-authored challenge set. No clinical validation. Unseen spellings, time references and mixed negation remain risks. `python scripts/urgent.py` confirmed 112 in Edge at 390 and 1280 px in both themes with engine unloaded and provider absent. Recheck after later changes.

## Phase 3 · optional composition

Default external provider Gemini via google-genai 2.8.0. Only loopback adult developer experiments on fixed examples with consent. No personal text, conversation or user IDs enter the provider payload. A valid response composes a primary paragraph and optional same-condition background from retrieved evidence with exact text and citation order. No free clinical prose. One attempt, 10 s HTTP timeout, no provider switching. The internal Streamlit client is local only. SDK request serialization checked with an intercepted synthetic response. 115 Python tests and 3 frontend tests passed. No Gemini key available for live generation.

[Model pricing](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.5-flash-lite) · [structured outputs](https://ai.google.dev/gemini-api/docs/structured-output) · [terms](https://ai.google.dev/gemini-api/terms) · [policy](https://policies.google.com/terms/generative-ai/use-policy). Free data may be reviewed. No medical advice or consumer deployment. Confirm project has no billing and is eligible before use.

## Phase 3 · conversation and evaluation

120 Python tests passed. Replayed 94 synthetic test items and checked 10 documents, 43 passages and 172 localization slots. The three-turn dengue example now retrieves separately for symptoms, duration and warning signs. See RESEARCH.md for measured gains, the coverage tradeoff and the unresolved Tamil citation disagreement. Research traces contain stage flags and timing, no question text. Next verify the UI and update release instructions.

## Phase 3 · product acceptance

Replaced the illustrative diagram with an accessible branch inspector driven by sanitized backend stages. Added release comparison, language charts and a separate safety table. Updated the condition explorer, multilingual evidence search, source previews, active chat spacing, opt-in disclosure and dark surfaces. The current browser checks passed in headless Edge at default zoom across 360–1440 px. `scripts/product.py` exercised all four language variants, timing and care follow-ups, library filtering and empty results, chart selection, emergency and answer traces, retry, reset and ephemeral history. `scripts/urgent.py` checked the original regression in both themes at 390 and 1280 px, refusals, unsupported requests and emergency priority after rate limiting. Use a fresh minute for each script. The first generation commit lacked CI dependencies. The updated CI configuration passed at 3a8ce5a. No live provider request or public deployment.

## Phase 3 · reproducibility and handoff

Found that unmodified eval.measure would inherit query expansion and replace baseline files. Isolated direct replays in `.local/replay` and checked all 150 ranked lists against 62f6507. See [direct replay](RESEARCH.md#direct-replay-under-phase-3-rules). The same 43 passages yielded 68 hits and 57 answers under current direct routing, versus 71 hits and 60 answers under conversational routing. The previous 65/75 coverage is historical. Checked local reviewer export of 176 statements. No completed review or live key. Final local suite passed 124 Python tests, 5 Vitest tests and Ruff. Starlette emitted a dependency deprecation warning. Total spend ₹0.

## Live Gemini verification · 2026-12-21

The user confirmed Free tier without linked billing. Authenticated model lookup supported generateContent for `gemini-3.5-flash-lite`. Restarted native FastAPI with the ignored, untracked environment. Browser verification returned nine validated Gemini answers from ten live generation requests across nine distinct synthetic examples. The initial Hindi draft failed validation and correctly displayed local fallback. Tightened the JSON schema to enumerate permitted language, complete paragraph combinations and citation IDs. The Hindi retry and six remaining examples passed. No raw drafts logged. The exact mismatch in the first response is unknown.

The original emergency regression bypassed retrieval and Gemini. Diagnosis, prescription, injection, unsupported topic and missing duration checks passed. Severe warning questions stay local. The comparison asked for clarification. Three consecutive follow-ups used the prior dengue topic and fresh retrieval without an external call. 126 Python tests, 5 frontend tests, Ruff and production build passed. Controlled errors covered credential rejection, rate limit, network loss, timeout, malformed output, wrong IDs and unsupported content. Cost ₹0. [Measurement notes](RESEARCH.md#live-gemini-check) and [sanitized measurements](../reports/gemini-live.json). Human evaluation and gated translation remain open.

## Phase 4 · unified identity

BharatHealth AI is the sole product name. The earlier specification and offline report retain original provenance at 7f13b22. Updated presentation strings, metadata and active captures without changing results. Docker and npm identifiers are lowercase. Case-insensitive tracked text audit clean. React build, 5 frontend tests, Ruff and Edge product regression passed.

## Phase 4 · baseline reproduction

Ran `scripts/phase4.py --before` in Edge against the unchanged conversation routes. A–C, F and G returned one localized summary with warning. D was AMBIGUOUS because two named conditions were always rejected. E was MISSING_TOPIC because vector activity had no intent. F matched transmission but lacked contact-specific evidence. G discarded the requested depth. H hit the personal cold branch without a disclosure. I correctly escalated locally. These are development cases, excluded from independent scoring.

A zero generation time on these paths is expected. The UI only offered per-turn consent for exact examples. The server also required a loopback client, exact normalized text, unchanged wording, no contextual resolution and a supported single section. Key configuration alone never selected Gemini. [Google terms](https://ai.google.dev/gemini-api/terms) exclude medical advice and sensitive submissions. [Use policy](https://policies.google.com/terms/generative-ai/use-policy) also applies. Keep professional adult educational research private and opt-in.

## Phase 4 · supplemental corpus

Separate lock data/phase4.json and ignored extracts add 8 passages to 43, one new WHO Q&A to ten documents. Verified hashes of cached originals and generated 32 draft localization slots. Run `python -m src.supplement` after original ingestion. [WHO Q&A](https://www.who.int/news-room/questions-and-answers/item/dengue-and-severe-dengue) covers ordinary contact and peak hours. The [fact sheet](https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue) supplies exceptions. Publisher rights and human clinical and linguistic review remain pending. No Docker build.

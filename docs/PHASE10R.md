# BharatHealth AI · Phase 10R

Open [the local application](http://127.0.0.1:8000/) or [start with the assistant](http://127.0.0.1:8000/#assistant). The release branch is feat/phase-10r. Work starts from 90eecd8, preserving the backend, transcript work and historical reports. Nothing was deployed. Total paid expenditure was ₹0, with zero Gemini requests and zero Gemini tokens for this redesign.

## See the work

[Before](../assets/10r/before.jpg) · [11 visual studies](../assets/10r/targets.jpg) · [Opening and chapters](../assets/10r/after.jpg) · [Internal pages](../assets/10r/inside.jpg) · [Phones](../assets/10r/phones.jpg) · [Motion recording](../assets/10r/reading.webm)

The 18.7-second, silent 1280 × 800 WebM uses a local Edge screencast. It records the integrated design before the renderer moved to a worker. The final screenshots use the worker build. The opening still holds a module request to make the intermediate percentage inspectable. Recording overhead affects playback timing. The first and last reference videos remain private. The source browser, actual replies, citation panel and comparison captures stay under .local/edition because they include excerpts or medical content.

![Final desktop cover](../assets/10r/cover.jpg)

## What changed

The [audit](VISUAL_AUDIT.md) found a portrait competing with the headline, a centered welcome form and repetitive dark panels. The GhostCred recording showed how typography can hold a scene and how a color change can explain a state change. The new subject is a publication opening around a question. The graphic system uses original printed covers, Newsreader, DM Sans, Devanagari and Tamil. See [creative direction](CREATIVE_DIRECTION.md), [design system](DESIGN_SYSTEM.md) and [asset provenance](ASSET_LICENSES.md).

The [seven chapters](SCROLL_STORYBOARD.md) move from a folded cover to four editable question variants, a live local source example, illustrated routing boundaries, the five-condition atlas, a recorded scientific result and the working assistant. The language control changes the draft. Only a deliberate click starts the local example. The alternate outcomes are labelled illustrations. The architecture examples actually submit fixed local requests and show which of the fifteen stages ran. The research comparison reads Challenge 9 data at depths one, three and five. Direct Recall@3 is 68.18% on 22 supported turns against 61 passages. The earlier 43-passage experiment used different inputs.

The [reading desk](../assets/10r/assistant.jpg) keeps input, language selection, export and reset close to the conversation. Area-specific answers use the original local service. Citations now open a reading panel with the English passage, document metadata, original link and navigation across citations. A relevance score is not a medical assessment. Atlas sections have jump links, the evidence index retains search and filtering, privacy separates emergency and developer controls, and About uses the supported scripts as its graphic.

## Three passes

1. Composition. Compared the first Edge build with the studies. Replaced generic internal titles, landscape tabs and repeated welcome prompts with a two-column reading desk, illustrated volumes and an annotated study opener. See 6c34b5b, 7b164fa and e99c69f.
2. Motion and materials. Improved grazing light, separated alternative outcomes, fixed pause so it preserves the current geometry, limited overdraw and moved WebGL initialization to a worker after measuring a synchronous stall. See dda6091, 5472317 and 34e285a. [Motion details](MOTION_DESIGN.md).
3. Product checks. Corrected the source index numbering, removed a duplicate emergency link, fixed single-section demonstrations, adjusted script spacing and prevented intro replay on returning home. See a97687c, 4cea09c and 571c1b5. [Accessibility](ACCESSIBILITY.md) and [frontend architecture](FRONTEND_ARCHITECTURE.md).

## Verification and handover

- Python 3.11, 226 backend tests and 13 frontend tests passed. Ruff lint, Ruff formatting, Prettier, TypeScript and the production Vite build were checked. There is no dedicated frontend lint command. Non-blocking dependency notices include the Starlette test-client alias, Node module registration and bundled module directives.
- The Edge product and urgent checks used real local answers. They covered English, Hindi, Hinglish, Tamil, follow-up, unsupported questions, diagnosis and dose refusal, evidence, retry, navigation and urgent calls even at the rate limit. The synthetic Hinglish breathing and chest-pain case immediately exposed the India 112 link. The [existing safety record](../reports/safety9.json) contains 77 cases. It remains historical.
- The browser matrix covered eight routes at 1920, 1440, 1280, 1024, 768, 430, 390 and 360 pixels, five condition details, Tamil layout, chart data, Escape, skipped and returning entry, reduced motion, pause, forced WebGL loss, matching citations and a mobile comparison. There were no uncaught page errors in the final replay. A separate [retention run](../reports/retention10r-100.json) checked all 100 questions and exports, bounded context, navigation, reset and empty browser storage.
- Provider availability was read from loopback. The Gemini developer switch was off by default. Live examples explicitly disabled external use. Provider and IndicTrans2 safeguards used local tests. No fresh translation benchmark, model downloads, external medical requests or live paid integrations were needed.
- [Measured performance](FRONTEND_PERFORMANCE.md) includes all six samples, an earlier slow run and the worker correction. Final local LCP ranged from 172 to 1708 ms. Maximum observed shift sum was 0.0535. Physical devices, slower networks, Safari, screen readers and native-language and clinical validation remain open. Synthetic results cannot establish clinical readiness.

To resume, use git log and git status on feat/phase-10r. Run python -m pytest, ruff check ., ruff format --check ., npm test --prefix frontend and npm run build --prefix frontend. Serve with python -m uvicorn src.api:app --host 127.0.0.1 --port 8000 --no-access-log. Run scripts/phase10r.py and scripts/edition_performance.py. Keep scripts/product.py with BH_CHECK_ONLY=1, scripts/urgent.py and scripts/long8.py in separate request windows. Do not publish source captures. The older Living Spectrum branch and PR #2 are separate from this delivery.

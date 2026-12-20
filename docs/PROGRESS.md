# Phase 2 delivery · ArogyaVani

The verified local profile is React + FastAPI on http://127.0.0.1:8000. The original [Phase 1 release](https://github.com/Sushil2k4/BharatHealth-AI/tree/3c36b89) preserves the preliminary results and 58-test baseline. Latest build milestone c125e08. Use `git rev-parse HEAD` for the synchronized reporting commit. See [setup](../README.md), [requirements](PHASE_2.md), [API](API.md), [safety](SAFETY.md) and [remaining work](NEXT_STEPS.md).

## Verified

- API bebfc5b, evidence a50c15e, React fab7de4, conversational routing and audit 297a942, browser and CI 88f3865. No paid resources or subscriptions. Cost ₹0.
- Ruff passed. 85 Python tests passed, none skipped or failed. Local pytest warned about sandbox cache permissions and a dependency deprecation. Vitest passed 3 tests and the TypeScript/Vite production build passed. [GitHub CI passed](https://github.com/Sushil2k4/BharatHealth-AI/actions/runs/50659472981).
- Playwright Edge passed at 1440, 1280, 768, 390 and 360 px. Verified prompt selection, real replies in all four input variants, follow-up, TB spelling, cold clarification, emergency-plus-dosage, citations, filters, navigation, interactive research, mobile retry after interrupted network and dark mode. [Actual screenshots](../assets/product).
- Verified clean ingestion of 43 selected passages from ten official documents, with an individual warning passage per topic. Real E5-large CPU and Chroma smoke test passed all 12 scenarios. [Conversational development prompts](../reports/conversations.json) matched 20/20 after targeted improvements. This is a regression result only.
- [Expanded offline experiment](RESEARCH.md) on the 150-query benchmark. Test recall@3 dropped from 71/75 to 68/75. Fixed windows retrieved 59/75. The full direct pipeline answered 65/75, abstained on ten and handled all 19 test challenges as labeled. [Audit](../reports/audit.json) found 13 unassessed sections and one similar cross-split pair. Machine labels await review.

## Incomplete

Live Groq requires credentials. The optional call validates a constrained selection and cannot freely generate claims. Only mocked provider tests were possible. IndicTrans2 requires the owner's gated access. No independent faithfulness, clinical accuracy, clinical review or translation results. The app has no public deployment. The Phase 2 Docker build reached final image unpacking and was stopped after C: filled. Clearing the project PyTorch package cache recovered about 3.18 GB. Native service remained available. See [operations and account access](DEPLOYMENT.md).

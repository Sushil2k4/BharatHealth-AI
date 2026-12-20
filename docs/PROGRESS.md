# Delivery status · 20 December 2026

**Local academic pilot. Public clinical release withheld.** Repository [Sushil2k4/BharatHealth-AI](https://github.com/Sushil2k4/BharatHealth-AI), branch main. Cloned empty. Last documentation milestone e939da9, current delivery status is the following commit. Use `git rev-parse HEAD` for the exact current hash. Fourteen scoped commits including this report. No paid resources activated. Cost ₹0.

## Verified

- Windows, Python 3.11.15, 16 logical processors, 16 GB system memory. Two fresh sets of seven WHO sources matched 32 reviewed passage hashes. An independent Docker build also matched. No source files or weights tracked.
- CPU E5 large and persistent Chroma, normalized embeddings, model and corpus version checks, filtered warnings, direct top three, localized summaries, emergency-first rules and restricted intent handling. All five example queries returned the intended section in the live smoke test.
- `python -m pytest -q` passed 58 tests with zero failures or skips. Ruff lint and format passed for 20 Python files. `python -m scripts.smoke` passed 12 of 12 real-model scenarios after the safety expansion. The combined dosage/emergency scenario escalated. Missing key, rate limit, timeout, invalid IDs, unsafe drafts, unavailable index and missing warning were tested with local fixtures or mocks. Corrupt on-disk vector contents were not exhaustively fault-tested.
- Streamlit AppTest covered navigation, language override, emergency, clear and missing dashboard data. Local Edge rendered desktop and 390 px mobile without horizontal overflow. A real click expanded the WHO excerpt and the next message escalated. [Screenshots](../assets/desktop.png). GitHub [CI passed](https://github.com/Sushil2k4/BharatHealth-AI/actions/runs/50642022401).
- [150-case dataset](../data/evaluation/core.jsonl), [measured results](../reports/RESULTS.md), [safety replay](../reports/components.json) and [research notes](RESEARCH.md). Held-out recall@3 .94667, fixed-window .84. The local API-free path answered 68/75 supported prompts with expected evidence and handled 19/19 test challenges. Gold labels and translations are pending human review.
- Native localhost, Docker build, container health and cold offline retrieval succeeded. The validation container was stopped. [Exact reproduction commands](../README.md) and [resource measurements](DEPLOYMENT.md).

## Partial or blocked

- Review slides unavailable. Registration numbers kept out of tracked files. SIH references unverified. Source coverage is deliberately narrow. No Indian clinical guidelines added. PDF ingestion is page-specific. General-purpose splitting, conflict detection and multi-condition reasoning are limited. Missing disease-specific red flags for TB, diabetes and fever prevent public release.
- Groq requires a free account key. Llama options requested are currently enterprise-only. Alternative constrained selector tested with mocks only. No unrestricted generation, semantic faithfulness score, clinical validation or LLM safety ablation. IndicTrans2 access terms require the user's account. No translation result reported.
- No public deployment, public cold-start test, ONNX/quantization comparison or clinical approval. No license granted on the owners' behalf. See [next steps](NEXT_STEPS.md) and [corrections](DECISIONS.md).

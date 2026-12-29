# BharatHealth AI

**Multilingual, source-grounded health information research**

[Open BharatHealth AI](https://bharathealth-ai.vercel.app/) · [Ask a question](https://bharathealth-ai.vercel.app/#assistant) · [Production screenshots](assets/121) · [Release verification](docs/PHASE12_1.md)

Ask a general educational question in English, Hindi, Hinglish or Tamil. Try “Explain the difference between dengue and malaria”, then “Which of these is caused by a parasite?” and “Explain their prevention methods in a table.” Open the citations to inspect the public summaries and official links.

The hosted assistant performs live FastAPI retrieval over precomputed multilingual E5 section vectors. Its vocabulary is limited. Unrecognized wording may require rephrasing. Use only general, nonpersonal questions. The server can reconstruct accepted terms. Adults only. This research prototype awaits independent clinical and language review.

![Live composer](assets/121/assistant.jpg)

[Comparison](assets/121/answer4.jpg) · [Contextual prevention table](assets/121/answer6.jpg) · [Tamil on mobile](assets/121/answer11.jpg) · [Public and local capabilities](docs/DEPLOYMENT_PARITY.md)

Use `npm ci --prefix frontend`, `npm run build:live --prefix frontend` and `python scripts/stage121.py --site` for the [isolated live deployment](docs/LIVE_DEPLOYMENT.md). The archived `build:public` command produces the recorded Phase 12 fallback only.

## Local research edition

[Phase 9 results](docs/PHASE9.md) · [Current architecture](docs/FINAL_ARCHITECTURE.md) · [Research summary](docs/RESEARCH_CONSOLIDATION.md) · [Phase 10 interface and tests](docs/PHASE10.md)

Local research prototype with 61 passages from 16 documents. The Phase 9 48-turn synthetic test matched all expected actions and covered all 22 evidence targets. Raw-query Recall@3 was 68.18%. Independent clinical and multilingual review is pending. See the [evaluation limits](docs/EVALUATION_METHODOLOGY.md).

[Phase 8 report](docs/PHASE8.md) · [Conversation architecture](docs/CONVERSATION_ARCHITECTURE.md) · [30 browser examples](docs/PHASE8_CASES.md) · [Evidence matrix](docs/COVERAGE8.md)

[Phase 7 safety and live results](docs/PHASE7.md) · [23 before-and-after cases](docs/PHASE7_CASES.md) · [Research dashboard](assets/phase7/study.png)

[Phase 6 results](docs/PHASE6.md) · [Browser comparisons](docs/PHASE6_CASES.md) · [Routing audit](docs/PHASE6_ROOT_CAUSE.md) · [Dashboard](assets/phase6/study.png)

[Phase 5 findings](docs/PHASE5.md) · [Translation benchmark](reports/paired5.json) · [Research dashboard](assets/phase5/study.png)

[Phase 4 findings](docs/PHASE4.md) · [Nine browser examples](docs/PHASE4_CASES.md) · [Side-by-side comparison](assets/phase4/D.png)

Ask questions in English, Hindi, Hinglish or Tamil. Explore cited public health passages about dengue, malaria, tuberculosis, type 2 diabetes and acute fever. Source excerpts remain in English. Fever alone cannot establish a viral cause. Seasonal influenza is one qualified example.

**Earlier Living Spectrum captures**

[Opening](assets/spectrum/opening.jpg) · [Mobile](assets/spectrum/mobile.jpg) · [Source map](assets/spectrum/network.jpg) · [Assistant](assets/spectrum/assistant.jpg) · [Research](assets/spectrum/research.jpg) · [Living Spectrum gallery](assets/spectrum)

**Earlier Phase 10 captures**

[Assistant](assets/phase10/assistant.jpg) · [Comparison](assets/phase10/comparison.jpg) · [Mobile](assets/phase10/mobile.jpg) · [Research](assets/phase10/research.jpg) · [All Phase 10 captures](assets/phase10)

**Earlier interface archive**

[Emergency alert](assets/product/emergency.png) · [Duration follow-up](assets/product/duration.png) · [Mobile](assets/product/mobile-chat.png) · [Conversation](assets/product/followup.png) · [Citations](assets/product/citations.png) · [Research lab](assets/product/research.png) · [Interactive architecture](assets/product/architecture.png) · [All captures](assets/product)

> Educational prototype awaiting clinical and language review. Do not use it for diagnosis, prescribing or triage. For emergencies in India, [call 112](https://www.mha.gov.in/index.php/scheme/dial-112-emergency-response-support-system-erss). No endorsement by public authorities. Keep personal details out of questions.

## Run locally

Use Python 3.11, Node 24 or newer and Git on x86-64 Windows or Linux. The first build downloads the official documents, Python packages and 2.24 GB model. Allow several GB of free RAM and storage.

```powershell
git clone https://github.com/Sushil2k4/BharatHealth-AI.git
cd BharatHealth-AI
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
npm ci --prefix frontend
npm run build --prefix frontend
python -m src.corpus
python -m src.supplement
python -m src.search
python -m uvicorn src.api:app --host 127.0.0.1 --port 8000 --no-access-log
```

On Linux use `python3.11 -m venv .venv` and `source .venv/bin/activate`. Open [BharatHealth AI](http://127.0.0.1:8000). No provider key required. Use one worker. The health endpoint reports cold until the first retrieval, then loading and ready. Emergency escalation runs locally while retrieval initializes. See [deployment](docs/DEPLOYMENT.md) for Docker, Vite development, gated accounts and free hosting constraints. Streamlit remains a legacy internal view only. Native execution was verified. The Phase 2 Docker build was interrupted during image unpacking due to disk exhaustion.

## How it works

```mermaid
flowchart LR
 UI[React client] --> API[FastAPI]
 API --> E{Emergency}
 E -->|yes| U[Local escalation]
 E -->|no| I{Intent and scope}
 I -->|restricted| R[Refusal or clarification]
 I -->|allowed| Q[Bounded references and section planning]
 Q --> M[Multilingual E5 large]
 M --> C[Chroma top three or filtered section searches]
 C --> G{Relevance and section}
 G -->|missing| A[Abstain]
 G -->|match| W[Validated condition warnings]
 W -->|missing| A
 W --> S[Local summary or opt-in Gemini or Groq composition]
 S --> V[Validate claim and citation]
 V --> O[Localized response with warning]
```

The browser keeps all turns in tab memory until reset or reload. Export downloads a private JSON file. Only bounded metadata such as topic labels and public evidence IDs can carry over to the local server. External research mode requires `BH_DEVELOPER_MODE=free-research` and explicit opt-in under Trust & safety. Gemini is the default external provider. Only vocabulary-checked single-section educational questions on the private loopback server support opt-in developer experiments. The provider receives a topic, language, public excerpts and localized facts. Free-form questions remain with the app. See [configuration and terms](docs/DEPLOYMENT.md#optional-developer-experiments). The default path selects a localized summary bound to a verified passage. Explore conditions, filter the evidence library or inspect sanitized traces without disabling safety checks. [API and architecture](docs/API.md) · [Safety and limitations](docs/SAFETY.md) · [Source manifest](data/manifest.json).

## What we measured

| Held-out retrieval | Positive N | Precision@3 | Recall@3 | MRR@3 |
|---|---:|---:|---:|---:|
| [Original 32 passages](https://github.com/Sushil2k4/BharatHealth-AI/tree/3c36b89/reports) |75|31.56%|94.67%|.8756|
| 43 passages, section aware |75|30.22%|90.67%|.8467|
| [IndicTrans2 then E5, 43 passages](reports/paired5.json) |75|32.89%|98.67%|.9556|
| 44 fixed windows |75|26.22%|78.67%|.6267|
| [43 conversational](reports/phase3.json) |75|31.56%|94.67%|.9000|

The conversational variant retrieved 71/75 assigned sections and answered 60/75. More conservative fever handling reduced coverage. Hinglish retrieval improved from 9/13 to 11/13. A separate [synthetic emergency set](reports/emergency.json) had 24 true positives and 24 true negatives. Human assessment remains outstanding.

Under the new guardrails the [isolated direct replay](reports/phase3-direct.json) answered 57/75 with unchanged rankings. The following figures describe the historical Phase 2 run.

The expanded collection retrieved the single labeled passage for 68 questions. The complete direct pipeline answered 65 and abstained on 10. All 19 held-out challenge actions matched expectations, including six emergencies. The synthetic benchmark uses one relevant passage per positive, so precision@3 cannot exceed 33.33%. These are retrieval and routing results only. The separate local translation-first run retrieved 74/75. Independent semantic faithfulness review remains pending. [Research design](docs/RESEARCH.md) · [Case outcomes](reports/cases.csv) · [Release status](docs/PROGRESS.md).

## Verification

Run from another activated terminal at the repository root. The browser test uses Edge on Windows or Chromium on Linux (`python -m playwright install chromium`). It expects a fresh local server and updates screenshots. Direct replays go to `.local/replay`. The conversational and emergency scripts regenerate their own Phase 3 files. Keep human annotations separate.

```sh
ruff check .
ruff format --check .
python -m pytest -q
npm test --prefix frontend
python -m scripts.smoke
python scripts/spectrum.py
python scripts/entry10.py
python scripts/phase10.py
# In a fresh rate window, set BH_CHECK_ONLY=1 to preserve earlier captures
python scripts/product.py
python -m eval.measure
python -m eval.report
python -m eval.ablate
python -m eval.audit
python -m eval.guardrails
python -X utf8 -m eval.phase3
# Run in a fresh rate-limit window
python scripts/urgent.py
```

[Academic attribution and viva](docs/VIVA.md) · [Review corrections](docs/DECISIONS.md) · [Contributing](CONTRIBUTING.md) · [Privacy](SECURITY.md)

## Rights

No software license has been granted by the owners yet. Models, documents and dependencies retain their own terms. Check [WHO permissions](https://www.who.int/about/policies/publishing/copyright) and each Indian publisher's terms before reuse. Keep extracted material and Docker images local until rights are cleared.

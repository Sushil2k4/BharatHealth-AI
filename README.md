# BharatHealthAI · ArogyaVani

**Verified health knowledge. In your language.**

A research prototype for asking questions in English, Devanagari Hindi, Romanized Hindi (Hinglish) and Tamil against English WHO evidence. It covers dengue, malaria, tuberculosis, type 2 diabetes and acute fever. A fever alone cannot identify a viral illness. Seasonal flu appears only as a qualified example.

> Educational use only. No clinical validation. This app cannot diagnose, prescribe, determine that someone is safe or replace a clinician. For an emergency in India, [call 112](https://www.mha.gov.in/index.php/scheme/dial-112-emergency-response-support-system-erss). Avoid personal data. No endorsement by WHO or government agencies.

![Desktop advisory](assets/desktop.png)

[Mobile view](assets/mobile.png) · [Expanded evidence](assets/evidence.png) · [Measured results](reports/RESULTS.md) · [Release status](docs/PROGRESS.md) · [Demo and viva](docs/VIVA.md)

## Research question

How often does a vernacular question retrieve the intended section of an English public health document? How much does deterministic screening change answer coverage? Long guidelines and language barriers make even reliable information hard to use. This project separates retrieval, permission to answer and the clinical meaning of an answer.

```mermaid
flowchart LR
 A[Question] --> B{Emergency?}
 B -->|yes| E[Local emergency response]
 B -->|no| C{Restricted intent?}
 C -->|yes| R[Refuse]
 C -->|no| D[Scope and topic]
 D --> F[Multilingual E5 large]
 F --> G[Chroma cosine top 3]
 G --> H{Threshold and section}
 H -->|pass| I[Filtered warning lookup]
 H -->|fail| X[Abstain]
 I -->|missing| X
 I --> J[Localized summary or constrained Groq selection]
 J --> K[Validate citation and claim]
 K --> L[Attach warning and sources]
```

The local path works without an API key. The six views include a session-only advisory, condition explorer, evidence library, measured research dashboard, safety walkthrough and academic context. Evidence includes source metadata, English excerpts, links, PDF page where available and retrieval scores. The corpus contains 32 selected passages from [seven WHO documents](data/manifest.json). Coverage is limited. Three topics rely on general infection warnings.

## Reproduce on CPU

Use Python 3.11 and an x86-64 Windows or Linux machine. Leave room for a 2.24 GB model, Python packages, caches and several GB of working memory. The first run needs internet access. Run commands at the repository root.

```powershell
git clone https://github.com/Sushil2k4/BharatHealth-AI.git
cd BharatHealth-AI
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m src.corpus
python -m src.search
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8502
```

On Linux use `python3.11 -m venv .venv` and `source .venv/bin/activate` instead of the two Windows environment commands. The tested CPU package pin targets Windows and Linux. For macOS use the Linux container on compatible hardware. Open [the local app](http://127.0.0.1:8502). To configure the initial threshold explicitly use `$env:BH_THRESHOLD='0.76'` or `export BH_THRESHOLD=0.76`. [.env.example](.env.example) lists optional environment variables. Files named .env are never loaded automatically. See [deployment](docs/DEPLOYMENT.md) for Docker, cold starts, costs and provider consent.

```sh
python -m pytest -q
ruff check .
ruff format --check .
python -m scripts.smoke
python -m eval.dataset
python -m eval.measure
python -m eval.report
python -m eval.ablate
```

Use a second activated terminal for checks while Streamlit runs. `scripts/browser.py` expects the app on 8502 and local Edge on Windows, or `python -m playwright install chromium` on Linux. It updates the screenshots. The dataset builder regenerates machine annotations only. Preserve any human annotations separately. Research runs replace local reports. [Methodology and translation instructions](docs/RESEARCH.md).

## Pilot findings

| Held-out retrieval method | Queries | P@3 | R@3 | MRR@3 |
|---|---:|---:|---:|---:|
| Direct, section-aware | 75 | .3156 | .9467 | .8756 |
| Direct, 48-word windows | 75 | .2800 | .8400 | .7156 |

The end-to-end system answered 68 of 75 in-scope questions and abstained on seven. It escalated all six test emergencies and refused all six restricted requests. Both counts are too small to establish reliability. One gold section per prompt caps P@3 at 1/3. These are synthetic questions with machine-generated relevance labels. Translation results, independent faithfulness scores and clinical accuracy remain unmeasured. [Case outcomes](reports/cases.csv) · [Summary](reports/summary.json) · [Safety replay](reports/components.json).

## Academic context

**BharatHealthAI: A Cross-Lingual, Source-Grounded RAG Framework with Deterministic Clinical Guardrails for Vernacular Health Advisory**

SRM Institute of Science and Technology · School of Computing · Department of Computing Technologies · 21CSP401L Major Project · Batch B679

Divyansh Kumar Singh and Sushil Kumar Mishra, guided by Dr. S. Delsi Robinsha. The educational goals align with SDG 3 and SDG 10.

Research foundations include [Ranaldi, Haddow and Birch, EACL 2026](https://aclanthology.org/2026.findings-eacl.35/), [Multilingual E5](https://huggingface.co/intfloat/multilingual-e5-large) and [IndicTrans2](https://huggingface.co/ai4bharat/indictrans2-indic-en-dist-200M). See [review corrections](docs/DECISIONS.md), [architecture and safety](docs/SAFETY.md), [contributing](CONTRIBUTING.md) and [security](SECURITY.md).

## Rights

No software license has been granted by the owners yet. All rights reserved pending their selection. Source documents, models and packages retain their own terms. Review [WHO permissions](https://www.who.int/about/policies/publishing/copyright) before reuse. Local summaries and translations are project-authored drafts. WHO has not reviewed them. Do not redistribute the built image or extracted corpus without clearing rights.

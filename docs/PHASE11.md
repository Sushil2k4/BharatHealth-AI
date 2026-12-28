# Phase 11 release handover

Started on feat/phase-10r at 3c5e395 with clean status and passing GitHub checks. Local main was behind origin/main 05f4839. The only remote main-only commit was PR 1. Merge base 185f418 and initial merge-tree matched the feature tree exactly. No local user edits to preserve. Existing Edge and Chromium available on Windows. Node 26.12.1, Python 3.11.15, 76 GiB free on E. Production FastAPI on loopback. Cached E5 and optional Indic files present. No Docker build or deployment.

## Release decision

- **Local research** is ready for synthetic use with the cached model.
- **Academic demonstration** is ready with supervision and a warm worker.
- **Portfolio** screenshots are available for private presentation. Clear rights before public use.
- **Public synthetic demonstration** is a Phase 12 candidate only.
- **Public live assistant** remains blocked by hosting, privacy, dependency and validation gaps.
- **Clinical use** is unsupported.

[QA and screenshots](QA_MATRIX.md) · [Performance](PERFORMANCE_FINAL.md) · [Security and privacy](SECURITY_AUDIT.md) · [Assets](ASSET_LICENSES.md) · [Deployment](DEPLOYMENT_FEASIBILITY.md)

## Handover

The feature branch had 88 unique commits at entry. Tested app checkpoint 426b04a. Preserve PR 1 ancestry. Check delivery using git log --oneline 3c5e395..feat/phase-10r, git diff feat/phase-10r origin/main and [Actions](https://github.com/Sushil2k4/BharatHealth-AI/actions). Require identical trees at integration. No new corpus, model changes, billing, external provider calls or API tokens.

Use Python 3.11 and [local setup](../README.md). Run npm ci --prefix frontend, npm run build --prefix frontend, python -m pytest, ruff check ., ruff format --check ., npm test --prefix frontend and frontend/node_modules/.bin/prettier --check frontend/src. Start one worker. Run the live suites in another terminal in separate rate windows.

```sh
python -m uvicorn src.api:app --host 127.0.0.1 --port 8000 --no-access-log
python scripts/reading.py release11
python -c "from eval.check10r3 import check; check('release11')"
python scripts/six11.py
npm install --prefix .local/qa11 --ignore-scripts --no-fund --no-audit axe-core@4.14.1
python scripts/access11.py
python scripts/phase10r.py layouts opening
python scripts/retention10r3.py
python -c "from eval.safety7 import run; run('.local/safety11.json')"
python -c "from eval.guardrails import measure; print(measure()['all'])"
```

Windows browser harness expects Edge, Chrome and a Playwright Chromium shell. Retention and timing require the private synthetic trace from scripts/reading.py after. Use separate output paths for historical reruns. Here scripts/challenge10r3.py wrote to .local/context11-final.json, layouts and retention used private output copies. Preserve the original reports. No independent clinical or translation assessment.

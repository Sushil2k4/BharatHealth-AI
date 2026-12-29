# Phase 12.1 supersedes the recorded primary assistant

The [assistant](https://bharathealth-ai.vercel.app/#assistant) now performs live educational retrieval. See [edition differences](DEPLOYMENT_PARITY.md). The following describes the archived build only. Its URLs now point to the live release.

# Two editions, one application

[Public home](https://bharathealth-ai.vercel.app/) · [Guided assistant](https://bharathealth-ai.vercel.app/#assistant) · [Source index](https://bharathealth-ai.vercel.app/#evidence) · [Research](https://bharathealth-ai.vercel.app/#research)

The public site is a static research demonstration. A visitor chooses from ten scenarios and can advance through 19 recorded turns. The English comparison retains the two topics through a parasite question, a prevention table and a bibliography. The diabetes sequence moves from Hindi through simplification, Tamil and English. Four dengue turns show independently recorded language variants. Seven short examples cover malaria, tuberculosis, acute viral fever, scope, clarification, refusal and emergency escalation. The emergency reply is a simulation. The 112 link is real and requires a visitor action.

## Provenance

The comparison and diabetes groups use turns 6–9 and 11–14 from the synthetic [development session](../eval/turns10r3.txt). The other 11 answers came from the local server using fixed prompts and external generation disabled. Response text, blocks, warning and trace measurements refer to those recordings. Each citation joins a verified ID with publication metadata and the project's English claim in place of publisher text. The original publication remains linked. No unseen conversation or visitor question is processed. Recording language and clinical quality await independent review.

The portfolio Vite mode substitutes the #edition module at build time. Only this mode imports [examples](../frontend/demo/examples.json). Chart data comes from selected fields in published experiments through [reports.mjs](../frontend/demo/reports.mjs). Historical provider results describe their own experiments. No live generation runs here. There is no public chat composer, user account, health submission endpoint, analytics integration, model or provider credential. Source filtering and navigation run in memory. Vercel can receive request metadata, including IP addresses. Following an external link contacts its publisher.

## Reproduce

From the repository root use Node 24 as in CI. The release was built locally with Node 26.12.1.

```sh
npm ci --prefix frontend --no-fund --no-audit
npm run build:public --prefix frontend
python -m http.server 4173 --bind 127.0.0.1 --directory frontend/portfolio
# Separate terminal with Python Playwright and Edge
python scripts/public_browser.py
```

The static build needs no Python, model, local server or .env file. The HTTP server above is for preview only. For the full private application follow [local setup](../README.md#run-locally) and use npm run build --prefix frontend. It writes frontend/dist separately. Never publish that directory or the checkout.

Only to intentionally refresh the synthetic recordings, use the local research setup and a fresh rate window for each live script. Run python scripts/reading.py release11, then python scripts/capture12.py and python -m scripts.public12. These commands regenerate local captures and replace the projected fixture. Use an isolated checkout if preserving original private captures. Review the diff and verify the public files before releasing. Timing values can change. Never substitute personal prompts. The cover can be reproduced with python scripts/preview12.py while previewing the portfolio at port 4173. See [deployment](DEPLOYMENT.md) for publication.

# Deployment and account access

## Current production

Follow [live release operations](LIVE_DEPLOYMENT.md) and [public privacy controls](SECURITY_AUDIT.md). The static instructions below apply only to historical rollback.

## Phase 12 static portfolio archive

[Production](https://bharathealth-ai.vercel.app/) · [Assistant](https://bharathealth-ai.vercel.app/#assistant) · [Release record](PHASE12.md)

Vercel Hobby, project bharathealth-ai. The account was checked with vercel teams ls. The [terms](https://vercel.com/legal/terms) allow personal or noncommercial use. [Hobby limits](https://vercel.com/docs/plans/hobby) include 100 GB fast transfer. Quotas can interrupt availability. Check current terms and account status before each release. Stop on any paid plan, trial or payment request.

The CLI publishes a separate temporary static root. No Git integration, automatic deployment or remote npm commands. Framework Other, project root dot, no environment variables required. Build locally in frontend, then copy the verified frontend/portfolio tree to public inside the temporary root. The [configuration](../frontend/demo/vercel.json) sets public as the output and includes CSP, framing protection, referrer and permissions policies. Hash routes load the same index on refresh. Use /#assistant rather than /assistant. No catch-all API rewrite.

From a clean checkout on the authorized Hobby account after CI, run in PowerShell with Node and Vercel CLI installed. Check the selected project and domain before production promotion. The link command can create .env.local, so link in a separate temporary directory. Copy only project metadata to the fresh upload directory. Do not upload the checkout or link directory.

```powershell
npm.cmd ci --prefix frontend --no-fund --no-audit
if ($LASTEXITCODE) { throw "Install failed" }
npm.cmd run build:public --prefix frontend
if ($LASTEXITCODE) { throw "Build failed" }
vercel.cmd teams ls
vercel.cmd project inspect bharathealth-ai --scope sushil2k4s-projects
$sha = git rev-parse HEAD
$link = node frontend/demo/stage.mjs
if ($LASTEXITCODE) { throw "Staging failed" }
vercel.cmd link --cwd $link --project bharathealth-ai --scope sushil2k4s-projects --yes
if ($LASTEXITCODE) { throw "Link failed" }
$stage = node frontend/demo/stage.mjs
if ($LASTEXITCODE) { throw "Site verification failed" }
New-Item -ItemType Directory -Path (Join-Path $stage '.vercel') | Out-Null
Copy-Item -LiteralPath (Join-Path $link '.vercel/project.json') -Destination (Join-Path $stage '.vercel/project.json')
Get-ChildItem -Force -LiteralPath $stage
vercel.cmd deploy --cwd $stage --prod --scope sushil2k4s-projects --meta "releaseCommit=$sha" --non-interactive
if ($LASTEXITCODE) { throw "Deployment failed" }
python scripts/verify_static.py
python scripts/public_browser.py --production
```

Keep any temporary auth files private and remove the CLI-generated token file from the verified temporary link folder after use. A Vercel ready status alone is insufficient. Inspect the unauthenticated production domain. For rollback select a previously verified static deployment or rebuild the last good static commit. The private application and its data must never be uploaded.

## Private local demonstration

Use [the README setup](../README.md) from the repository root. The production server binds to localhost on port 8000 with access logging off. The Vite developer option is `npm run dev --prefix frontend` in another terminal with the API running. It proxies /api to port 8000. Restart the Python worker after source or corpus updates. Use one worker to avoid duplicating E5 memory.

```sh
docker build -t bharathealthai:v2 .
docker run --rm -d --name bharathealthai-v2 -p 127.0.0.1:8510:8000 bharathealthai:v2
curl -f http://127.0.0.1:8510/api/health
docker stop bharathealthai-v2
```

**Phase 2 Docker verification is incomplete.** The build completed npm, Python dependencies, all 43 passages and E5 indexing. Docker filled C: while unpacking the image on Windows. The build was interrupted, and clearing the project’s PyTorch package cache recovered about 3.18 GB. Docker layers can still occupy space. Use the verified native app. Before retrying, allocate Docker storage on a drive with adequate headroom and confirm the health endpoint and a real chat request. No indiscriminate pruning or virtual disk manipulation was performed.

The Node 24 stage builds static assets. Python 3.11 downloads and verifies the release and E5 large, then embeds the corpus once. Starting a new container restores the image's model, locked excerpts and Chroma collection. The service runs as an unprivileged user with Hugging Face offline mode. The runtime never embeds the corpus on a request. Chroma may write internal files to the ephemeral layer. Health verifies the process only. Ask a synthetic dengue question to test the model. Never publish the built image without clearing source redistribution rights.

The Phase 2 Windows CPU experiment loaded the index and model in 7.70 seconds with cached weights. Peak working set was 1,790,259,200 bytes. Warm median / p95 were 115.2 / 156.8 ms for embedding, 1.20 / 1.70 ms for Chroma search and 109 / 157.3 ms over mixed routes including bypasses. Working set does not measure all committed memory. Paging, especially alongside Docker on 16 GB machines, can greatly increase cold latency. These are local process measurements, not service guarantees. No quantized substitute was used.

If a source no longer matches, inspect the publisher and the selected section. Do not automatically replace hashes. Review citations, translations and rights before refreshing a release. For index corruption preserve the original directory, then rerun ingestion and indexing from a clean checkout. The default guardrail threshold is 0.76. Set BH_THRESHOLD only for controlled studies.

## Zero-cost decision

- [Render](https://render.com/pricing) lists 512 MB for the free web instance, below measured residency. [Free services](https://render.com/docs/free) also sleep after inactivity and have ephemeral filesystems.
- [Hugging Face Spaces](https://huggingface.co/docs/hub/spaces-overview) lists CPU Basic at 16 GB, two cores and 50 GB ephemeral storage, but creating a Docker Space requires a paid plan. Free static hosting cannot serve the index. A possible Gradio ZeroGPU exception for eligible accounts does not run this Docker architecture.
- [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) hosts static content, with a published site size limit of 1 GB. A detached client without a reachable backend could not answer. [GitHub Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) standard public runners handle CI and manual experiments only.
- [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app) lists variable memory up to about 2.7 GB. It cannot host the primary FastAPI application as configured.

No publicly reachable service or billed resource was provisioned. An owner-authorized free host capable of the full container, clinical review, source rights clearance, TLS, provider privacy review and deployment-level abuse controls remain outstanding.

## Phase 8 evidence upgrade

Run `python -m src.supplement` using the prepared local cache before starting the current build. This checks `data/phase8.json` and writes a separate processed overlay. Keep prior manifests and indexes for historical replays. The [Phase 7 study](PHASE7.md) used the private developer profile. Its research driver explicitly opts in and makes real calls. Keep it separate from automated CI.

## Optional CPU translation

Prepare the pinned cache using the authenticated [Phase 5 instructions](PHASE5.md) including the Windows toolkit and offline translation experiment. Set `$env:BH_LOCAL_TRANSLATION="on"` in the server shell before starting Uvicorn to allow local fallback on eligible retrieval misses. Leave it unset to skip this stage. The application does not download weights. Missing resources, timeout and busy workers leave local handling available. See [measured worker costs](PHASE6.md#reliability-and-performance).

## Optional developer experiments

Only for adult professional developers running educational research privately on loopback. Review [Gemini terms](https://ai.google.dev/gemini-api/terms), [prohibited use](https://policies.google.com/terms/generative-ai/use-policy), [pricing](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.5-flash-lite) and [model support](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite). Do not use for clinical practice, personal medical advice, a consumer service or an audience including minors. Free-tier data may be retained, reviewed by people and used for product improvement. Never submit personal or confidential information. No provider is required.

1. Confirm eligibility and a free project without billing in [AI Studio](https://aistudio.google.com/apikey). If unavailable, stay local. The code cannot verify your account tier.
2. Edit the ignored project-root `.env`. Only create it from `.env.example` if missing. Enter your own key after `GEMINI_API_KEY=`. Keep `LLM_PROVIDER=gemini` and `GEMINI_MODEL=gemini-3.5-flash-lite`. Process variables take precedence. Never use a VITE variable.
3. In the private server shell set `$env:BH_DEVELOPER_MODE="free-research"` before starting `python -m uvicorn src.api:app --host 127.0.0.1 --port 8000 --no-access-log`. Open Trust & safety, review the conditions and select “I meet these conditions and enable research mode” only if eligible. Eligible examples route automatically while enabled. Disable the setting or reload to revoke browser consent. Check the actual mode and citations. A configured provider alone does not verify live success.
4. `LLM_PROVIDER=local` disables providers. To test Groq separately, set `LLM_PROVIDER=groq` and supply `GROQ_API_KEY` only on an eligible free account after reviewing its terms. The model defaults to `openai/gpt-oss-20b`. No automatic cross-provider retry.

The ordinary composer has no provider checkbox. Eligible single-topic educational examples require both server and browser enablement. See [Phase 6](PHASE6.md). Run `python scripts/generation.py --canonical --free-project` for one synthetic check only after confirming eligibility and the free tier. An allowed request sends a fixed topic and language plus up to two public passages with identifiers and project summaries. No chat text or patient history is included. One attempt uses a 10-second HTTP timeout, a 1,024 token cap and structured output. The service rejects altered facts and wrong citations, uses local summaries on errors and withholds answers on explicit abstention. Do not proxy this development server to public users. The [live check](RESEARCH.md#live-gemini-check) verified the Gemini path. Account eligibility and quotas can change.

## Optional IndicTrans2

Sign in and review the [checkpoint terms](https://huggingface.co/ai4bharat/indictrans2-indic-en-dist-200M). Submit the publisher's request form and wait for granted access. Generate a read-only token at [Hugging Face settings](https://huggingface.co/settings/tokens) restricted to this model. Set HF_TOKEN for the isolated research process through a secret manager or masked terminal input. Use the verified [Phase 5 workflow](PHASE5.md#reproduction) for local offline translation. Review the pinned remote code before executing. Never put either token in browser code, screenshots, version control or chat. The project-root ignored .env was used for the Phase 5 model download. The app can use local query translation on eligible misses with the CPU switch enabled. It never exposes a translation endpoint.

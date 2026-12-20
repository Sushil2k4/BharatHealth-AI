# Deployment and account access

## Primary demonstration

Use [the README setup](../README.md) from the repository root. The production server binds to localhost on port 8000 with access logging off. The Vite developer option is `npm run dev --prefix frontend` in another terminal with the API running. It proxies /api to port 8000. Restart the Python worker after source or corpus updates. Use one worker to avoid duplicating E5 memory.

```sh
docker build -t arogyavani:v2 .
docker run --rm -d --name arogyavani-v2 -p 127.0.0.1:8510:8000 arogyavani:v2
curl -f http://127.0.0.1:8510/api/health
docker stop arogyavani-v2
```

**Phase 2 Docker verification is incomplete.** The build completed npm, Python dependencies, all 43 passages and E5 indexing. Docker filled C: while unpacking the image on Windows. The build was interrupted, and clearing the project’s PyTorch package cache recovered about 3.18 GB. Docker layers can still occupy space. Use the verified native app. Before retrying, allocate Docker storage on a drive with adequate headroom and confirm the health endpoint and a real chat request. No indiscriminate pruning or virtual disk manipulation was performed.

The Node 24 stage builds static assets. Python 3.11 downloads and verifies the release and E5 large, then embeds the corpus once. Starting a new container restores the image's model, locked excerpts and Chroma collection. The service runs as an unprivileged user with Hugging Face offline mode. The runtime never embeds the corpus on a request. Chroma may write internal files to the ephemeral layer. Health verifies the process only. Ask a synthetic dengue question to test the model. Never publish the built image without clearing source redistribution rights.

The measured Windows CPU experiment loaded the index and model in 7.70 seconds with cached weights. Peak working set was 1,790,259,200 bytes. Warm median / p95 were 115.2 / 156.8 ms for embedding, 1.20 / 1.70 ms for Chroma search and 109 / 157.3 ms over mixed routes including bypasses. Working set does not measure all committed memory. Paging, especially alongside Docker on 16 GB machines, can greatly increase cold latency. These are local process measurements, not service guarantees. No quantized substitute was used.

If a source no longer matches, inspect the publisher and the selected section. Do not automatically replace hashes. Review citations, translations and rights before refreshing a release. For index corruption preserve the original directory, then rerun ingestion and indexing from a clean checkout. The default guardrail threshold is 0.76. Set BH_THRESHOLD only for controlled studies.

## Zero-cost decision

- [Render](https://render.com/pricing) lists 512 MB for the free web instance, below measured residency. [Free services](https://render.com/docs/free) also sleep after inactivity and have ephemeral filesystems.
- [Hugging Face Spaces](https://huggingface.co/docs/hub/spaces-overview) lists CPU Basic at 16 GB, two cores and 50 GB ephemeral storage, but creating a Docker Space requires a paid plan. Free static hosting cannot serve the index. A possible Gradio ZeroGPU exception for eligible accounts does not run this Docker architecture.
- [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) hosts static content, with a published site size limit of 1 GB. A detached client without a reachable backend could not answer. [GitHub Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) standard public runners handle CI and manual experiments only.
- [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app) lists variable memory up to about 2.7 GB. It cannot host the primary FastAPI application as configured.

No publicly reachable service or billed resource was provisioned. An owner-authorized free host capable of the full container, clinical review, source rights clearance, TLS, provider privacy review and deployment-level abuse controls remain outstanding.

## Optional Groq

The requested Llama variants are enterprise-only in the checked [model list](https://console.groq.com/docs/models). The adapter defaults to openai/gpt-oss-20b. [Free limits](https://console.groq.com/docs/rate-limits) listed 10 requests/minute, 100/day, 8K tokens/minute and 200K/day. Check the account's actual limits. Do not enable billing. On an eligible account create a project key in [Groq Console](https://console.groq.com/keys). In an activated PowerShell terminal use a masked prompt, never a literal secret or a VITE variable.

```powershell
$env:GROQ_API_KEY = [Net.NetworkCredential]::new('', (Read-Host 'Groq key' -AsSecureString)).Password
python -m uvicorn src.api:app --host 127.0.0.1 --port 8000 --no-access-log
Remove-Item Env:GROQ_API_KEY
```

Stop the previous local server before starting another on the same port. Refresh the client and explicitly opt in for a synthetic question. Check for the Groq validated selection mode. Model and evidence IDs must match the allowed candidate exactly. The adapter makes a single request at temperature 0.1 with up to 800 completion tokens and a 10-second HTTP phase timeout. Invalid drafts, provider rejection, rate limits and timeouts return a visibly labeled local fallback. Live account compatibility is unverified.

## Optional IndicTrans2

Sign in and review the [checkpoint terms](https://huggingface.co/ai4bharat/indictrans2-indic-en-dist-200M). Submit the publisher's request form and wait for granted access. Generate a read-only token at [Hugging Face settings](https://huggingface.co/settings/tokens) restricted to this model. Set HF_TOKEN through the same masked process-level method. Follow the separate Linux environment instructions in [research](RESEARCH.md). Review the pinned remote code before executing. Never put either token in browser code, screenshots, version control or chat. No token was available during this delivery.

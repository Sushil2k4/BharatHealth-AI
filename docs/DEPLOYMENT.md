# Local deployment and operational notes

## Verified profile

CPU-only Python 3.11 with the original E5 large checkpoint. The native Windows build took 56.21 s with weights present. Peak process working set was 1,940,316,160 bytes during that build, with 4,541,583,360 bytes of private memory at sampling. The 16 GB system was under memory pressure. The evaluation cold load took 21.85 s. Warm median / p95 were 249.8 / 335.6 ms for embedding, 2.07 / 2.72 ms for Chroma and 237.5 / 332.4 ms across all routes. The mixed-route median is lower because some decisions bypass retrieval. No external generation was timed.

```sh
docker build -t arogyavani:pilot .
docker run --rm -d --name arogyavani-pilot -p 127.0.0.1:8510:8501 arogyavani:pilot
curl -f http://127.0.0.1:8510/_stcore/health
docker exec arogyavani-pilot python -c "from src.pipeline import ask; from src.search import Index; print(ask('How can I prevent dengue?',Index).reason)"
docker stop arogyavani-pilot
```

The tested Docker build downloaded sources and weights, built 32 vectors, then started Streamlit on 8501 as an unprivileged user. The image baked in the cached model, corpus and versioned collection. New containers start from the same image on ephemeral storage. Runtime performs no re-embedding. Chroma can maintain internal files in the writable layer. It is logically read-only during service, not a filesystem read-only deployment. Docker reported image size 1,885,600,270 bytes. Container build-step RSS at sampling was 2,039,869,440 bytes. The local health check returned OK. A cold Docker exec probe with offline Hugging Face access returned VERIFIED_SECTION after 45.71 s. This was a local test before the final pattern expansion. No public endpoint was created. Health alone does not test model readiness.

When a source changes, do not remove the lock. Review the changed sections and translations, refresh checksums after review and rebuild the dataset and evaluation. If Chroma is missing, build with `python -m src.search`. For corruption, preserve the old data directory for inspection and rebuild in a clean clone. Restart Streamlit after changing code or data because file watching is disabled. Slow first requests may reflect download, verification or memory paging. No quantization, ONNX conversion or model downgrade was benchmarked.

## Hosting assessment

- [Render](https://render.com/pricing) lists 512 MB on the free web instance, below the measured footprint.
- [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app) documents variable memory up to approximately 2.7 GB. That ceiling leaves insufficient predictable headroom for the full model and cold initialization.
- [Hugging Face Spaces](https://huggingface.co/docs/hub/spaces-overview) lists 16 GB RAM, two cores and 50 GB ephemeral storage for CPU Basic. Current documentation requires a paid plan to create compute-backed Spaces despite zero hourly CPU Basic pricing. Static hosting cannot run this app.
- [GitHub Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) supports free standard public runners. Both workflows restrict themselves to public repositories. Routine CI excludes weights. The manual offline workflow prints a report without uploading the underlying documents.

Use local Docker or native Streamlit for review. No cost was incurred. No free public host with adequate verified resources, account authorization and clinical release readiness was established. Authentication alone cannot resolve these limitations. Never publish raw documents or the built image without checking redistribution terms.

## Optional Groq

The app defaults to local execution. The requested Llama variants are enterprise-only according to [Groq models](https://console.groq.com/docs/models) and [deprecations](https://console.groq.com/docs/deprecations). The adapter targets openai/gpt-oss-20b, explicitly separate from the proposed Llama experiment. [Free plan limits](https://console.groq.com/docs/rate-limits) listed 10 requests per minute, 100 per day, 8K tokens per minute and 200K per day when checked. Confirm actual organization limits first. Use only a free account, set GROQ_API_KEY privately in the launching environment, optionally override GROQ_MODEL, restart and opt in for a synthetic query. No key is required for any reported result. One request per turn at temperature 0.1, maximum 800 completion tokens, 10 s HTTP phase timeout, no automatic retries. The provider has only been tested with mocks.

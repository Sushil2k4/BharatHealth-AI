# Phase 12.1 live hosting decision

[Production operations](LIVE_DEPLOYMENT.md) · [Parity](DEPLOYMENT_PARITY.md)

Existing local sizes in bytes were 2,261,764,467 for E5, 297,705,916 for the retrieval store and 921,517,569 for IndicTrans2. The Phase 11 retrieval process peaked at 1,930,534,912 bytes. Separate paired experiment translation and retrieval RSS readings were 1,038,045,184 and 1,877,712,896 bytes. They are not additive peak measurements. Historical direct initialization took 20.65–40.59 seconds. The cached offline public vector build took 94.17 seconds including 23.818 seconds to load E5, peaking at 1,813,536,768 bytes. No model download.

The E5 cache alone exceeds the [Vercel Python function bundle limit](https://vercel.com/docs/functions/limitations) of 500 MB. Hobby offers 2 GB and one vCPU. A 15 second function deadline was chosen for lightweight retrieval. The [usage allowance](https://vercel.com/docs/functions/usage-and-pricing) includes four CPU hours, 360 GB-hours and one million invocations. Exhaustion can interrupt service. Personal noncommercial use only. No paid failover.

[Render free compute](https://render.com/docs/compute-plans) at 512 MB and 0.1 CPU falls short of measured retrieval memory and [sleeps after inactivity](https://render.com/docs/free). [Spaces](https://huggingface.co/docs/hub/spaces-overview) lists CPU Basic with 16 GB and two cores, but creation eligibility for a new conventional Docker Space could not be established at zero account cost. Avoid paid prerequisites and gated weights. The same-origin Vercel function only needs 499,712 bytes of E5 vectors, the authored library and lightweight application dependencies.

[Gemini terms](https://ai.google.dev/gemini-api/terms) restrict clinical advice and sensitive data on unpaid services. No public Gemini path or secret. The private research restrictions below remain in force.

# Phase 12 decision under a ₹0 ceiling

Phase 11 research only. No deployment, paid plan, account change or billing. Recheck official terms and account-specific limits immediately before any signup.

| Option | Evidence and decision |
|---|---|
| Private full application | Keep one Windows loopback worker and existing local caches. CPU E5 uses 2.262 GB on disk, optional IndicTrans2 0.922 GB, local vector directory including historical collections 0.298 GB. Measured E5 process peak working set 1.931 GB excludes co-resident translation and concurrent workers. Health reachable within 2.635 s in one run, lazy model load 20.65–40.59 s. Allow a synthetic warmup. |
| Python web service | [Render free](https://render.com/docs/free) provides 750 workspace hours monthly, sleeps after 15 idle minutes and lacks persistent local storage. Outbound traffic and build allowances can incur charges with billing or suspension without it. CPU, RAM, timeouts and exact account allowances remain unverified for this workload. Repeated model pulls and cold latency rule out relying on it. |
| Hosted container | [Spaces](https://huggingface.co/docs/hub/spaces-overview) lists 2 CPU cores, 16 GB RAM and 50 GB temporary disk on CPU Basic. Creating a Docker or Gradio compute Space requires a paid plan despite the hardware rate. Static hosting cannot run the Python service. Reject under this budget. |
| Public synthetic portfolio | [Cloudflare Pages limits](https://developers.cloudflare.com/pages/platform/limits/) include 500 free monthly builds, 20 minutes per build and 25 MiB per file. [Static bandwidth](https://www.cloudflare.com/products/pages/) is unlimited. The 2.323 MB production build fits by size. The current app depends on local APIs. Prepare a separate static export with cleared synthetic content and no input, API routes, secrets, models, tracking or copyrighted excerpts. No server request duration dependency. |

Recommend private full research plus a separately reviewed static demonstration. Do not ship the current dist unchanged. No live model or Gemini on the public path. Provider request logs can expose IP metadata even for static pages. Review privacy notice, log retention, accessibility, rights, notices and headers first. Card requirements and regional eligibility were not confirmed by signup. Stop if a card, overage billing or paid function is required. Never embed secrets in frontend environment variables. No public live hosting option verified within budget.

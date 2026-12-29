# Live release operations

[Website](https://bharathealth-ai.vercel.app/) · [Composer](https://bharathealth-ai.vercel.app/#assistant) · [Health](https://bharathealth-ai.vercel.app/api/chat)

Vercel Hobby hosts both the compiled React site and one same-origin Python FastAPI function in bharathealth-ai. GET /api/chat reports worker readiness. POST runs the live pipeline. The first retrieval builds the read-only index in that worker. An idle or replaced worker may start cold. No uptime guarantee. The visitor needs neither an account nor a connection to the developer machine.

## Reproduce from the repository root

Use the locked npm tree, Python 3.11 for repository tooling, and a separate clean interpreter for the staged function tests. Vercel runtime selection is Python 3.12. Use the committed vectors unless the summary inputs change. Rebuild those only with the private pinned cache and `python -m scripts.vectors121`. Never upload that cache.

```powershell
npm ci --prefix frontend
npm test --prefix frontend
npm run build --prefix frontend
npm run build:live --prefix frontend
npm audit --prefix frontend
python scripts/review121.py
python scripts/stage121.py --site
```

Stop on failure. Set $stage to the final absolute directory printed by staging. Inspect its file list. Install live/requirements.txt and httpx into the isolated test environment and run its Python with `scripts/check121.py $stage`. TestClient dependencies stay outside staging. The stage includes only api/chat.py, selected src modules and verified data, exact requirements, .python-version, vercel.json and public. The function configuration includes src/** with a 15 second ceiling. Framework Other, root dot, public output, automatic Python install, no remote frontend build. Hash routes resolve through index.html. CSP limits fetch and forms to self.

No app secrets. VERCEL_ENV and VERCEL_URL identify the current preview origin. BH_LIVE_TEST=1 allows loopback port 4174 only outside Vercel. Never connect the full repository or use the local .env. Confirm the existing personal Hobby account, quotas and terms before any upload. Stop if a trial or charge is required.

```powershell
$sha = git rev-parse HEAD
Push-Location -LiteralPath $stage
vercel link --project bharathealth-ai --scope sushil2k4s-projects --yes
vercel deploy --scope sushil2k4s-projects --meta "releaseCommit=$sha"
```

Use an authorized browser at the exact preview deployment hostname. Check the composer, comparison, source references, language changes and urgent action with synthetic examples from scripts/live121.py. Keep protection enabled. Revoke any temporary automation grant created for preview testing. After passing, publish the same staged files.

```powershell
vercel deploy --prod --scope sushil2k4s-projects --meta "releaseCommit=$sha"
Pop-Location
python scripts/live121.py --production
python scripts/resilience121.py
python scripts/verify_static.py --live
python scripts/public_browser.py --production --live
```

Allow a new minute before repeating chat checks. Use Edge and Playwright. Verify the production alias, HTTP status, anonymous access, response headers and deployment metadata. Git pushes alone do not publish. Keep staged output until verification.

## Rollback

If live safety, privacy or functionality fails, use the linked staging directory and Vercel Instant Rollback to the verified Phase 12 static deployment dpl_8bT7stJJsV75uSbisqPH46sGhN2s after confirming availability. Run `vercel rollback https://bharathealth-61g8saoka-sushil2k4s-projects.vercel.app --scope sushil2k4s-projects`. Verify the alias serves the labelled recordings, no active chat endpoint and no text entry. If unavailable, reproduce the [static release](DEPLOYMENT.md) from 92c6c92 in a separate worktree. No history rewrite or credential changes required.

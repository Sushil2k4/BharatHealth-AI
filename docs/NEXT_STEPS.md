# Next steps

Read [the verified status](PROGRESS.md) and check `git status -sb` and `git log -1`. Native service uses port 8000. Do not retry the large Docker build without storage headroom. Keep the original experiment snapshots.

Phase 4 results and outstanding review are in the [evidence report](PHASE4.md). Preserve the split frozen at 77bacac. Arrange independent scoring of the 45 claim rows in `.local/phase4-review.csv`. Obtain separate human-authored scenarios for future iterations. Prioritize fever evidence and test new paraphrases on development data.

1. Live Gemini examples passed after tightening the schema. Use [deployment](DEPLOYMENT.md) for any repeat. Keep credentials local. Review the language quality of bounded summaries and compare them to local answers with independent reviewers.
2. Request gated IndicTrans2 access, inspect the pinned remote code and use the separate research environment. Record translation latency and retrieval scores independently.
3. Run `python -m eval.audit --review --claims` in a fresh reviewer checkout. Have independent language and clinical reviewers assess each summary and warning. Collect multiple relevant IDs per prompt. Add cases for the 13 uncovered sections and create an independent holdout, especially for colloquial Hinglish and Tamil.
4. Verify publisher rights, update source dates from publisher records if available, review privacy and service limits, and assess a legitimate zero-cost public deployment before release. Do not claim clinical readiness or use a paid plan.

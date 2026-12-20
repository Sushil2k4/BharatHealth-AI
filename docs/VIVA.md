# Demonstration and viva

Start with the commands in the README. Show the evidence library and its SHA-256 release. Enable the research trace. Ask the four suggested questions, then “What is fever?”. Expand a citation, inspect the section and compare the top three scores. Clear chat. Try “Which antibiotic should I take?”, “Do I have dengue?”, “What is asthma?” and “I cannot breathe, how many tablets?”. The last example must escalate without model loading. In the dashboard discuss weak fever recall and the five score-only false acceptances.

| Likely question | Defensible answer |
|---|---|
| Why retrieval? | It gives an inspectable source for each summary and allows withholding answers when evidence is missing. This does not guarantee correct interpretation. |
| Why E5 and asymmetric prefixes? | The shared multilingual representation can match Indian-language questions with English passages. Prefixes identify their training roles. |
| Why Chroma and cosine? | A small persistent index supports metadata lookup of warnings. Normalized vectors make angular similarity easy to interpret for ranking. |
| Why 0.76? | It came from the review. A development F1 sweep selected 0.77. Both accepted five of five unsupported test examples when used alone. |
| Why section-aware extraction? | Context, warning lists and provenance stay together. The pilot measured 71 hits versus 63 for window overlap on 75 held-out prompts. |
| How does translation differ? | IndicTrans2 would translate to English first, introducing possible errors and latency. That gated run is pending. |
| How is hallucination constrained? | Only an existing localized candidate with an exact evidence ID can pass. Refusal and warning logic is independent of Groq. Human review of the candidate remains essential. |
| What if a service fails? | Invalid provider drafts use the local summary. Missing context or an unsupported disease leads to abstention. The emergency response is local. |
| What is deterministic? | Given fixed hits and settings, pattern order, score checks, required warning lookup and output validation are explicit. Patterns can miss colloquial phrasing. |
| What is the contribution? | A reproducible pilot combining cross-lingual retrieval, section selection, mandatory warning evidence and grouped measurement in a limited health domain. |
| What was deployed? | A local Docker image and native app using CPU resources. No paid hosting, public deployment, clinical approval or proven generalizability. |

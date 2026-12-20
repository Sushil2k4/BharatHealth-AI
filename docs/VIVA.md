# Demonstration and viva

Start with the commands in the README. Show the evidence library and its SHA-256 release. Expand Research trace below an answer. Ask the four suggested questions, then “What is fever?”. Expand a citation, inspect the section and compare the top three scores. Clear chat. Try “Which antibiotic should I take?”, “Do I have dengue?”, “What is asthma?” and “I cannot breathe, how many tablets?”. The last example must escalate without model loading. In the dashboard discuss weak fever recall and the five score-only false acceptances.

| Likely question | Defensible answer |
|---|---|
| Why retrieval? | It gives an inspectable source for each summary and allows withholding answers when evidence is missing. This does not guarantee correct interpretation. |
| Why E5 and asymmetric prefixes? | The shared multilingual representation can match Indian-language questions with English passages. Prefixes identify their training roles. |
| Why Chroma and cosine? | A small persistent index supports metadata lookup of warnings. Normalized vectors make angular similarity easy to interpret for ranking. |
| Why 0.76? | It came from the review. A development F1 sweep selected 0.77. Both accepted five of five unsupported test examples when used alone. |
| Why section-aware extraction? | Context, warning lists and provenance stay together. The expanded run measured 68 hits versus 59 for window overlap on 75 held-out prompts. |
| How does translation differ? | IndicTrans2 would translate to English first, introducing possible errors and latency. That gated run is pending. |
| How is hallucination constrained? | Only an existing localized candidate with an exact evidence ID can pass. Refusal and warning logic is independent of Gemini and Groq. Human review of the candidate remains essential. |
| What if a service fails? | Invalid provider drafts use the local summary. Missing context or an unsupported disease leads to abstention. The emergency response is local. |
| What is deterministic? | Given fixed hits and settings, pattern order, score checks, required warning lookup and output validation are explicit. Patterns can miss colloquial phrasing. |
| What is the contribution? | A reproducible pilot combining cross-lingual retrieval, section selection, mandatory warning evidence and grouped measurement in a limited health domain. |
| What was deployed? | A local Docker image and native app using CPU resources. No paid hosting, public deployment, clinical approval or proven generalizability. |

## Academic attribution

**BharatHealth AI: A Cross-Lingual, Source-Grounded RAG Framework with Deterministic Clinical Guardrails for Vernacular Health Advisory**

SRM Institute of Science and Technology · School of Computing · Department of Computing Technologies · 21CSP401L Major Project · Batch B679. Divyansh Kumar Singh and Sushil Kumar Mishra, guided by Dr. S. Delsi Robinsha. Educational objectives align with SDG 3 and SDG 10.

For Phase 2 show “Dengue ke symptoms kya hain?” followed by “Aur ye kaise failta hai?”. Explain that only the last answered topic is sent back. Compare lowercased TB spelling on the product route with direct retrieval. The former can expand an abbreviation and normalize punctuation. The latter remains frozen for comparison. Be explicit about decreased recall, one-label bias and unvalidated translations.

## Phase 3 demonstration

Start with the Hinglish breathing and chest-pain regression. Show the local 112 alert and the skipped retrieval stages in How it works. Reset, choose dengue symptoms, ask “Aur ye kitne din tak rehta hai?” and then “Isme kab doctor ke paas jaana chahiye?”. Expand the timing source and compare the warning section. Switch between direct and conversational results in Research lab. Explain why 71 hits can coexist with 60 answers and why ID agreement cannot establish meaning. Only describe a live provider run if its validated mode was observed.

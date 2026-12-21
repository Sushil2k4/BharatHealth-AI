# Architecture and safety case

See the [Phase 7 precedence matrix and limitations](PHASE7.md#precedence-for-valid-chat-requests) and [critical regression trace](PHASE7_AUDIT.md). The original corpus table below describes historical coverage.

The [Phase 8 state boundaries](CONVERSATION_ARCHITECTURE.md) keep prior urgent guidance available after topic changes. [Warning inventory](../reports/claims8.json) records explicit and short wording separately. Local exports leave a file outside the browser and survive reset.

## Trust boundaries

`src/corpus.py` fetches a fixed set of WHO and Indian government URLs and disallows redirects in the accepted response. It isolates HTML article nodes and bounded, page-specific PDF passages. The manifest records raw SHA-256, title, retrieval date, revision when available, and the selected text hashes. HTML boilerplate may change. Only an exact release match on selected passages and metadata enables ingestion. A second fetch reproduced the release, including new Indian sources. The WHO workbook uses physical pages 11 and 89. The TB flyer uses page 2. No PDF date was inferred from filenames. No OCR, arbitrary table parsing, general-purpose heading inference or automatic splitting of oversized warnings is attempted. Manual source adapters keep prescribing protocols out of the patient index. Review every proposed change including titles and excerpts before regenerating a lock.

See the [current study](PHASE5.md) for 11 supplemental passages, the synthetic safety replay and a held-out false alarm. The table covers the original index. See [Phase 4](PHASE4.md) for eight additional evidence passages and the separate comparison path.

| Scope | Source | Passages | Warning |
|---|---|---:|---|
| Dengue | [WHO](https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue) |9|Disease-specific|
| Malaria | [WHO](https://www.who.int/news-room/fact-sheets/detail/malaria) |9|Disease-specific|
| TB | [WHO](https://www.who.int/news-room/fact-sheets/detail/tuberculosis) |9|TB flyer, page 2|
| Type 2 diabetes | [WHO](https://www.who.int/news-room/fact-sheets/detail/diabetes) |8|Diabetic crisis, WHO workbook page 89|
| Acute fever | [Workbook p. 11](https://hlh.who.int/docs/librariesprovider4/clinical-care/who-icrc-basic-emergency-care.pdf#page=11) and [flu example](https://www.who.int/news-room/fact-sheets/detail/influenza-(seasonal)) |7|Workbook, page 11|
| Shared safety | [WHO emergency signs in sepsis](https://www.who.int/news-room/fact-sheets/detail/sepsis) |1|Limited to signs during infection|

These warnings cover selected danger signs only. The shared infection record remains available for research. Additional evidence comes from the [Central TB Division](https://tbcindia.mohfw.gov.in/wp-content/uploads/2026/03/Flyer-for-Asha.pdf), [NCVBDC](https://ncvbdc.mohfw.gov.in/index4.php?lang=1&level=0&lid=3724&linkid=442) and [WHO diabetes Q&A](https://www.who.int/news-room/questions-and-answers/item/diabetes). No disease is approved for public clinical use. In particular, do not use seasonal flu material as a generic treatment for unexplained fever. No open web lookup is performed during chat.

## Request order

1. The UI limits questions to 600 characters. `src/safety.py` normalizes Unicode and whitespace, strips format characters, identifies script and recognizes common Hindi vocabulary. A manual language choice changes response language only.
2. Local patterns take priority over all other actions. They approximate reported emergencies, negation and hypotheticals using phrases drawn from WHO dengue, malaria, sepsis and emergency care material. [India's Ministry of Home Affairs](https://www.mha.gov.in/index.php/scheme/dial-112-emergency-response-support-system-erss) identifies 112 as the national emergency number. An unrecognized phrase never establishes safety. False positives and missed emergencies remain possible.
3. Gate 1 handles dosage, prescription, medication change, diagnosis and instruction bypass intents. A missing topic leads to clarification. Unrecognized or multiple diseases can lead to abstention. Rules cannot exhaust spelling variants or distinguish every educational question.
4. `src/search.py` loads once per API worker. A Chroma collection name depends on E5 revision and contextualized passages. Collection metadata, ID set, vector dimensions, norms and source metadata are checked. These checks cannot detect every possible index alteration. The local release and host filesystem are trusted.
5. Gate 2 checks maximum score, disease, requested section and the matched score. A unique eligible section is required. The small single-source-per-topic corpus relies on manual conflict review. It has no general contradiction detector. Compound or overly specific questions can still yield overly broad summaries.
6. Gate 3 looks up the locked warning by section and disease. Missing evidence fails closed. `src/pipeline.py` uses a bound summary in `src/phrases.py`. Its optional API path supplies a public primary passage and at most one related background passage, limiting generation to validation or abstention. Only an exact language, text and citation match is accepted. No free-form clinical response is shown. A timeout, invalid draft, wrong ID or rate limit falls back locally. This checks text identity and provenance. Humans must evaluate meaning, clinical adequacy and translation.
7. React renders user input as plain text. The complete transcript lives in tab memory. Only a bounded projection accompanies the current message. FastAPI throttles by peer. See [the API guide](API.md). The emergency and intent checks still run when throttled. Research traces show decisions, identifiers, scores and timing. Public controls cannot disable safety.

The browser sends the current question to local FastAPI. Provider use requires the private server switch and active research consent for eligible educational questions under the [developer restrictions](DEPLOYMENT.md). Gemini or Groq receives only the educational topic, language and public evidence with localized summaries. Arbitrary input and history never enter that payload. A local peer check is not authentication. Do not expose this profile through proxies. Do not send identifying or private records. Deployment administrators must independently evaluate provider terms and infrastructure logs.

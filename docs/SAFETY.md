# Architecture and safety case

## Trust boundaries

`src/corpus.py` fetches a fixed set of WHO URLs and disallows redirects in the accepted response. It isolates HTML article nodes and a bounded, page-specific PDF paragraph. The manifest records raw SHA-256, title, retrieval date, revision when available, and the selected text hashes. HTML boilerplate may change. Only an exact release match on selected passages and metadata enables ingestion. A second clean fetch reproduced all 32. The PDF uses physical page 11. The date remains unknown. No OCR, arbitrary table parsing, general-purpose heading inference or automatic splitting of oversized warnings is attempted. Manual source adapters keep prescribing protocols out of the patient index. Review every proposed change including titles and excerpts before regenerating a lock.

| Scope | Source | Passages | Warning |
|---|---|---:|---|
| Dengue | [WHO](https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue) |7|Disease-specific|
| Malaria | [WHO](https://www.who.int/news-room/fact-sheets/detail/malaria) |7|Disease-specific|
| TB | [WHO](https://www.who.int/news-room/fact-sheets/detail/tuberculosis) |6|General infection only|
| Type 2 diabetes | [WHO](https://www.who.int/news-room/fact-sheets/detail/diabetes) |5|General infection only|
| Acute fever | [Workbook p. 11](https://hlh.who.int/docs/librariesprovider4/clinical-care/who-icrc-basic-emergency-care.pdf#page=11) and [flu example](https://www.who.int/news-room/fact-sheets/detail/influenza-(seasonal)) |6|General infection only|
| Shared safety | [WHO emergency signs in sepsis](https://www.who.int/news-room/fact-sheets/detail/sepsis) |1|Limited to signs during infection|

This pilot does not supply disease-specific emergency coverage for TB, diabetes or fever. General infection warnings cannot cover all complications. No disease is approved for public clinical use. In particular, do not use seasonal flu material as a generic treatment for unexplained fever. No open web lookup is performed during chat.

## Request order

1. The UI limits questions to 600 characters. `src/safety.py` normalizes Unicode and whitespace, strips format characters, identifies script and recognizes common Hindi vocabulary. A manual language choice changes response language only.
2. Local patterns take priority over all other actions. They approximate reported emergencies, negation and hypotheticals using phrases drawn from WHO dengue, malaria, sepsis and emergency care material. [India's Ministry of Home Affairs](https://www.mha.gov.in/index.php/scheme/dial-112-emergency-response-support-system-erss) identifies 112 as the national emergency number. An unrecognized phrase never establishes safety. False positives and missed emergencies remain possible.
3. Gate 1 handles dosage, prescription, medication change, diagnosis and instruction bypass intents. A missing topic leads to clarification. Unrecognized or multiple diseases can lead to abstention. Rules cannot exhaust spelling variants or distinguish every educational question.
4. `src/search.py` loads once per Streamlit process. A Chroma collection name depends on E5 revision and contextualized passages. Collection metadata, ID set, vector dimensions, norms and source metadata are checked. These checks cannot detect every possible index alteration. The local release and host filesystem are trusted.
5. Gate 2 checks maximum score, disease, requested section and the matched score. A unique eligible section is required. The small single-source-per-topic corpus relies on manual conflict review. It has no general contradiction detector. Compound or overly specific questions can still yield overly broad summaries.
6. Gate 3 looks up the locked warning by section and disease, or the shared infection record. Missing evidence fails closed. `src/pipeline.py` uses a bound summary in `src/phrases.py`. Its optional API path supplies one acceptable choice and warning context, limiting generation to validation or abstention. Only an exact language, text and citation match is accepted. No free-form clinical response is shown. A timeout, invalid draft, wrong ID or rate limit falls back locally. This checks text identity and provenance. Humans must evaluate meaning, clinical adequacy and translation.
7. `app.py` renders user input as text and HTML only from static application markup. Session state keeps eight turns and throttles requests per session. The emergency and intent checks still run when throttled. Research traces show decisions, identifiers, scores and timing. Public controls cannot disable safety.

The local output route does not transmit user questions. If a key is configured, the user can explicitly opt into transmitting their question and retrieved context to Groq. Do not send identifying or private records. Deployment administrators must independently evaluate provider terms and infrastructure logs.

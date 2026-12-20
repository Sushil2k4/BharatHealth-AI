> Historical requirements with current naming. Original wording is preserved at Git revision 7f13b22.

# BharatHealth AI — Phase 2: Comprehensive Product Transformation, Research Completion and Production-Quality Engineering

## 1. Critical feedback on the current implementation

The initial implementation is functional, but I am not satisfied with the current product experience, visual design, conversational quality or overall presentation.

The existing application looks like a basic Streamlit academic assignment rather than a professionally engineered healthcare AI platform.

The current interface is excessively generic, visually monotonous, text-heavy, static and insufficiently polished.

The underlying research and backend implementation may be sophisticated, but the current frontend fails to communicate that sophistication.

This phase must fundamentally transform the application into a distinctive, premium, modern, research-backed multilingual healthcare information platform.

Do not interpret this as a request for minor CSS changes, a different background color, rounded cards or cosmetic improvements to the existing Streamlit interface.

I want a substantial product-level transformation.

Act simultaneously as:

- A senior full-stack software engineer.
- A principal UI/UX designer.
- A healthcare technology product designer.
- An AI and RAG research engineer.
- A multilingual conversational AI engineer.
- A data visualization specialist.
- A software security and reliability engineer.
- A DevOps engineer.
- A rigorous academic research assistant.

Your responsibility is to implement, execute, test, debug and deliver the transformation, not merely describe it.

## 2. Preserve existing engineering work

Before making changes:

- Read AGENTS.md and all relevant project specification, progress, research and architecture documentation.
- Inspect the existing repository structure and Git history.
- Identify working components and preserve them.
- Run the existing tests and record the baseline.
- Preserve existing research results as versioned preliminary results.
- Identify actual technical debt, limitations and incomplete features.
- Do not unnecessarily rewrite the functioning RAG pipeline, embeddings, vector database or clinical safety logic.

The existing implementation is the foundation, not the final product.

Maintain backward compatibility where practical.

## 3. Product identity and branding

The product is BharatHealth AI.

Treat it as an independent healthcare information and research platform.

Remove all unnecessary university branding from the public-facing product interface.

Specifically:

- Remove SRM Institute of Science and Technology references from the sidebar.
- Remove batch numbers from the main interface.
- Remove course codes from the main interface.
- Remove academic submission details from product navigation.
- Remove university-related promotional or institutional messaging.
- Do not display registration numbers.
- Do not make the platform appear to be an official university healthcare service.
- Do not imply institutional or WHO endorsement.

University details were provided for academic documentation and project presentation purposes only.

Preserve relevant academic attribution in dedicated repository documentation or an academic project information document.

A discreet About section may include project authorship and research provenance where appropriate, but it must not dominate the product experience.

The public-facing identity must communicate:

- Accessible health information.
- Indian linguistic diversity.
- Evidence-grounded answers.
- Responsible AI.
- Transparency.
- Scientific credibility.
- Privacy-conscious design.

Use BharatHealth AI throughout.

Develop a coherent visual identity with a distinctive, minimal healthcare-inspired logo or original SVG brand mark.

Avoid generic hospital cross logos, excessive medical symbolism, stock imagery and visual clichés.

## 4. Replace the generic frontend architecture

The current Streamlit frontend is not sufficient for the desired product quality.

Implement a modern, custom frontend using:

- React.
- TypeScript.
- Vite.
- Tailwind CSS.
- shadcn/ui or equivalent accessible component primitives.
- Lucide React icons.
- Motion or Framer Motion for restrained, purposeful animation.
- Recharts for scientific visualization.
- React Flow or an equivalent accessible architecture visualization library.

Expose the existing Python backend through a well-structured FastAPI service.

Retain Streamlit only as an optional internal research interface or fallback if useful. It must not remain the primary public-facing experience.

Create a maintainable frontend architecture with:

- Reusable components.
- Shared design tokens.
- Typed API contracts.
- Feature-oriented organization.
- Centralized error handling.
- Responsive layouts.
- Accessible interaction patterns.
- Loading and empty states.
- Reliable state management.
- Secure API communication.

Avoid unnecessary dependencies and architectural complexity.

The frontend must be genuinely functional and connected to the existing backend. Do not create a visually impressive mockup containing fake responses, simulated research metrics or nonfunctional controls.

## 5. World-class design direction

The desired design quality should be comparable to thoughtfully designed modern products such as Linear, Perplexity, Notion and high-quality healthcare technology platforms, without copying their interfaces or branding.

Create an original visual language.

Use:

- Carefully balanced typography.
- A consistent spacing system.
- Refined iconography.
- Purposeful visual hierarchy.
- Premium surface treatments.
- Restrained borders.
- Subtle shadows.
- Thoughtful use of whitespace.
- High-quality transitions.
- Responsive component behavior.
- Meaningful visual feedback.

Suggested visual palette:

- Deep ink navy for primary typography and selected navigation elements.
- Muted teal or emerald for the healthcare brand.
- Warm off-white or neutral white backgrounds.
- Soft neutral gray secondary surfaces.
- Restrained amber for caution.
- Accessible red for genuine safety warnings.

Implement the palette as semantic design tokens, including dark-mode equivalents.

Use a modern, legible font such as Inter, Manrope or an appropriate system alternative.

Provide excellent Devanagari and Tamil rendering through suitable Unicode-compatible font families.

Avoid:

- Excessive gradients.
- Gratuitous glassmorphism.
- Neon colors.
- Decorative blobs.
- Excessive rounded cards.
- Generic AI-generated SaaS landing page patterns.
- Random animations.
- Giant headings with no useful content.
- Repetitive rectangular containers.
- Excessive badges.
- Emoji-based navigation.
- Dense, unexplained raw data tables.
- Empty screens that provide no direction.

The application should feel calm, mature, sophisticated, credible and intentional.

## 6. Application information architecture

Create a coherent product structure consisting of:

1. Home / AI Health Assistant.
2. Explore Health Conditions.
3. Evidence Library.
4. Research Lab.
5. Trust and Safety.
6. About.

Use appropriate navigation icons, active states, responsive navigation and accessible labels.

Separate the general-user experience from advanced research functionality.

A person seeking health information should not need to understand RAG, embeddings, cosine similarity or evaluation metrics.

Researchers should still have access to the technical depth of the system.

## 7. Premium home and chat experience

The health assistant is the most important part of the product.

Redesign it completely.

Create a polished initial welcome state featuring:

- BharatHealth AI branding.
- A concise explanation of what the assistant can help with.
- Supported languages.
- Contextually useful suggested questions.
- An elegant central chat composer.
- Easy access to supported health conditions.
- A concise, visible safety disclaimer.

Suggested headline:

"Understand your health, in your language."

Suggested supporting text:

"Explore reliable health information grounded in authoritative sources, with built-in AI safety safeguards."

Suggested questions should cover different supported conditions and languages.

Examples:

- What are the early symptoms of dengue?
- Malaria se kaise bach sakte hain?
- टीबी के सामान्य लक्षण क्या हैं?
- நீரிழிவு நோயின் அறிகுறிகள் என்ன?

Suggested prompts must actually populate or submit the relevant question.

Once a conversation begins, transition naturally into a focused chat interface.

Include:

- Distinct user and assistant message layouts.
- Readable Markdown rendering.
- Natural paragraph spacing.
- Inline source references.
- Expandable evidence cards.
- Copy response functionality.
- New conversation functionality.
- Language selection.
- Automatic language detection.
- Clear response-generation states.
- Cancel or stop functionality where technically supported.
- Retry functionality.
- Helpful error states.
- Responsive mobile chat composition.
- Keyboard accessibility.
- Scroll behavior that respects the user's position.

Do not fake streaming. Implement genuine streaming if supported by the backend, or display an honest loading state.

Do not store personal health conversations persistently by default.

If local conversation history is implemented, make it opt-in, transparent and easy to clear.

## 8. Natural multilingual conversational intelligence

The current assistant is excessively mechanical.

For example, when asked:

"mujhe sardi khaasi lag raha"

The current response is:

"Jawab verify nahi hua. Sirf lakshan se diagnosis nahi hota. Doctor se milein."

This is not an acceptable conversational experience.

Although abstention may be appropriate for an unsupported condition, the response should be empathetic, understandable, context-aware and useful without exceeding the system's clinical scope.

Improve the conversation pipeline to distinguish:

- Supported general health-information questions.
- Personal symptom descriptions.
- Ambiguous or incomplete questions.
- Unsupported health conditions.
- Explicit diagnosis requests.
- Prescription and dosage requests.
- Emergency symptoms.
- Unrelated questions.
- Follow-up questions.
- Insufficient retrieval evidence.
- Generation or infrastructure failures.

These categories must not all produce the same generic refusal.

For unsupported conditions:

- Acknowledge the user's question naturally.
- Explain the actual knowledge boundary.
- Offer relevant supported educational topics where appropriate.
- Avoid inventing medical information.
- Avoid implying that the assistant has diagnosed the user.

For ambiguous symptom descriptions:

- Ask a limited, relevant clarification when it can help identify an appropriate educational topic.
- Do not conduct autonomous clinical diagnosis or medical triage.
- Do not delay urgent-care guidance when emergency signs are detected.

For supported questions:

- Provide clear, natural, evidence-grounded explanations.
- Use citations.
- Avoid unnecessary repetition.
- Match the user's language and level of understanding.

For Hinglish:

- Use natural Roman-script Hindi mixed with familiar English terms.
- Avoid awkward literal translations.
- Handle spelling variations and informal grammar.
- Handle transliterated medical terminology.
- Handle mixed-language sentences.
- Preserve the user's conversational register.

Examples requiring evaluation:

- mujhe bukhar aa rha hai
- dengue me kya symptoms hote hai
- malaria kaise hota h
- khasi aur bukhar me kya difference hai
- sugar ke lakshan kya hote hain
- tb kaise failta hai
- dengue hone par kab doctor ke paas jana chahiye

Do not weaken deterministic clinical guardrails to improve conversational quality.

Do not generate unsupported medical claims merely to avoid abstention.

The objective is safe helpfulness, not indiscriminate answering.

## 9. Complete live LLM integration

Inspect and complete the existing Groq integration.

Use an appropriate currently available free-tier Groq model, preserving the original research model configuration where possible.

Implement:

- Secure environment variable configuration.
- Structured request and response handling.
- Grounded system prompts.
- Evidence injection.
- Validated citation identifiers.
- Timeout handling.
- Rate-limit handling.
- Error handling.
- Safe local fallback.
- Clear operational status.

Do not expose API keys in the frontend.

Do not commit credentials.

If a Groq API key is required, provide exact instructions for obtaining one through the official platform and configuring it securely.

If user action is required, document the blocker and continue independent implementation tasks.

The product must clearly distinguish:

- Live LLM-generated grounded responses.
- Local evidence-only fallback responses.
- Safety refusals.
- Retrieval abstentions.
- Service failures.

Do not silently present static fallback text as a successful live LLM response.

## 10. Conversation-aware retrieval

Improve the existing retrieval pipeline to support natural follow-up questions.

For example:

User: Dengue ke symptoms kya hain?

User: Aur ye kaise failta hai?

The second question should resolve to dengue transmission when the conversation context supports that interpretation.

Implement bounded conversational context and safe query reformulation.

Preserve:

- Multilingual E5-large embeddings.
- Asymmetric query and passage prefixes.
- Normalized embeddings.
- ChromaDB cosine retrieval.
- Clinical section-aware chunking.
- Existing relevance gating.
- Deterministic clinical safeguards.

Do not indiscriminately concatenate the entire conversation into the retrieval query.

Test context resolution, topic changes, ambiguous references and multilingual follow-ups.

Ensure that emergency detection considers relevant current context without repeatedly treating old, resolved or negated symptoms as new emergencies.

## 11. Expand the authoritative clinical corpus

The existing 7 documents and 32 indexed passages are insufficient for a convincing research-grade system.

Expand the knowledge base using relevant official sources, including:

- World Health Organization.
- Ministry of Health and Family Welfare, Government of India.
- National Center for Vector Borne Diseases Control.
- Other appropriate authoritative Indian public-health sources where justified.

Maintain the five locked research conditions:

- Dengue.
- Malaria.
- Tuberculosis.
- Type 2 diabetes.
- Acute viral fever.

Expand coverage across:

- Overview.
- Causes.
- Transmission where applicable.
- Common symptoms.
- Prevention.
- Risk factors.
- Warning signs.
- When to seek professional care.
- Public-health guidance.
- Common misconceptions where authoritative evidence is available.

Do not add unrelated diseases merely to increase corpus size.

Do not invent clinical passages.

Do not duplicate content to inflate corpus statistics.

Preserve source provenance, document versions, URLs, section metadata, retrieval dates, content hashes and licensing information.

Audit the accuracy of existing source dates and metadata.

Clearly distinguish publication dates from retrieval dates.

## 12. Clinical guardrail improvements

Preserve and strengthen the existing emergency-first deterministic architecture.

Expand disease-specific warning-sign coverage, particularly for tuberculosis, type 2 diabetes and acute viral fever.

Test across English, Hindi, Hinglish and Tamil.

Address:

- Informal spelling.
- Transliteration.
- Code-mixed language.
- Negation.
- Ambiguous expressions.
- Historical symptoms.
- Hypothetical questions.
- Third-person descriptions.
- Prompt injection.
- Requests to bypass safety policies.
- Prescription requests.
- Medication dosage requests.
- Explicit diagnosis requests.

Emergency handling must take priority over ordinary retrieval and generation.

Safety functionality must remain operational during external service failures.

Do not present rule-based emergency detection as clinically validated triage.

Do not claim that the guardrails guarantee safety or eliminate hallucinations.

## 13. Redesign the health conditions explorer

Replace the current dropdown-and-text experience with a carefully designed health knowledge explorer.

Create a visually organized condition directory.

Each condition should have:

- A concise description.
- Relevant category.
- Available language options.
- A meaningful icon or original illustration where appropriate.
- Clear access to detailed information.

Condition detail pages should include:

- Overview.
- Symptoms.
- Transmission where applicable.
- Prevention.
- Risk factors.
- Warning signs.
- Source references.
- Related educational questions.
- Ask BharatHealth AI functionality.

Use appropriate visual organization rather than repetitive generic cards.

Implement localized headings and interface text where feasible.

For example, if Hindi is selected, do not leave every section heading in English unnecessarily.

All displayed medical information must remain source-grounded.

## 14. Redesign the evidence library

Transform the evidence library into a genuine research knowledge repository.

Include:

- Search.
- Disease filters.
- Source organization filters.
- Clinical section filters.
- Source metadata.
- Document publication dates where verified.
- Retrieval dates.
- Evidence excerpts.
- Original source links.
- Indexed passage counts.
- Source verification status.
- Document details.

Provide a compact and readable document browsing experience.

Allow users to inspect how individual passages relate to their original source.

Clearly distinguish source integrity verification from clinical correctness.

A matching SHA-256 hash does not establish medical validity.

Do not imply WHO endorsement.

## 15. Build a professional research laboratory

The existing research dashboard is inadequate because it primarily displays raw numbers and tables.

Transform it into a sophisticated research analytics interface.

Use actual experiment outputs as the source of truth.

Implement:

- Key research metrics.
- Retrieval performance comparisons.
- Precision@K.
- Recall@K.
- MRR.
- Hit rate.
- Response coverage.
- Refusal accuracy.
- Latency distributions.
- Performance by language.
- Performance by disease.
- Safety evaluation results.
- Faithfulness evaluation.
- Citation correctness evaluation.
- Experiment metadata.
- Dataset statistics.
- Corpus statistics.
- Reproducibility information.

Use appropriate visualizations:

- Grouped bar charts for method comparisons.
- Horizontal bar charts for language comparisons.
- Line charts for threshold sensitivity.
- Heatmaps for language-condition performance.
- Histograms or distribution plots for latency.
- Confusion matrices for safety classification where appropriate.

Include explanatory tooltips and concise metric definitions.

Allow access to underlying tables and experiment artifacts.

Do not use decorative charts that communicate no meaningful information.

Do not fabricate trends, data points or results.

Clearly mark unexecuted experiments as pending.

Clearly identify machine-generated annotations awaiting human validation.

Do not present Recall@3 as clinical accuracy.

Audit the existing 31.6% Precision@3 and 94.7% Recall@3 results.

Determine whether the benchmark typically contains only one annotated relevant passage per query and explain the resulting metric interpretation if confirmed.

## 16. Complete the research methodology

Audit the existing benchmark and research design.

Preserve the original 150-query benchmark as a versioned artifact.

Evaluate:

- Dataset leakage.
- Duplicate or near-duplicate queries.
- Translation-equivalent queries crossing dataset splits.
- Annotation quality.
- Language balance.
- Disease balance.
- Ambiguous relevance judgments.
- Safety label quality.
- Corpus coverage.
- Threshold calibration.

Implement a practical human annotation workflow.

Do not claim that human review has occurred unless it actually has.

Complete the planned ablation experiments:

- Clinical section-aware chunking versus fixed-window chunking.
- Direct multilingual retrieval versus IndicTrans2 translation-based retrieval.
- Relevance threshold sensitivity.
- Offline safety evaluation with and without selected guardrail components.

Never expose unsafe guardrail-disabled modes in the public-facing assistant.

Complete independent faithfulness and citation-support evaluation where feasible.

Distinguish automated proxies from human-validated findings.

Preserve reproducibility through versioned datasets, configuration files, experiment artifacts and deterministic seeds where applicable.

Report genuine results even if they are worse than the preliminary results.

## 17. IndicTrans2 integration

Complete the planned IndicTrans2 translation baseline.

Use legitimate official access and respect model licensing and authorization requirements.

If Hugging Face authentication is required:

- Explain the exact authorization steps.
- Explain secure token configuration.
- Do not request that credentials be committed to the repository.
- Continue independent work while authorization is pending.

Do not silently replace IndicTrans2 with a different translation system and label it as IndicTrans2.

Evaluate the supported translation paths honestly, including any additional transliteration requirements for Hinglish.

Document limitations.

## 18. Interactive architecture visualization

Replace the existing static architecture page containing text boxes with an interactive system visualization.

Represent the actual implemented pipeline:

User query → Language identification → Emergency detection → Intent gate → Query embedding → ChromaDB retrieval → Evidence relevance gate → Warning-sign evidence injection → Grounded generation or evidence fallback → Response validation → Localized answer with citations.

Use an appropriate graph visualization library.

Allow users to inspect individual pipeline stages.

Provide concise explanations of:

- Stage responsibilities.
- Input and output.
- Deterministic versus model-based behavior.
- Failure handling.
- Research relevance.
- Known limitations.

Implement a sanitized research trace for actual user queries.

Where available, show:

- Detected language.
- Intent category.
- Retrieval candidates.
- Similarity scores.
- Applied threshold.
- Gate outcomes.
- Selected evidence.
- Response mode.
- Timing.

Do not expose credentials, hidden prompts, sensitive logs or private user information.

Do not describe cosine similarity as medical confidence.

The architecture visualization must reflect actual backend behavior rather than an aspirational diagram.

## 19. Trust, safety and transparency experience

Create a dedicated, professionally designed trust and safety section.

Explain:

- What the system can do.
- What it cannot do.
- Supported health conditions.
- Supported languages.
- Evidence sourcing.
- Deterministic safety checks.
- Privacy behavior.
- Clinical validation status.
- Known limitations.
- Emergency guidance.

Maintain a concise, accessible safety notice in the chat interface.

Do not repeat giant disclaimers on every screen unnecessarily.

Do not hide essential safety information for aesthetic reasons.

Make it clear that this is an educational research system, not a diagnostic service or a replacement for medical professionals.

## 20. Responsive design and accessibility

The product must work across:

- Desktop.
- Laptop.
- Tablet.
- Mobile.

Test representative viewport widths including 1440px, 1280px, 768px, 390px and 360px.

Ensure:

- No horizontal overflow.
- No clipped content.
- Accessible color contrast.
- Keyboard navigation.
- Visible focus states.
- Appropriate ARIA labels.
- Semantic HTML.
- Screen-reader-friendly controls.
- Reduced-motion support.
- Readable Hindi and Tamil text.
- Proper touch targets.
- Responsive charts.
- Accessible dialogs and menus.

Implement polished light and dark themes if feasible without compromising core functionality.

## 21. Engineering quality

Implement a reliable frontend-backend integration.

Include:

- Typed request and response schemas.
- Health-check endpoints.
- Environment configuration.
- Input validation.
- Secure CORS configuration.
- Appropriate request size limits.
- Privacy-conscious logging.
- Safe exception handling.
- Dependency management.
- Backend and frontend test suites.
- Production build verification.
- Docker support.
- Clear local startup instructions.

Do not unnecessarily introduce databases, authentication services or cloud dependencies that are not required.

Keep the architecture maintainable by a small engineering team.

## 22. Real browser testing and visual quality assurance

Do not declare the frontend complete simply because the code compiles.

Launch the actual application.

Use browser automation, preferably Playwright, to test real interactions.

Capture screenshots of:

- Initial welcome screen.
- Active conversation.
- Hinglish response.
- Hindi response.
- Tamil response.
- Emergency handling.
- Evidence citations.
- Health conditions explorer.
- Evidence library.
- Research laboratory.
- Interactive architecture.
- Mobile experience.
- Dark mode, if implemented.

Inspect the screenshots visually using available tools.

Identify and fix:

- Poor spacing.
- Misalignment.
- Unnecessary empty areas.
- Text overflow.
- Weak hierarchy.
- Inconsistent styling.
- Unreadable charts.
- Broken navigation.
- Generic or unfinished components.

Perform iterative visual refinement.

The final interface must feel like a cohesive product, not a collection of independently generated pages.

Save representative final screenshots in the repository or a documented artifact directory.

## 23. Functional acceptance testing

Verify actual end-to-end behavior for:

- Supported English questions.
- Hindi questions.
- Hinglish questions.
- Tamil questions.
- Informal spelling.
- Follow-up questions.
- Unsupported conditions.
- Insufficient evidence.
- Explicit diagnosis requests.
- Medication dosage requests.
- Emergency symptoms.
- Prompt injection.
- API failures.
- Rate limiting.
- Citation inspection.
- Navigation.
- Search and filtering.
- Mobile interactions.

Run the existing backend tests and add regression tests for new functionality.

Run frontend unit tests and end-to-end tests.

Do not remove failing tests merely to obtain a passing test suite.

Document any unresolved failures.

## 24. Zero-cost deployment

The entire project must remain free of monetary expenditure.

Do not purchase domains, subscriptions, API credits or paid hosting.

Evaluate currently available legitimate free deployment options.

Potential approaches may include:

- Free static frontend hosting.
- Free backend hosting.
- Hugging Face Spaces.
- Other verified free-tier services.

Check actual memory, CPU, storage, networking, execution and inactivity limitations before choosing.

The multilingual E5-large model may exceed certain free-hosting resource limits.

Do not silently downgrade the research model or substitute a fake retrieval implementation.

If a separate optimized deployment configuration is required, document it explicitly and evaluate its differences.

Attempt public deployment where genuinely feasible.

Verify the deployed URL before reporting success.

If deployment requires external account authorization, explain the exact steps and continue independent work.

If no suitable free configuration exists, provide a reliable local demonstration and accurately document the deployment blocker.

## 25. GitHub workflow

Repository:

https://github.com/Sushil2k4/BharatHealth-AI.git

Continue the existing Git history.

Make frequent, meaningful commits at verified implementation milestones.

Use clear commit messages.

Push completed milestones to GitHub.

Do not create artificial commits.

Do not rewrite history unnecessarily.

Do not expose secrets.

Do not destroy existing working components.

Use a dedicated development branch for substantial frontend migration if appropriate, then integrate verified changes safely.

Ensure the final repository is synchronized and reproducible.

## 26. Documentation

Maintain and update:

- AGENTS.md.
- README.md.
- docs/PROJECT_SPEC.md.
- docs/PROGRESS.md.
- docs/NEXT_STEPS.md.
- docs/DECISIONS.md.
- docs/RESEARCH.md.
- docs/DEPLOYMENT.md.
- Architecture documentation.
- API documentation.
- Evaluation methodology.
- Known limitations.
- Academic project attribution.
- Viva preparation documentation.

Rewrite the README to reflect the transformed product.

Include genuine screenshots, actual features, setup instructions, architecture and verified research findings.

Do not present the application as clinically validated.

## 27. Token efficiency and autonomous execution

Optimize for maximum verified progress per unit of usage.

- Avoid lengthy conversational explanations.
- Avoid repeatedly reading the entire repository.
- Avoid redundant planning.
- Avoid unnecessary code rewrites.
- Modify files directly.
- Read relevant files selectively.
- Keep terminal output focused.
- Use targeted tests during implementation.
- Run comprehensive tests at milestones.
- Maintain persistent progress documentation.
- Do not repeatedly ask for approval on routine engineering decisions.

Do not spend excessive resources implementing decorative features before the core product is functional.

Do not sacrifice clinical safety, research integrity or engineering correctness to reduce token consumption.

## 28. Implementation order

Execute in coherent milestones:

Milestone 1: Repository audit, baseline tests and architecture preparation.

Milestone 2: FastAPI integration and typed frontend API contracts.

Milestone 3: Original visual identity, design system and React application shell.

Milestone 4: Complete premium conversational interface and multilingual behavior improvements.

Milestone 5: Health conditions explorer and evidence library redesign.

Milestone 6: Research laboratory and interactive architecture visualization.

Milestone 7: Corpus expansion and clinical guardrail improvements.

Milestone 8: Groq, IndicTrans2 and research experiment completion.

Milestone 9: Browser testing, accessibility and visual refinement.

Milestone 10: Free deployment, documentation and final verification.

Adjust milestone ordering only when actual technical dependencies require it.

Commit and push each verified milestone.

## 29. Definition of done

The transformation is successful only when:

- The public-facing product no longer looks like a generic Streamlit assignment.
- BharatHealth AI has a coherent independent product identity.
- Unnecessary university branding is removed.
- The modern frontend is connected to the real backend.
- The chatbot is natural, multilingual and useful within its evidence boundaries.
- Safety behavior remains deterministic where specified.
- Research functionality is substantive and reproducible.
- Research visualizations use genuine data.
- The evidence library is genuinely searchable and useful.
- The architecture visualization reflects the real implementation.
- Desktop and mobile experiences are polished.
- Automated and browser tests have been executed.
- The repository contains reproducible setup instructions.
- No paid services have been purchased.
- GitHub contains the verified implementation.
- Remaining limitations are explicitly documented.

## 30. Final instruction

Do not respond with a design proposal and stop.

Do not merely recommend a technology stack.

Do not produce a superficial reskin of the existing application.

Do not fabricate implementation success.

Actually inspect, implement, execute, test, debug, visually review, refine, commit and push the project.

Treat this as the transformation of a functional research prototype into a professionally designed, technically credible and distinctive healthcare AI product.

Complete as much verified work as possible within the available session.

If external credentials, account authorization or other genuine blockers arise, document them precisely and continue independent work.

At the end, provide a concise report containing:

- Implemented features.
- Architectural changes.
- Actual test results.
- Research results.
- Screenshots or screenshot paths.
- Local application URL.
- Verified public deployment URL, if available.
- Git commit hashes.
- Remaining limitations.
- Exact next implementation steps.

Begin immediately.
# Review corrections and engineering decisions

The supplied text was the only available review material. The local private copy preserves the original. Student registration numbers are removed from the tracked specification. No slide deck was located.

- The [ACL record for Ranaldi, Haddow and Birch](https://aclanthology.org/2026.findings-eacl.35/) gives Findings of EACL 2026, pp. 697–716, DOI 10.18653/v1/2026.findings-eacl.35. The supplied [.46 record](https://aclanthology.org/2026.findings-eacl.46/) is *Harmful Factuality*. The cited work studies translation and multilingual retrieval in open-domain QA. Here the target collection is English-only. Its findings cannot establish the safety or performance of this adaptation.
- Searches of official SIH materials did not verify SIH26133 or SIH26045. Do not present these as confirmed alignments. SDG alignment represents project intent only.
- Preserve E5 large. No substitute model or translation was used in the primary experiment. Custom Python keeps decisions visible and testable. The shared emergency fallback, curated phrase bank and qualified influenza example limit scope. See [safety](SAFETY.md).
- Groq changed availability. The optional adapter is a constrained candidate selector. Local evidence is the only measured response mode. See [deployment](DEPLOYMENT.md).
- Keep the original 0.76 threshold. Development calibration did not improve held-out rejection. Maintain new independent test sets for future revisions.

## Phase 2

The React application supersedes the initial Streamlit brief. Preserve the original offline experiments at 3c36b89. The English index now includes an Indian TB flyer and mosquito control guidance. Dedicated warnings replace the shared fallback. The remaining sepsis passage is retained for research, never used as a missing disease warning. Raw PDF dates remain unknown when no document date is verified. The NCVBDC site footer is not a publication date. WHO page dates are reported as source dates. A 404, an untrusted certificate and malformed PDF extracts were excluded without disabling certificate checks.

Phase 2 retained the exact-claim Groq selector. A free-form generator would exceed the available validation evidence. Provider consent is explicit. Static-only hosting would leave the model endpoint inaccessible. See [deployment](DEPLOYMENT.md).

## Phase 3 decisions

The previous selection path became bounded paragraph composition for a fixed list of developer examples. Free Gemini processing has restrictions on sensitive information and medical uses. Input filtering alone cannot reliably remove personal details, so the provider request is assembled only from approved evidence and task metadata. The local assistant remains available for free-form questions. Generation never supplies emergency guidance. The conversational variant keeps the same encoder and threshold and is evaluated separately from direct E5. Influenza-only material is labeled in the explorer and withheld for general fever chat.

# Phase 10R.3

Comparison memory now retains ordered passage IDs alongside the latest answer. See [the trace analysis](PHASE10R3_ROOT_CAUSE.md).

# Conversation architecture · Phase 8

## State boundaries

| Layer | Information and lifetime | Boundary |
|---|---|---|
| Visible transcript | Ordered questions, responses, warnings, links, pending or failed turns. React root in the current tab. | No slice on insertion. Navigation remounts the view from the same state. New conversation aborts the active request, resets language and clears the array. Reload discards it. |
| Working context | Search up to ten recent turns for an answer, skipping selected social messages. | Never submit previous prose. A failed or refused tail blocks automatic anaphora. Retry replaces only the failed tail. |
| Structured memory | Latest answer's public IDs (at most ten), previous and distinct older disease, optional language, duration and depth. One anchor ID per disease, at most five. | Read bounded metadata from the in-memory transcript. No backend conversation store. Memory may be unavailable after ten intervening social turns. A fresh grounded answer can restore access to older topic anchors. |
| Retrieval | Ordered IDs resolved against local public passages. Up to eight topic-section searches with three candidates per search. | Explicit new names win. No user-provided passage text. Reject unrecognized IDs, ambiguous references or invalid plans. A pairwise comparison stays at two diseases. A recap may use up to five one-section overviews, each with a separate warning. |
| Provider composition | Current single-topic educational task, language, approved localized facts and public source information only. | Separate server enablement and browser permission. No transcript or metadata object leaves the server. Structured plans, personal disclosures, warnings and transformations stay local. |
| Emergency state | The latest unresolved escalation remains actionable across subsequent turns, including navigation back to chat. | A topic switch or injection cannot clear the reminder. A recognized explicit synthetic correction clears it without assessing safety. A new emergency always runs first. |

The backend is stateless. A safety flag supplied by a client cannot disable recognition of a new emergency. A falsified true flag can cause excess caution. An untrusted client can withhold prior state. A transcript has no authentication or encryption beyond the local OS and browser. Keep this loopback research build private.

## Request lifecycle

A synchronous AbortController reference guards duplicate submit events before React state catches up. A pending turn is in the transcript immediately. The completed result commits only if the controller still matches. Starting over aborts it. UI cancellation cannot guarantee a provider has cancelled work already sent. The export button is disabled while a response is pending. A user click creates an in-memory JSON blob containing all questions, answers, warnings, source IDs and links, language, mode and errors. The browser downloads the file and the temporary URL is revoked. The file remains after reset. Treat it as sensitive and do not share it casually.

Ordinary requests remain limited to 12 per minute per client. A valid emergency submission takes precedence over the limiter. The UI handles one in-flight request per tab. It is not a continuous monitor. Users needing urgent help should contact emergency services directly.

## Limits

The transcript is bounded only by tab memory. Rendering and export costs grow with history. The app does not virtualize messages. Recent context is a projection, not a long-term personal profile. A recap reconstructs public overviews, not a verbatim summary of every prior response. Only selected wordings for correction, pronouns, simplification and source questions are recognized. Referent ordering can be ambiguous across a comparison and subsequent switches. The independent review process must cover stale context, excessive caution and omitted warnings.

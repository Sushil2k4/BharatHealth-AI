"""Validate localized evidence and mandatory warnings independently of providers."""

import time
import re
from dataclasses import dataclass, field
from src.safety import emergency, refusal, scope, language, normalize, threshold, LANGS
from src.phrases import claim, phrase
from src.search import Hit
from src.providers import compose, educational, configured, renderings


@dataclass
class Result:
    action: str
    reason: str
    lang: str
    text: str
    warning: str = ""
    citations: list[Hit] = field(default_factory=list)
    trace: dict = field(default_factory=dict)
    blocks: list[dict] = field(default_factory=list)


def early_trace(detected, reason, action):
    return dict(
        detected=detected,
        reason=reason,
        action=action,
        stages=dict(
            input="ran",
            language="ran",
            emergency="ran",
            intent="ran",
            scope="triggered",
            abstain="triggered",
            output="ran",
        ),
    )


DURATION = r"how long (?!after)|duration|kitne din(?! baad)|kab tak|कितने दिन(?! बाद)|कब तक|எத்தனை நாள்|எத்தனை நாட்கள்|எவ்வளவு காலம்"


def retrieval_query(q, disease, section):
    """Lexical expansion from the inferred intent only, never gold labels."""
    disease_term = {"tb": "tuberculosis", "diabetes": "type 2 diabetes", "fever": "fever"}.get(
        disease, disease
    )
    if section == "duration":
        return f"{disease_term} symptoms duration how long do symptoms last"
    if section == "when_to_seek_help":
        return f"{disease_term} warning signs severe symptoms when to seek immediate medical help"
    if language(q) == "hinglish" and section:
        return f"{disease_term} {section.replace('_', ' ')}. {q}"
    return q


def ask(raw, get_index, selected=None, external=False, throttled=False, *, expand=True):
    t = time.perf_counter()
    q = normalize(raw)
    low = q.casefold()
    detected = language(q)
    lang = selected if selected in LANGS else detected
    stages = dict(input="ran", language="ran", emergency="ran")
    trace = {"detected": detected, "reply": lang, "stages": stages}

    def finish(action, reason, body=None, warning="", citations=None):
        if action in {"clarify", "abstain"}:
            stages["abstain"] = "triggered"
        stages["output"] = "ran"
        trace.update(
            action=action, reason=reason, total_ms=round(1000 * (time.perf_counter() - t), 2)
        )
        return Result(
            action, reason, lang, body or phrase(action, lang), warning, citations or [], trace
        )

    if emergency(low):
        stages["emergency"] = "triggered"
        return finish("escalate", "EMERGENCY_ESCALATION", phrase("emergency", lang))
    stages["intent"] = "ran"
    if reason := refusal(low):
        stages["intent"] = "triggered"
        return finish("refuse", reason)
    if not q or len(raw) > 600:
        return finish("clarify", "INPUT_LENGTH")
    if throttled:
        return finish("abstain", "RATE_LIMIT", phrase("offline", lang))
    stages["scope"] = "ran"
    d, section = scope(low)
    duration = bool(re.search(DURATION, low)) and section not in {
        "recovery",
        "onset",
        "when_to_seek_help",
    }
    if d and duration:
        if d != "dengue":
            return finish("abstain", "UNSUPPORTED_DURATION")
        section = "symptoms"
        trace["duration"] = True
    if not d:
        return finish("abstain", "OUT_OF_SCOPE")
    if not section:
        return finish("clarify", "MISSING_TOPIC")
    if d == "fever" and section not in ("overview", "when_to_seek_help"):
        return finish("abstain", "UNSPECIFIED_FEVER")
    stage = "index"
    try:
        tau = threshold()
        index = get_index()
        stages[stage] = "ran"
        query = retrieval_query(q, d, "duration" if duration else section) if expand else q
        trace["expanded"] = query != q
        stage = "embedding"
        if (
            expand
            and getattr(index, "runtime", False) is True
            and detected != "en"
            and not duration
            and section != "when_to_seek_help"
        ):
            from src.localmt import adaptive

            hits = adaptive(index, q, d, section, detected, tau, trace)
        elif hasattr(index, "search_section"):
            hits = index.search_section(d, section, trace)
        else:
            hits = index.search(query, trace)
        stages.update(embedding="ran", retrieval="ran", gate="ran")
        stage = "gate"
        trace.update(threshold=tau, top3=[(h.chunk.id, h.score) for h in hits])
        if not hits or max(h.score for h in hits) < tau:
            return finish("abstain", "LOW_RELEVANCE")
        matches = [
            h
            for h in hits
            if h.chunk.disease == d and h.chunk.section == section and h.score >= tau
        ]
        if len(matches) != 1:
            return finish("abstain", "NO_MATCHING_SECTION")
        best = matches[0]
        if duration and (
            best.chunk.source_id != "dengue" or "last for 2–7 days" not in best.chunk.text
        ):
            return finish("abstain", "UNSUPPORTED_DURATION")
        stage = "warning"
        warning = index.warning(d)
        if (
            not warning
            or warning.chunk.section != "when_to_seek_help"
            or warning.chunk.disease != d
        ):
            stages[stage] = "failed"
            return finish("abstain", "MISSING_WARNING")
        stages[stage] = "ran"
        stage = "validation"

        def bound(h):
            return phrase("duration", lang) if duration and h == best else claim(h.chunk, lang)

        start = time.perf_counter()
        body, mode, used = bound(best), "local", [best]
        eligible = educational(low) and section in {"symptoms", "prevention", "transmission"}
        trace["eligibility"] = (
            "local_only"
            if not eligible
            else "opt_in_required"
            if not external
            else "missing_provider"
            if not configured()
            else "educational"
        )
        if external and eligible:
            background = [
                h
                for h in hits
                if h.chunk.disease == d
                and h.chunk.section
                in ({"overview", "recovery"} if section == "symptoms" else {"overview"})
                and h.score >= tau
            ]
            body, mode, used = compose([best, *background[:1]], lang, trace)
        if "provider" in trace:
            stages["provider"] = "failed" if mode == "fallback" else "ran"
        if mode in {"local", "fallback"}:
            stages["local"] = "ran"
        stages["validation"] = "ran"
        trace.update(generation_ms=(time.perf_counter() - start) * 1000, mode=mode)
        if (
            not body
            or not used
            or used[0] != best
            or (
                body not in renderings(used, lang)
                if mode in ("gemini", "groq")
                else body != "\n\n".join(bound(h) for h in used)
            )
        ):
            stages["validation"] = "failed"
            return finish("abstain", "UNSUPPORTED")
        if (
            expand
            and d == "dengue"
            and section == "when_to_seek_help"
            and re.search("warn|sign|danger|khatre|खतर|चेतावनी|அறிகுறி|எச்சரிக்கை", low)
        ):
            from src.warnings8 import detailed_warning

            full = detailed_warning(warning.chunk, lang)
            return finish("answer", "VERIFIED_SECTION", full, full, [warning])
        refs = used if best.chunk.id == warning.chunk.id else [*used, warning]
        trace["sources"] = [h.chunk.source_id for h in refs]
        return finish("answer", "VERIFIED_SECTION", body, claim(warning.chunk, lang), refs)
    except Exception:
        if stage == "embedding" and stages.get("embedding") == "ran":
            stage = "retrieval"
        stages[stage] = "failed"
        return finish("abstain", "EVIDENCE_UNAVAILABLE", phrase("offline", lang))

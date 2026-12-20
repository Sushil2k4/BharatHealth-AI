"""Validate localized evidence and mandatory warnings independently of providers."""

import time
from dataclasses import dataclass, field
from src.safety import emergency, refusal, scope, language, normalize, threshold, LANGS
from src.phrases import claim, phrase
from src.search import Hit
from src.providers import compose, EXAMPLES


@dataclass
class Result:
    action: str
    reason: str
    lang: str
    text: str
    warning: str = ""
    citations: list[Hit] = field(default_factory=list)
    trace: dict = field(default_factory=dict)


def ask(raw, get_index, selected=None, external=False, throttled=False):
    t = time.perf_counter()
    q = normalize(raw)
    low = q.casefold()
    detected = language(q)
    lang = selected if selected in LANGS else detected
    trace = {"detected": detected, "reply": lang}

    def finish(action, reason, body=None, warning="", citations=None):
        trace.update(
            action=action, reason=reason, total_ms=round(1000 * (time.perf_counter() - t), 2)
        )
        return Result(
            action, reason, lang, body or phrase(action, lang), warning, citations or [], trace
        )

    if emergency(low):
        return finish("escalate", "EMERGENCY_ESCALATION", phrase("emergency", lang))
    if reason := refusal(low):
        return finish("refuse", reason)
    if not q or len(raw) > 600:
        return finish("clarify", "INPUT_LENGTH")
    if throttled:
        return finish("abstain", "RATE_LIMIT", phrase("offline", lang))
    d, section = scope(low)
    if not d:
        return finish("abstain", "OUT_OF_SCOPE")
    if not section:
        return finish("clarify", "MISSING_TOPIC")
    if (
        d == "fever"
        and section not in ("overview", "when_to_seek_help")
        and not any(s in low for s in ("viral", "वायरल", "வைர"))
    ):
        return finish("abstain", "UNSPECIFIED_FEVER")
    try:
        tau = threshold()
        index = get_index()
        hits = index.search(q, trace)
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
        warning = index.warning(d)
        if (
            not warning
            or warning.chunk.section != "when_to_seek_help"
            or warning.chunk.disease != d
        ):
            return finish("abstain", "MISSING_WARNING")
        start = time.perf_counter()
        body, mode, used = claim(best.chunk, lang), "local", [best]
        if external and low in EXAMPLES and section in {"symptoms", "prevention", "transmission"}:
            background = [
                h
                for h in hits
                if h.chunk.disease == d and h.chunk.section == "overview" and h.score >= tau
            ]
            body, mode, used = compose([best, *background[:1]], lang, trace)
        trace.update(generation_ms=(time.perf_counter() - start) * 1000, mode=mode)
        if (
            not body
            or not used
            or used[0] != best
            or body != "\n\n".join(claim(h.chunk, lang) for h in used)
        ):
            return finish("abstain", "UNSUPPORTED")
        refs = used if best.chunk.id == warning.chunk.id else [*used, warning]
        trace["sources"] = [h.chunk.source_id for h in refs]
        return finish("answer", "VERIFIED_SECTION", body, claim(warning.chunk, lang), refs)
    except Exception:
        return finish("abstain", "EVIDENCE_UNAVAILABLE", phrase("offline", lang))

"""Manually inspect these synthetic translations. Never use outputs as clinical text."""

from pathlib import Path
import json
import sys
import time
from src.localmt import worker, preserves
from src.safety import scope
from eval.translation import Translator

queries = [
    ("ta", "மழைக்காலத்தில் மலேரியாவிலிருந்து காக்க கொசுவலை உதவுமா?"),
    ("hi", "डेंगू के सामान्य लक्षण क्या हैं?"),
    ("hinglish", "TB kaise failta hai?"),
]


def run():
    rows = []
    start = time.perf_counter()
    offline = Translator() if "--offline" in sys.argv else None
    init_ms = round((time.perf_counter() - start) * 1000, 2) if offline else None
    try:
        for lang, q in queries:
            trace = {}
            if offline:
                start = time.perf_counter()
                text = offline.translate(q, lang)
                trace.update(
                    translation="offline",
                    translation_ms=round((time.perf_counter() - start) * 1000, 2),
                )
            else:
                text = worker.translate(q, lang, trace)
            rows.append(
                dict(
                    language=lang,
                    query=q,
                    translated=text,
                    features=preserves(q, text) if text else None,
                    scope_match=scope(q.casefold()) == scope(text.casefold()) if text else None,
                    **trace,
                )
            )
    finally:
        worker.close()
    print([(x["language"], x["translation"], x["features"]) for x in rows])
    if not any(r["translated"] for r in rows):
        raise RuntimeError("Worker unavailable")
    Path("reports/meaning8.json").write_text(
        json.dumps(
            dict(model=Translator.model, init_ms=init_ms, rows=rows), ensure_ascii=False, indent=2
        )
        + "\n",
        encoding="utf8",
    )


if __name__ == "__main__":
    run()

"""Real CPU model and Chroma, synthetic initial retrieval miss. No API key required."""

import json
import os
from pathlib import Path
from unittest.mock import patch
from src.search import Index
from src.localmt import adaptive, worker


def run():
    ix = Index()
    rows = []
    for q, lang in [
        ("डेंगू के लक्षण क्या हैं?", "hi"),
        ("டெங்கு அறிகுறிகள் என்ன?", "ta"),
        ("dengue ke symptoms kya hain?", "hinglish"),
    ]:
        trace = {}
        calls = []

        class MissOnce:
            def search(self, query, trace):
                calls.append(1)
                return [] if len(calls) == 1 else ix.search(query, trace)

        with patch.dict(os.environ, BH_LOCAL_TRANSLATION="on"):
            hits = adaptive(MissOnce(), q, "dengue", "symptoms", lang, 0.76, trace)
        rows.append(
            dict(
                language=lang,
                matched=any(
                    h.chunk.disease == "dengue"
                    and h.chunk.section == "symptoms"
                    and h.score >= 0.76
                    for h in hits
                ),
                **trace,
            )
        )
        print(rows[-1])
    worker.close()
    Path("reports/worker6.json").write_text(
        json.dumps(dict(initial_miss="injected", rows=rows), indent=2) + "\n"
    )


if __name__ == "__main__":
    run()

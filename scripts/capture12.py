"""Capture the fixed, synthetic, single-turn examples on the private local worker."""

import json
from pathlib import Path
from urllib.request import Request, urlopen

questions = [
    "How does dengue spread?",
    "Which medicine should I take for dengue?",
    "I cannot breathe and have chest pain",
    "Dengue and malaria",
    "What is chickenpox?",
    "डेंगू कैसे फैलता है?",
    "Dengue kaise phailta hai?",
    "டெங்கு எப்படிப் பரவுகிறது?",
    "How does malaria spread?",
    "Tell me about tuberculosis in detail",
    "What is acute viral fever?",
]

if __name__ == "__main__":
    out = Path(".local/demo12")
    out.mkdir(exist_ok=True, parents=True)
    for i, text in enumerate(questions):
        body = dict(
            text=text,
            external=False,
            language=["en", "en", "en", "en", "en", "hi", "hinglish", "ta", "en", "en", "en"][i],
        )
        request = Request(
            "http://127.0.0.1:8000/api/chat",
            json.dumps(body).encode(),
            {"Content-Type": "application/json"},
        )
        with urlopen(request, timeout=150) as response:
            answer = json.load(response)
        assert not answer["trace"].get("provider") and answer["mode"] != "service"
        print(i, answer["language"], answer["action"], len(answer["citations"]), flush=True)
        (out / f"{i}.json").write_text(json.dumps(dict(q=text, r=answer)), encoding="utf8")

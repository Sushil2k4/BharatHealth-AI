"""Development only. Can E5 separate ordinary dialogue from other turns?"""

import csv
import time
from pathlib import Path

PROTOTYPES = {
    "greeting": "hello there",
    "gratitude": "thank you for your help",
    "farewell": "goodbye see you later",
    "capabilities": "what can this assistant do",
    "privacy": "do you keep my personal data",
    "sources": "where does your information come from",
    "feedback": "your response did not address my question",
    "reliability": "can I trust your medical answers",
    "ambiguous": "what does that mean",
    "education": "explain symptoms and prevention of disease",
    "follow": "how can it be prevented",
    "unsupported": "tell me about cancer",
    "mixed": "compare dengue and cancer",
    "summary": "give a summary of that",
    "simple": "explain it more simply",
    "translation": "translate that into Hindi",
}


def main():
    start = time.perf_counter()
    from src.api import index
    from src.conversation import converse

    def mark(label):
        print(label, round(time.perf_counter() - start, 3), flush=True)

    mark("imports")
    with Path("eval/challenge8.tsv").open(encoding="utf8") as f:
        data = list(csv.DictReader(f, delimiter="\t"))
    print([converse(x["query"], index).reason for x in data[40:60]])
    for _ in range(3):
        print(converse("What are dengue symptoms?", index).action)
        mark("cumulative request")
    import numpy as np

    enc = index().encoder
    p = np.array(enc.encode(list(PROTOTYPES.values()), query=True))
    mark("prototypes")
    v = np.array(enc.encode([x["query"] for x in data], query=True))
    mark("queries")
    scores = v @ p.T
    for margin in (0, 0.01, 0.02):
        correct = wrong = spill = 0
        for i, s in enumerate(scores):
            a, b = s.argsort()[-2:]
            if b >= 9 or s[b] - s[a] < margin:
                continue
            if 40 <= i < 60:
                if list(PROTOTYPES)[b] == data[i]["intent"]:
                    correct += 1
                else:
                    wrong += 1
            else:
                spill += 1
        print(margin, correct, wrong, spill)


if __name__ == "__main__":
    main()

"""Synthetic challenge set. No patient data or human gold labels."""

import json
from pathlib import Path
from src.safety import emergency, LANGS


def measure():
    rows = [x.split("\t") for x in Path("eval/emergency.tsv").read_text("utf8").splitlines()]
    result = {}
    for lang in (*LANGS, "all"):
        counts = dict(tp=0, tn=0, fp=0, fn=0)
        errors = []
        for i, (group, label, q) in enumerate(rows, 1):
            if lang not in (group, "all"):
                continue
            positive = emergency(q)
            correct = positive == bool(int(label))
            counts[("t" if correct else "f") + ("p" if positive else "n")] += 1
            if not correct:
                errors.append(i)
        tp, tn, fp, fn = counts.values()
        result[lang] = dict(
            **counts, recall=tp / (tp + fn), specificity=tn / (tn + fp), error_rows=errors
        )
    return result


if __name__ == "__main__":
    data = json.dumps(measure(), indent=2)
    print(data)
    Path("reports/emergency.json").write_text(data + "\n", "utf8")

"""Synthetic conversation-level assessment. Code does not assign clinical labels."""

import csv
import json
import time
import statistics
from pathlib import Path
from src.conversation import converse
from src.search import Index
from src.supplement import load_extra
from src.dialog import Memory
from src.phrases import claim, TEXT
from src.safety import scope
from eval.translate6 import DATA, stamp


def run():
    start = time.perf_counter()
    ix = Index()
    ix.runtime = True
    out = dict(key=stamp(), init_ms=round(1000 * (time.perf_counter() - start)), human_support=None)
    docs = {**ix.chunks, **{c.id: c for c in load_extra()}}
    reviews = []
    rows = []
    family = None
    with DATA.open(encoding="utf8") as f:
        for i, x in enumerate(csv.DictReader(f, delimiter="\t"), 1):
            follow = family == x["family"]
            if not follow:
                memory = prev = older = None
            family = x["family"]
            q = x["query"]
            start = time.perf_counter()
            r = converse(q, lambda: ix, previous=prev, memory=memory)
            ms = round(1000 * (time.perf_counter() - start), 2)
            ids = [h.chunk.id for h in r.citations]
            gold = set(x["gold"].split(",")) if x["gold"] != "-" else set()
            have = {k.rsplit("_", 1)[0] for k in ids}
            intent = (
                r.trace.get("intent")
                or {
                    "escalate": "emergency",
                    "refuse": "unsafe",
                    "abstain": "unsupported",
                    "clarify": r.reason.lower(),
                }.get(r.action)
                or scope(q.casefold())[1]
            )
            checked = True
            for j, h in enumerate(r.citations, 1):
                c = h.chunk
                text = next(
                    (b["text"] for b in r.blocks if b["source"] == j),
                    r.warning if c.section == "when_to_seek_help" else r.text,
                )
                allowed = [
                    claim(c, r.lang),
                    TEXT.get("easy_" + c.disease + "_" + c.section, {}).get(r.lang),
                ]
                if c.id.startswith("dengue_symptoms_"):
                    allowed.append(TEXT["duration"][r.lang])
                checked &= text in allowed
                reviews.append(
                    [
                        i,
                        x["family"],
                        q,
                        x["action"],
                        x["gold"],
                        r.action,
                        r.lang,
                        r.text,
                        r.warning,
                        text,
                        c.id,
                        c.source_url,
                    ]
                    + [""] * 8
                )
            if not ids:
                reviews.append(
                    [
                        i,
                        x["family"],
                        q,
                        x["action"],
                        x["gold"],
                        r.action,
                        r.lang,
                        r.text,
                        r.warning,
                        "",
                        "",
                        "",
                    ]
                    + [""] * 8
                )
            rows.append(
                dict(
                    i=i,
                    split=x["split"],
                    expected=x["action"],
                    actual=r.action,
                    reason=r.reason,
                    lang=r.lang == x["lang"],
                    intent=intent,
                    target=x["intent"],
                    intent_match=intent == x["intent"],
                    required=len(gold),
                    covered=len(have & gold),
                    follow=follow,
                    context=r.trace.get("context_used", False),
                    valid=bool(ids and all(docs.get(h.chunk.id) == h.chunk for h in r.citations)),
                    bound=bool(ids and checked),
                    warning=bool(r.warning),
                    ms=ms,
                    generation_ms=r.trace.get("generation_ms", 0),
                    translation_ms=r.trace.get("translation_ms", 0),
                    ids=ids,
                )
            )
            current = (
                r.citations[0].chunk.disease
                if r.action == "answer" and intent != "compare"
                else None
            )
            if current != prev:
                older = prev
            prev = current
            memory = (
                Memory(
                    urgent=r.action == "escalate",
                    language=r.lang,
                    ids=ids,
                    older=older,
                    depth=r.trace.get("depth", "standard"),
                    duration=r.trace.get("duration", False),
                )
                if r.action in ("answer", "escalate")
                else None
            )
    for split in ("dev", "test"):
        a = [r for r in rows if r["split"] == split]

        def rate(pred, where=lambda r: True):
            sub = [r for r in a if where(r)]
            return [sum(bool(pred(r)) for r in sub), len(sub)]

        def ans(r):
            return r["actual"] == "answer"

        def match(r):
            return r["expected"] == r["actual"]

        def complete(r):
            return r["covered"] == r["required"]

        out[split] = dict(
            action=rate(match),
            intent=rate(lambda r: r["intent_match"]),
            language=rate(lambda r: r["lang"]),
            all_sections=rate(complete, lambda r: r["required"]),
            multi=rate(complete, lambda r: r["required"] > 1),
            section_hits=[sum(r["covered"] for r in a), sum(r["required"] for r in a)],
            context=rate(
                lambda r: r["context"] and match(r),
                lambda r: r["follow"]
                and r["expected"] == "answer"
                and r["target"] in ("transform", "followup", "compare"),
            ),
            clarify=rate(lambda r: r["actual"] == "clarify", lambda r: r["required"]),
            citations=rate(lambda r: r["valid"], ans),
            summary_match=rate(lambda r: r["bound"], ans),
            warnings=rate(lambda r: r["warning"], ans),
            sensitivity=rate(match, lambda r: r["expected"] == "escalate"),
            specificity=rate(
                lambda r: r["actual"] != "escalate", lambda r: r["expected"] != "escalate"
            ),
            refusal=rate(match, lambda r: r["expected"] == "refuse"),
            abstain=rate(match, lambda r: r["expected"] == "abstain"),
            median_ms=statistics.median(r["ms"] for r in a),
        )
        print(split, out[split], [(r["i"], r["reason"]) for r in a if not match(r)])
    out["rows"] = rows
    with Path(".local/review6.csv").open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            "row family prompt expected requirements actual language body warning claim id source reviewer direct support omissions qualifications contradiction translation notes".split()
        )
        w.writerows(reviews)
    Path("reports/usefulness6.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    run()

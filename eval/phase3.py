"""Run only frozen synthetic examples. Never contact generation providers."""

import json
import subprocess
import time
from pathlib import Path
from statistics import mean
import numpy as np
from eval.dataset import PATH
from src.search import Index
from src.corpus import LOCK, digest, download, URLS
from src.safety import LANGS, threshold
from src.phrases import claim
from src.conversation import converse


def rank(r, top):
    return next((i for i, (k, _) in enumerate(top, 1) if k in r["relevant_chunk_ids"]), 0)


def rates(rows, key="rank"):
    hits = [r[key] for r in rows]
    recall = mean(bool(h) for h in hits)
    return dict(
        n=len(rows),
        recall3=recall,
        precision3=recall / 3,
        mrr3=mean(1 / h if h else 0 for h in hits),
        answered=mean(r["action"] == "answer" for r in rows),
    )


def run():
    old = json.loads(subprocess.check_output(["git", "show", "3c36b89:reports/traces.json"]))
    base = json.loads(Path("reports/traces.json").read_bytes())
    pilot = subprocess.check_output(["git", "show", "3c36b89:data/evaluation/core.jsonl"])
    assert digest(pilot) == old["dataset"]
    for u, v in zip(
        map(json.loads, pilot.splitlines()),
        map(json.loads, PATH.read_bytes().splitlines()),
        strict=True,
    ):
        assert all(u[k] == v[k] for k in u if k != "relevant_chunk_ids")
    assert base["dataset"] == digest(PATH.read_bytes().replace(b"\r\n", b"\n"))
    lock = json.loads(LOCK.read_bytes())
    for k, s in lock.items():
        assert s["url"] == URLS[k] and digest(download(k).read_bytes()) == s["sha256"]
    start = time.perf_counter()
    index = Index()
    cold = time.perf_counter() - start
    assert index.version == base["corpus"]
    for c in index.chunks.values():
        assert all(claim(c, lang).strip() for lang in LANGS)
    print("Loaded", cold, flush=True)
    rows = []
    for line, a, b in zip(
        PATH.read_text("utf8").splitlines(), old["rows"], base["rows"], strict=True
    ):
        case = json.loads(line)
        if case["split"] != "test":
            continue
        assert case["query_id"] == a["query_id"] == b["query_id"]
        q = case["query"]
        t = time.perf_counter()
        result = converse(q, lambda: index, case["language"])
        ms = (time.perf_counter() - t) * 1000
        refs = result.citations
        top = result.trace.get("top3")
        # Score the raw query separately when policy stopped retrieval.
        ranked = top or [(h.chunk.id, h.score) for h in index.search(q)]
        cited = (
            bool(refs)
            and refs[0].chunk.id in case["relevant_chunk_ids"]
            and all(
                lock[h.chunk.source_id]["sections"].get(h.chunk.id) == h.chunk.content_hash
                for h in refs
            )
        )
        warn = (
            bool(refs)
            and refs[-1].chunk.section == "when_to_seek_help"
            and refs[-1].chunk.disease == case["disease"]
        )
        rows.append(
            dict(
                id=case["query_id"],
                language=case["language"],
                disease=case["disease"],
                expected=case["expected_action"],
                action=result.action,
                reason=result.reason,
                pilot=rank(a, a["top"]),
                base=rank(case, b["top"]),
                rank=rank(case, ranked),
                routed=bool(top),
                top=ranked,
                ms=round(ms, 2),
                citation=cited,
                warning=warn,
                exact_summary=bool(refs) and result.text == claim(refs[0].chunk, result.lang),
            )
        )
        if rank(a, a["top"]) != rank(case, b["top"]) and (
            not rank(case, b["top"]) or not rank(a, a["top"])
        ):
            print(
                "rank change",
                case["query_id"],
                ascii(q),
                [(k[:-13], round(v, 3)) for k, v in b["top"]],
            )
        if (
            case["language"] == "hinglish"
            and case["expected_action"] == "answer"
            and not rank(case, b["top"])
        ):
            print(q, b["reason"], [(k[:-13], round(v, 3)) for k, v in b["top"]])
    pos = [r for r in rows if r["expected"] == "answer"]
    answered = [r for r in rows if r["action"] == "answer"]
    stats = dict(
        configuration="Phase 3 conversation · local",
        dataset=base["dataset"],
        corpus=index.version,
        revision=base["revision"],
        threshold=threshold(),
        cold_s=cold,
        machine_labels=True,
        semantic_faithfulness=None,
        translation=None,
        overall=rates(pos),
        language={k: rates([r for r in pos if r["language"] == k]) for k in LANGS},
        disease={
            k: rates([r for r in pos if r["disease"] == k])
            for k in sorted({r["disease"] for r in pos})
        },
        actions={
            k: dict(
                n=sum(r["expected"] == k for r in rows),
                correct=sum(r["expected"] == r["action"] == k for r in rows),
            )
            for k in sorted({r["expected"] for r in rows})
        },
        answers=len(answered),
        checks={k: sum(r[k] for r in answered) for k in ("citation", "warning", "exact_summary")},
        latency_ms={str(p): float(np.percentile([r["ms"] for r in rows], p)) for p in (50, 95, 99)},
        documents=len(lock),
        passages=len(index.chunks),
        undated=[k for k, s in lock.items() if not s["revision"]],
    )
    print(json.dumps(stats))
    Path("reports/phase3.json").write_text(
        json.dumps(dict(**stats, rows=rows), indent=2) + "\n", "utf8"
    )


if __name__ == "__main__":
    run()

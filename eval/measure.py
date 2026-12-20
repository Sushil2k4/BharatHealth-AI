"""Only operates on the checked-in synthetic dataset. No provider calls."""

import json
import time
import psutil
import sys
from eval import REPLAY
from eval.dataset import PATH
from src.corpus import digest
from src.search import Index, passage, MODEL, REV
from src.safety import threshold
from src.pipeline import ask


def fixed_windows(index, questions):
    import chromadb

    # Group by source so a window never combines different documents.
    groups = {}
    for i, c in index.chunks.items():
        groups.setdefault(c.source_id, []).extend((i, w) for w in passage(c).split())
    texts, owners = [], []
    for words in groups.values():
        for start in range(0, len(words), 48):
            block = words[start : start + 48]
            texts.append(" ".join(w for i, w in block))
            owners.append(set(i for i, w in block))
    db = chromadb.EphemeralClient().create_collection(
        "fixed-48", embedding_function=None, metadata={"hnsw:space": "cosine"}
    )
    db.add(ids=list(map(str, range(len(texts)))), embeddings=index.encoder.encode(texts))
    results = db.query(
        query_embeddings=index.encoder.encode(questions, True), n_results=3, include=[]
    )
    return [[sorted(owners[int(i)]) for i in group] for group in results["ids"]], len(texts)


def run(translate=False):
    cases = [json.loads(s) for s in PATH.read_text("utf8").splitlines()]
    start = time.perf_counter()
    index = Index()
    cold = time.perf_counter() - start
    print("loaded", cold, flush=True)
    rows = []
    for case in cases:
        q = case["query"]
        r = ask(q, lambda: index, selected=case["language"], expand=False)
        trace = r.trace
        top = trace.get("top3") or [(h.chunk.id, h.score) for h in index.search(q)]
        ids = [h.chunk.id for h in r.citations]
        rows.append(
            dict(
                **case,
                actual=r.action,
                reason=r.reason,
                top=top,
                citations=ids,
                warning=bool(r.warning),
                detected=trace["detected"],
                times={k: v for k, v in trace.items() if k.endswith("_ms")},
            )
        )
        if len(rows) % 30 == 0:
            print(len(rows), flush=True)
    out = REPLAY
    out.mkdir(exist_ok=True, parents=True)
    result = dict(
        configuration="Phase 3 direct, no query expansion",
        model=MODEL,
        revision=REV,
        corpus=index.version,
        dataset=digest(PATH.read_bytes().replace(b"\r\n", b"\n")),
        threshold=threshold(),
        cold_s=cold,
        rows=rows,
    )

    # Exclude reference texts and questions from trace artifacts.
    def save():
        mem = psutil.Process().memory_info()
        result.update(rss_bytes=mem.rss, peak_wset_bytes=getattr(mem, "peak_wset", None))
        (out / "traces.json").write_text(json.dumps(result, separators=(",", ":")), encoding="utf8")

    questions = [row.pop("query") for row in rows]
    for row in rows:
        row.pop("reference_answer")
    save()
    fixed, result["windows"] = fixed_windows(index, questions)
    for row, w in zip(rows, fixed, strict=True):
        row["fixed"] = w
    save()
    if translate:
        from eval.translation import Translator

        translator = Translator()
        result["translator"] = translator.model
        for row, q in zip(rows, questions, strict=True):
            t = time.perf_counter()
            english = translator.translate(q, row["language"])
            row["times"]["translation_ms"] = (time.perf_counter() - t) * 1000
            row["translated"] = [[h.chunk.id] for h in index.search(english)]
        save()


if __name__ == "__main__":
    run("--translate" in sys.argv)

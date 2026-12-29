"""Offline build. Only project summaries, public IDs and normalized E5 vectors."""

import json
import math
import time
import psutil
import struct
import hashlib
from pathlib import Path
from src.search import Encoder, REV

if __name__ == "__main__":
    assert Path(".local/e5/model.safetensors").exists()
    rows = json.loads(Path("frontend/demo/examples.json").read_text("utf8"))["library"]["passages"]
    queries = []
    docs = []
    for row in rows:
        c = row["chunk"]
        label = {
            "diabetes": "Type 2 diabetes",
            "tb": "Tuberculosis TB",
            "fever": "Acute fever",
        }.get(c["disease"], c["disease"])
        subject = label + " " + c["section"].replace("_", " ")
        queries.append(subject)
        docs.append(subject + ". " + c["text"])
    start = time.perf_counter()
    enc = Encoder()
    print("loaded", time.perf_counter() - start, psutil.Process().memory_info().rss, flush=True)
    vectors = enc.encode(queries, query=True) + enc.encode(docs)
    assert all(len(v) == 1024 and abs(math.hypot(*v) - 1) < 0.0001 for v in vectors)
    blob = b"".join(struct.pack("<1024f", *v) for v in vectors)
    folder = Path("live")
    folder.mkdir(exist_ok=True)
    (folder / "summary.f32").write_bytes(blob)
    (folder / "index.json").write_text(
        json.dumps(
            dict(
                model=REV,
                sha256=hashlib.sha256(blob).hexdigest(),
                inputs=hashlib.sha256(json.dumps(docs).encode()).hexdigest(),
                ids=[p["id"] for p in rows],
            ),
            indent=2,
        )
        + "\n"
    )
    print(len(blob), time.perf_counter() - start, psutil.Process().memory_info().peak_wset)

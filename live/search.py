"""Read-only E5 section retrieval. Never embed a visitor's text."""

from dataclasses import dataclass
from functools import lru_cache
import hashlib
import json
import math
import struct
import time
from src.corpus import ROOT, Chunk, load


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    rank: int
    distance: float | None = None

    @property
    def score(self):
        return None if self.distance is None else 1 - self.distance


class Index:
    def __init__(self):
        manifest = json.loads((ROOT / "index.json").read_bytes())
        blob = (ROOT / "summary.f32").read_bytes()
        self.rows = load()
        if (
            hashlib.sha256(blob).hexdigest() != manifest["sha256"]
            or [c.id for c in self.rows] != manifest["ids"]
            or len(blob) != 8192 * len(self.rows)
        ):
            raise ValueError("Invalid public index")
        vectors = list(struct.iter_unpack("<1024f", blob))
        self.queries = {(c.disease, c.section): v for c, v in zip(self.rows, vectors)}
        self.documents = vectors[len(self.rows) :]
        if len(self.queries) != len(self.rows) or any(
            abs(math.hypot(*v) - 1) > 0.0001 for v in vectors
        ):
            raise ValueError("Invalid vectors")

    def search_section(self, disease, section, trace):
        start = time.perf_counter()
        query = self.queries.get((disease, section))
        if not query:
            return []
        scored = sorted(
            (
                (sum(x * y for x, y in zip(query, vector, strict=True)), c)
                for c, vector in zip(self.rows, self.documents, strict=True)
                if c.disease == disease and c.source_id != "flu"
            ),
            key=lambda item: item[0],
            reverse=True,
        )
        trace["search_ms"] = trace.get("search_ms", 0) + (time.perf_counter() - start) * 1000
        trace["retrieval_route"] = "E5 section vectors · public summaries"
        return [Hit(c, n, 1 - score) for n, (score, c) in enumerate(scored[:3], 1)]

    def focused(self, pairs, trace):
        if not 1 <= len(pairs) <= 8:
            raise ValueError("Section budget")
        return [self.search_section(d, s, trace) for d, s in pairs]

    def warning(self, disease):
        return next(
            (
                Hit(c, 1)
                for c in self.rows
                if c.disease == disease and c.section == "when_to_seek_help"
            ),
            None,
        )


@lru_cache(maxsize=1)
def index():
    return Index()

"""CPU E5 with immutable, corpus-specific Chroma collections."""

import os
import json
import time
import hashlib
from threading import Lock
from pathlib import Path
from dataclasses import dataclass
from src.corpus import Chunk, load, digest

MODEL = "intfloat/multilingual-e5-large"
REV = "3d7cfbdacd47fdda877c5cd8a79fbcc4f2a574f3"
WEIGHTS = "020afdebf2762b29fcaf286629a96c3b3b65af241f6a08226b1cfee60a21def6"
os.environ["ANONYMIZED_TELEMETRY"] = "False"
os.environ["TOKENIZERS_PARALLELISM"] = "false"


def prefix(text, query):
    return ("query: " if query else "passage: ") + text


def passage(c):
    disease = {
        "fever": "Acute fever",
        "tb": "Tuberculosis (TB)",
        "diabetes": "Type 2 diabetes",
    }.get(c.disease, c.disease.capitalize())
    return f"{disease} | {c.source_title} | {c.section.replace('_', ' ')}. {c.text}"


def verify_weights(folder):
    start = time.perf_counter()
    with (folder / "model.safetensors").open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != WEIGHTS:
            raise ValueError("Wrong E5 weights")
    return time.perf_counter() - start


class Encoder:
    def __init__(self):
        start = time.perf_counter()
        from concurrent.futures import ThreadPoolExecutor

        folder = Path(".local/e5")
        with ThreadPoolExecutor(max_workers=1) as pool:
            check = pool.submit(verify_weights, folder) if folder.exists() else None
            import torch
            from transformers import AutoTokenizer, AutoModel
            from huggingface_hub import snapshot_download

            imported = time.perf_counter()
        if not folder.exists():
            folder = Path(
                snapshot_download(
                    MODEL,
                    revision=REV,
                    allow_patterns=[
                        "config.json",
                        "model.safetensors",
                        "tokenizer*.json",
                        "special_tokens_map.json",
                        "sentencepiece.bpe.model",
                    ],
                )
            )
        hash_seconds = check.result() if check else verify_weights(folder)
        verified = time.perf_counter()
        torch.set_num_threads(min(4, os.cpu_count() or 1))
        self.tokenizer = AutoTokenizer.from_pretrained(folder)
        tokenized = time.perf_counter()
        self.model = AutoModel.from_pretrained(folder, use_safetensors=True).eval()
        self.lock = Lock()
        self.startup = dict(
            imports=imported - start,
            verify_wait=verified - imported,
            hash_seconds=hash_seconds,
            tokenizer=tokenized - verified,
            weights=time.perf_counter() - tokenized,
        )

    def encode(self, texts, query=False):
        import torch

        vectors = []
        with self.lock, torch.inference_mode():
            for i in range(0, len(texts), 4):
                batch = self.tokenizer(
                    [prefix(x, query) for x in texts[i : i + 4]],
                    padding=True,
                    return_tensors="pt",
                    truncation=False,
                )
                if batch.input_ids.shape[1] > 512:
                    raise ValueError("E5 token budget exceeded")
                mask = batch.attention_mask.unsqueeze(-1)
                pooled = (self.model(**batch).last_hidden_state * mask).sum(1) / mask.sum(1)
                vectors.extend(torch.nn.functional.normalize(pooled, dim=1).tolist())
        return vectors


def similarity(distance):
    if not -1e-5 <= distance <= 2.00001:
        raise ValueError("Invalid cosine distance")
    return 1.0 - distance


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    rank: int
    distance: float | None = None

    @property
    def score(self):
        return similarity(self.distance) if self.distance is not None else None


class Index:
    def __init__(self, build=False):
        start = time.perf_counter()
        import chromadb

        imported = time.perf_counter()

        self.chunks = {c.id: c for c in load()}
        self.version = digest((MODEL + REV + "".join(map(passage, self.chunks.values()))).encode())[
            :20
        ]
        db = chromadb.PersistentClient(path="data/vectorstore")
        self.client = db
        self.extra_lock = Lock()
        self.section_vectors = {}
        self.section_hits = {}
        self.warnings = {}
        self.runtime = False
        self.extended = None
        name = "e5-" + self.version
        meta = {"hnsw:space": "cosine", "revision": REV, "model": MODEL}
        if build:
            self.db = db.get_or_create_collection(name, metadata=meta, embedding_function=None)
        else:
            self.db = db.get_collection(name, embedding_function=None)
        if any(self.db.metadata.get(k) != v for k, v in meta.items()):
            raise ValueError("Incompatible collection")
        connected = time.perf_counter()
        self.encoder = Encoder()
        loaded = time.perf_counter()
        if build:
            ids = [i for i in self.chunks if i not in set(self.db.get(include=[])["ids"])]
            if ids:
                vectors = self.encoder.encode([passage(self.chunks[i]) for i in ids])
                self.db.add(
                    ids=ids,
                    embeddings=vectors,
                    metadatas=[self.metadata(self.chunks[i]) for i in ids],
                )
        stored = self.db.get(include=["metadatas", "embeddings"])
        if set(stored["ids"]) != self.chunks.keys():
            raise ValueError("Incomplete collection")
        for i, m, v in zip(stored["ids"], stored["metadatas"], stored["embeddings"], strict=True):
            if self.metadata(self.chunks[i]) != m or len(v) != 1024 or not abs(v @ v - 1) < 1e-4:
                raise ValueError("Index mismatch")

        self.startup = dict(
            chroma_import=imported - start,
            connection=connected - imported,
            **self.encoder.startup,
            validation=time.perf_counter() - loaded,
        )

        # Derive warnings only after validating every stored ID and metadata row.
        for c in self.chunks.values():
            if c.section == "when_to_seek_help":
                self.warnings[c.disease] = None if c.disease in self.warnings else Hit(c, 0)

    @staticmethod
    def metadata(c):
        return dict(
            disease=c.disease, section=c.section, content_hash=c.content_hash, source=c.source_id
        )

    def search(self, q, times=None):
        t = time.perf_counter()
        v = self.encoder.encode([q], query=True)
        mid = time.perf_counter()
        if times is not None and "stages" in times:
            times["stages"].update(embedding="ran", retrieval="failed")
        r = self.db.query(query_embeddings=v, n_results=3, include=["distances"])
        if times is not None:
            times.update(
                embedding_ms=(mid - t) * 1000, search_ms=(time.perf_counter() - mid) * 1000
            )
        return [
            Hit(self.chunks[i], n, d)
            for n, (i, d) in enumerate(zip(r["ids"][0], r["distances"][0], strict=True), 1)
        ]

    def focused(self, pairs, trace):
        """Separate section queries on the same cosine space. No changes to baseline."""
        from src.supplement import load_extra

        if not 1 <= len(pairs) <= 8:
            raise ValueError("Invalid section budget")
        with self.extra_lock:
            if self.extended is None:
                extra = load_extra()
                added = {c.id: c for c in extra}
                if added:
                    db = self.client.get_or_create_collection(
                        "supp-" + digest((REV + "".join(map(passage, extra))).encode())[:20],
                        metadata={"hnsw:space": "cosine"},
                        embedding_function=None,
                    )
                    existing = set(db.get(include=[])["ids"])
                    missing = [c for c in extra if c.id not in existing]
                    if missing:
                        db.add(
                            ids=[c.id for c in missing],
                            embeddings=self.encoder.encode([passage(c) for c in missing]),
                            metadatas=[self.metadata(c) for c in missing],
                        )
                    if set(db.get(include=[])["ids"]) != added.keys():
                        raise ValueError("Overlay drift")
                self.extended = (
                    {(c.disease, c.section) for c in extra},
                    added,
                    db if added else None,
                )
        extra_keys, added, db = self.extended
        terms = {
            "febrile_syndrome": "acute fever headache chills muscles joints viral bacterial infections",
            "outcomes": "heart attack stroke kidney failure eyes feet diabetes complications",
            "relapse": "malaria relapse dormant liver parasites vivax ovale",
            "immunity": "four serotypes long term immunity short protection",
            "asymptomatic": "start with few or no symptoms",
            "daily_care": "healthy food activity blood sugar testing",
            "noncommunicable": "noncommunicable diseases",
            "course": "most people mild or no symptoms recover weeks",
            "mild_infection": "previous infection mild symptoms early testing",
            "biting": "Aedes mosquito daytime peak biting periods",
            "bite_protection": "avoid mosquito bites clothing screens nets",
            "contact": "direct person to person spread by contact",
            "exceptions": "maternal transmission and blood transfusions",
            "progression": "TB disease symptoms mild for months",
            "long_term": "damage nerves blood vessels over time",
            "delayed_signs": "type 2 mild symptoms unnoticed years",
            "parasites": "Plasmodium parasite species",
            "causes": "insulin production causes",
            "management": "care medical check ups",
        }
        t = time.perf_counter()
        names = {"diabetes": "Type 2 diabetes", "tb": "Tuberculosis (TB)", "fever": "Acute fever"}
        # Only cache fixed section prompts derived from locked public metadata.
        with self.extra_lock:
            missing = [pair for pair in pairs if pair not in self.section_vectors]
            trace["cached_sections"] = len(pairs) - len(missing)
            if missing:
                embedded = self.encoder.encode(
                    [names.get(d, d) + " " + terms.get(s, s.replace("_", " ")) for d, s in missing],
                    query=True,
                )
                for pair, v in zip(missing, embedded, strict=True):
                    if len(self.section_vectors) >= 80:
                        self.section_vectors.pop(next(iter(self.section_vectors)))
                    self.section_vectors[pair] = v
            vectors = [self.section_vectors[pair] for pair in pairs]
        mid = time.perf_counter()
        trace.update(embedding_ms=(mid - t) * 1000)
        groups = []
        trace["cached_rankings"] = 0
        for pair, v in zip(pairs, vectors, strict=True):
            with self.extra_lock:
                cached = self.section_hits.get(pair)
            if cached is not None:
                groups.append(list(cached))
                trace["cached_rankings"] += 1
                continue
            d, s = pair
            collection, lookup = (db, added) if pair in extra_keys else (self.db, self.chunks)
            r = collection.query(
                query_embeddings=[v],
                where={"$and": [{"disease": d}, {"section": s}]},
                n_results=3,
                include=["distances"],
            )
            groups.append(
                [
                    Hit(lookup[i], rank, x)
                    for rank, (i, x) in enumerate(
                        zip(r["ids"][0], r["distances"][0], strict=True), 1
                    )
                ]
            )
            if groups[-1]:
                with self.extra_lock:
                    if len(self.section_hits) < 80:
                        self.section_hits[pair] = tuple(groups[-1])
        trace.update(search_ms=(time.perf_counter() - mid) * 1000)
        return groups

    def warning(self, disease):
        if self.runtime:
            return self.warnings.get(disease)
        key = disease
        r = self.db.get(
            where={"$and": [{"section": "when_to_seek_help"}, {"disease": key}]}, include=[]
        )
        if len(r["ids"]) == 1:
            c = self.chunks[r["ids"][0]]
            if c.disease == key and c.section == "when_to_seek_help":
                return Hit(c, 0)
        return None


if __name__ == "__main__":
    import psutil

    t = time.perf_counter()
    index = Index(build=True)
    print(index.version, len(index.chunks), "build seconds", time.perf_counter() - t)
    for query in [
        "How can dengue be prevented?",
        "मलेरिया क्या है?",
        "TB kaise failta hai?",
        "டைப் 2 நீரிழிவு என்றால் என்ன?",
        "What is fever?",
    ]:
        print([(h.chunk.id, round(h.score, 4)) for h in index.search(query)])
    print(json.dumps(psutil.Process().memory_info()._asdict()))

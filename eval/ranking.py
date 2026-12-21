"""Research-only retrieval using predicted metadata. No access to gold labels."""

import re
import math
from collections import Counter
import numpy as np
from src.safety import DISEASES, TOPICS
from src.understanding import resolve
from src.search import passage
from src.supplement import load_extra


def words(q):
    return re.findall(r"[^\W_]+", q.casefold())


def lexical(texts, q):
    bags = [Counter(words(x)) for x in texts]
    lengths = [sum(b.values()) for b in bags]
    avg = sum(lengths) / len(bags)
    scores = np.zeros(len(bags))
    for t in set(words(q)):
        df = sum(t in b for b in bags)
        idf = math.log(1 + (len(bags) - df + 0.5) / (df + 0.5))
        for i, b in enumerate(bags):
            scores[i] += idf * 2.2 * b[t] / (b[t] + 1.2 * (0.25 + 0.75 * lengths[i] / avg))
    return scores


def rank(scores):
    return np.argsort(-scores, kind="stable")


class Ranker:
    def __init__(self, ix):
        self.ix = ix
        self.docs = [*ix.chunks.values(), *load_extra()]
        self.texts = [passage(c) for c in self.docs]
        base = ix.db.get(include=["embeddings"])
        existing = dict(zip(base["ids"], base["embeddings"], strict=True))
        self.vectors = np.array(
            [existing[c.id] for c in ix.chunks.values()]
            + ix.encoder.encode(self.texts[len(existing) :])
        )
        self.cache = {}

    def score(self, q):
        if q not in self.cache:
            self.cache[q] = self.vectors @ self.ix.encoder.encode([q], query=True)[0]
        return self.cache[q]

    def search(self, q, prev):
        low = q.casefold()
        direct = self.score(q)
        plan = resolve(low, prev)
        named = [d for d, p in DISEASES.items() if re.search(p, low)]
        diseases = plan.topics if plan else named
        sections = plan.sections if plan else [s for s, p in TOPICS.items() if re.search(p, low)]
        context = (prev + " " + q) if prev and not named else q
        norm = " ".join([context, *diseases, *sections]).replace("_", " ")
        dense = rank(direct)
        bm = lexical(self.texts, q)
        lexical_order = [i for i in rank(bm) if bm[i] > 0]
        rrf = 1 / (61 + np.argsort(dense))
        for j, i in enumerate(lexical_order):
            rrf[i] += 1 / (61 + j)
        boost = np.array(
            [0.04 * (c.disease in diseases) + 0.05 * (c.section in sections) for c in self.docs]
        )
        parts = [self.score(f"{d} {s.replace('_', ' ')}") for d in diseases for s in sections][:8]
        decomposed = np.maximum.reduce(parts) if parts else direct
        bm /= max(1, bm.max())
        methods = dict(
            dense=dense,
            bm25=lexical_order,
            hybrid=rank(direct + 0.04 * bm),
            rrf=rank(rrf),
            disease=[i for i in dense if not diseases or self.docs[i].disease in diseases],
            section=[i for i in dense if not sections or self.docs[i].section in sections],
            normalized=rank(self.score(norm)),
            context=rank(self.score(context)),
            decomposed=rank(decomposed),
            reranked=rank(direct + boost),
            combined=rank(self.score(norm) + boost + 0.02 * bm),
        )
        names = [c.disease + "_" + c.section for c in self.docs]
        return {k: [names[i] for i in order[:5]] for k, order in methods.items()}, float(
            direct.max()
        )

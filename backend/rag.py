"""Simple TF-IDF vector search (pure Python, no API key).

Production path: swap TFIDFIndex for pgvector embeddings
(see database/schema.sql) — the search(query, k) interface stays the same.
"""
import math
import re
from collections import Counter

STOP = set("the a an and or of to in for with on is are be as by at from this that it".split())


def tokenize(text: str):
    return [t for t in re.findall(r"[a-z0-9+#.]+", text.lower()) if t not in STOP and len(t) > 1]


class TFIDFIndex:
    """Embeds documents as TF-IDF vectors; cosine-similarity retrieval."""

    def __init__(self, docs):
        self.docs = docs
        self.tokens = [tokenize(d.get("text") or d.get("question", "")) for d in docs]
        n = len(docs)
        df = Counter()
        for toks in self.tokens:
            df.update(set(toks))
        self.idf = {t: math.log((n + 1) / (c + 1)) + 1 for t, c in df.items()}
        self.vectors = [self._vectorize(toks) for toks in self.tokens]

    def _vectorize(self, toks):
        tf = Counter(toks)
        vec = {t: (1 + math.log(c)) * self.idf.get(t, 1.0) for t, c in tf.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    def embed(self, text: str):
        """Return a sparse embedding dict (pgvector-ready interface)."""
        return self._vectorize(tokenize(text))

    def search(self, query: str, k: int = 5):
        q = self.embed(query)
        scored = []
        for doc, vec in zip(self.docs, self.vectors):
            score = sum(q.get(t, 0.0) * v for t, v in vec.items())
            scored.append((round(score, 4), doc))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [{"score": s, **d} for s, d in scored[:k] if s > 0]

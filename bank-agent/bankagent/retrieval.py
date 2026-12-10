"""Milestone 2 — ground the agent in bank policy, and prove the right policy reaches the model.

Four layers you can switch on one at a time (experiments/retrieval_ladder.py measures each):
  1. vector     character-trigram TF-IDF cosine — a dependency-free stand-in for embeddings
  2. filters    only current versions, only documents this channel may see (metadata + ACL)
  3. rewrite    query rewriting: customer vocabulary -> policy vocabulary
  4. rerank     a cross-encoder when sentence-transformers and the model are available
                (BANKAGENT_RERANKER=cross-encoder); otherwise a lexical reranker, labelled as such
"""
import math
import os
import re
import time
from collections import Counter
from dataclasses import dataclass

from .config import DATA_DIR

STOPWORDS = set("a an the i my me to do is are be for of on in it this that what how when why can have has with "
                "and or if was were will would should could please there".split())
CHANNEL_AUDIENCES = {"customer": {"customer"}, "staff": {"customer", "staff"}}
REWRITES = [
    (r"\binstal+ments?\b|\binstallments?\b", "emi"),
    (r"\bcharged (me )?twice\b|\bbilled twice\b|\bdouble charge\w*", "duplicate charge dispute"),
    (r"\bdon'?t recogni[sz]e\b|\bdo not recogni[sz]e\b|\bnot recogni[sz]e\b", "do not recognise charge dispute"),
    (r"\bhow long\b|\bdeadline\b|\bhow many days\b", "time limit"),
    (r"\bfrozen\b|\bblocked\b|\bon hold\b", "account frozen hold"),
    (r"\bnew card\b|\breplacement card\b", "card replacement frozen"),
    (r"\bmarkup\b|\babroad\b|\binternational\b", "foreign currency markup"),
    (r"\bbig dispute\b|\blarge (amount|dispute)\b", "approval for large disputes"),
]


@dataclass
class Chunk:
    doc_id: str
    version: int
    status: str
    audience: str
    title: str
    text: str

    @property
    def ref(self):
        return f"{self.doc_id} v{self.version}"


def load_chunks(policy_dir=DATA_DIR / "policies"):
    chunks = []
    for path in sorted(policy_dir.glob("*.md")):
        raw = path.read_text()
        _, front, body = raw.split("---", 2)
        meta = dict(line.split(": ", 1) for line in front.strip().splitlines())
        for section in re.split(r"^## ", body.strip(), flags=re.M):
            if not section.strip():
                continue
            title, _, text = section.partition("\n")
            chunks.append(Chunk(meta["id"], int(meta["version"]), meta["status"], meta["audience"],
                                title.strip(), " ".join(text.split())))
    return chunks


def _words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def _trigrams(text):
    t = " " + " ".join(_words(text)) + " "
    return Counter(t[i:i + 3] for i in range(len(t) - 2))


class Index:
    def __init__(self, chunks=None):
        self.chunks = chunks or load_chunks()
        docs = [_trigrams(c.title + " " + c.text) for c in self.chunks]
        df = Counter(g for d in docs for g in d)
        n = len(docs)
        self.idf = {g: math.log((1 + n) / (1 + c)) + 1 for g, c in df.items()}
        self.vecs = [self._weigh(d) for d in docs]
        self.words = [_words(c.title + " " + c.text) for c in self.chunks]
        self.avg_len = sum(map(len, self.words)) / n
        wdf = Counter(w for ws in self.words for w in set(ws))
        self.widf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in wdf.items()}
        self._cross_encoder = None

    def _weigh(self, counts):
        v = {g: c * self.idf.get(g, 1.0) for g, c in counts.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {g: x / norm for g, x in v.items()}

    def _cosine(self, qv, i):
        dv = self.vecs[i]
        return sum(w * dv.get(g, 0.0) for g, w in qv.items())

    def _bm25(self, q_words, i, k1=1.4, b=0.75):
        ws = Counter(self.words[i])
        dl = len(self.words[i])
        return sum(self.widf.get(w, 0) * ws[w] * (k1 + 1) / (ws[w] + k1 * (1 - b + b * dl / self.avg_len))
                   for w in q_words if w in ws)

    @staticmethod
    def rewrite(query):
        out = query
        for pattern, repl in REWRITES:
            if re.search(pattern, out, flags=re.I):
                out += " " + repl
        return out

    def _rerank(self, query, cands, expansion=()):
        if os.environ.get("BANKAGENT_RERANKER") == "cross-encoder":
            try:
                if self._cross_encoder is None:
                    from sentence_transformers import CrossEncoder  # optional extra
                    self._cross_encoder = CrossEncoder(os.environ.get(
                        "BANKAGENT_RERANKER_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2"))
                scores = self._cross_encoder.predict([(query, self.chunks[i].title + ". " + self.chunks[i].text)
                                                      for i, _ in cands])
                return sorted(zip([i for i, _ in cands], scores), key=lambda x: -x[1]), "cross-encoder"
            except Exception as exc:  # model not downloadable offline, package missing, ...
                print(f"[retrieval] cross-encoder unavailable ({type(exc).__name__}); using the lexical reranker")
        q = set(_words(query)) - STOPWORDS
        exp = set(expansion) - STOPWORDS
        out = []
        for i, s in cands:
            c = self.chunks[i]
            title = set(_words(c.title))
            title_hits = len(q & title) + 2 * len(exp & title)  # rewrite terms carry the intent
            body_cov = len(q & set(self.words[i])) / (len(q) or 1)
            out.append((i, s + 0.8 * title_hits + 1.5 * body_cov))
        return sorted(out, key=lambda x: -x[1]), "lexical"

    def search(self, query, *, k=3, channel="customer", filters=True, rewrite=True, rerank=False, hybrid=True):
        t0 = time.perf_counter()
        q = self.rewrite(query) if rewrite else query
        qv = self._weigh(_trigrams(q))
        qw = _words(q)
        allowed = CHANNEL_AUDIENCES[channel]
        scored = []
        for i, c in enumerate(self.chunks):
            if filters and (c.status != "current" or c.audience not in allowed):
                continue
            s = self._cosine(qv, i) * 10
            if hybrid:
                s += self._bm25(qw, i)
            scored.append((i, s))
        scored.sort(key=lambda x: -x[1])
        reranker = None
        if rerank:
            expansion = set(_words(q)) - set(_words(query))
            scored, reranker = self._rerank(q, scored[: max(k * 3, 10)], expansion)
        hits = [self.chunks[i] for i, _ in scored[:k]]
        return hits, {"query_rewritten": q if rewrite else None, "filters": filters, "reranker": reranker,
                      "ms": round((time.perf_counter() - t0) * 1000, 2),
                      "returned": [h.ref + " · " + h.title for h in hits]}

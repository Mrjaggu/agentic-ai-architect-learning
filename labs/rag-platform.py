"""Synthetic policy RAG lab. Python 3.10+, no network, packages or credentials."""
from math import exp, log, ceil
import re

def tokens(text):
    return set(re.findall(r'[a-z0-9]+', text.lower()))

class Index:
    def __init__(self):
        self.versions = {}
        self.docs = {}

    def apply(self, doc, version, clauses):
        # Ordered source revision per document. None is a deletion.
        if version <= self.versions.get(doc, -1):
            return False
        self.versions[doc] = version
        if clauses is None:
            self.docs.pop(doc, None)
        else:
            self.docs[doc] = list(clauses)
        return True

    def search(self, product, question, k):
        query = tokens(question)
        rows = [(f'{doc}@{self.versions[doc]}:{i}', kind, text)
                for doc, clauses in self.docs.items()
                for i, (code, kind, text) in enumerate(clauses)
                if code == product]
        def score(row):
            words = tokens(row[2])
            return len(query & words) / len(query | words)
        return sorted((r for r in rows if score(r) > 0),
                      key=lambda r: (-score(r), r[0]))[:k]

    def answer(self, product, question, required, k=3):
        # Caller supplies a validated intent and product in this lab.
        hits = self.search(product, question, k)
        evidence = {kind: set() for kind in required}
        for ref, kind, text in hits:
            if kind in evidence:
                evidence[kind].add(text)
        if any(len(values) != 1 for values in evidence.values()):
            return 'REVIEW', hits
        # Extractive generation with a citation for each selected fact.
        lines = []
        for kind in required:
            ref, _, text = next(row for row in hits if row[1] == kind)
            lines.append(f'{text} [{ref}]')
        return ' '.join(lines), hits

def sizing(documents=100_000_000, chunks=8, dimension=768, copies=2):
    n = documents * chunks
    return dict(vectors=n, raw_GB=n*dimension*4*copies/1e9,
                pq_GB=n*(96+8)*copies/1e9,
                build_hours=n/20_000/3600,
                workers=ceil(500*4/(100*.7)))

def loss(positive, *negatives, temperature=.1):
    return log(1 + sum(exp((n-positive)/temperature) for n in negatives))

def run():
    print('Sizing:', sizing())
    print('Easy vs hard loss:', round(loss(.8,.1),4), round(loss(.8,.75),4))
    idx = Index()
    fee = ('P7','fee','P7 replacement fee is INR 200.')
    waiver = ('P7','waiver','First replacement fee waiver applies once.')
    idx.apply('fees',1,[('P7','fee','P7 replacement fee is INR 300.')])
    idx.apply('fees',2,[fee,fee])
    idx.apply('terms',1,[waiver])
    idx.apply('other',1,[('P8','fee','P8 replacement fee is INR 900.')])
    question = 'P7 replacement fee and waiver'
    def ask(k):
        return idx.answer('P7',question,['fee','waiver'],k)
    for k in (2,3):
        answer,hits = ask(k)
        print('k =',k,[r[0] for r in hits],answer)
        assert all('other' not in r[0] for r in hits)
    assert ask(2)[0]=='REVIEW'
    assert 'INR 200' in ask(3)[0] and 'terms@1:0' in ask(3)[0]
    assert not idx.apply('fees',2,[waiver])
    idx.apply('terms',2,None)
    assert not idx.apply('terms',1,[waiver])
    assert ask(3)[0]=='REVIEW'
    assert idx.answer('P9',question,['fee'])[0]=='REVIEW'
    print('PASS: scope, coverage, citations, replay and deletion')

if __name__ == '__main__':
    run()

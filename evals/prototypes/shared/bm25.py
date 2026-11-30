"""P4 round 5: the keyword arm, BM25 over code chunks (rank-bm25 BM25Okapi, its defaults).

Tokenizer rule: every match of [A-Za-z_$][A-Za-z0-9_$]* or [0-9]+, lowercased and kept
whole; when it splits into 2 or more parts (on _ and $, and at camelCase and
ACRONYMWord boundaries), each lowercased part is added after it. Questions use the same rule.
"""
import re

WORD = re.compile(r"[A-Za-z_$][A-Za-z0-9_$]*|[0-9]+")
CAMEL = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")


def code_tokens(text):
    out = []
    for word in WORD.findall(text):
        out.append(word.lower())
        parts = [p.lower() for piece in re.split(r"[_$]+", word) for p in CAMEL.split(piece) if p]
        if len(parts) > 1:
            out += parts
    return out


IDENT = re.compile(r"[A-Za-z_$][A-Za-z0-9_$]*")
CODE_SHAPED = re.compile(r"[_$0-9]|[a-z][A-Z]|[A-Z][A-Z][a-z]")


def shared_identifiers(question, code, unit_name):
    """Identifier rule (round 5): a code token is an identifier when it is code-shaped (holds _,
    $ or a digit, or an inner capital) or is the unit's own name; it is shared when the question
    holds it whole, case kept. Split parts never count."""
    in_code = {w for w in IDENT.findall(code) if CODE_SHAPED.search(w)} | {unit_name}
    return sorted(set(IDENT.findall(question)) & in_code)


class BM25Index:
    """One repo's chunks; search returns the chunks with a score above 0, best first, ties in upload order."""

    def __init__(self, chunks):
        from rank_bm25 import BM25Okapi
        self.chunks = list(chunks)
        self.bm25 = BM25Okapi([code_tokens(c["text"]) for c in self.chunks])

    def search(self, question, k):
        import numpy as np
        scores = self.bm25.get_scores(code_tokens(question))
        order = np.argsort(-scores, kind="stable")[:k]
        return [self.chunks[i] for i in order if scores[i] > 0]

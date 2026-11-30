"""P4 round 6 steps 6b-6d: the kept stack's top 50 re-sorted by a cross-encoder reranker.

The reranker reads the query against the exact text BM25 indexes for each piece (name header when
present, then the window lines; for units of 512 tokens or fewer the app's text, which may end
with the cut marker), cut to fit the model's input limit. Ties keep the stack's order; only the
first 50 candidates enter. Runs in .venv-app (fastembed 0.9.1, local model files only).
"""
DEPTH = 50  # the stack's saved top 50 (round 6 depth)


def rerank(query, candidates, score, depth=DEPTH):
    """The first `depth` candidates, best score first; equal scores keep their old order."""
    head = list(candidates[:depth])
    scores = score(query, [c["text"] for c in head])
    order = sorted(range(len(head)), key=lambda i: -scores[i])  # sorted is stable
    return [head[i] for i in order]


TOP_UNITS = 10  # step 6r2: units of the reranked top 10 bring their other windows


def unit_of(c):
    return (c["repo"], c["file"], c["name"], c["unit_start"])


def rerank_expand(query, candidates, units, score, depth=DEPTH, top=TOP_UNITS):
    """Step 6r2: re-sort the first `depth` candidates, then score the other windows of the units
    in the new top `top` (from `units`: unit key -> its pieces) and merge all by score. Ties keep
    the old candidates first, then siblings in unit order; no piece comes twice."""
    head = list(candidates[:depth])
    scores = list(score(query, [c["text"] for c in head]))
    order = sorted(range(len(head)), key=lambda i: -scores[i])
    seen, extra, keys = {c["id"] for c in head}, [], []
    for i in order[:top]:
        if unit_of(head[i]) not in keys:
            keys.append(unit_of(head[i]))
    for k in keys:
        for c in units.get(k, []):
            if c["id"] not in seen:
                seen.add(c["id"])
                extra.append(c)
    pool = head + extra
    if extra:
        scores += list(score(query, [c["text"] for c in extra]))
    return [pool[i] for i in sorted(range(len(pool)), key=lambda i: -scores[i])]


class _WithText:
    """unit key -> its saved pieces with their texts, built only for the units asked for."""

    def __init__(self, units, texts):
        self.units, self.texts = units, texts

    def get(self, key, default=()):
        return [dict(e, text=self.texts[e["id"]]) for e in self.units.get(key, default)]


def rerank_saved(queries, saved, texts, score, depth=DEPTH, units=None):
    """{query id: the saved pieces re-sorted}; each piece's text comes from `texts` by its id,
    and the saved entries come back as they were saved. With `units` (unit key -> saved pieces),
    step 6r2: the top 10's units add their other windows (rerank_expand)."""
    out = {}
    for x in queries:
        pieces = [dict(e, text=texts[e["id"]]) for e in saved[x["id"]]]
        ranked = (rerank(x["question"], pieces, score, depth) if units is None
                  else rerank_expand(x["question"], pieces, _WithText(units, texts), score, depth))
        out[x["id"]] = [{k: v for k, v in e.items() if k != "text"} for e in ranked]
    return out


MODELS = {"6b": "Xenova/ms-marco-MiniLM-L-6-v2",  # step -> its pinned reranker (fastembed 0.9.1)
          "6c": "jinaai/jina-reranker-v1-turbo-en",
          "6d": "jinaai/jina-reranker-v2-base-multilingual",
          "6c-2k": "jinaai/jina-reranker-v1-turbo-en",
          "6r1": "jinaai/jina-reranker-v2-base-multilingual",
          "6r2": "jinaai/jina-reranker-v2-base-multilingual"}  # miss repair steps keep 6d's model
LIMITS = {"6c-2k": 2048}  # step -> input limit in tokens; other steps keep the one fastembed sets


class CrossEncoderScorer:
    """One step's reranker as a scorer: (query, texts) -> scores, each text cut to fit the
    model's input limit (its tokenizer's truncation length) with the query whole."""

    def __init__(self, step, cache_dir, threads, encoder_cls=None, batch_size=64):
        if encoder_cls is None:
            from fastembed.rerank.cross_encoder import TextCrossEncoder as encoder_cls
        self.model_name, self.batch_size = MODELS[step], batch_size
        self.encoder = encoder_cls(model_name=self.model_name, cache_dir=cache_dir, threads=threads, local_files_only=True)
        from tokenizers import Tokenizer
        model = self.encoder.model
        getattr(model, "_ensure_tokenizer", lambda: None)()  # fastembed loads its tokenizer lazily
        if step in LIMITS:  # the model's own tokenizer must stop cutting at the old limit too
            old = model.tokenizer.truncation
            model.tokenizer.enable_truncation(max_length=LIMITS[step], strategy=old["strategy"], direction=old["direction"])
        self.limit = model.tokenizer.truncation["max_length"]
        self.counter = Tokenizer.from_str(model.tokenizer.to_str())  # same tokenizer, never cuts
        self.counter.no_truncation()
        self.counter.no_padding()
        self._counts = {"inputs": 0, "cut": 0, "over_after_cut": 0}

    def fit(self, query, text):
        """The text cut at the last whole token that keeps (query, text) within the limit."""
        enc = self.counter.encode(query, text)
        over = len(enc.ids) - self.limit
        if over <= 0:
            return text
        doc = [i for i, s in enumerate(enc.sequence_ids) if s == 1]
        keep = len(doc) - over
        return text[:enc.offsets[doc[keep - 1]][1]] if keep > 0 else ""

    def counts(self):
        return dict(self._counts)

    def __call__(self, query, texts):
        fitted = []
        for text in texts:
            cut = self.fit(query, text)
            self._counts["inputs"] += 1
            self._counts["cut"] += cut != text
            self._counts["over_after_cut"] += len(self.counter.encode(query, cut).ids) > self.limit
            fitted.append(cut)
        return list(self.encoder.rerank(query, fitted, batch_size=self.batch_size))

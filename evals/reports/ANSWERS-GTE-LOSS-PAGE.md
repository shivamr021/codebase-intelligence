# Answers to your 8 notes on the gte loss page (2026-11-25)

## Note 13: "no guessing, find out the actual cause" (R4-python-03) — now checked
- The pool held two overlapping pieces of the same class: lines 19-61 (holds the answer at 38-39) and lines 19-36 (stops short).
- jina scored them 0.284 and 0.0097, so 19-61 came first (`20261124-145210-p4-fixed-index/jina-cache.jsonl:52-53`).
- gte scored them 2.546 and 2.624, so 19-36 came first by 0.08 (`20261125-151441-p4-r8-gte-n/run-1/gte-dev.jsonl`, ids 0 and 1).
- The overlap rule keeps the higher piece and drops any lower piece that shares a line with it (`swap-rerun/fixplan/collapse.py:22-29`).
- So 19-61 was thrown away, and no other top-5 piece reaches lines 38-39. My earlier "merged differently" line was a loose guess; this is the real chain.
- Fix idea, not tested: when two overlapping pieces are near-tied, keep the longer one, or keep their union.

## Note 1: look-alike files — is this where the helper model comes in?
- Partly yes: a helper that rewrites the question could add the file's language code, like "sv" for Swedish.
- That is the parked idea DEFER:p4-r8-query-rewrite, a paid group 3 run; nothing has tested it on these questions.

## Note 5: a code-trained model would have got this right
- Not tested yet, and I have not checked how much code either reranker saw in training.
- The code-trained models tried so far were search models (CodeRankEmbed and others), never a reranker, and none was kept (`P4-r8-plan-draft.md:31`).

## Note 6: 512 is not enough for this
- Agreed this matters: 512 is the read limit of today's search model (bge), so it cuts what the search can see.
- It also matters for run A: its plan caps merged pieces at 512 for the same reason (question OQ2).
- A bigger window needs a different search model, such as the Voyage runs in group 2; their window size is not checked here.

## Note 7: we care only about the English piece
- The two locale losses ask about Swedish and Japanese locale files in zod, so they are not English-only questions.
- If English-only is the rule, those questions should leave the question sets; that is your call, and it changes past baselines.

## Notes 10 and 12: file and controller names are only a location, not a search signal
- CORRECTED: pieces cut from mid-unit start with a "file path :: unit name" header (shared/retrieval.py:393); 1,409 of 5,000 dev reranker texts carry it.
- So gte did see file paths on those pieces. Live answers now go to the Answers section of the lavish page.
- Not yet checked: whether the keyword search reads file paths; that needs one look at `shared/bm25.py`.
- A context marker per piece is the parked idea DEFER:p4-ctx-line; Voyage V3 tries it first.

## Note 14: risky runs should be explained with examples first
- You are right; the two at-risk losses were named in the brief but never shown to you with examples.
- From now on, every run's at-risk list comes to you with examples and the harm, before the go.

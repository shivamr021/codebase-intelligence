# REPORT V1 — phase RED
Proof side file: `reports/PROOF-V1-RED.md` (test table, verbatim commands, OQ4 quotes, Test Rigor table, mutation table).

## 1. Result
- changed: 26 new red tests in `swap-rerun/v1/test_voyage_v1.py` (24) and `test_voyage_v1_e2e.py` (2), plus stub `voyage_v1.py`.
- verified: both files exit 1 against the stub; all 26 fail on their own assertion, none on import.
- blocker: none; no paid call made, and no run folder, ledger or Voyage cache exists yet.
- next: the owner reviews the red tests; GREEN starts only on a prompt saying `GREEN`.

## 2. RED section
sha256 at RED end (GREEN keeps both test files unchanged):
- `test_voyage_v1.py` `b1e71da1a18b075f31b4541c6926a3b1d96ad3ecd497b40f8e460d6c4b687810`
- `test_voyage_v1_e2e.py` `4d436270df88dc27fab4e169d29005b79f0d102622676e49922e0bc4ee39a756`
- stub `voyage_v1.py` `d53c2d0b752009e7cfbe6ba458a1d0fe2c6d14e6e5bdf602d19e18be1bec1ba0`

Tests T1-T26 with file:line: PROOF A. Unit tests start at `test_voyage_v1.py:65` (T1) and end at `:610` (T26); e2e at `test_voyage_v1_e2e.py:42` (T5) and `:59` (T11).

Red runs (full commands: PROOF B):
- unit file: exit 1, `24 failed in 0.25s`, 24 assertion lines, 0 `ERROR`; failing ids T1-T4, T6-T10, T12-T26.
- e2e file (16G scope): exit 1, `2 failed in 1.44s`, 2 assertion lines, 0 `ERROR`; failing ids T5, T11.
- Each test was first run alone, in file order, and failed on its own assertion.
- Start suites: `test_score_r10.py` exit 0 `13 passed`; `test_header_h.py` exit 0 `9 passed`.

OQ4 data-use (live curl 2026-11-26; exact quotes in PROOF C):
- `https://www.mongodb.com/docs/voyageai/management/model-training-data.md`: "MongoDB can collect the data that you send to the Atlas Embedding and Reranking API and use it to improve Voyage AI models."
- `https://www.mongodb.com/docs/atlas/tutorial/manage-organization-settings.md` line 219: "For requests that you send directly to the self-serve Atlas Embedding and Reranking API, you can opt out from your prompts and generations being used to train Voyage models in your dashboard settings."
- Reading: an opt-out exists, so `BLOCKER data-use` does not apply; retention period is not stated on the MongoDB pages.

`SIGN-TABLE losses 0..5 min-fixes 6 8 10 12 13 15 max-fixes 20`

`LEAK-CHECK matches 0` (targets: both RED reports, PROOF and PLAIN files, `swap-rerun/v1/` D1 files and stub, scratchpad draft and logs; no run folder, ledger or `shared/data/voyage-cache/` exists in RED).

Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` printed `[]`; 0 review comments.

FALLBACK lines:
- `FALLBACK:TOOL context7+mcp__fetch→curl because neither MCP tool is loaded in this session`.
- `FALLBACK:TOOL codebase-memory→Read/rg` (pre-declared by the brief; `swap-rerun/` is not indexed).
- `FALLBACK:APPROACH mutants of the stub→mutants of a scratchpad draft of voyage_v1.py because the stub fails every test`.

Interface note: `cache_append(path, kind, texts, vecs)` takes `kind`, because the cache key includes `input_type` (rule 7a); GREEN keeps it.

New owner question: is the Atlas "train on my data" opt-out switched off for this organization (it needs a payment method on file)? Default: proceed under the ruling; owner checks the toggle before GREEN's smoke step. blocking: no.

## 3. Test Rigor Check
Full per-test table: PROOF D. Every expected value is a hand literal; mocks sit only at the HTTP send, sleep, tokenizer count and key file (a hand key in tmp). Each test checks two or more cases with different answers, so a hardcoded build fails. Every one of the 26 tests is the named catcher of at least one mutant below.

## 4. Mutation table
Full 61-row table: PROOF E (scratchpad copies of a draft that passes 24/24 unit and 2/2 e2e).
- 60 of 61 mutants fail at least one test (rc 1); every D1 list item is covered.
- D1 items, mutant id → failing tests: wrong model M1 → 12 tests; pieces as query M2 → T2; questions as document M3 → T2; dims 2048 M4 → T2,T3,T10; truncation off M5 → T2,T3,T10; batch 129 M6 → T2,T23; over 60,000 M7 → T3,T10,T23; order reversed M9 → T2,T3,T10.
- 401 retried M11 → T18; 429 not retried M12 → T8,T16; retry 7 M13 → T16,T19,T23; usage not summed M14 → T4,T9; budget ignored M15 → T13; key in log M16 → T19; key in exception M17 → T16,T19; any host M19 → T20.
- BM25 changed E2 → T11; bge question vectors with change on E3 → T11; timeout not retried M21 → T7; quota retried M22 → T17; lane cap M23 → T12,T15; ledger per folder M24 → T15; cache keys equal M25 → T1; torn line M26 → T21; run 2 reads cache M28 → T22; smoke repeat diff M29 → T22.
- Survivor: E6 "vector leg normalisation dropped" (rc 0); cosine is scale-free, so GREEN's runtime `NORM` line and `BLOCKED norm` guard cover it.

## 5. Group counts
| group | count | brief's reason | matches |
|---|---|---|---|
| middle | 6 (T1-T6) | one test per new part every real run passes: two batching rules, replies, cache, one question end to end, part 3 with V1's bars | yes |
| edges | 5 (T7-T11) | network failures retried without paying twice, the one too-big text, the vector-only change | yes |
| bad | 15 (T12-T26) | paid spend, key secrecy, wrong vectors or settings reaching search; each guard its own test | yes |
Counts match the brief: 26 total, 24 unit and 2 e2e.

RED READY
REPORT COMPLETE

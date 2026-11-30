# REPORT-R1-RED (lane qf-p4-r1)

## Result
- changed: new `swap-rerun/r1/test_rerank_r1.py` holds 18 test ids (21 cases) against a stub `rerank_r1.py`.
- verified: all 21 cases fail on their own assertion; the V1 suites and pinned files did not change.
- blocker: none.
- next: GREEN code, then steps 0-5 in a new run folder (the brief says do not stop).

## RED
Command (run from `/home/anshu0312` under a 16G systemd scope with `.venv-app`):
```
python -m pytest -q -p no:cacheprovider --rootdir swap-rerun/r1 swap-rerun/r1/test_rerank_r1.py -rf
21 failed in 6.68s
EXIT 1
```
- Each test was written alone, run alone, and failed on its own assertion against the stub, never on an import.
- The throttle test first failed with `ValueError: max() arg is an empty sequence`; I fixed it with `default=0`, then re-ran it alone.
- Failing ids, all 18 (21 cases), are listed verbatim in `PROOF-R1-RED.md` "RED run, failing ids".
- test sha256 `b032bc204c9ba8b27b571bb68674e24c82ba5e4d1e45aa7c6d9aef5448144e18` (the same after GREEN).
- RED stub sha256 `d445efca42ba34042ca490d168818e3e4af0159cb74179d1cceb7dcf215be56c`.

V1 suites at RED start, all unchanged:
- `test_voyage_v1.py` 24 passed EXIT 0.
- `test_voyage_v1_e2e.py` 2 passed EXIT 0.
- `test_voyage_v1_fast.py` 26 passed EXIT 0.
- `sha256sum -c` on `voyage_v1.py`, the 3 V1 test files, `score_r10.py`, `collapse.py` and `run.sh`: all OK.

Leak check over `swap-rerun/r1`, `reports/`, `voyage-ledger.jsonl`, `shared/data/voyage-cache` and the scratchpad:
```
LEAK-CHECK matches 0
```

OQ4 data-use citation (copied from `REPORT-V1-RED.md`, no new fetch):
- `https://www.mongodb.com/docs/voyageai/management/model-training-data.md`: "MongoDB can collect the data that you send to the Atlas Embedding and Reranking API and use it to improve Voyage AI models."
- `https://www.mongodb.com/docs/atlas/tutorial/manage-organization-settings.md` line 219: "For requests that you send directly to the self-serve Atlas Embedding and Reranking API, you can opt out from your prompts and generations being used to train Voyage models in your dashboard settings."
- V1's reading: an opt-out exists, and the pages state no retention period. R1 sends the same texts to the same host.

Substitutions:
- FALLBACK:SOURCE brief reply key `results` → doc key `data` because the Voyage reranker reference (read 2026-11-26) shows `data[{relevance_score,index}]`; `results` is accepted only when `data` is absent.
- FALLBACK:TOOL codebase-memory-mcp → Read/rg because the lab is not a git repo; files were read by path.
- FALLBACK:TOOL context7 → curl of the Voyage docs page because only the reply shape needed checking.
- FALLBACK:APPROACH a 400 that names neither the model nor tokens stops as `voyage 400` with no split, because one request is one question.

## Test Rigor Check
The per-test table (the break each test catches, its hand-worked literal, why a fake cannot pass) is in `PROOF-R1-RED.md` "Test Rigor Check". It was moved there only because of the 8 KB report cap.

## Mutation table
Each mutant is a scratchpad copy of the GREEN `rerank_r1.py` with one change, run against the unchanged test file. The runner is scratchpad `mutate.py`; it printed `MUTANTS 13 survived []` and EXIT 0.

| mutation | test that fails | observed |
|---|---|---|
| R1b fed `fused` | 3, 5 | 2 failed, 19 passed |
| R1c fed `vector` | 5 | 1 failed, 20 passed |
| raw `ranked[:5]` hit check | 1, 2, 10 | 3 failed, 18 passed |
| ties by score order only (ties reversed) | 4 | 1 failed, 20 passed |
| top_k 49 | 3 | 1 failed, 20 passed |
| truncation off | 3 | 1 failed, 20 passed |
| request-cap gate skipped | 6 | 1 failed, 20 passed |
| lane-cap gate skipped | 11 | 1 failed, 20 passed |
| throttle off | 7 | 1 failed, 20 passed |
| run 2 reads cache (refusal removed) | 16 | 1 failed, 20 passed |
| 404/400 retried (endpoint stop removed) | 13 [400], 13 [404] | 2 failed, 19 passed |
| key in log (`SEND <headers>` printed) | 14 | 1 failed, 20 passed |
| guard allows any host | 15 | 1 failed, 20 passed |

"Another model tried" has no separate mutant, because test 13's double records every model asked for and the list must be ["rerank-3"].

## Group counts
- Middle 5 (tests 1-5): paths every arm passes, as the brief says.
- Edges 5 (tests 6-10): the request, rate and repeat limits, as the brief says.
- Bad 8 (tests 11-18): money, secret and wrong-input guards, as the brief says.
- The 18 ids make 21 cases: test 12 has 3 bad replies and test 13 has 2 statuses.

RED READY
REPORT COMPLETE

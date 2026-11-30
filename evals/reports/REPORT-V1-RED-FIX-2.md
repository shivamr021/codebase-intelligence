# REPORT V1 RED fix 2 — lane qf-p4-v1-fix2
Brief: `split-p4/LANE-V1-RED-FIX-2.md`. RED only; GREEN is not part of this lane. Nothing committed.

## 1. Result
- changed: `swap-rerun/v1/test_voyage_v1.py:641-673` now holds PROOF C's guard fixture, appended unchanged, nothing else touched.
- verified: the file hashes to `53779801…57b5`, and 24 of 24 tests fail alone on their own assertion.
- blocker: none.
- next: owner reviews this report, then a separate GREEN lane pins the test file at `53779801…57b5`.

`FALLBACK:TOOL codebase-memory→Read/rg` because `swap-rerun/` is not indexed (pre-declared).
`FALLBACK:TARGET probe socket ai.mongodb.com→localhost:9` because the brief forbids any call to `ai.mongodb.com` and the guard refuses every host alike.
`FALLBACK:METHOD probe-imports-real-file→byte-identical copy of the real test file beside the probe stub` because pytest puts the test file's folder first on `sys.path`, so the real stub would shadow a `PYTHONPATH` probe; both copies hash `53779801088a8d70…`.

## 2. Red run
Pre-edit hashes matched: `b1e71da1…7810`, `4d436270…a756`, `d53c2d0b…1ba0`.
Append: PROOF C's code block body (PROOF lines 25-57) appended with `cat >>`, rc 0; predicted and real sha256 both `53779801088a8d70c4e5448d211778bcca3ccc35f8b732c0ab94a865520557b5`.

Unit command (LANE-V1 Limits: the H command with `swap-rerun/v1` paths, as in PROOF B), from `/home/anshu0312`:
```
PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false personal/ai-feature-lab/p4-chunking/.venv-app/bin/python -m pytest -q -p no:cacheprovider --rootdir personal/ai-feature-lab/p4-chunking/swap-rerun/v1 personal/ai-feature-lab/p4-chunking/swap-rerun/v1/test_voyage_v1.py
```
Last line `24 failed in 0.24s`; exit code 1; `^ERROR` lines 0; `network refused` lines 0.

Each test alone, file order (R4), same env, node id `<file>::<test>`: 24 of 24 rc 1, each `1 failed`.
- First `E` line of each is the test's own assertion, e.g. T1 `assert (0, 0, 0, False, False) == (3, 0, 0, True, True)`, T21 `assert (0, 0, 0) == (2, 1, 1)`.
- rg count of `network refused|^ERROR|OSError|ImportError|AttributeError|TypeError|KeyError|FileNotFound`: 0 in 23 runs.
- T24: 3 hits, all its own source in the traceback (docstring, `except FileNotFoundError`); failure is the `(early, dev, after, wrong)` assertion.
- e2e file not run; unchanged (sha256 below).

## 3. Test Rigor Check
- Fixture `_no_network_and_tmp_paths`, autouse, `test_voyage_v1.py:648-673`; `_HOOK` `:645`; teardown check `:670-673`.
- Refuses every socket connect and name lookup via `retrieval.no_network()` (`shared/retrieval.py:241-247`), an audit hook installed once, as `test_voyage_v1_e2e.py:31`.
- Moves `V.KEY_PATH` to `<tmp>/guard/api_key` (`HAND_KEY` only, mode 600), `V.LEDGER` and `V.CACHE` under `<tmp>/guard/`.
- A GREEN that bypasses `make_send` cannot reach the network: the audit hook fires on every socket, so urllib, http.client and raw `_socket` are refused.
- A swallowed refusal still fails: teardown diffs `retrieval.NETWORK_CALLS` and fails with `network refused in a unit test: <n> attempt(s)`.
- Real files are safe: the stub's key, ledger and cache constants (`voyage_v1.py:21-23`) point under `tmp_path` in every test; T15 keeps its own `LEDGER` (`:255`).
- Limit kept: a GREEN that shells out (`subprocess` curl) escapes an in-process hook; LANE-V1 rule 1 allows only `urllib.request`. DEFER:V1-SUBPROC (carried).
- No assertion, expected value or test changed or added; lines 1-640 are the pre-edit file byte for byte.

## 4. Mutation table (D2 probe re-run, scratchpad only)
Probes `scratchpad/probe-swallow/` and `scratchpad/probe-raise/`: real stub lines 1-114 plus a `main` that never calls `make_send`, appends a line to `LEDGER`, calls `urlopen("http://localhost:9/v1/embeddings")`, then `_socket.socket().connect(("127.0.0.1", 9))`; "swallow" catches both, "raise" re-raises the urllib error.
Scratchpad: `/tmp/claude-1000/-home-anshu0312-personal-ai-feature-lab-p4-chunking/8056d328-b7cd-4210-b6dc-ff94aa53c60a/scratchpad/` (may be cleared on reboot).

| mutant | test that fails | observed |
|---|---|---|
| bypass sender, error swallowed | T25 | rc 1, `1 failed, 23 deselected, 1 error`; teardown `network refused in a unit test: 14 attempt(s), first socket.getaddrinfo localhost` |
| bypass sender, error swallowed | T25 + T26 | rc 1, `2 failed, 22 deselected, 2 errors`; teardown `14 attempt(s)` and `96 attempt(s)` |
| bypass sender, error raised | T25 | rc 1, `1 failed, 23 deselected, 1 error`; `PROBE urllib URLError <urlopen error network refused in a measured run: socket.getaddrinfo>`; teardown `1 attempt(s)` |
| bypass sender, error raised | T25 + T26 | rc 1, `2 failed, 22 deselected, 2 errors`; teardown `1 attempt(s)` each |
| write to the ledger path | T25 | `PROBE ledger /tmp/pytest-of-anshu0312/pytest-59/test_paid_and_scoring_steps_re0/guard/voyage-ledger.jsonl`; then `real-ledger-absent` for `swap-rerun/v1/voyage-ledger.jsonl` |

`network refused` observed in every probe log; `Connection refused` count 0 in all 4, so no attempt reached a socket. No call to Voyage or `ai.mongodb.com`.
Swallow runs: T25's `capsys` took the `PROBE` stderr lines, so the teardown counts show the attempts instead.

## 5. Group counts
middle 6 (T1-T6), edges 5 (T7-T11), bad 15 (T12-T26), unchanged from `LANE-V1.md` "What varies"; 24 unit plus 2 e2e, none added or removed.

## 6. sha256 and leak check
TESTS-SHA256: 53779801088a8d70c4e5448d211778bcca3ccc35f8b732c0ab94a865520557b5  test_voyage_v1.py
TESTS-SHA256: 4d436270df88dc27fab4e169d29005b79f0d102622676e49922e0bc4ee39a756  test_voyage_v1_e2e.py
TESTS-SHA256: d53c2d0b752009e7cfbe6ba458a1d0fe2c6d14e6e5bdf602d19e18be1bec1ba0  voyage_v1.py
`test_voyage_v1.py` at `53779801…57b5` is GREEN's pin.
`LEAK-CHECK matches 0` (`rg -c -F -f` on the key file over this report, `swap-rerun/v1/test_voyage_v1.py` and the scratchpad; no matching file).

AUDIT GATE: P1 met; P2 met (exit 1, `24 failed`, 0 `ERROR`, own assertions); P3 met (`network refused` observed); P4 met (`LEAK-CHECK matches 0`).
RED READY
REPORT COMPLETE

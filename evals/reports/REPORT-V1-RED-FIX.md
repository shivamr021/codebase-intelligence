# REPORT V1 RED fix — lane qf-p4-v1-fix
Proof side file: `reports/PROOF-V1-RED-FIX.md` (hook text, commands, fixture text, probe table).

## 1. Result
- changed: `PROOF-V1-RED.md:53,58,65,67,68,76,147,149` corrected against the test lines and marked `FIXED r1`.
- verified: the guard works on a scratchpad copy: 24 failed on their own assertion, and every bypass socket was refused.
- blocker: hook `script_seal` blocked the edit to `swap-rerun/v1/test_voyage_v1.py`, so the guard is not in the real file.
- next: owner thaws that file, then the fixture in PROOF C is appended unchanged and red is re-run.

BLOCKER: script_seal — `test_voyage_v1.py` is sealed by lane `qf-p4-v1`; only an owner thaw reopens it (PROOF A, verbatim). I did not route around it; the real file is byte-unchanged.
New owner question: thaw `test_voyage_v1.py` for this one append? Default: yes, the owner ruling of 2026-11-26 already asked for the guard. blocking: yes.
`FALLBACK:APPROACH guard in test_voyage_v1.py→guard proven on a scratchpad copy because script_seal blocked the edit`
`FALLBACK:TARGET probe socket ai.mongodb.com→localhost:9 because the brief forbids any call to ai.mongodb.com and the guard refuses every host alike`
`FALLBACK:FILE report-only→PROOF-V1-RED-FIX.md side file because lane_report_cap_guard capped the report at 8000 bytes`
`FALLBACK:TOOL codebase-memory→Read/rg` (pre-declared; `swap-rerun/` is not indexed).

## 2. Red run
Unit command from `LANE-V1.md` Limits, verbatim (full text PROOF B), on the real sealed file: last line `24 failed in 0.23s`, exit 1, 0 `ERROR`. This run has no guard.
Guarded scratchpad copy (real file + fixture, no test line moved): each test alone in file order 24/24 exit 1 on its own assertion; whole copy `24 failed in 0.23s`, exit 1, 0 `ERROR`. PARTIAL VERIFICATION ONLY: proves the copy, not the sealed file.
The e2e file was not run; it is unchanged (sha256 equal).

## 3. Test Rigor Check
- Fixture: `_no_network_and_tmp_paths`, autouse, copy lines `:648-673` (same lines in the real file after the append); text in PROOF C.
- Refuses: every socket connect and name lookup, via `retrieval.no_network()` (`shared/retrieval.py:241-247`), installed once, as in `test_voyage_v1_e2e.py:31`.
- Moves: `V.KEY_PATH` → `<tmp>/guard/api_key` (`HAND_KEY` only, mode 600), `V.LEDGER` → `<tmp>/guard/voyage-ledger.jsonl`, `V.CACHE` → `<tmp>/guard/voyage-cache/voyage-code-4.jsonl`.
- T15 sets its own `LEDGER` in its body (`test_voyage_v1.py:255`), after the fixture, so its override wins; `guard/` keeps T19's `tmp_path/api_key` absent until T19 writes it.
- Why a bypass of `make_send` cannot reach the network: the audit hook fires in C on every socket, so urllib, http.client or raw `_socket` are all refused.
- Why a swallowed refusal still fails: teardown compares `retrieval.NETWORK_CALLS` before and after and fails with `network refused in a unit test: <n> attempt(s)`.
- Why the real files are safe: the stub's key, ledger and cache constants (`voyage_v1.py:21-23`) all point under `tmp_path` in every test.
- Not moved on purpose: `SOURCE_RUN`, `R10_BASE`, `H_RUN`, `BRIEF`, `BASE_BRIEF`, `RULING` are read-only inputs (T24 reads them; T26 `:623-625` patches its own).
- Limit: a GREEN that shells out (`subprocess` curl) escapes an in-process hook; LANE-V1 rule 1 allows only `urllib.request`. DEFER:V1-SUBPROC
- No assertion, expected value or test changed or added; the copy differs from the real file only at `:642-673`.

## 4. Mutation table (D2 probe, scratchpad only; full rows PROOF D)
| mutant | test that fails | observed |
|---|---|---|
| bypass sender opens a socket, error swallowed | T25 (and T26) | rc 1; `network refused in a measured run: socket.connect` / `socket.getaddrinfo`; teardown `network refused in a unit test: 14 attempt(s)` |
| bypass sender opens a socket, error raised | T25, T26 | rc 1, `2 failed, 2 errors`; raised error holds `network refused in a measured run: socket.getaddrinfo` |
| write to the real ledger path | T25 (T26 on `_tree`) | the probe wrote to `/tmp/pytest-of-anshu0312/pytest-28/.../guard/voyage-ledger.jsonl`; real `swap-rerun/v1/voyage-ledger.jsonl` absent after all runs |

## 5. Group counts
middle 6 (T1-T6), edges 5 (T7-T11), bad 15 (T12-T26), unchanged from `REPORT-V1-RED.md:55-61`; 24 unit plus 2 e2e, none added or removed.

D3 rows in `PROOF-V1-RED.md`, each re-read against its test line, all marked `FIXED r1`:
- `:53` T12 (`test_voyage_v1.py:225-228`), T13 (`:235-238`), T18 (`:286-288`) check one case each.
- `:58` T3 3 × 20,000 (`:105`); `:65` T10 83,344 (`:117`); `:67` T12 8,990,000 + 20,000 (`:225-227`).
- `:68` T13 5,990,000 + 20,000 (`:235-237`), false clause "another build's spend does not count" removed.
- `:76` T21 2 hits (`:344-349`); `:147,149` E6 is an equivalent mutant (`shared/retrieval.py:305-306,311`); `BLOCKED norm` covers only zero or non-finite norms.
- `REPORT-V1-RED.md:45,53` still carry the old wording; that file is not owned, so the PROOF rows replace those claims.

NOTE kept: T20 tests `net_guard` as a pure function only (`test_voyage_v1.py:317-328`); no change.
NOTE kept: 403 auth and 403/429 with a quota `detail` have no test (`:284-288`); no change.
NOTE kept: `batch=2` fixes 1-based batch numbering, and `tokens=<t>` is unchecked (`:281`); no change.

## 6. sha256 and leak check
TESTS-SHA256: b1e71da1a18b075f31b4541c6926a3b1d96ad3ecd497b40f8e460d6c4b687810  test_voyage_v1.py
TESTS-SHA256: 4d436270df88dc27fab4e169d29005b79f0d102622676e49922e0bc4ee39a756  test_voyage_v1_e2e.py
TESTS-SHA256: d53c2d0b752009e7cfbe6ba458a1d0fe2c6d14e6e5bdf602d19e18be1bec1ba0  voyage_v1.py
All three equal the RED-end values because the seal blocked the edit; they are not new GREEN pins.
After the thawed append, `test_voyage_v1.py` must hash to `53779801088a8d70c4e5448d211778bcca3ccc35f8b732c0ab94a865520557b5`, and that value becomes GREEN's pin.
`LEAK-CHECK matches 0` (`rg -c -F -f` on the key file over this report, `PROOF-V1-RED-FIX.md`, `PROOF-V1-RED.md`, `swap-rerun/v1/test_voyage_v1.py` and the scratchpad).

AUDIT GATE: P2, P3 and P4 met; P5 partly met (hashes and leak check done, but no new test-file hash); P1 unmet because of script_seal.
RED NOT READY (BLOCKER script_seal)
REPORT COMPLETE

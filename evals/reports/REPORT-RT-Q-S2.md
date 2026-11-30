# REPORT RT-Q-S2: red tests for question repair (P1), slice 2, seam S-Q

Files changed: 0 lab files, plus this report (it replaced the launcher's 55-byte `STATUS: IN PROGRESS` placeholder). Product code: 0 lines.
Tests run: 0. The owned test file could not be created.
Findings by severity: BLOCKER 1 (BRIEF-WRONG: the seal hook denies the owned file name); open questions 5 (0 blocking).

## 1. Result

- BLOCKER: the seal hook refused to create `swap-rerun/fixplan/test_questions_freeze.py`, so 0 of 10 rows have red tests.
- Why: the hook treats any new file whose name holds the sealed stem `test_questions` as a copy of the sealed file.
- Verified: the P1 command exits 4 (`file or directory not found`), and 0 lab files changed.
- Next: the owner renames the owned file in the brief (recommended) or grants a thaw, then reruns this slice.

## 2. Tests

0 tests written. Rows 3, 4, 5, 6, 7, 8, 14, 47, 54 and 59 have no red test.

BRIEF-WRONG `LANE-RT-Q-S2.md:140` observed=`Write` of `/home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_questions_freeze.py` was denied by the PreToolUse hook with the message: `script_seal: /home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/fixplan/test_questions.py is sealed. Lane qf-p4-rt-q wrote it, and its report ... ended with REPORT COMPLETE on 2026-11-23.`

Root cause (2 attempts, per EFFORT FLOOR):
1. `script_seal_guard.py:93-134` (`pre_tool`) runs `script_seal.name_rule` (`script_seal.py:627-648`) for a path that does not exist yet. That rule picks a seal whose file stem the new name holds "with no letter on either side". `_` is not a letter, so `test_questions_freeze` holds `test_questions` and the new file is treated as the sealed one.
2. No exemption applies. `python3 ~/.claude/hooks/script_seal.py status` (exit 0) lists `sealed 68f13e6e… …/fixplan/test_questions.py round=lane-qf-p4-rt-q` and no thaw. The file is not a temp file, its key is not released, and it is not in the report folder.

I did not rename the file, write it through Bash, or write a copy elsewhere. Each of those would work around the hook and break FILES OWNED.

## 3. Test Rigor Check

0 tests, so 0 rigor rows and no mutation table. Every slice-2 behavior is still unprotected, as listed in `PROOF-RT-Q.md:36`.

Design worked out before the deny, for the rerun. All literals come by hand from `test_questions.py:22-118`.
- 3: the dev file holds `R4-tsx-01-r9` (App.tsx 9000-9010, unit `renderStaticScene` 9000-9100/900, `inside`) and `R5-python-10-r9` (models.py 300-310, unit `whole` 4-1400/99, `past`). Both old ids are gone from the r9 files and listed as removed.
- 4: `alternates == [[EX+"Stats/MultiDimension.tsx", 503, 504]]`, plus a second case with the test alternate first and in another test file (`dragCreate.test.tsx`).
- 5, 6: R5-python-10 with no repair is refused in both modes. The full draft passes `--dry-run`. R5-python-03 is copied byte for byte, with and without an explicit KEEP.
- 7: rivals `== [EX+"LayerUI.tsx:502-502"]` with the real 64-77 rival, plus a case with an interior 66-75 rival.
- 8, 54: `widened` is true for R4-javascript-04 (77-92 to 77-106) and R4-tsx-14 (76-78 to 73-78), and false for R5-tsx-07 and R7-typescript-02. R7-typescript-02 rivals are `[V4+":327-334"]` or `[V4+":340-345"]`, following the reads.
- 14, 59: the leak edits are `packet.results`, a record-level `hit`, `packet.first_verdict`, and a labelled proposed-gold candidate. Each goes through `refused()` in both modes.
- 47: `--dry-run` leaves the tree unchanged. `--freeze` then writes exactly the 5 files, and the manifest hashes match them. The removed set is {R4-tsx-01, R5-python-10, R4-python-01}, each with a non-empty reason, and the old files still match their pins.

## 4. Group counts beside this brief's reasons

| group | brief rows (reason) | written | differs because |
|---|---|---|---|
| middle | 3, 47 (three verdicts write a gold; freeze output) | 0 | BRIEF-WRONG file-name deny |
| edge | 4-8, 54 (shapes the audit and review found) | 0 | same |
| bad | 14, 59 (cheap hits; blind check) | 0 | same |

## 5. Scratch proofs, durations, proposals, open questions

- Scratch proofs: 0. Durations: none, because 0 tests ran. Sleeps: 0.
- `FALLBACK:TOOL codebase-memory→Read/rg` was used for `swap-rerun/` and the split docs (pre-declared). `span_hit` and `strict_hit` were read through the graph (`shared/retrieval.py:891`, `:183`).
- `FALLBACK:APPROACH hypothesis→literal table because .venv-app has no hypothesis` (`ModuleNotFoundError`), re-checked this lane.
- Excerpt hashes all match `INDEX.md`, and the PF source sha256 is `c278c790…`. The ADR line 40 is byte-identical to its excerpt (`cmp` exit 0).
- Proposal (recommended): rename the owned file at `LANE-RT-Q-S2.md:28,140` to `test_freeze_r9.py`, a name without the sealed stem. This keeps the seal on `test_questions.py` intact, which a thaw would open.

Open questions (each one runs on its default):
- Q-E: where does row 8 record "widened"? Default: `widened: true` on the frozen record; a KEEP record gets no new key. blocking: no.
- Q-F: what shape is `questions-removed-r9.json`? Default: `{"removed": [{"id", "reason"}]}`. blocking: no.
- Q-G: what shape is `MANIFEST-r9.json`? Default: `{"files": {name: sha256}}` covering the other 4 written files. blocking: no.
- Q-H: in the fixture, R6-tsx-09's new gold equals its library alternate. Default: the alternate stays, because PF:141 says only the test one is dropped. blocking: no.
- Q-I: the brief's Goal line (`:23`) omits row 59, but its rows table includes it. Default: row 59 is in scope. blocking: no.

Predicates at return time:
- P1 fails. The command exits 4 with `ERROR: file or directory not found: …/test_questions_freeze.py` and `no tests ran in 0.00s`. It needs exit 1 with `failed`.
- P2 fails. VERIFICATION 1 was rerun and exits 4. Item 2 (run order) has no entries, and item 3 (mutation table) is absent.
- P3 holds. `find . -newer <lane start marker> -type f` in the lab lists 0 files (exit 0). `test_questions.py` sha256 is still `68f13e6e9482d62e…`. Changed: this report only. Earlier in the lane, the brief's second action wrote `.lane-done-check.<session>`, as the brief requires.
- STOP WHEN is not met: 0 of 10 rows have a red test.

Review mailbox: `tuicr review list --repo /home/anshu0312/personal/ai-feature-lab/p4-chunking` printed `[]` (exit 0), so there are 0 sessions and 0 review comments.

NEXT: The owner renames the owned file to `test_freeze_r9.py` in `LANE-RT-Q-S2.md` (or grants a thaw), then relaunches this slice.
REPORT COMPLETE

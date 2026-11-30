# REPORT qf-p4-swap-questions

STATUS: DONE, 2026-11-22

## Result

- All 14 listed issues are now frozen questions, and none was skipped.
- All 14 rows pass the size and first-line check against the pinned commits, with exit 0.
- The file has mode 0444, and its sha256 is below.
- No code search, scoring, embedder or reranker ran, and no independent reviewer has read the answers.

File: `/home/anshu0312/personal/ai-feature-lab/p4-chunking/swap-rerun/questions/queries-r8-bigfile.json`

sha256: `08f7b5b28f6ee892cd156d11351e3764e846ecaf7e28fe2c9fab99df1bc4d564`

## Rows

| id | repo | issue |
|---|---|---|
| R8-python-01 | flask | 5380 |
| R8-typescript-01 | zod | 6545 |
| R8-typescript-02 | zod | 5670 |
| R8-typescript-03 | zod | 5957 |
| R8-typescript-04 | zod | 3876 |
| R8-typescript-05 | zod | 3187 |
| R8-typescript-06 | zod | 6074 |
| R8-tsx-01 | excalidraw | 8742 |
| R8-tsx-02 | excalidraw | 3014 |
| R8-tsx-03 | excalidraw | 9091 |
| R8-tsx-04 | excalidraw | 8647 |
| R8-tsx-05 | excalidraw | 7267 |
| R8-tsx-06 | excalidraw | 7214 |
| R8-tsx-07 | excalidraw | 9118 |

## Skipped issues

None of the 14 was skipped. These four doubtful issues were not added, as the brief requires.

| repo | issue | status |
|---|---|---|
| zod | 1403 | doubtful, not added |
| zod | 5221 | doubtful, not added |
| excalidraw | 12679 | doubtful, not added |
| excalidraw | 6959 | doubtful, not added |

## What to know before scoring

**Evidence:** each question comes from a saved issue, and each answer was read at the pinned commit. The issue URL is in each row. The issues were saved on 2026-11-20 and were not fetched again.

**Inference:** picking each answer span, and each `why`, is my judgement from reading code. No code was run to confirm the behaviour.

**Wording:** the questions are rewrites, not full quotes. Each shares a run of at least 7 consecutive words with its issue's title and body, ignoring case and punctuation. The joining words are mine.

These rows need care when their misses are read:

| id | caveat | effect on scoring |
|---|---|---|
| R8-typescript-01 | The pinned code no longer behaves as the issue reports. | The answer explains the pinned behaviour. |
| R8-typescript-02 | The pinned code already has what the issue asks for. | The answer points at the pinned behaviour. |
| R8-typescript-03 | A second valid code path exists. | One span is recorded, so a hit on the other path counts as a miss. |
| R8-typescript-04 | An option in the issue has another name at the pin. | The question keeps the asker's older word. |
| R8-tsx-03 | The reported root cause is outside the repo. | The answer explains the symptom only. |
| R8-tsx-05 | The replacement API is newer than the issue's comments. | The choice of span is inference. |
| R8-tsx-06 | The pinned code handles the error differently from the issue. | The answer explains the pinned behaviour. |

The brief's field names `url` and `quote` differ from round 7's `source_url` and `source_quote`. Here `quote` is the first line of the answer's code, while round 7's `source_quote` holds the asker's words. A scorer must not treat them as the same field.

## Proof

### P1: size and quote

```sh
python3 -I -c 'import json,subprocess,os,hashlib
L="/home/anshu0312/personal/ai-feature-lab/p4-chunking/"
p=L+"swap-rerun/questions/queries-r8-bigfile.json"
d=json.load(open(p)); ok=0
for r in d["queries"]:
    b=subprocess.check_output(["git","-C",L+"shared/data/"+r["repo"],"show",d["pins"][r["repo"]]+":"+r["file"]])
    good=len(b)>50000 and b.decode().split("\n")[r["start_line"]-1]==r["quote"]
    ok+=good; print(r["id"],"PASS" if good else "FAIL")
print("passed",ok,"of",len(d["queries"]),"mode",oct(os.stat(p).st_mode&0o777),"sha256",hashlib.sha256(open(p,"rb").read()).hexdigest())
raise SystemExit(0 if ok==len(d["queries"])==14 else 1)'; echo "exit=$?"
```

```text
R8-python-01 PASS
R8-typescript-01 PASS
R8-typescript-02 PASS
R8-typescript-03 PASS
R8-typescript-04 PASS
R8-typescript-05 PASS
R8-typescript-06 PASS
R8-tsx-01 PASS
R8-tsx-02 PASS
R8-tsx-03 PASS
R8-tsx-04 PASS
R8-tsx-05 PASS
R8-tsx-06 PASS
R8-tsx-07 PASS
passed 14 of 14 mode 0o444 sha256 08f7b5b28f6ee892cd156d11351e3764e846ecaf7e28fe2c9fab99df1bc4d564
exit=0
```

### P2: 14 accounted for, same hash

A scratch checker compared the (repo, issue) pairs with the brief's list. It also checked ids, field names, URLs against the saved issues, pins, line ranges and the working tree against the pins.

```text
$ python3 -I scripts/check.py <frozen file> --frozen
rows 14 accounted True unique_ids True
mode 0444
sha256 08f7b5b28f6ee892cd156d11351e3764e846ecaf7e28fe2c9fab99df1bc4d564
failures 0
frozen exit=0
```

The same checker was given a damaged scratch copy with a changed quote, a small file and a missing row. It failed as intended:

```text
rows 13 accounted False unique_ids False
failures 5
negative exit=1
```

### P3: commands that ran

Paths of answer files and line ranges are left out on purpose.

| command or tool | used for | code search or scoring |
|---|---|---|
| `cat`, `sed -n`, `ls`, `wc`, `stat`, `head`, `date` | briefs, anchor lines, folder listings, sizes | no |
| Read tool | plan, pinned source, rendered issues, saved tool output, this report | no |
| `jq` | round 7 schema and first row, its distinct language labels, saved issue JSON | no |
| `git rev-parse`, `git status`, `git show <pin>:<file>` | pins, clean trees, pinned bytes | no |
| codebase-memory `list_projects`, `check_index_coverage`, `get_file_outline` | project id, index freshness, declarations of a file named by exact path | no |
| ToolSearch | loading tool definitions by exact name | no, it does not read code |
| `python3 -I` | draft, checks, damaged copy, freeze, report self-check | no |
| `sha256sum` | new file and round 7 pin | no |
| `printf`, `echo`, `mkdir` | done-check marker, output labels, folders | no |

`gh` was not needed, because all 14 issues were saved. No web request was made.

FALLBACK:TOOL `search_graph` → `get_file_outline` and Read because the brief forbids search and BM25.

### What I saw beyond the question sources

- The required plan shows old total hit counts for other question sets, with nothing on these 14.
- I read round 7's top-level header and distinct language labels, beyond the first row, to match label spelling.
- I opened no run folder, ranking or model report.

### Scope

- I wrote the question file, this report, the done-check marker and scratch files.
- The three pinned trees are clean, and round 7's sha256 still matches its pin.
- No verification-ledger row was written, because the common rules limit this lane's writes.

### Report self-check

A script looked in this report for each row's question, answer file, quote, reason and line range, and compared the hash.

```text
leaks 0 [] sha_in_report True
exit=0
```

### Audit gate

| predicate | state |
|---|---|
| P1: size and quote on every row | holds |
| P2: 14 accounted for, hash matches | holds |
| P3: commands listed, none a search or scoring command | holds |

NEXT: show the owner the plan's step 2 card and case table for a go, keeping this question file closed until last.
REPORT COMPLETE

# REPORT qf-p4-lab2-fullscan: full scan of every P4 prototype report and lab folder

Status: done 2026-11-21, one pass, read-only. No model was loaded, no lab code, run folder, brief or query file was changed. All arithmetic scripts and their outputs live in `reports/fullscan-scratch/` (folder frozen at `fullscan-scratch/frozen-at.txt`). Paths: `reports/` = `/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/`; `P4` = `/home/anshu0312/personal/ai-feature-lab/p4-chunking`; `runs/` = `P4/shared/data/runs/`.

## 1. Result

- Changed: wrote this report plus scratch scripts; 128 measured arms ledgered, no lab file touched.
- Verified: no arm ever beat `6d` at sign-test p<0.05; best clean gain is 4 fixes, 0 losses.
- Blocker: none; 114 needs all 15 ever-fixed misses at once with zero losses, never measured.
- Next: owner approves the next-round keep rule in section 6 before any round-2 verdict is read.

New non-test code: 0 lines (scratch arithmetic scripts only, about 330 lines, never imported by the lab).

## 2. Scan coverage

Frozen at lane start (`fullscan-scratch/frozen-at.txt`). Commands, run from `reports/` and `P4/`:
- Reports: `fd -d 1 -t f -e md . | rg -v '^(\./)?P4-lab2-'` gave **41** files (`fullscan-scratch/scan-reports-md.txt`). The brief says 42. With the 4 excluded `P4-lab2-*.md` files the count is 45. GAP: I cannot tell which 42nd file the brief meant; the cause is `UNPROVEN`.
- Report sub-folders (`fd -d 1 -t d .`): 10 scratch folders (`adhd-bias-scratch`, `attack-questions-scratch`, `attack-search-scratch`, `gap-ledger-scratch`, `github-questions-scratch`, `model1-review-scratch`, `model1-verify-scratch`, `qwen-probe-20261121`, `replay-review-scratch`, `replay-scratch`). Only `replay-scratch/results/` and `replay-scratch/rows/` were read (32 + 32 files, used to cross-check the replay table). GAP: the other 9 scratch folders were listed, not read; their reports were read instead.
- Lab folders: `chonkie`, `llamaindex`, `text-splitter`, `line-windows`, `code-models`, `rerankers`, `locale-tie`, `pool-recall`, `shared`, plus `P4/REPORT.md` (204 lines) and `P4/README.md` (150 lines), all read. File list: `fullscan-scratch/lab-tree.txt` (fd, excluding venvs, data and caches). GAP: `P4/.lane-reports/` exists but is not in the scan list and was not read.
- Run folders: `command ls -1 runs/` gave 47 entries, 0 matching `*-p4-lab2-*` at freeze (`fullscan-scratch/runs-list.txt`). Every run JSON was listed (`fullscan-scratch/run-jsons.txt`, 249 files) and every non-shard JSON parsed (`fullscan-scratch/scan2.out`, 135 lines). Big JSONL score caches were never opened.
- Code reading: none was needed (every number came from reports or run JSON), so `codebase-memory-mcp` was not queried.
- Method: four read-only reader agents each read a slice of the reports in full and wrote `fullscan-scratch/ledger-A.md` (rounds 1-5), `ledger-B.md` (round 6), `ledger-C.md` (round 7), `ledger-D.md` (lab round 1 and research). I read `ADHD-p4-rank-bias.md` and the common briefs myself, and re-derived every dev and held-out score below from run JSON where one exists (section 3, column "JSON check").

Every one of the 41 reports and 9 lab folders has at least one row in section 3 (coverage map at the end of section 3).

## 3. Ledger

Source keys (all in `reports/` unless marked): `r1` P4-r1-harness.md, `att1` P4-r1-harness.attempt1.md, `ch`/`li`/`ts` P4-r2-chonkie/llamaindex/text-splitter.md, `r3` P4-r3-languages.md, `r3b` P4-r3b-languages.md, `r4` P4-r4-retrieval.md, `r5` P4-r5-strategy.md, `RANK` P4-r6-ranking.md, `CODE` P4-r6-code-models.md, `M` P4-r7-model1.md, `R` P4-r7-replay.md, `pool` P4-lab-pool.md, `swap` P4-lab-swap.md, `lt` P4-lab-locale-tie.md, `AQW` ADHD-p4-qwen-run.md, `REP` P4/REPORT.md, `RDM` P4/README.md.

Metric per round: r1-r2 = 9 word cases passed; r3 = 36 real-code twins passed; r4 = lenient hit@5 of 80; r5 part 1 = strict hit@5 of 80; r5 part 2 onward = strict span-hit@5 of 120 dev (40 held-out from r6, 40 GitHub from r7). "f/l" = fixes/losses; "vs 6d" unless marked. "JSON check" = I re-derived dev and held-out from the run JSON's `span_ranks` (`fullscan-scratch/scan2.out`, `flips.out`): ✓ = matches the report.

### 3a. Rounds 1-5 (chunking, search strategy)

| round | lane | arm | change tried | dev | ho | GH | f/l (vs) | verdict | taught | went wrong | source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | r1 | char cut (app copy) | reproduce app 3000-char cut | 1/9 | n/a | n/a | reference | reproduced | today's cut loses long-function tails (152/229 lines) and goes over 512 tokens | attempt 1 blocked by `script_seal`; attempt 2 lost red output in a power cut | r1:16-29,35; att1:8 |
| 1 | r1 | line windows | whole-line 512-token windows | 9/9 | n/a | n/a | 0 lost lines vs 152/229 | baseline for r2 | plain windows meet rules 1-3 | 4 mutants survived (`DEFER:P4-proto-*`) | r1:17-26,94-113 |
| 2 | ts | text-splitter raw / snapped | library cuts; snapped to lines | 7/9 both | n/a | n/a | raw 65/45 wrong-line chunks; snapped 6/8 over limit | snapped = 2nd choice | library cuts inside lines; snapping grows past 512 | stale bytecode mutant row; M12 uncaught; 4 tests green first | ts:14-31,86,101-104; REP:49 |
| 2 | ch | Chonkie raw / snapped | CodeChunker | 6/9 both | n/a | n/a | raw 4/1 over, 29/21 wrong | not picked | sizes from bytes; HF tokenizer drops 2 special tokens | tests 5-7 green first; `FALLBACK:SOURCE` | ch:16-48,55,73 |
| 2 | li | LlamaIndex raw / snapped | CodeSplitter | 0/9 both | n/a | n/a | raw 245/312 lines lost | fails rules 2-3 | strips edges; 9 word cases are not code (case-set flaw) | wrong research cite in brief; `FALLBACK:API` | li:17-51,145-148 |
| 3 | r3 | (blocked) | round 3 first try | n/a | n/a | n/a | n/a | `BRIEF-WRONG` | 8 sealed files in write list | blocked before TDD loop | r3:14 |
| 3 | r3b | line windows | 4 languages, app units | 36/36 | n/a | n/a | baseline | keep | only arm with 0/0/0 in all 4 languages; ID collisions 0/4/48/244 | "one test at a time" broken 4 times; 5 mutants survived until new tests | r3b:67,131,188; REP:76-127 |
| 3 | r3b | text-splitter raw / snapped | language hand-off | 20/36 both | n/a | n/a | raw rule 2 fails ×4; snapped rule 1 fails ×4 | snapped = r4 pick 2 | over-limit is snapped's only fault | T4 survived to test #18 | r3b:68-69,182 |
| 3 | r3b | Chonkie raw / snapped | same | 21/36 both | n/a | n/a | rules 1-2 fail | reserve | n/a | C4 survived | r3b:70-71,183 |
| 3 | r3b | LlamaIndex raw / snapped | same | 20/36 both | n/a | n/a | lines lost both modes | not picked | raises on 3/36/47 JS/TS/TSX units | L1, L4 survived | r3b:72-73,184 |
| 4 | r4 | baseline (app) | app chunks, one index per repo | 56/80 lenient | n/a | n/a | reference | "best" but suspect | lenient rule credited text past 512 tokens | first run dir VOID (Qdrant network call); baseline rebuilt after re-pin | r4:21-22,152-153 |
| 4 | r4 | line-windows / +name / ts-snapped | windows as chunks | 47 / 53 / 48 of 80 | n/a | n/a | −9 / −3 / −8 vs base | not picked | name header helps (47→53) | DISAGREE overwrite count 5596 (r4:66) vs 4974 (r4:73) | r4:44-73; REP:162-164 |
| 5 p1 | r5 | strict re-score of r4 | count only lines the model read | base 41, lw 47, lw+name 53, ts 48 of 80 | n/a | n/a | lw+name +12 vs base | r4 verdict reversed | the baseline lead was text past 512 tokens | none | r5:79-106 |
| 5 p2 | r5 | baseline (120 q) | app chunking | 62 ✓ | n/a | n/a | vs 6d 1/38 | reference | 21/58 misses truncation-class | HEAD moved `8626c8b`→`85d985a` mid-run | r5:125,184-188 |
| 5 p2 | r5 | line-windows+name | collision-free ID | 76 ✓ | n/a | n/a | vs base 25/11, p 0.029; vs 6d 1/24 | propose | collision-free ID keeps 148 chunks | "1 arm results differ" = only `app_head` label | r5:126,299,36 |
| 5 p2 | r5 | text-splitter-snapped | snapped windows | 75 ✓ | n/a | n/a | vs base 22/9; vs 6d 3/27 | propose | lowest context | none | r5:127,300 |
| 5 p2 | r5 | bm25 | keyword only | 72 ✓ | n/a | n/a | vs base 25/15 p 0.154; vs 6d 2/29 | not proposed | keyword-only does not pass | none | r5:128,301 |
| 5 p2 | r5 | hybrid (= 6-base) | vector + BM25, RRF K=60 | 88 ✓ | n/a | n/a | vs base 33/7 p 4.2e-5; vs 6d 2/13 | best, kept | biggest gain at same context | `DEFER:P4-hybrid-app-lines` | r5:129,302,323 |
| 5 p2 | r5 | small-to-big (+ equal budget) | return whole unit | 78 ✓ (63 at equal budget) | n/a | n/a | vs base 24/8; vs hybrid 1/11 | not kept | its lead is extra context, not ranking | smoke-run budget bug fixed before freeze | r5:130,170-172,306,330 |

### 3b. Round 6 (re-sort the hybrid top 50; code models)

| round | lane | arm | change tried | dev | ho | GH | f/l | verdict | taught | went wrong | source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 6 | RANK | 6-base | save top 50, add held-out | 88 ✓ | 19 ✓ | n/a | vs 6d 2/13 | stack base | dev recall@50 = 109 caps any re-sort | first launch exit 127 (`/usr/bin/time` missing); mutant on disk <1 s during run 1; tests added mid-run | RANK:73-107,960-963 |
| 6 | RANK | 6a | name for `anonymous` units | 93 ✓ | 20 ✓ | n/a | vs 6-base 5/0 (p 0.0625); vs 6d 3/9 | dropped | 5 flips can never pass p<0.05 | wrapper exited 1 after both runs exited 0 (`tail -2`); s/query 2.198 vs 2.543 (ratio 1.157, NOISY) | RANK:111-163,965 |
| 6 | RANK | 6a-all | header on every renamed chunk | 93 ✓ | 21 ✓ | n/a | vs 6-base 5/0; vs 6d 3/9 | dropped | recall@50 113→114 | `output-r6.md` append broke (zsh word-split) | RANK:256-303,971 |
| 6 | RANK | 6b | MiniLM-L-6 reranker, 512 | 84 ✓ | 21 ✓ | n/a | vs 6-base 6/10; vs 6d 3/18 | dropped | 43% of inputs cut at 512 | printer edited after runs, `code.sha256` stale | RANK:167-212,977 |
| 6 | RANK | 6c / 6c-2k | jina v1 turbo, 512 / 2048 | 91 ✓ / 91 ✓ | 21 ✓ / 21 ✓ | n/a | vs 6-base 9/6; vs 6d 2/10 | dropped | 2048 limit changed no hit | 6c-2k peak 7.9 GiB near the 8 GB cap | RANK:217-343 |
| 6 | RANK | 6d attempt 1 | jina v2 multilingual, 1024 | n/a | n/a | n/a | n/a | lost | 8 GB cap too small (peak 11.7 GiB) | memory kill 00:41:05; folder holds a 0-byte log only | RANK:966; `runs/20261119-191017-p4-r6-6d/logs/6d-1.log` |
| 6 | RANK | 6d-rerun (attempt 2) | same, 24 GB cap | n/a | n/a | n/a | n/a | lost | `/tmp` scratch dies on reboot | machine down 01:04; 0-byte log | RANK:967-970; `runs/20261119-191927-p4-r6-6d-rerun/PROPOSAL.md` |
| 6 | RANK | **6d (6d-3)** | same, attempt 3 | 99 ✓ | 23 ✓ | 28 (M:80) | vs 6-base 13/2, p 0.0074 | **kept** | only reranker that passed; 6.7 s/query | succeeded on the 3rd try | RANK:348-381 |
| 6 | RANK | 6r1 | `file :: name` header on reranker input | 100 ✓ | 24 ✓ | n/a | 3/2 | dropped | header lifts wrong windows too | gate exit 1 on wrong channels; T33 green first | RANK:850-883,979 |
| 6 | RANK | 6r2 | score sibling windows of top-10 units | 102 ✓ | 24 ✓ | n/a | 3/0 | dropped | clean but too small; recall@50 112 | none beyond contention | RANK:887-919 |
| 6 | CODE | bge gate + 3 code models | embedder swap | bge hybrid 88 in both runs (`runs/20261119-182448-p4-r6-code-bge/run-{1,2}/hybrid.json`) | n/a | n/a | n/a | none (report stops `IN PROGRESS`) | the bge gate did reproduce 88, but no report says so | lane stopped; 3 model folders hold no run output; run 2 designed to re-embed only 500 texts | CODE:3,15; REVIEW-p4-r6-code-model-r1.md:75 |
| 6 | RDM, REP | round-6 summary | summary of 6-base → 6d | 88 → 99 | 19 → 23 | n/a | 13/2 | 6d kept | 2 vague questions, 1 wrong gold (R4-tsx-14) | none | RDM:96,106-120; REP:197-204 |

### 3c. Round 7 (model 1, replay, Qwen) — replay ideas I1-I28 and groups

| round | lane | arm | change tried | dev | ho | GH | f/l vs 6d | verdict | taught | went wrong | source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 7 | M | bge gate (6-base, 6d) | re-run old stack through new wrapper | 88 ✓, 99 ✓ | 19 ✓, 23 ✓ | 24, 28 | 0/0 | gate PASS | batch 4 / pool off = batch 64 ranks; 0 of 160 lists differ from r6 | 6-base s/query 2.137 vs 1.648 (ratio 1.30) | M:78-89,106 |
| 7 | M | m1-base | jina-embeddings-v2-base-code first stage | 87 ✓ | 18 ✓ | 27 | vs 6d 1/13 | secondary | recall@50 111 > 109 | token cap 2048 not 8192 (3 passages cut) | M:21,91-116 |
| 7 | M | m1-6d | model-1 + 6d reranker | 98 ✓ | 23 ✓ | 28 | 1/2 (1 language) | FAIL, keep bge | better recall did not become hits | wall 91 min vs 70.8 projected (+28%); ran at load 14-16 during replay (R:95), M omits it; `6d-1.crash` redo | M:25-31,72,198 |
| 7 | AQW | Qwen3-Reranker-0.6B (r7) | reranker swap | n/a | n/a | n/a | n/a | stopped on a speed estimate | timing and scoring code were both untrustworthy | scored all vocab positions, forced fp32, load 20-40, CPUs pinned across both cache halves | AQW:3,44-48 |
| 7 | R | I1 containment collapse | drop windows inside an earlier window | 100 | 24 | n/a | 1/0 | FAIL | exact and free | none | R:38,146 |
| 7 | R | I2 any-overlap collapse | drop overlapping windows | 99 | 26 | n/a | 2/2 | FAIL | ho +3, dev net 0 | none | R:39,147 |
| 7 | R | I3 one slot per unit (soft k=1 … hard) | demote 2nd windows | 100 … 87 | 23 | n/a | 1/0 … 1/13 | FAIL | hard rule kills 2nd-window answers | none | R:40,148-151 |
| 7 | R | I4 same-file penalty | rank + λ·same-file count | 98 … 91 | 23 | n/a | 0/1 … 0/8 | FAIL | only loses | none | R:41,152-155 |
| 7 | R | I5 function vote (6 variants) | order units by vote | 85 … 75 | 22 … 20 | n/a | 2/16 … 2/26 | FAIL | whole-unit vote is badly harmful | none | R:42,156-161 |
| 7 | R | I6 rank blend (w=0.9 … 0.5) | blend 6d and 6-base ranks | 101 … 96 | 24-25 | n/a | 2/0 … 3/6 | FAIL | light blend gives clean +2 | none | R:43,162-165 |
| 7 | R | I7 score + first-stage rank | z + α·rank term | 99 … 97 | 24-25 | n/a | 0/0 … 2/4 | FAIL | no dev gain | none | R:44,166-169 |
| 7 | R | I8 many-window bonus (β, gated τ) | z + β·windows-in-50 | 103 (β=0.1) … 100 | 25 | n/a | 5/1 (4 languages); β=0.2 6/2 | FAIL | best single idea; the loss clause binds | 3 variants tie at 103, earlier one taken | R:45,170-175,312 |
| 7 | R | I9 add sibling windows (T=1,3,10) | score siblings of top T units | 102 … 100 | 24 | n/a | 3/0 … 1/0 | FAIL | clean gains, 3.9 pairs/question | batch-64 run before power cut, 5.5 GB peak | R:46,176-180,99 |
| 7 | R | I10 best-window context | prefix C lines of best window | 101 … 98 | 24 | n/a | 6/4 … 2/3 | FAIL | as many losses as fixes | none | R:47,181-182 |
| 7 | R | I11 rerank input rewrite (V1-V3) | split identifiers / comments first | 102 (V1) … 94 | 24-26 | n/a | 3/0 … 0/5 | FAIL | identifier split = clean +3 at 0 extra pairs | most expensive pass, shared machine | R:48,183-185,114 |
| 7 | R | I12 question-centred slice | re-cut around question words | 100 … 98 | 25 | n/a | 1/0 … 1/2 | FAIL | gate passed 6/13 but end gain +1 | none | R:49,186-188 |
| 7 | R | I13 / I13b new cuts, first line | new slices | 100 … 98; 99 | 23-26 | n/a | 4/3 … 1/2; 1/1 | FAIL | cuts trade fixes for losses | none | R:50-51,189-192 |
| 7 | R | I14 / I15 / I16 BM25 words (base I17) | stop words off / stem / path tokens | 100 / 99 / 98 | 23 / 22 / 23 | n/a | 2/1 / 1/1 / 0/1 | FAIL | small; AS predicted 4, got 2 | BM25 side only (vector leg past 50 never saved) | R:52-54,193-195,246 |
| 7 | R | I17 fused 50 ∪ BM25 50 | bigger pool | 98 | 23 | n/a | 0/1 | FAIL | predicted +2 needed language names | BM25 side only | R:55,196 |
| 7 | R | I18 per-file cap (2,3,5) | cap per file, refill | 92 … 81 | 23 … 19 | n/a | 1/7 … 1/19 | FAIL | diversity cap strongly harmful | BM25 refill only | R:56,197-199 |
| 7 | R | I19 / I19d language names, detector | add locale names | 100 / 100 | 23 / 25 | n/a | 2/1 / 2/1 | FAIL | detector = hand best case | detector rules fixed after seeing best case (not pre-registered) | R:57,200-201,317 |
| 7 | R | I20 / I24 / I25 / I28 | WordNet / doc2query / code model / multilingual | n/a | n/a | n/a | n/a | not tested | no offline resource | n/a | R:58,62,63,66 |
| 7 | R | I21 / I22 / I23 / I26 / I27 | callers, question split, Levenshtein, 30/15 slices, tags | 99-98 / 98-96 / 98 / 93 / 98 | 22-23 | n/a | ≤2 fixes, 1-8 losses | FAIL | no gain | none | R:59-65,202-210 |
| 7 | R | G-A | I8 → +I3 → +I1 | 103 → 101 → 102 | 25-26 | n/a | final 4/1 | FAIL | stacking I3 undid I8 fixes | none | R:69,256-258 |
| 7 | R | G-B | 6r2 → +I9 → +I12 → +I1 | 102 → 103 | 24 → 26 | n/a | final 4/0, 3 languages | FAIL (2 short) | closest to passing | DISAGREE label: R:10 calls 103/26 "6r2 + containment collapse" but R:20 gives that as 103/25; 26 needs I12 (R:261-262) | R:10,20,70,259-262 |
| 7 | R | G-C | I17 pool + words + locale table | 98 → 104 | 25 | n/a | final 6/1, 2 languages | FAIL | best total, leans on a zod-only table (trap, IDEAS-p4-r7.md:71) | none | R:9,71,263-269 |
| 7 | R | G-S6 | I17 → cap=5 → I14 | 92 | 23 | n/a | 1/8 | FAIL | cap drags group down | none | R:72,270-272 |
| 7 | R | G-ALL | best of each group stacked | 100 → 102 | 27 | n/a | final 7/4 | FAIL | gains do not add when stacked | `KeyError: '_r0'` crash, fixed | R:73,273-282 |
| 7 | R | proposed untested stack | 6r2 + I11 V1 + I6 + I1 | n/a | n/a | n/a | claimed 6/0 | not run | n/a | DISAGREE: union of members' fixes is 7, not 6 (R:307 vs R:146,162,180,183) | R:307 |

All 87 replay table rows (idea and group) satisfy dev = 99 + fixes − losses when "base I17" rows use their stated "vs 6d" counts (`fullscan-scratch/collect.py`, printed `arith-mismatch … []`).

### 3d. Lab round 1 (2026-11-21: pool, swap, locale-tie)

| round | lane | arm | change tried | dev | ho | GH | f/l vs 6d | verdict | taught | went wrong | source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lab1 | pool | gate + step 0 | re-sort cached scores; leg recall | 99 | 23 | 28 | n/a | GATE PASS 160/160 | either leg holds 113/120 in its top 50 | bge passage vectors never saved, re-embedded (`FALLBACK:DATA`) | pool:16-24,103-119 |
| lab1 | pool | F1 (K, depth, bge prefix grid → prefix on) | query prefix on vector leg | 101 | 23 | 28 | 2/0, 1 language | keep 6d | prefix lifts recall 109→111, only 2 become hits | research pick's CC fusion, depth 200 and I14 stack not tested | pool:17,30,143-163; RESEARCH-p4-p1-pool.md:68 |
| lab1 | pool | F2 (+ CodeRankEmbed 3rd list) | third RRF leg | 101 | 23 | 27 | 3/1, 2 languages | keep 6d | CodeRankEmbed recall@200 = 119/120 | run shared CPU, 1726 s inflated; research named jina-v2-code first, no FALLBACK line | pool:18,31,85-90,173-183 |
| lab1 | pool | N notes | plain-English notes per piece | n/a | n/a | n/a | n/a | `BLOCKED notes` | no local generative model | blocked before run | pool:19,32 |
| lab1 | swap | gte-6d | gte-reranker-modernbert-base | 101 ✓ | 28 ✓ | 28 | 5/3, 3 languages | keep 6d | best held-out ever (28); too slow for Space (56.8 s/question) | timings at load 20-40; probe false `STALLED` | swap:37-41,100-108,133-147,165 |
| lab1 | swap | gte + 6r2 / +I9 / +I12 / G-B | siblings on gte scores | 105 / 105 / 103 / 103 | 29 / 29 / 30 / 30 | n/a | 9/3, 9/3, 8/4, 8/4 | no verdict (secondary) | 105 = highest dev ever, but keeps gte's 3 losses | run-1 scores only | swap:169-180 |
| lab1 | swap | qwen-6d | Qwen3-Reranker-0.6B | n/a | n/a | n/a | n/a | `BLOCKED time qwen-6d 227` | 0.6B fp32 decoder ≈ 5 min/question on 2 vCPU | trial stopped at 106/164 pairs (exit 143), peak RSS not printed | swap:42,96-99,184-190 |
| lab1 | lt | gate | rebuild BM25/RRF, re-sort | 99 | 23 | 28 | n/a | GATE PASS | rebuild matches | `stimulus_diff.py` not run | lt:7,42-45,89-99 |
| lab1 | lt | L1 locale names in BM25 | `langcodes` name token | 99 | 24 | 28 | 0/0 | keep 6d | eo/gu reach rank 6/10; km, fr stay out (rank 121, 142) | reranker-header half of research pick not tested | lt:23-26,51,122; RESEARCH-p4-p5-locale.md:61 |
| lab1 | lt | L2 δ=0.1/0.3/0.7 | name-match logit boost | 99 | 23-24 | 28 | 0/0 | keep 6d | boost acts only on pool members | brief grid replaced by research grid | lt:27,52,123-125 |
| lab1 | lt | T1 word-overlap penalty (8 variants) | z − β·shared words, gated or not | 99 … 89 | 22-23 | 24-27 | best 2/2 (tsx only); β=0.4 2/12 | keep 6d | "more shared words" is also real signal | min-max for z-score (`FALLBACK:INTERPRETATION`) | lt:28-30,53-54,126-133 |
| lab1 | lt | S1 (L1 + T1) | stack | 99 | 24 | 27 | 2/2 | keep 6d | two null arms stack to null | none | lt:31-33,55,134 |
| lab1 | lt | S1+G-B (secondary) | G-B with T1 stage | 104 | 25 | 26 | 6/1, 3 languages | no verdict (would fail on 1 loss) | 6 fixes in 3 languages, but a loss | none | lt:114,136,185-195 |

Number cross-checks: lab dev scores F1 101, F2 101, L1 99, T1 β=0.1 99, s1-gb G-B 103 match `runs/20261121-135640-p4-lab-F{1,2}/verdict-dev.json` and `runs/20261121-135518-p4-lab-*/run-1/*.json` (`fullscan-scratch/lab-metrics.out`).

DISAGREE rows found (numbers that differ between reports):
- r4 overwrite count 5596 (r4:66) vs 4974 (r4:73).
- G-B held-out 26 vs 25 for the same label (R:10 vs R:20); explained by I12, but mislabelled.
- Untested-stack fix union 7 (R:146,162,180,183) vs 6 (R:307).
- Space rate at 2 threads 0.185 s/pair (M:70) vs 0.276 s/pair (R:83); different samples and load.
- `lane_probe.py` missing (R:82) vs created and tested (M:36).
- zod locale files 62 (RESEARCH-p4-p5-locale.md:7) vs 61 mapped (lt:68).
- Chunk count 14396 (RANK:123) vs 14385 (REVIEW-p4-r6-code-model-r1.md:75) vs 13,936 (RESEARCH-p4-code-models.md:37); scopes not stated, `UNPROVEN` which is right.
- Resolved, not a disagreement: "11 never reach the reranker" (RANK:605) vs "7" (RESEARCH-p4-code-models.md:58) — 7 is P1 only; P1 7 + P5 locale 4 = 11 (`ADHD-p4-rank-bias.md:131,135`).

Coverage map (every scanned report and lab folder → rows above or below):

| file or folder | where covered |
|---|---|
| P4-r1-harness(.attempt1), P4-r2-* (3), P4-r3-languages, P4-r3b-languages, P4-r4-retrieval, P4-r5-strategy | 3a rows |
| P4-r3-plan-attack, P4-lessons-and-r5-plan, P4-id-key-research, P4-memory-audit | non-arm rows, `fullscan-scratch/ledger-A.md:76-81`; patterns W5, W7 |
| P4-r6-ranking, P4-r6-code-models, REVIEW-p4-r6-ranking-r1/r2, REVIEW-p4-r6-code-model-r1/r2, RESEARCH-p4-code-models | 3b rows; reviews `ledger-B.md:66-70`; pattern W5 |
| P4-r7-model1, P4-r7-replay, ADHD-p4-qwen-run | 3c rows |
| P4-r7-github-questions, REVIEW-p4-r7-model1-brief(-r2), REVIEW-p4-model1-code, REVIEW-p4-r7-replay-brief, ATTACK-p4-r7-questions, ATTACK-p4-r7-search, IDEAS-p4-r7, ADHD-p4-lane-run-gaps | non-arm rows `ledger-C.md:104-113`; patterns W5, W7 |
| P4-lab-pool, P4-lab-swap, P4-lab-locale-tie | 3d rows |
| RESEARCH-p4-p1-pool, -p2-siblings, -p3-word-overlap, -p5-locale, -summary | `ledger-D.md:107-111`; pattern W6 |
| ADHD-p4-rank-bias | section 7 (problem list) |
| P4/REPORT.md, P4/README.md | 3a and 3b summary rows |
| lab `line-windows`, `text-splitter`, `chonkie`, `llamaindex` | 3a (r1-r5) |
| lab `code-models` | 3b CODE row, 3c model-1 rows |
| lab `rerankers` | 3d swap rows (`rerankers/logs/summary-dev.md`, `summary-full.md` agree with swap) |
| lab `locale-tie` | 3d lt rows (`locale-tie/report-new.md:264` wording differs from lt:264) |
| lab `pool-recall` | 3d pool rows (`pool-recall/PROPOSAL.md` = pool:9-24) |
| lab `shared` | every run JSON check (`fullscan-scratch/scan2.out`) |

## 4. Patterns (what kept going wrong)

Named W1-W10 so they are not confused with the problem types P1-P9. Each entry gives root cause, rule, signal and every row it appeared in (source file:line).

### W1. Timings taken on a shared, loaded machine
- Root cause: lanes ran in parallel on one 32-CPU machine with no pinning, no lock and no load check, so seconds measured the neighbours. Pinning was tried but did not bind: `AllowedCPUs=0,1` was accepted and ignored (R:92), and locale-tie found no cpuset controller (lt:83).
- Rule: next time a seconds number feeds a decision, take it under the lab2 lock and pinning, run it twice, and print the ratio.
- Signal: run-1/run-2 seconds ratio over 1.15, or a load average near the core count.
- Rows: r5 seconds with 6 runs in parallel (r5:324); every r6 second "under contention" (RANK:67); 6a 351.6/406.9 s, ratio 1.157 (`runs/20261119-183218-p4-r6-6a/run-{1,2}/6a.json`, `fullscan-scratch/fullpart.out:11-12`); r7 bge-gate 6-base 341.9/263.6 s, ratio 1.30 (`fullpart.out:27,29`); m1-base 24.0/15.2 s, ratio 1.58 (`fullpart.out:33-34`); m1-6d at load 14-16 during the replay (R:95), not mentioned in M; replay I11 on the shared machine (R:95,114); gte at load 20-40 (swap:100,165); F2 1726 s inflated (pool:90); r7 Qwen at load 20-40 with CPUs across both cache halves (AQW:47-48).
- Risk for round 2: the lab2 CPU rules require `systemd-run … -p AllowedCPUs=` (`qf-p4-lab2-common.md:15`), which lt:83 found has no effect on this machine. `UNPROVEN` whether the round-2 lanes hit this; they must print the scope's real CPU set.

### W2. Runs lost to memory kills, power cuts and volatile scratch
- Root cause: caps were set before peaks were measured, the reranker batch defaulted to 64, scratch sat in `/tmp`, and writes were not restart-safe.
- Rule: next time, a Space-shaped trial measures the peak first, and every write is temp-file + fsync + link (Run safety rules, `qf-p4-lab-common.md:59-64`).
- Signal: a run folder with a 0-byte log and no `.exit` file.
- Rows: 6d attempt 1 memory kill (RANK:966); 6d attempt 2 machine down (RANK:967); `/tmp` scratch wiped (RANK:968-970); 5 OOM kills plus 1 unproven (P4-memory-audit.md:9-13); r1 power cut lost red output (r1:35); model-1 red lines lost (M:135-147); replay cache now mixes batch 64 and batch 4 scores (R:77,314); model-1 `6d-1.crash` redo (M:198); lab Qwen trial stopped, exit 143 (swap:96). After the 2026-11-20 Run safety rules, no further memory kill appears in M, R or the three lab reports.

### W3. "Two runs" proved determinism, not noise
- Root cause: the CPU pipeline is deterministic, so run 2 repeats run 1 exactly; it is not a second sample (experiment-protocol B4, effective-n illusion).
- Rule: next time, call run 2 a determinism check, and spend the effort on more questions instead.
- Signal: run-1 and run-2 JSON of the same byte size (for example `runs/20261120-103916-p4-r6-6d-3/run-{1,2}/6d.json`, 2239271 bytes each).
- Rows: 23 full same-arm pairs and 4 cross-day 6d pairs with 0 flips (section 5a); code-model run 2 designed to re-embed 500 texts only (REVIEW-p4-r6-code-model-r1.md:75); lt run 2 reused cached scores (lt:207); replay run 2 on 20 questions (R:78); F1, F2, gte run 2 on 500 pairs (pool:157,177; swap:138).

### W4. Oversized or unfinished lanes
- Root cause: one lane carried several arm families plus infrastructure (cache, drill, probes, vendored libraries) and its tests; the 500-line cap was advisory.
- Rule: next time, one arm family per lane, infrastructure in its own lane, and a hard stop at 500 new lines.
- Signal: a lane adds a second runner script or a `vendor/` folder.
- Rows: RANK new code 626 then 694 lines (RANK:973-978); pool 671 (pool:248); lt 1012 (lt:85,271); model 1 over 500 (M:199); code-model lane stopped at `IN PROGRESS` (CODE:3,15); r7 Qwen lane stopped (AQW:3); lab qwen `BLOCKED time` (swap:42).

### W5. Brief defects, caught only by review
- Root cause: briefs cite file:line and rules from memory. Every review blocker checked was real (`fullscan-scratch/ledger-B.md:66-69`, `ledger-C.md:105-108`).
- Rule: next time, keep the brief-review lane before every launch and re-open each cited line.
- Signal: a brief cites a line in a file nobody opened this session.
- Rows: one venv for libraries that cannot share one (att1:41); 8 sealed files in the r3 write list (r3:14); wrong research cite (li:145); false whitespace rule (ts:52); a non-existent 2-of-4 test cited (REVIEW-p4-r6-ranking-r2.md:56-58); 10 model-1 brief blockers (REVIEW-p4-r7-model1-brief.md:97-106); 6 replay brief blockers (REVIEW-p4-r7-replay-brief.md:15-18); cites into 20-line files (M:196); `cache.py:71` for `:39` (ADHD-p4-lane-run-gaps.md:13); an unsourced claim (P4-id-key-research.md:35).

### W6. An arm tested a weaker version of the research pick
- Root cause: the brief-to-lane step dropped parts of the pick, so a "keep 6d" verdict judged a smaller idea than the research named.
- Rule: next time, diff the arm spec against the research pick and label the row `PARTIAL` with the missing parts.
- Signal: a research pick has two or more parts, and the arm row names one.
- Rows: F1 without CC fusion, depth 200 or the I14 stack (RESEARCH-p4-p1-pool.md:68 vs pool:17); F2 with CodeRankEmbed, not the jina-v2-code first pick, and no FALLBACK line (pool:18); L1 without the reranker header (RESEARCH-p4-p5-locale.md:61 vs lt:25-26); T1 min-max for z-score (lt:29); L2 on another grid (lt:27); model 1 at 2048 tokens, not 8192 (M:21).

### W7. The ruler was found wrong after measuring
- Root cause: the question set and the hit rule were attacked after rounds ran, not before.
- Rule: next time, attack the ruler before a new question set is frozen, and discount fixes on known-bad keys.
- Signal: an arm's fix list holds a question already flagged in RDM:111-120.
- Rows: lenient r4 rule reversed (r4:22; r5:105); R4-tsx-14 gold wrong (RDM:111-120; RANK:633); 4 dev misses are correct alternates (ATTACK-p4-r7-questions.md:7-10); R5-python-02 counted as a fix in 31 of 128 arms (`fullscan-scratch/survivors.py` output); small-to-big judged on the matched window only (r5:171-172); word cases that are not code (li:46).

### W8. Data needed later was never saved
- Root cause: each run saved only what its own question needed.
- Rule: next time, save every leg's ranked list to depth 200 for every set, per run.
- Signal: "BM25 side only" or `FALLBACK:DATA` in a report.
- Rows: r5 saved top 10 only (RANK:21); vector ranks not saved (ADHD-p4-rank-bias.md:198); vector leg past 50 not saved (R:246,315); bge passage vectors not saved (pool:24); r6-base has no GitHub pools (swap:16).

### W9. TDD and mutation slips
- Root cause: in big lanes tests get written after the code is designed, and one-test-at-a-time breaks as lanes grow (tied to W4).
- Rule: next time, write each red line to a file before its code, and keep lanes small.
- Signal: "green on first run" in a report.
- Rows: green first (ch:73; li:69; ts:69; r3b:131; r4:109; r5:226; RANK:476; pool:227; swap:214,220; lt:228); mutants that survived until new tests (r1:94-113; r3b:188; r4:116-129; r5:229; lt:232; M:165).

### W10. Hand-typed numbers that disagree
- Root cause: report numbers were typed, not generated from the run JSON; the replay, which built tables by script (`replay-scratch/report_build.py`), still had label slips.
- Rule: next time, generate every table from run JSON and quote the generator's output path.
- Signal: one quantity appears twice with different values.
- Rows: the 7 DISAGREE items in section 3 (r4:66 vs 73; R:10 vs 20; R:307; M:70 vs R:83; R:82 vs M:36; RESEARCH-p4-p5-locale.md:7 vs lt:68; RANK:123 vs two others).

## 5. Noise (D2)

### 5a. Run noise (same arm, run twice)

| pair | full or partial | dev flips | dev rank changes | source |
|---|---|---|---|---|
| 6d-3 run 1 vs run 2 | full: 8000 pairs rescored each, 1071.7 s / 1082.9 s | 0 | 0 | `fullscan-scratch/flips.out:27`; `fullpart.out:21-22`; `runs/20261120-103916-p4-r6-6d-3/logs/6d-{1,2}.log` |
| 6d-3 (r6) vs r7 bge-gate 6d, both runs (4 pairs) | full: a fresh rerun the next day, 10000 pairs, batch 4 with the pool off vs batch 64 | 0 | 0 | `flips.out:28-29,32-33`; `fullpart.out:28,30` |
| r7 bge-gate 6d run 1 vs run 2 | full | 0 | 0 | `flips.out:36` |
| 6d attempt 1, 6d-rerun | none: both died in run 1, with no run JSON | n/a | n/a | `runs/20261119-191927-p4-r6-6d-rerun/PROPOSAL.md`; RANK:966-967 |
| 6-base, 6a, 6a-all, 6b, 6c, 6c-2k, 6r1, 6r2, r7 6-base, m1-base, m1-6d run 1 vs run 2 | full (6b, 6c and 6c-2k re-sort the base run's saved top 50, so the first stage is not re-run; RANK:169) | 0 each | 0 each | `flips.out:8,13-24` |
| r5 arms (6) and r6 code-bge arms (4), run 1 vs run 2 | full | 0 each | 0 each | `flips.out:2-12` |
| gte-6d run 1 vs run 2 | partial: 500 of 10000 pairs rescored, max diff 2.24e-06 | 0 | 0 | `flips.out:25`; swap:138 |
| F1, F2 | partial: 500 pairs, diff 0.0 | n/a (verdict files only) | n/a | `fullpart.out:51,53` |
| lt arms (6d, L1, L2, T1, S1, S1+G-B) | replay of the same cached scores, plus a 500-pair fresh rescore with diff 0.0 | 0 metric fields differ | n/a | lt:197-207 |
| replay ideas | partial: 20 questions and 994 pairs; every idea scored once | n/a | n/a | `replay-scratch/run2.out`; R:78 |

Result: 23 full same-folder pairs and 4 full cross-day 6d pairs show 0 dev flips and 0 rank changes. Run noise is 0 on this stack. The partial runs show only score drift (at most 2.24e-06), never flip noise. All the noise that matters is question-sample noise.

### 5b. How big a gain 120 questions can prove (question-sample noise)

The test is an exact two-sided sign test (McNemar) on paired fixes and losses. The bootstrap resamples the 120 dev questions (10,000 draws, `numpy.default_rng(20261121)` re-seeded per arm). Script: `fullscan-scratch/noise.py`; floor table: `fullscan-scratch/floor.tsv`.

| losses | fewest fixes for sign p < 0.05 | p at that point | fewest fixes for a bootstrap 95% lower bound > 0 |
|---|---|---|---|
| 0 | 6 | 0.03125 | 4 |
| 1 | 8 | 0.03906 | 7 |
| 2 | 10 | 0.03857 | 9 |
| 3 | 12 | 0.03516 | 11 |

- On 120 questions, the smallest provable gain is +6 net (6 fixes and 0 losses). A single loss raises the bar to 8 fixes.
- The bootstrap is looser than the exact test here (4/0 has exact p = 0.125), because resampling discrete ties understates the spread. Decisions should use the exact test.
- Selection noise: 128 measured arms and variants were tried on the same 120 questions. A Bonferroni bar over 128 tries would need 13 fixes and 0 losses (`fullscan-scratch/survivors.py` output). That is more than any arm reached: the most fixes at 0 losses is 4 (`s1-gb G-B`). Variants are strongly correlated, so 13/0 overstates the bar. The true family-wise bar lies between 6/0 and 13/0 (`UNPROVEN` where).
- Of 128 arms, 0 reached p < 0.05 in the positive direction, and 31 reached p < 0.05 in the negative direction (`survivors.py` output).

### 5c. Every past arm vs 6d (dev, 120 questions)

Fix languages are `n/a` for the 13 replay rows whose question ids are listed only against I17. The source column is the row or run JSON the counts came from. `fullscan-scratch/noise.tsv` holds the same rows.

| # | family | arm | dev | fixes | losses | fix langs | gap | sign p | bootstrap 95% CI of gap | source |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | r7-replay | 6d 6d saved | 99 | 0 | 0 | 0 | +0 | 1 | [+0, +0] | `reports/P4-r7-replay.md:145` |
| 2 | r7-replay | I1 contain | 100 | 1 | 0 | 1 | +1 | 1 | [+0, +3] | `reports/P4-r7-replay.md:146` |
| 3 | r7-replay | I2 overlap | 99 | 2 | 2 | 1 | +0 | 1 | [-4, +4] | `reports/P4-r7-replay.md:147` |
| 4 | r7-replay | I3 hard | 87 | 1 | 13 | 1 | -12 | 0.001831 | [-19, -5] | `reports/P4-r7-replay.md:148` |
| 5 | r7-replay | I3 soft k=1 | 100 | 1 | 0 | 1 | +1 | 1 | [+0, +3] | `reports/P4-r7-replay.md:149` |
| 6 | r7-replay | I3 soft k=2 | 98 | 1 | 2 | 1 | -1 | 1 | [-4, +2] | `reports/P4-r7-replay.md:150` |
| 7 | r7-replay | I3 soft k=4 | 90 | 1 | 10 | 1 | -9 | 0.01172 | [-15, -3] | `reports/P4-r7-replay.md:151` |
| 8 | r7-replay | I4 lambda=1 | 98 | 0 | 1 | 0 | -1 | 1 | [-3, +0] | `reports/P4-r7-replay.md:152` |
| 9 | r7-replay | I4 lambda=2 | 98 | 0 | 1 | 0 | -1 | 1 | [-3, +0] | `reports/P4-r7-replay.md:153` |
| 10 | r7-replay | I4 lambda=4 | 96 | 0 | 3 | 0 | -3 | 0.25 | [-7, +0] | `reports/P4-r7-replay.md:154` |
| 11 | r7-replay | I4 lambda=8 | 91 | 0 | 8 | 0 | -8 | 0.007812 | [-14, -3] | `reports/P4-r7-replay.md:155` |
| 12 | r7-replay | I5 A-sum | 78 | 2 | 23 | 1 | -21 | 1.943e-05 | [-30, -12] | `reports/P4-r7-replay.md:156` |
| 13 | r7-replay | I5 A-sum-size | 75 | 2 | 26 | 1 | -24 | 3.032e-06 | [-33, -15] | `reports/P4-r7-replay.md:157` |
| 14 | r7-replay | I5 A-count | 78 | 2 | 23 | 1 | -21 | 1.943e-05 | [-30, -12] | `reports/P4-r7-replay.md:158` |
| 15 | r7-replay | I5 A-first | 84 | 1 | 16 | 1 | -15 | 0.0002747 | [-23, -8] | `reports/P4-r7-replay.md:159` |
| 16 | r7-replay | I5 B-sum | 85 | 2 | 16 | 1 | -14 | 0.001312 | [-22, -6] | `reports/P4-r7-replay.md:160` |
| 17 | r7-replay | I5 B-sum-size | 77 | 0 | 22 | 0 | -22 | 4.768e-07 | [-31, -14] | `reports/P4-r7-replay.md:161` |
| 18 | r7-replay | I6 w=0.9 | 101 | 2 | 0 | 2 | +2 | 0.5 | [+0, +5] | `reports/P4-r7-replay.md:162` |
| 19 | r7-replay | I6 w=0.8 | 98 | 1 | 2 | 1 | -1 | 1 | [-4, +2] | `reports/P4-r7-replay.md:163` |
| 20 | r7-replay | I6 w=0.7 | 97 | 2 | 4 | 2 | -2 | 0.6875 | [-7, +3] | `reports/P4-r7-replay.md:164` |
| 21 | r7-replay | I6 w=0.5 | 96 | 3 | 6 | 2 | -3 | 0.5078 | [-9, +3] | `reports/P4-r7-replay.md:165` |
| 22 | r7-replay | I7 alpha=0.1 | 99 | 0 | 0 | 0 | +0 | 1 | [+0, +0] | `reports/P4-r7-replay.md:166` |
| 23 | r7-replay | I7 alpha=0.2 | 97 | 1 | 3 | 1 | -2 | 0.625 | [-6, +2] | `reports/P4-r7-replay.md:167` |
| 24 | r7-replay | I7 alpha=0.4 | 97 | 2 | 4 | 2 | -2 | 0.6875 | [-7, +3] | `reports/P4-r7-replay.md:168` |
| 25 | r7-replay | I7 alpha=0.8 | 98 | 3 | 4 | 2 | -1 | 1 | [-6, +4] | `reports/P4-r7-replay.md:169` |
| 26 | r7-replay | I8 bonus beta=0.05 | 100 | 2 | 1 | 2 | +1 | 1 | [-2, +5] | `reports/P4-r7-replay.md:170` |
| 27 | r7-replay | I8 bonus beta=0.1 | 103 | 5 | 1 | 4 | +4 | 0.2188 | [+0, +9] | `reports/P4-r7-replay.md:171` |
| 28 | r7-replay | I8 bonus beta=0.2 | 103 | 6 | 2 | 4 | +4 | 0.2891 | [-1, +10] | `reports/P4-r7-replay.md:172` |
| 29 | r7-replay | I8 gated tau=0.25 | 100 | 2 | 1 | 2 | +1 | 1 | [-2, +5] | `reports/P4-r7-replay.md:173` |
| 30 | r7-replay | I8 gated tau=0.5 | 101 | 3 | 1 | 3 | +2 | 0.625 | [-2, +6] | `reports/P4-r7-replay.md:174` |
| 31 | r7-replay | I8 gated tau=0.75 | 103 | 5 | 1 | 4 | +4 | 0.2188 | [+0, +9] | `reports/P4-r7-replay.md:175` |
| 32 | r7-replay | I9 T=1 | 100 | 1 | 0 | 1 | +1 | 1 | [+0, +3] | `reports/P4-r7-replay.md:176` |
| 33 | r7-replay | I9 T=3 | 101 | 2 | 0 | 2 | +2 | 0.5 | [+0, +5] | `reports/P4-r7-replay.md:177` |
| 34 | r7-replay | I9 T=5 | 101 | 2 | 0 | 2 | +2 | 0.5 | [+0, +5] | `reports/P4-r7-replay.md:178` |
| 35 | r7-replay | I9 T=10 units | 102 | 3 | 0 | 2 | +3 | 0.25 | [+0, +7] | `reports/P4-r7-replay.md:179` |
| 36 | r7-replay | I9 6r2 rule (units of top 10 windows) | 102 | 3 | 0 | 2 | +3 | 0.25 | [+0, +7] | `reports/P4-r7-replay.md:180` |
| 37 | r7-replay | I10 C=3 | 98 | 2 | 3 | 2 | -1 | 1 | [-5, +3] | `reports/P4-r7-replay.md:181` |
| 38 | r7-replay | I10 C=10 | 101 | 6 | 4 | 4 | +2 | 0.7539 | [-4, +8] | `reports/P4-r7-replay.md:182` |
| 39 | r7-replay | I11 V1 split | 102 | 3 | 0 | 2 | +3 | 0.25 | [+0, +7] | `reports/P4-r7-replay.md:183` |
| 40 | r7-replay | I11 V2 comments first | 94 | 0 | 5 | 0 | -5 | 0.0625 | [-10, -1] | `reports/P4-r7-replay.md:184` |
| 41 | r7-replay | I11 V3 both | 99 | 3 | 3 | 2 | +0 | 1 | [-5, +5] | `reports/P4-r7-replay.md:185` |
| 42 | r7-replay | I12 h=0 | 100 | 1 | 0 | 1 | +1 | 1 | [+0, +3] | `reports/P4-r7-replay.md:186` |
| 43 | r7-replay | I12 h=2 | 100 | 2 | 1 | 2 | +1 | 1 | [-2, +5] | `reports/P4-r7-replay.md:187` |
| 44 | r7-replay | I12 h=5 | 98 | 1 | 2 | 1 | -1 | 1 | [-4, +2] | `reports/P4-r7-replay.md:188` |
| 45 | r7-replay | I13 V1 block edge | 100 | 4 | 3 | 3 | +1 | 1 | [-4, +6] | `reports/P4-r7-replay.md:189` |
| 46 | r7-replay | I13 V2 half overlap | 98 | 3 | 4 | 1 | -1 | 1 | [-6, +4] | `reports/P4-r7-replay.md:190` |
| 47 | r7-replay | I13 V3 best run | 98 | 1 | 2 | 1 | -1 | 1 | [-4, +2] | `reports/P4-r7-replay.md:191` |
| 48 | r7-replay | I13b first line | 99 | 1 | 1 | 1 | +0 | 1 | [-3, +3] | `reports/P4-r7-replay.md:192` |
| 49 | r7-replay(vs6d from base col) | I14 nostop | 100 | 2 | 1 | n/a | +1 | 1 | [-2, +5] | `reports/P4-r7-replay.md:193` |
| 50 | r7-replay(vs6d from base col) | I15 stem | 99 | 1 | 1 | n/a | +0 | 1 | [-3, +3] | `reports/P4-r7-replay.md:194` |
| 51 | r7-replay(vs6d from base col) | I16 path | 98 | 0 | 1 | 0 | -1 | 1 | [-3, +0] | `reports/P4-r7-replay.md:195` |
| 52 | r7-replay | I17 fused50+BM25top50 | 98 | 0 | 1 | 0 | -1 | 1 | [-3, +0] | `reports/P4-r7-replay.md:196` |
| 53 | r7-replay(vs6d from base col) | I18 cap=2 | 81 | 1 | 19 | n/a | -18 | 4.005e-05 | [-26, -10] | `reports/P4-r7-replay.md:197` |
| 54 | r7-replay(vs6d from base col) | I18 cap=3 | 89 | 1 | 11 | n/a | -10 | 0.006348 | [-17, -4] | `reports/P4-r7-replay.md:198` |
| 55 | r7-replay(vs6d from base col) | I18 cap=5 | 92 | 1 | 8 | n/a | -7 | 0.03906 | [-13, -2] | `reports/P4-r7-replay.md:199` |
| 56 | r7-replay(vs6d from base col) | I19 hand-added names | 100 | 2 | 1 | n/a | +1 | 1 | [-2, +5] | `reports/P4-r7-replay.md:200` |
| 57 | r7-replay(vs6d from base col) | I19d script detector | 100 | 2 | 1 | n/a | +1 | 1 | [-2, +5] | `reports/P4-r7-replay.md:201` |
| 58 | r7-replay(vs6d from base col) | I21 V1 callers | 98 | 0 | 1 | 0 | -1 | 1 | [-3, +0] | `reports/P4-r7-replay.md:202` |
| 59 | r7-replay(vs6d from base col) | I21 V2 tests | 98 | 0 | 1 | 0 | -1 | 1 | [-3, +0] | `reports/P4-r7-replay.md:203` |
| 60 | r7-replay(vs6d from base col) | I21 V3 both | 99 | 0 | 0 | 0 | +0 | 1 | [+0, +0] | `reports/P4-r7-replay.md:204` |
| 61 | r7-replay | I22 gamma=0.25 | 98 | 1 | 2 | 1 | -1 | 1 | [-4, +2] | `reports/P4-r7-replay.md:205` |
| 62 | r7-replay | I22 gamma=0.5 | 97 | 1 | 3 | 1 | -2 | 0.625 | [-6, +2] | `reports/P4-r7-replay.md:206` |
| 63 | r7-replay | I22 gamma=1.0 | 96 | 2 | 5 | 2 | -3 | 0.4531 | [-8, +2] | `reports/P4-r7-replay.md:207` |
| 64 | r7-replay(vs6d from base col) | I23 lev<=2 | 98 | 0 | 1 | 0 | -1 | 1 | [-3, +0] | `reports/P4-r7-replay.md:208` |
| 65 | r7-replay | I26 30/15 slices top 3 | 93 | 2 | 8 | 2 | -6 | 0.1094 | [-12, +0] | `reports/P4-r7-replay.md:209` |
| 66 | r7-replay(vs6d from base col) | I27 tags | 98 | 0 | 1 | 0 | -1 | 1 | [-3, +0] | `reports/P4-r7-replay.md:210` |
| 67 | r7-replay-group | G-A +I8 bonus beta=0.1 | 103 | 5 | 1 | 4 | +4 | 0.2188 | [+0, +9] | `reports/P4-r7-replay.md:256` |
| 68 | r7-replay-group | G-A +I3 soft k=1 | 101 | 3 | 1 | 3 | +2 | 0.625 | [-2, +6] | `reports/P4-r7-replay.md:257` |
| 69 | r7-replay-group | G-A +I1 | 102 | 4 | 1 | 3 | +3 | 0.375 | [-1, +8] | `reports/P4-r7-replay.md:258` |
| 70 | r7-replay-group | G-B 6r2 (siblings of the top 10 windows) | 102 | 3 | 0 | 2 | +3 | 0.25 | [+0, +7] | `reports/P4-r7-replay.md:259` |
| 71 | r7-replay-group | G-B +I9 T=3 | 102 | 3 | 0 | 2 | +3 | 0.25 | [+0, +7] | `reports/P4-r7-replay.md:260` |
| 72 | r7-replay-group | G-B +I12 h=0 | 102 | 3 | 0 | 2 | +3 | 0.25 | [+0, +7] | `reports/P4-r7-replay.md:261` |
| 73 | r7-replay-group | G-B +I1 | 103 | 4 | 0 | 3 | +4 | 0.125 | [+1, +8] | `reports/P4-r7-replay.md:262` |
| 74 | r7-replay-group | G-C I17 alone | 98 | 0 | 1 | 0 | -1 | 1 | [-3, +0] | `reports/P4-r7-replay.md:263` |
| 75 | r7-replay-group | G-C +I14 | 100 | 2 | 1 | 1 | +1 | 1 | [-2, +5] | `reports/P4-r7-replay.md:264` |
| 76 | r7-replay-group | G-C +I15 | 99 | 2 | 2 | 1 | +0 | 1 | [-4, +4] | `reports/P4-r7-replay.md:265` |
| 77 | r7-replay-group | G-C +I16 | 99 | 2 | 2 | 1 | +0 | 1 | [-4, +4] | `reports/P4-r7-replay.md:266` |
| 78 | r7-replay-group | G-C +I19 detector | 102 | 4 | 1 | 2 | +3 | 0.375 | [-1, +8] | `reports/P4-r7-replay.md:267` |
| 79 | r7-replay-group | G-C +I21 V3 both | 102 | 4 | 1 | 2 | +3 | 0.375 | [-1, +8] | `reports/P4-r7-replay.md:268` |
| 80 | r7-replay-group | G-C +language-name table | 104 | 6 | 1 | 2 | +5 | 0.125 | [+0, +10] | `reports/P4-r7-replay.md:269` |
| 81 | r7-replay-group | G-S6 I17 alone | 98 | 0 | 1 | 0 | -1 | 1 | [-3, +0] | `reports/P4-r7-replay.md:270` |
| 82 | r7-replay-group | G-S6 +I18 cap=5 | 92 | 1 | 8 | 1 | -7 | 0.03906 | [-13, -2] | `reports/P4-r7-replay.md:271` |
| 83 | r7-replay-group | G-S6 +I14 | 92 | 1 | 8 | 1 | -7 | 0.03906 | [-13, -2] | `reports/P4-r7-replay.md:272` |
| 84 | r7-replay-group | G-ALL +I14 | 100 | 2 | 1 | 1 | +1 | 1 | [-2, +5] | `reports/P4-r7-replay.md:273` |
| 85 | r7-replay-group | G-ALL +I14+I17 | 100 | 2 | 1 | 1 | +1 | 1 | [-2, +5] | `reports/P4-r7-replay.md:274` |
| 86 | r7-replay-group | G-ALL +I14+I17+6r2 | 101 | 3 | 1 | 2 | +2 | 0.625 | [-2, +6] | `reports/P4-r7-replay.md:275` |
| 87 | r7-replay-group | G-ALL +I14+I17+6r2+I8 | 102 | 7 | 4 | 4 | +3 | 0.5488 | [-3, +10] | `reports/P4-r7-replay.md:276` |
| 88 | run-json | p4-r5-arms:baseline | 62 | 1 | 38 | 1 | -37 | 1.455e-10 | [-47, -27] | `P4/shared/data/runs/20261119-161930-p4-r5-arms/run-1/baseline.json` |
| 89 | run-json | p4-r5-arms:bm25 | 72 | 2 | 29 | 2 | -27 | 4.629e-07 | [-37, -17] | `P4/shared/data/runs/20261119-161930-p4-r5-arms/run-1/bm25.json` |
| 90 | run-json | p4-r5-arms:hybrid | 88 | 2 | 13 | 2 | -11 | 0.007385 | [-19, -4] | `P4/shared/data/runs/20261119-161930-p4-r5-arms/run-1/hybrid.json` |
| 91 | run-json | p4-r5-arms:line-windows+name | 76 | 1 | 24 | 1 | -23 | 1.55e-06 | [-32, -14] | `P4/shared/data/runs/20261119-161930-p4-r5-arms/run-1/line-windows+name.json` |
| 92 | run-json | p4-r5-arms:small-to-big | 78 | 1 | 22 | 1 | -21 | 5.722e-06 | [-30, -13] | `P4/shared/data/runs/20261119-161930-p4-r5-arms/run-1/small-to-big.json` |
| 93 | run-json | p4-r5-arms:text-splitter-snapped | 75 | 3 | 27 | 3 | -24 | 8.43e-06 | [-34, -14] | `P4/shared/data/runs/20261119-161930-p4-r5-arms/run-1/text-splitter-snapped.json` |
| 94 | run-json | p4-r6-base:6-base | 88 | 2 | 13 | 2 | -11 | 0.007385 | [-19, -4] | `P4/shared/data/runs/20261119-181439-p4-r6-base/run-1/6-base.json` |
| 95 | run-json | p4-r6-code-bge:bm25 | 72 | 2 | 29 | 2 | -27 | 4.629e-07 | [-37, -17] | `P4/shared/data/runs/20261119-182448-p4-r6-code-bge/run-1/bm25.json` |
| 96 | run-json | p4-r6-code-bge:hybrid | 88 | 2 | 13 | 2 | -11 | 0.007385 | [-19, -4] | `P4/shared/data/runs/20261119-182448-p4-r6-code-bge/run-1/hybrid.json` |
| 97 | run-json | p4-r6-code-bge:line-windows+name | 76 | 1 | 24 | 1 | -23 | 1.55e-06 | [-32, -14] | `P4/shared/data/runs/20261119-182448-p4-r6-code-bge/run-1/line-windows+name.json` |
| 98 | run-json | p4-r6-code-bge:small-to-big | 78 | 1 | 22 | 1 | -21 | 5.722e-06 | [-30, -13] | `P4/shared/data/runs/20261119-182448-p4-r6-code-bge/run-1/small-to-big.json` |
| 99 | run-json | p4-r6-6a:6a | 93 | 3 | 9 | 3 | -6 | 0.146 | [-13, +1] | `P4/shared/data/runs/20261119-183218-p4-r6-6a/run-1/6a.json` |
| 100 | run-json | p4-r6-6b:6b | 84 | 3 | 18 | 2 | -15 | 0.00149 | [-24, -7] | `P4/shared/data/runs/20261119-185340-p4-r6-6b/run-1/6b.json` |
| 101 | run-json | p4-r6-6c:6c | 91 | 2 | 10 | 2 | -8 | 0.03857 | [-15, -1] | `P4/shared/data/runs/20261119-190131-p4-r6-6c/run-1/6c.json` |
| 102 | run-json | p4-r6-6a-all:6a-all | 93 | 3 | 9 | 3 | -6 | 0.146 | [-13, +1] | `P4/shared/data/runs/20261120-102335-p4-r6-6a-all/run-1/6a-all.json` |
| 103 | run-json | p4-r6-6c-2k:6c-2k | 91 | 2 | 10 | 2 | -8 | 0.03857 | [-15, -1] | `P4/shared/data/runs/20261120-103016-p4-r6-6c-2k/run-1/6c-2k.json` |
| 104 | run-json | p4-r6-6d-3:6d | 99 | 0 | 0 | 0 | +0 | 1 | [+0, +0] | `P4/shared/data/runs/20261120-103916-p4-r6-6d-3/run-1/6d.json` |
| 105 | run-json | p4-r6-6r1:6r1 | 100 | 3 | 2 | 2 | +1 | 1 | [-3, +6] | `P4/shared/data/runs/20261120-111844-p4-r6-6r1/run-1/6r1.json` |
| 106 | run-json | p4-r6-6r2:6r2 | 102 | 3 | 0 | 2 | +3 | 0.25 | [+0, +7] | `P4/shared/data/runs/20261120-115839-p4-r6-6r2/run-1/6r2.json` |
| 107 | run-json | p4-r7-bge-gate:6-base | 88 | 2 | 13 | 2 | -11 | 0.007385 | [-19, -4] | `P4/shared/data/runs/20261120-152608-p4-r7-bge-gate/run-1/6-base.json` |
| 108 | run-json | p4-r7-bge-gate:6d | 99 | 0 | 0 | 0 | +0 | 1 | [+0, +0] | `P4/shared/data/runs/20261120-152608-p4-r7-bge-gate/run-1/6d.json` |
| 109 | run-json | p4-r7-m1-6d:6d | 98 | 1 | 2 | 1 | -1 | 1 | [-4, +2] | `P4/shared/data/runs/20261120-152608-p4-r7-m1-6d/run-1/6d.json` |
| 110 | run-json | p4-r7-m1-base:6-base | 87 | 1 | 13 | 1 | -12 | 0.001831 | [-19, -5] | `P4/shared/data/runs/20261120-152608-p4-r7-m1-base/run-1/6-base.json` |
| 111 | run-json | p4-lab-gte-6d:gte-6d | 101 | 5 | 3 | 3 | +2 | 0.7266 | [-3, +8] | `P4/shared/data/runs/20261121-082311-p4-lab-gte-6d/run-1/gte-6d.json` |
| 112 | lab-r1 | L1 | 99 | 0 | 0 | 0 | +0 | 1 | [+0, +0] | `P4/shared/data/runs/20261121-135518-p4-lab-l1/run-1/l1.json` |
| 113 | lab-r1 | L2 delta=0.1 | 99 | 0 | 0 | 0 | +0 | 1 | [+0, +0] | `P4/shared/data/runs/20261121-135518-p4-lab-l2/run-1/l2.json` |
| 114 | lab-r1 | L2 delta=0.3 | 99 | 0 | 0 | 0 | +0 | 1 | [+0, +0] | `P4/shared/data/runs/20261121-135518-p4-lab-l2/run-1/l2.json` |
| 115 | lab-r1 | L2 delta=0.7 | 99 | 0 | 0 | 0 | +0 | 1 | [+0, +0] | `P4/shared/data/runs/20261121-135518-p4-lab-l2/run-1/l2.json` |
| 116 | lab-r1 | S1 L1 beta=0.1 ungated | 99 | 2 | 2 | 1 | +0 | 1 | [-4, +4] | `P4/shared/data/runs/20261121-135518-p4-lab-s1/run-1/s1.json` |
| 117 | lab-r1 | T1 beta=0.05 ungated | 98 | 1 | 2 | 1 | -1 | 1 | [-4, +2] | `P4/shared/data/runs/20261121-135518-p4-lab-t1/run-1/t1.json` |
| 118 | lab-r1 | T1 beta=0.1 ungated | 99 | 2 | 2 | 1 | +0 | 1 | [-4, +4] | `P4/shared/data/runs/20261121-135518-p4-lab-t1/run-1/t1.json` |
| 119 | lab-r1 | T1 beta=0.2 ungated | 95 | 2 | 6 | 1 | -4 | 0.2891 | [-10, +1] | `P4/shared/data/runs/20261121-135518-p4-lab-t1/run-1/t1.json` |
| 120 | lab-r1 | T1 beta=0.4 ungated | 89 | 2 | 12 | 1 | -10 | 0.01294 | [-17, -3] | `P4/shared/data/runs/20261121-135518-p4-lab-t1/run-1/t1.json` |
| 121 | lab-r1 | T1 beta=0.05 gated | 98 | 1 | 2 | 1 | -1 | 1 | [-4, +2] | `P4/shared/data/runs/20261121-135518-p4-lab-t1/run-1/t1.json` |
| 122 | lab-r1 | T1 beta=0.1 gated | 98 | 1 | 2 | 1 | -1 | 1 | [-4, +2] | `P4/shared/data/runs/20261121-135518-p4-lab-t1/run-1/t1.json` |
| 123 | lab-r1 | T1 beta=0.2 gated | 96 | 1 | 4 | 1 | -3 | 0.375 | [-7, +1] | `P4/shared/data/runs/20261121-135518-p4-lab-t1/run-1/t1.json` |
| 124 | lab-r1 | T1 beta=0.4 gated | 93 | 1 | 7 | 1 | -6 | 0.07031 | [-11, -1] | `P4/shared/data/runs/20261121-135518-p4-lab-t1/run-1/t1.json` |
| 125 | lab-r1 | s1-gb G-B | 103 | 4 | 0 | 3 | +4 | 0.125 | [+1, +8] | `P4/shared/data/runs/20261121-135518-p4-lab-s1-gb/run-1/s1-gb.json` |
| 126 | lab-r1 | s1-gb S1+G-B | 104 | 6 | 1 | 3 | +5 | 0.125 | [+0, +10] | `P4/shared/data/runs/20261121-135518-p4-lab-s1-gb/run-1/s1-gb.json` |
| 127 | lab-r1 | F1 | 101 | 2 | 0 | 1 | +2 | 0.5 | [+0, +5] | `P4/shared/data/runs/20261121-135640-p4-lab-F1/verdict-dev.json` |
| 128 | lab-r1 | F2 | 101 | 3 | 1 | 2 | +2 | 0.625 | [-2, +6] | `P4/shared/data/runs/20261121-135640-p4-lab-F2/verdict-dev.json` |

## 6. Keep rule (D3)

### 6a. Is "6 fixes, 0 losses, 3 languages, both runs" right for 120 questions?

- **6 fixes, 0 losses: right.** It is exactly the smallest result that an exact two-sided sign test calls p < 0.05 (p = 0.031; 5/0 gives 0.0625; `floor.tsv` row 1). The bar matches what 120 questions can prove.
- **0 losses: stricter than the evidence needs.** 8 fixes with 1 loss (p 0.039) and 10 with 2 (p 0.039) are as strong as 6/0, but the rule refuses them. In hindsight this changed no verdict: no past arm reached 8/1 (the best were 6/1: G-C and S1+G-B; section 5c).
- **3 languages: a sound overfit guard, but tight.** The 21 dev misses are tsx 8, typescript 6, javascript 4, python 3 (`survivors.py` output). Three languages therefore forces fixes among the 7 python or javascript misses.
- **"Both runs": adds no evidence.** Runs are deterministic (section 5a). The clause is worth keeping only as a bug check.
- **Two gaps the rule does not cover.** (1) Answer-key artifacts: R5-python-02, whose alternate answer is already at rank 1 (ADHD-p4-rank-bias.md:136), counts as a "fix" in 31 of 128 arms. (2) Pick-then-test on the same dev set: arms choose 1 of up to 8 variants on dev, then the same dev decides the keep (for example the T1 grid, lt:53-54; the I5 grid, R:156-161).

### 6b. Proposed rule for the NEXT round only (owner approval needed; never applied to past arms)

An arm is kept against `6d` only if all five hold:
1. **Dev sign test.** Exact two-sided sign test on dev strict span-hit@5, p < 0.05. Fixes on the two P6 answer-key questions (`R4-tsx-14`, `R5-python-02`) count 0, but losses on them still count. Bar: 0 losses → 6 fixes; 1 → 8; 2 → 10; 3 → 12.
2. **Spread.** Fixes in at least 2 languages, and no language with more losses than fixes.
3. **One-look confirmation.** After the dev verdict is written down, held-out 40 and GitHub 40 must each be no worse than `6d` (23/40 and 28/40). They are never used to tune.
4. **Determinism.** Run 2 must give 0 dev flips. Any flip makes the arm `BLOCKED (nondeterminism)`, not "keep 6d".
5. **Declared pick.** If an arm has variants, its pick rule and the variant count are fixed before run 1 and printed in the report.

Label, not a keep: an arm is **promising** if it has 0 losses and at least 3 fixes after the P6 discount. A promising arm goes forward as a stack member for the next round.

Why this shape: rule 1 keeps the proven 120-question floor but stops refusing strong results that carry one loss. Rule 3 replaces the 3-language clause as the main overfit guard: gte-6d is the example of a held-out gain (28 vs 23) that a dev-only rule cannot see (swap:133-147). Rules 1 and 5 close the two gaps in 6a.

### 6c. Hindsight table (HINDSIGHT ONLY: no past verdict changes)

Run by `fullscan-scratch/hindsight.py` over all 128 arms. It printed `current keeps: []` and `proposed keeps: []`. Every past arm stays "keep 6d" under both rules, so the proposal moves no goalpost backwards. Eight rows reach the promising label, all of them sibling-window arms (6r2, I9, G-B, s1-gb G-B). Held-out net = arm held-out minus 23; `n/a` = not scored.

| # | arm | dev | fixes / losses | langs | current rule (as run) | fixes after P6 discount | sign p (discounted) | held-out net | proposed rule (HINDSIGHT) | tier | source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 6d 6d saved | 99 | 0 / 0 | 0 | keep 6d | 0 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:145` |
| 2 | I1 contain | 100 | 1 / 0 | 1 | keep 6d | 0 | 1 | 1 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:146` |
| 3 | I2 overlap | 99 | 2 / 2 | 1 | keep 6d | 1 | 1 | 3 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:147` |
| 4 | I3 hard | 87 | 1 / 13 | 1 | keep 6d | 1 | 0.00183 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:148` |
| 5 | I3 soft k=1 | 100 | 1 / 0 | 1 | keep 6d | 1 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:149` |
| 6 | I3 soft k=2 | 98 | 1 / 2 | 1 | keep 6d | 1 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:150` |
| 7 | I3 soft k=4 | 90 | 1 / 10 | 1 | keep 6d | 1 | 0.0117 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:151` |
| 8 | I4 lambda=1 | 98 | 0 / 1 | 0 | keep 6d | 0 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:152` |
| 9 | I4 lambda=2 | 98 | 0 / 1 | 0 | keep 6d | 0 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:153` |
| 10 | I4 lambda=4 | 96 | 0 / 3 | 0 | keep 6d | 0 | 0.25 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:154` |
| 11 | I4 lambda=8 | 91 | 0 / 8 | 0 | keep 6d | 0 | 0.00781 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:155` |
| 12 | I5 A-sum | 78 | 2 / 23 | 1 | keep 6d | 1 | 2.98e-06 | -3 | keep 6d (sign p>=0.05; <2 langs; held-out down or n/a) |  | `reports/P4-r7-replay.md:156` |
| 13 | I5 A-sum-size | 75 | 2 / 26 | 1 | keep 6d | 1 | 4.17e-07 | -3 | keep 6d (sign p>=0.05; <2 langs; held-out down or n/a) |  | `reports/P4-r7-replay.md:157` |
| 14 | I5 A-count | 78 | 2 / 23 | 1 | keep 6d | 1 | 2.98e-06 | -3 | keep 6d (sign p>=0.05; <2 langs; held-out down or n/a) |  | `reports/P4-r7-replay.md:158` |
| 15 | I5 A-first | 84 | 1 / 16 | 1 | keep 6d | 1 | 0.000275 | -2 | keep 6d (sign p>=0.05; <2 langs; held-out down or n/a) |  | `reports/P4-r7-replay.md:159` |
| 16 | I5 B-sum | 85 | 2 / 16 | 1 | keep 6d | 1 | 0.000275 | -1 | keep 6d (sign p>=0.05; <2 langs; held-out down or n/a) |  | `reports/P4-r7-replay.md:160` |
| 17 | I5 B-sum-size | 77 | 0 / 22 | 0 | keep 6d | 0 | 4.77e-07 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:161` |
| 18 | I6 w=0.9 | 101 | 2 / 0 | 2 | keep 6d | 1 | 1 | 1 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:162` |
| 19 | I6 w=0.8 | 98 | 1 / 2 | 1 | keep 6d | 1 | 1 | 1 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:163` |
| 20 | I6 w=0.7 | 97 | 2 / 4 | 2 | keep 6d | 1 | 0.375 | 2 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:164` |
| 21 | I6 w=0.5 | 96 | 3 / 6 | 2 | keep 6d | 2 | 0.289 | 2 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:165` |
| 22 | I7 alpha=0.1 | 99 | 0 / 0 | 0 | keep 6d | 0 | 1 | 1 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:166` |
| 23 | I7 alpha=0.2 | 97 | 1 / 3 | 1 | keep 6d | 1 | 0.625 | 2 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:167` |
| 24 | I7 alpha=0.4 | 97 | 2 / 4 | 2 | keep 6d | 1 | 0.375 | 1 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:168` |
| 25 | I7 alpha=0.8 | 98 | 3 / 4 | 2 | keep 6d | 2 | 0.688 | 2 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:169` |
| 26 | I8 bonus beta=0.05 | 100 | 2 / 1 | 2 | keep 6d | 1 | 1 | 1 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:170` |
| 27 | I8 bonus beta=0.1 | 103 | 5 / 1 | 4 | keep 6d | 4 | 0.375 | 2 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:171` |
| 28 | I8 bonus beta=0.2 | 103 | 6 / 2 | 4 | keep 6d | 5 | 0.453 | 3 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:172` |
| 29 | I8 gated tau=0.25 | 100 | 2 / 1 | 2 | keep 6d | 1 | 1 | 2 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:173` |
| 30 | I8 gated tau=0.5 | 101 | 3 / 1 | 3 | keep 6d | 2 | 1 | 2 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:174` |
| 31 | I8 gated tau=0.75 | 103 | 5 / 1 | 4 | keep 6d | 4 | 0.375 | 2 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:175` |
| 32 | I9 T=1 | 100 | 1 / 0 | 1 | keep 6d | 1 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:176` |
| 33 | I9 T=3 | 101 | 2 / 0 | 2 | keep 6d | 2 | 0.5 | 1 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:177` |
| 34 | I9 T=5 | 101 | 2 / 0 | 2 | keep 6d | 2 | 0.5 | 1 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:178` |
| 35 | I9 T=10 units | 102 | 3 / 0 | 2 | keep 6d | 3 | 0.25 | 1 | keep 6d (sign p>=0.05) | promising | `reports/P4-r7-replay.md:179` |
| 36 | I9 6r2 rule (units of top 10 windows) | 102 | 3 / 0 | 2 | keep 6d | 3 | 0.25 | 1 | keep 6d (sign p>=0.05) | promising | `reports/P4-r7-replay.md:180` |
| 37 | I10 C=3 | 98 | 2 / 3 | 2 | keep 6d | 2 | 1 | 1 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:181` |
| 38 | I10 C=10 | 101 | 6 / 4 | 4 | keep 6d | 5 | 1 | 1 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:182` |
| 39 | I11 V1 split | 102 | 3 / 0 | 2 | keep 6d | 2 | 0.5 | 1 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:183` |
| 40 | I11 V2 comments first | 94 | 0 / 5 | 0 | keep 6d | 0 | 0.0625 | 3 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:184` |
| 41 | I11 V3 both | 99 | 3 / 3 | 2 | keep 6d | 2 | 1 | 3 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:185` |
| 42 | I12 h=0 | 100 | 1 / 0 | 1 | keep 6d | 1 | 1 | 2 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:186` |
| 43 | I12 h=2 | 100 | 2 / 1 | 2 | keep 6d | 2 | 1 | 2 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:187` |
| 44 | I12 h=5 | 98 | 1 / 2 | 1 | keep 6d | 1 | 1 | 2 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:188` |
| 45 | I13 V1 block edge | 100 | 4 / 3 | 3 | keep 6d | 4 | 1 | 3 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:189` |
| 46 | I13 V2 half overlap | 98 | 3 / 4 | 1 | keep 6d | 3 | 1 | 3 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:190` |
| 47 | I13 V3 best run | 98 | 1 / 2 | 1 | keep 6d | 1 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:191` |
| 48 | I13b first line | 99 | 1 / 1 | 1 | keep 6d | 1 | 1 | 1 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:192` |
| 49 | I14 nostop | 100 | 2 / 1 | n/a | keep 6d | 2 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:193` |
| 50 | I15 stem | 99 | 1 / 1 | n/a | keep 6d | 1 | 1 | -1 | keep 6d (sign p>=0.05; <2 langs; held-out down or n/a) |  | `reports/P4-r7-replay.md:194` |
| 51 | I16 path | 98 | 0 / 1 | n/a | keep 6d | 0 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:195` |
| 52 | I17 fused50+BM25top50 | 98 | 0 / 1 | 0 | keep 6d | 0 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:196` |
| 53 | I18 cap=2 | 81 | 1 / 19 | n/a | keep 6d | 1 | 4.01e-05 | -4 | keep 6d (sign p>=0.05; <2 langs; held-out down or n/a) |  | `reports/P4-r7-replay.md:197` |
| 54 | I18 cap=3 | 89 | 1 / 11 | n/a | keep 6d | 1 | 0.00635 | -1 | keep 6d (sign p>=0.05; <2 langs; held-out down or n/a) |  | `reports/P4-r7-replay.md:198` |
| 55 | I18 cap=5 | 92 | 1 / 8 | n/a | keep 6d | 1 | 0.0391 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:199` |
| 56 | I19 hand-added names | 100 | 2 / 1 | n/a | keep 6d | 2 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:200` |
| 57 | I19d script detector | 100 | 2 / 1 | n/a | keep 6d | 2 | 1 | 2 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:201` |
| 58 | I21 V1 callers | 98 | 0 / 1 | n/a | keep 6d | 0 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:202` |
| 59 | I21 V2 tests | 98 | 0 / 1 | n/a | keep 6d | 0 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:203` |
| 60 | I21 V3 both | 99 | 0 / 0 | 0 | keep 6d | 0 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:204` |
| 61 | I22 gamma=0.25 | 98 | 1 / 2 | 1 | keep 6d | 1 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:205` |
| 62 | I22 gamma=0.5 | 97 | 1 / 3 | 1 | keep 6d | 1 | 0.625 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:206` |
| 63 | I22 gamma=1.0 | 96 | 2 / 5 | 2 | keep 6d | 2 | 0.453 | 0 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:207` |
| 64 | I23 lev<=2 | 98 | 0 / 1 | n/a | keep 6d | 0 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:208` |
| 65 | I26 30/15 slices top 3 | 93 | 2 / 8 | 2 | keep 6d | 2 | 0.109 | -3 | keep 6d (sign p>=0.05; held-out down or n/a) |  | `reports/P4-r7-replay.md:209` |
| 66 | I27 tags | 98 | 0 / 1 | n/a | keep 6d | 0 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:210` |
| 67 | G-A +I8 bonus beta=0.1 | 103 | 5 / 1 | 4 | keep 6d | 4 | 0.375 | 2 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:256` |
| 68 | G-A +I3 soft k=1 | 101 | 3 / 1 | 3 | keep 6d | 2 | 1 | 1 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:257` |
| 69 | G-A +I1 | 102 | 4 / 1 | 3 | keep 6d | 3 | 0.625 | 3 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:258` |
| 70 | G-B 6r2 (siblings of the top 10 windows) | 102 | 3 / 0 | 2 | keep 6d | 3 | 0.25 | 1 | keep 6d (sign p>=0.05) | promising | `reports/P4-r7-replay.md:259` |
| 71 | G-B +I9 T=3 | 102 | 3 / 0 | 2 | keep 6d | 3 | 0.25 | 1 | keep 6d (sign p>=0.05) | promising | `reports/P4-r7-replay.md:260` |
| 72 | G-B +I12 h=0 | 102 | 3 / 0 | 2 | keep 6d | 3 | 0.25 | 2 | keep 6d (sign p>=0.05) | promising | `reports/P4-r7-replay.md:261` |
| 73 | G-B +I1 | 103 | 4 / 0 | 3 | keep 6d | 3 | 0.25 | 3 | keep 6d (sign p>=0.05) | promising | `reports/P4-r7-replay.md:262` |
| 74 | G-C I17 alone | 98 | 0 / 1 | 0 | keep 6d | 0 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:263` |
| 75 | G-C +I14 | 100 | 2 / 1 | 1 | keep 6d | 2 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:264` |
| 76 | G-C +I15 | 99 | 2 / 2 | 1 | keep 6d | 2 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:265` |
| 77 | G-C +I16 | 99 | 2 / 2 | 1 | keep 6d | 2 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:266` |
| 78 | G-C +I19 detector | 102 | 4 / 1 | 2 | keep 6d | 4 | 0.375 | 2 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:267` |
| 79 | G-C +I21 V3 both | 102 | 4 / 1 | 2 | keep 6d | 4 | 0.375 | 2 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:268` |
| 80 | G-C +language-name table | 104 | 6 / 1 | 2 | keep 6d | 6 | 0.125 | 2 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:269` |
| 81 | G-S6 I17 alone | 98 | 0 / 1 | 0 | keep 6d | 0 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:270` |
| 82 | G-S6 +I18 cap=5 | 92 | 1 / 8 | 1 | keep 6d | 1 | 0.0391 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:271` |
| 83 | G-S6 +I14 | 92 | 1 / 8 | 1 | keep 6d | 1 | 0.0391 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:272` |
| 84 | G-ALL +I14 | 100 | 2 / 1 | 1 | keep 6d | 2 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:273` |
| 85 | G-ALL +I14+I17 | 100 | 2 / 1 | 1 | keep 6d | 2 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `reports/P4-r7-replay.md:274` |
| 86 | G-ALL +I14+I17+6r2 | 101 | 3 / 1 | 2 | keep 6d | 3 | 0.625 | 1 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:275` |
| 87 | G-ALL +I14+I17+6r2+I8 | 102 | 7 / 4 | 4 | keep 6d | 6 | 0.754 | 4 | keep 6d (sign p>=0.05) |  | `reports/P4-r7-replay.md:276` |
| 88 | p4-r5-arms:baseline | 62 | 1 / 38 | 1 | keep 6d | 1 | 1.46e-10 | n/a | keep 6d (sign p>=0.05; <2 langs; held-out down or n/a) |  | `P4/shared/data/runs/20261119-161930-p4-r5-arms/run-1/baseline.json` |
| 89 | p4-r5-arms:bm25 | 72 | 2 / 29 | 2 | keep 6d | 2 | 4.63e-07 | n/a | keep 6d (sign p>=0.05; held-out down or n/a) |  | `P4/shared/data/runs/20261119-161930-p4-r5-arms/run-1/bm25.json` |
| 90 | p4-r5-arms:hybrid | 88 | 2 / 13 | 2 | keep 6d | 2 | 0.00739 | n/a | keep 6d (sign p>=0.05; held-out down or n/a) |  | `P4/shared/data/runs/20261119-161930-p4-r5-arms/run-1/hybrid.json` |
| 91 | p4-r5-arms:line-windows+name | 76 | 1 / 24 | 1 | keep 6d | 1 | 1.55e-06 | n/a | keep 6d (sign p>=0.05; <2 langs; held-out down or n/a) |  | `P4/shared/data/runs/20261119-161930-p4-r5-arms/run-1/line-windows+name.json` |
| 92 | p4-r5-arms:small-to-big | 78 | 1 / 22 | 1 | keep 6d | 1 | 5.72e-06 | n/a | keep 6d (sign p>=0.05; <2 langs; held-out down or n/a) |  | `P4/shared/data/runs/20261119-161930-p4-r5-arms/run-1/small-to-big.json` |
| 93 | p4-r5-arms:text-splitter-snapped | 75 | 3 / 27 | 3 | keep 6d | 3 | 8.43e-06 | n/a | keep 6d (sign p>=0.05; held-out down or n/a) |  | `P4/shared/data/runs/20261119-161930-p4-r5-arms/run-1/text-splitter-snapped.json` |
| 94 | p4-r6-base:6-base | 88 | 2 / 13 | 2 | keep 6d | 2 | 0.00739 | -4 | keep 6d (sign p>=0.05; held-out down or n/a) |  | `P4/shared/data/runs/20261119-181439-p4-r6-base/run-1/6-base.json` |
| 95 | p4-r6-code-bge:bm25 | 72 | 2 / 29 | 2 | keep 6d | 2 | 4.63e-07 | n/a | keep 6d (sign p>=0.05; held-out down or n/a) |  | `P4/shared/data/runs/20261119-182448-p4-r6-code-bge/run-1/bm25.json` |
| 96 | p4-r6-code-bge:hybrid | 88 | 2 / 13 | 2 | keep 6d | 2 | 0.00739 | n/a | keep 6d (sign p>=0.05; held-out down or n/a) |  | `P4/shared/data/runs/20261119-182448-p4-r6-code-bge/run-1/hybrid.json` |
| 97 | p4-r6-code-bge:line-windows+name | 76 | 1 / 24 | 1 | keep 6d | 1 | 1.55e-06 | n/a | keep 6d (sign p>=0.05; <2 langs; held-out down or n/a) |  | `P4/shared/data/runs/20261119-182448-p4-r6-code-bge/run-1/line-windows+name.json` |
| 98 | p4-r6-code-bge:small-to-big | 78 | 1 / 22 | 1 | keep 6d | 1 | 5.72e-06 | n/a | keep 6d (sign p>=0.05; <2 langs; held-out down or n/a) |  | `P4/shared/data/runs/20261119-182448-p4-r6-code-bge/run-1/small-to-big.json` |
| 99 | p4-r6-6a:6a | 93 | 3 / 9 | 3 | keep 6d | 3 | 0.146 | -3 | keep 6d (sign p>=0.05; held-out down or n/a) |  | `P4/shared/data/runs/20261119-183218-p4-r6-6a/run-1/6a.json` |
| 100 | p4-r6-6b:6b | 84 | 3 / 18 | 2 | keep 6d | 2 | 0.000402 | -2 | keep 6d (sign p>=0.05; held-out down or n/a) |  | `P4/shared/data/runs/20261119-185340-p4-r6-6b/run-1/6b.json` |
| 101 | p4-r6-6c:6c | 91 | 2 / 10 | 2 | keep 6d | 2 | 0.0386 | -2 | keep 6d (sign p>=0.05; held-out down or n/a) |  | `P4/shared/data/runs/20261119-190131-p4-r6-6c/run-1/6c.json` |
| 102 | p4-r6-6a-all:6a-all | 93 | 3 / 9 | 3 | keep 6d | 3 | 0.146 | -2 | keep 6d (sign p>=0.05; held-out down or n/a) |  | `P4/shared/data/runs/20261120-102335-p4-r6-6a-all/run-1/6a-all.json` |
| 103 | p4-r6-6c-2k:6c-2k | 91 | 2 / 10 | 2 | keep 6d | 2 | 0.0386 | -2 | keep 6d (sign p>=0.05; held-out down or n/a) |  | `P4/shared/data/runs/20261120-103016-p4-r6-6c-2k/run-1/6c-2k.json` |
| 104 | p4-r6-6d-3:6d | 99 | 0 / 0 | 0 | keep 6d | 0 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `P4/shared/data/runs/20261120-103916-p4-r6-6d-3/run-1/6d.json` |
| 105 | p4-r6-6r1:6r1 | 100 | 3 / 2 | 2 | keep 6d | 2 | 1 | 1 | keep 6d (sign p>=0.05; <2 langs) |  | `P4/shared/data/runs/20261120-111844-p4-r6-6r1/run-1/6r1.json` |
| 106 | p4-r6-6r2:6r2 | 102 | 3 / 0 | 2 | keep 6d | 3 | 0.25 | 1 | keep 6d (sign p>=0.05) | promising | `P4/shared/data/runs/20261120-115839-p4-r6-6r2/run-1/6r2.json` |
| 107 | p4-r7-bge-gate:6-base | 88 | 2 / 13 | 2 | keep 6d | 2 | 0.00739 | -4 | keep 6d (sign p>=0.05; held-out down or n/a) |  | `P4/shared/data/runs/20261120-152608-p4-r7-bge-gate/run-1/6-base.json` |
| 108 | p4-r7-bge-gate:6d | 99 | 0 / 0 | 0 | keep 6d | 0 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `P4/shared/data/runs/20261120-152608-p4-r7-bge-gate/run-1/6d.json` |
| 109 | p4-r7-m1-6d:6d | 98 | 1 / 2 | 1 | keep 6d | 1 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `P4/shared/data/runs/20261120-152608-p4-r7-m1-6d/run-1/6d.json` |
| 110 | p4-r7-m1-base:6-base | 87 | 1 / 13 | 1 | keep 6d | 1 | 0.00183 | -5 | keep 6d (sign p>=0.05; <2 langs; held-out down or n/a) |  | `P4/shared/data/runs/20261120-152608-p4-r7-m1-base/run-1/6-base.json` |
| 111 | p4-lab-gte-6d:gte-6d | 101 | 5 / 3 | 3 | keep 6d | 4 | 1 | 5 | keep 6d (sign p>=0.05) |  | `P4/shared/data/runs/20261121-082311-p4-lab-gte-6d/run-1/gte-6d.json` |
| 112 | L1 | 99 | 0 / 0 | 0 | keep 6d | 0 | 1 | 1 | keep 6d (sign p>=0.05; <2 langs) |  | `P4/shared/data/runs/20261121-135518-p4-lab-l1/run-1/l1.json` |
| 113 | L2 delta=0.1 | 99 | 0 / 0 | 0 | keep 6d | 0 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `P4/shared/data/runs/20261121-135518-p4-lab-l2/run-1/l2.json` |
| 114 | L2 delta=0.3 | 99 | 0 / 0 | 0 | keep 6d | 0 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `P4/shared/data/runs/20261121-135518-p4-lab-l2/run-1/l2.json` |
| 115 | L2 delta=0.7 | 99 | 0 / 0 | 0 | keep 6d | 0 | 1 | 1 | keep 6d (sign p>=0.05; <2 langs) |  | `P4/shared/data/runs/20261121-135518-p4-lab-l2/run-1/l2.json` |
| 116 | S1 L1 beta=0.1 ungated | 99 | 2 / 2 | 1 | keep 6d | 2 | 1 | 1 | keep 6d (sign p>=0.05; <2 langs) |  | `P4/shared/data/runs/20261121-135518-p4-lab-s1/run-1/s1.json` |
| 117 | T1 beta=0.05 ungated | 98 | 1 / 2 | 1 | keep 6d | 1 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `P4/shared/data/runs/20261121-135518-p4-lab-t1/run-1/t1.json` |
| 118 | T1 beta=0.1 ungated | 99 | 2 / 2 | 1 | keep 6d | 2 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `P4/shared/data/runs/20261121-135518-p4-lab-t1/run-1/t1.json` |
| 119 | T1 beta=0.2 ungated | 95 | 2 / 6 | 1 | keep 6d | 2 | 0.289 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `P4/shared/data/runs/20261121-135518-p4-lab-t1/run-1/t1.json` |
| 120 | T1 beta=0.4 ungated | 89 | 2 / 12 | 1 | keep 6d | 2 | 0.0129 | -1 | keep 6d (sign p>=0.05; <2 langs; held-out down or n/a) |  | `P4/shared/data/runs/20261121-135518-p4-lab-t1/run-1/t1.json` |
| 121 | T1 beta=0.05 gated | 98 | 1 / 2 | 1 | keep 6d | 1 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `P4/shared/data/runs/20261121-135518-p4-lab-t1/run-1/t1.json` |
| 122 | T1 beta=0.1 gated | 98 | 1 / 2 | 1 | keep 6d | 1 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `P4/shared/data/runs/20261121-135518-p4-lab-t1/run-1/t1.json` |
| 123 | T1 beta=0.2 gated | 96 | 1 / 4 | 1 | keep 6d | 1 | 0.375 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `P4/shared/data/runs/20261121-135518-p4-lab-t1/run-1/t1.json` |
| 124 | T1 beta=0.4 gated | 93 | 1 / 7 | 1 | keep 6d | 1 | 0.0703 | -1 | keep 6d (sign p>=0.05; <2 langs; held-out down or n/a) |  | `P4/shared/data/runs/20261121-135518-p4-lab-t1/run-1/t1.json` |
| 125 | s1-gb G-B | 103 | 4 / 0 | 3 | keep 6d | 3 | 0.25 | 3 | keep 6d (sign p>=0.05) | promising | `P4/shared/data/runs/20261121-135518-p4-lab-s1-gb/run-1/s1-gb.json` |
| 126 | s1-gb S1+G-B | 104 | 6 / 1 | 3 | keep 6d | 5 | 0.219 | 2 | keep 6d (sign p>=0.05) |  | `P4/shared/data/runs/20261121-135518-p4-lab-s1-gb/run-1/s1-gb.json` |
| 127 | F1 | 101 | 2 / 0 | 1 | keep 6d | 2 | 0.5 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `P4/shared/data/runs/20261121-135640-p4-lab-F1/verdict-dev.json` |
| 128 | F2 | 101 | 3 / 1 | 2 | keep 6d | 2 | 1 | 0 | keep 6d (sign p>=0.05; <2 langs) |  | `P4/shared/data/runs/20261121-135640-p4-lab-F2/verdict-dev.json` |

## 7. Is 114 reachable? (D1)

Base: `6d` dev 99/120, so 114 needs +15. The 21 dev misses in `runs/20261120-103916-p4-r6-6d-3/run-1/6d.json` are exactly the 21 ids in the problem list (`ADHD-p4-rank-bias.md:131-137`); `fullscan-scratch/reach.py` printed `same set: True`.

### 7a. Per problem type

| problem | dev misses | fixed by any measured arm | fixed by a 0-loss arm | never fixed | best measured ceiling or cap | source |
|---|---|---|---|---|---|---|
| P1 answer not in the 50 (non-locale) | 7 | 3 (R4-python-14, R5-tsx-03, R5-tsx-09) | 2 (R5-tsx-03, R5-tsx-09) | 4: R4-javascript-03, R4-javascript-16, R4-typescript-09 (vague), R5-tsx-01 | `6d` recall@50 109 caps every re-sort (RANK:605). The best measured pool was recall@50 112 (6r2, RANK:911; `s1-gb` G-B, `lab-metrics.out:15`). CodeRankEmbed reaches recall@200 119/120, but RRF kept only 3 of its 4 P1 answers in the 50 (pool:31). | ADHD-p4-rank-bias.md:131 |
| P2 siblings crowd the top 5 | 3 | 3 | 2 (R4-tsx-07 via I11 V1; R5-javascript-08 via I6 w=0.9) | 0 | R4-tsx-04 was fixed only with losses (I8, T1, S1) | :132 |
| P3 more shared words wins | 2 | 2 | 1 (R4-tsx-09: F1, G-B, I11 V1, …) | 0 | R5-javascript-04 was fixed only by r5 baseline and ts-snapped (24-38 losses) | :133 |
| P4 window lacks the question words | 2 | 1 (R4-typescript-10) | 0 | R4-tsx-10 | R4-typescript-10 only with losses (I8, I10, I13b, gte) | :134 |
| P5 locale lookalikes | 4 | 4 | 1 (R5-typescript-10 via 6r2) | 0 | R4-typescript-18, R5-typescript-01 and R5-typescript-07 only with losses (G-C 6/1; 6a 3/9) | :135 |
| P6 answer-key problems | 2 | 1 (R5-python-02) | 1 | R4-tsx-14 (gold span wrong) | R5-python-02 is a key artifact (alternate answer at rank 1); R4-tsx-14 needs a ruler fix, which the repaired set already does: 6d repaired 100 (RANK:638) | :136 |
| P7 name over body | 1 | 1 (R4-python-15, 34 arms) | 0 | 0 | always with losses | :137 |
| P8 near ties | 0 own | n/a | n/a | n/a | amplifier, counted under P2-P7 | :138 |
| P9 idea-made biases | 0 own | n/a | n/a | n/a | blocks adoption: the loss side of every row in section 5c | :139 |
| **total** | **21** | **15** | **7** | **6** | | `reach.py` output |

Per-question detail (every arm that fixed each miss) is in `fullscan-scratch/reach.tsv`.

| problem | dev miss id | arms that fixed it | of them with 0 losses | example arms |
|---|---|---|---|---|
| P1 | R4-python-14 | 2 | 0 | gte 6r2; p4-r5-arms:text-splitter-snapped |
| P1 | R4-javascript-03 | 0 | 0 | none |
| P1 | R4-javascript-16 | 0 | 0 | none |
| P1 | R4-typescript-09 | 0 | 0 | none |
| P1 | R5-tsx-01 | 0 | 0 | none |
| P1 | R5-tsx-03 | 26 | 9 | F1; F2; G-ALL +I14; G-ALL +I14+I17; G-ALL +I14+I17+6r2; G-ALL +I14+I17+6r2+I8 |
| P1 | R5-tsx-09 | 23 | 8 | F2; G-ALL +I14; G-ALL +I14+I17; G-ALL +I14+I17+6r2; G-ALL +I14+I17+6r2+I8; G-B +I9 T=3 |
| P2 | R4-tsx-04 | 14 | 0 | G-A +I8 bonus beta=0.1; G-ALL +I14+I17+6r2+I8; I10 C=10; I10 C=3; I13 V2 half overlap; I8 bonus beta=0.1 |
| P2 | R4-tsx-07 | 9 | 1 | G-A +I1; I10 C=10; I11 V1 split; I11 V3 both; I8 bonus beta=0.2; gte 6r2 |
| P2 | R5-javascript-08 | 31 | 1 | G-A +I1; G-A +I3 soft k=1; G-A +I8 bonus beta=0.1; G-ALL +I14+I17+6r2+I8; G-S6 +I14; G-S6 +I18 cap=5 |
| P3 | R4-tsx-09 | 30 | 7 | F1; G-A +I1; G-A +I3 soft k=1; G-B +I1; G-B +I12 h=0; I11 V1 split |
| P3 | R5-javascript-04 | 2 | 0 | p4-r5-arms:baseline; p4-r5-arms:text-splitter-snapped |
| P4 | R4-typescript-10 | 10 | 0 | G-A +I8 bonus beta=0.1; I10 C=10; I10 C=3; I13b first line; I8 bonus beta=0.1; I8 bonus beta=0.2 |
| P4 | R4-tsx-10 | 0 | 0 | none |
| P5 | R4-typescript-18 | 3 | 0 | G-C +I19 detector; G-C +I21 V3 both; G-C +language-name table |
| P5 | R5-typescript-01 | 3 | 0 | G-C +language-name table; p4-r6-6a-all:6a-all; p4-r6-6a:6a |
| P5 | R5-typescript-07 | 3 | 0 | G-C +I19 detector; G-C +I21 V3 both; G-C +language-name table |
| P5 | R5-typescript-10 | 18 | 10 | G-ALL +I14+I17+6r2; G-ALL +I14+I17+6r2+I8; G-B +I1; G-B +I12 h=0; G-B +I9 T=3; G-B 6r2 (siblings of the top 10 windows) |
| P6 | R4-tsx-14 | 0 | 0 | none |
| P6 | R5-python-02 | 32 | 5 | F2; G-A +I1; G-A +I3 soft k=1; G-A +I8 bonus beta=0.1; G-ALL +I14+I17+6r2+I8; G-B +I1 |
| P7 | R4-python-15 | 35 | 0 | G-A +I8 bonus beta=0.1; G-ALL +I14+I17+6r2+I8; I10 C=10; I11 V3 both; I13 V1 block edge; I13 V3 best run |

### 7b. Gap and mixes

- **Best measured single arm:** 104 (G-C, 6/1, R:269; S1+G-B, 6/1, lt:136), which is 10 short. The best clean arm is 103 (G-B, 4/0, R:262), 11 short. The highest dev ever is 105 (gte + 6r2, 9/3, a secondary row, swap:173), 9 short.
- **Arithmetic ceiling of everything measured:** 99 + 15 ever-fixed = **114 exactly**. Every one of the 15 must land in one stack with 0 losses, because the other 6 misses were never fixed by anything.
- **Best loss-free mix:** the union of the 0-loss fixes is 7 misses (R4-tsx-07, R4-tsx-09, R5-javascript-08, R5-python-02, R5-tsx-03, R5-tsx-09, R5-typescript-10), giving **106 at most**. That is the replay's untested stack 6r2 + I11 V1 + I6 w=0.9 + I1 (R:307). It holds only if the fixes add without new losses, which is `UNPROVEN`: G-ALL stacked 7 fixes and gained 4 losses (R:273-276). One of the 7 (R5-python-02) is a key artifact, so the honest loss-free ceiling is 105.
- **The rest of the way to 114 (8 more):** only the 8 misses that today come with losses can supply it: R4-python-15 (P7), R4-tsx-04 (P2), R5-javascript-04 (P3), R4-typescript-10 (P4), R4-typescript-18, R5-typescript-01 and R5-typescript-07 (P5), and R4-python-14 (P1). All 8 are needed, with no loss.
- **Verdict:** no mix of measured fixes reaches 114. 114 is reachable only in the oracle sense that every fixable miss is fixed once by some arm. A real path needs at least one of: (a) problem-gated arms that keep the 8 lossy fixes without their losses (gating so far did not remove losses: I8 gated 5/1, R:170-175; T1 gated 1/2, lt:130-133); (b) new P1 pool fixes for the 4 never-fixed answers; (c) the owner's ruler call on R4-tsx-14 (RDM:111-120).

## 8. ADHD summary

- **Frames (5 isolated, parallel branches, 6 ideas each, 2 per question):** regulator, competitor trying to break it, inversion, speedrunner, biology (wild). Shared context: `fullscan-scratch/adhd-context.md`.
- **Clusters (30 ideas):**
  - Gate each fix to its problem (per-query trigger, confidence gate, clonal selection, veto merge, language quarantine): 8 ideas. [N6 V5 F8]
  - Selection over 128 arms is the real noise (Bonferroni, null-max shuffle, an alpha budget): 5. [N7 V7 F8]
  - Answer-key floor (P6 discount, error budget, weighted ledger): 4. [N6 V9 F9]
  - Two stages: dev screen, then one held-out look: 4. [N5 V9 F9]
  - Judge the stack, not the strain (consortium, bench): 3. [N5 V6 F6]
  - Fragile-question panel (recurring losers): 3. [N7 V4 F5]
  - Pool 200 questions, or cluster effective-n: 3. [N6 V4 F6]
- **Survivors, checked against the ledger:**
  - ★ P6 discount. It is measured: R5-python-02 is a "fix" in 31 of 128 arms (`survivors.py`). It became rule 1 of 6b.
  - Two-stage confirmation. gte-6d shows a held-out gain that dev cannot see (swap:133-147). It became rule 3 of 6b, as no-regression only, so held-out stays a guard.
  - Declared pick plus a variant count, in place of Bonferroni. 13/0 is above anything reachable (5b). It became rule 5.
  - Problem gating. It survives as the D1 direction only; the gating measured so far did not remove losses (section 7b).
- **Traps:**
  - Language quarantine (keep 6d on typescript). It is built from the dev loss list, so it tunes on dev.
  - Fragile-question loss discount. It forgives losses on exactly the questions most often broken, and the counts mix in weak old stacks (`survivors.py`: R5-typescript-05 lost 41 times).
  - One pooled 200-question test. It spends both guard sets as decision data.
  - Veto merge ("6d's rank 1 must stay"). Losses happen at ranks 4-5 (fragile hits, ADHD-p4-rank-bias.md:108-123), so the veto blocks nothing.
  - File-family effective-n. It is right in principle (B4), but 120 questions cannot measure it.
- `FALLBACK:APPROACH 3 deepen agents → inline deepen against saved files because each survivor had to be checked with arithmetic on run data this lane already held.`
- **Provocation:** make the ruler the next arm. A pre-registered ruler round (fix R4-tsx-14, accept the listed alternates) would move 6d's with-alternates score to 103 (R:20). That shows how much of the gap to 114 is ruler, not ranking.

Limits:
- No verification-ledger row was written, because the brief allows writes only to this report and the scratch folder.
- `Skill("superpowers:verification-before-completion")` is not installed in this session's skill list. `FALLBACK:SKILL verification-before-completion → manual check`: every count in sections 5-7 was re-run from the scratch scripts (exit 0) before this line was written.

NEXT: Owner rules on the section 6b keep rule before any round-2 lane's dev verdict is read.
REPORT COMPLETE

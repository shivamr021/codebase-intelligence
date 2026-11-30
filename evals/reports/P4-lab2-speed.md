# P4 lab round 2: Space reranker speed (lane qf-p4-lab2-speed, 2026-11-21)

Brief: `qf-p4-lab2-speed.md`. Lane folder: `P4/space-speed/` (P4 = `/home/anshu0312/personal/ai-feature-lab/p4-chunking`).

## 0. Experiment proposal (pre-registered 2026-11-21 16:30, before any measured run) and the dev verdict

Approval: the owner's go counts as approval (`qf-p4-lab-common.md:40`; owner note 8: "Ok, we can try all approaches to lessen the time and get the answer.").

- Claim if it holds: variant X reranks 50 pieces per question N times faster than its model's V0 on a 2-vCPU layout, with 0 dev losses vs that V0.
- Tier: 0 (probe for a ship decision the owner makes later), plus the lab's own two-timings and two-runs rules.
- Hypothesis H1: at least one variant per model is faster than V0 at 2 threads with 0 dev losses.
- Null H0: no variant is both faster (ratio-clean) and loss-free; then V0 stays and the gap is reported.
- Unit of analysis: one question (50 pieces) for answers; one timed step (one process, one layout) for speed.
- Experiment folder: `P4/space-speed/experiment/20261121-105657-lab2-speed` (`new_run_dir.py` exit 0, `logs/new_run_dir.out`).
- Stimulus gate: one manifest per variant vs V0, 12 manifests, each changes only its declared channel; `stimulus_diff.py` exit 0 for 12/12 (`logs/stimulus_diff.out`).

### Variants (one change each vs that model's V0)

| id | change | jina-6d (fastembed, `.venv-app`) | gte (`rerankers/.venv` torch; ONNX rows in lane `.venv`) |
|---|---|---|---|
| V0 | none: current path, batch 4 | ONNX fp32, pool off, cap 1024 | torch fp32, cap 8192 (round-1 path) |
| V1 | batches sorted by input length within each question | yes | yes |
| V2 | ONNX int8, `quantize_dynamic(QInt8)` | int8 file loaded through fastembed `specific_model_path` (same tokenizer, fit, batch) | optimum export, then int8; extra check row `X-fp32onnx` (the export alone) separates export error from quantisation error |
| V3 | bf16 | skipped: fastembed runs an ONNX fp32 graph on onnxruntime; there is no bf16 switch on that path, and a bf16 ONNX graph would be a second change (new file, new runtime kernels) | `model.to(bfloat16)` |
| V4 | token cap per input | 512 only (V0 already caps at 1024) | 512 and 1024 |
| V5 | rerank only the fusion top 20, keep 21-50 in fusion order | re-sort of V0 scores | re-sort of V0 scores |
| V6 | only the fusion top 30 enter the reranker | re-sort of V0 scores | re-sort of V0 scores |

### Speed measure
- Sample: `data/sample-timing-<model>.json`, 10 length bands (deciles of all 10,000 pairs by the tokens the model reads), 6 pairs per band = 60 pairs, grouped by question (jina 3 questions, gte 4), seed 20261121 (`sample.py`).
- s/query = sample seconds / 60 x 50. Model load and one warm-up pair are outside the timed seconds.
- Layouts: 8 threads on `0-7`; 2 threads on `0,16` (one core, two hyper-threads) and on `0,1` (two cores).
- Every timed step: `flock P4/.lab-timing.lock` + `systemd-run --scope -p AllowedCPUs=<set> -p MemoryMax=12G -p MemorySwapMax=0` (`run_step.sh`). The process refuses to time unless `/proc/locks` shows the lock held by its own ancestor (`marks.require_lock`).
- Busy check after the lock: `/proc/stat` twice 5 s apart over CPUs 0-7,16-23; over 10% → re-read every 60 s up to 20 min, then `VOID-LOAD`. Scope `cpu.pressure` `some avg10` over 5 at the end → `VOID-LOAD`. Two timings per row; ratio over 1.15 → `NOISY`.
- Schedule: interleaved, never arm-blocked. Timing 1 of every row, then timing 2 of every row; inside each pass, layouts are taken in turn per variant.
- ISA: bf16 and int8 rows are labelled `lab ISA`. Torch rows gte V0 and V3 are timed once more at `0,1` with `ONEDNN_MAX_CPU_ISA=AVX2` (2 timings). onnxruntime int8 rows say `needs VNNI for this speed`.
- V5 and V6 speed: V0 measured s/pair x 20 or 30 pairs (brief), no new timing.

### Answer measure
- Dev strict span-hit@5 on all 120 dev questions; fixes and losses vs that model's V0 (jina V0 = replay cache `scores-70ee21e7ff95.jsonl`, 99/120; gte V0 = `scores-gte-6d-4d192fe85064.jsonl`, 101/120).
- V1: 500-pair seeded dev sample (`data/sample-dev500.json`); full dev re-score only if max abs diff vs V0 is over 1e-4.
- V2, V3: full dev re-score (6,000 pairs), untimed, CPUs 8-15,24-31; run 2 = a fresh process re-scoring dev500; runs match at max abs diff ≤ 1e-4.
- V4: re-score only the dev pieces longer than the cap; run 2 re-scores them again in a fresh process.
- Column "max abs diff vs V0" on dev500 for every row (V5, V6: 0 by construction).
- Safe = 0 dev losses vs its V0 and its run 2 matches. Best safe pick = fastest safe row at 2 threads (`0,1`, the less pessimistic Space twin; `0,16` shown beside it). Best combo = up to 2 safe variants, timed and scored like a single row, never guessed.
- Held-out and GitHub are not scored here: the brief (line 33) asks for dev answer rows only. The guard against overfit is that no variant is tuned on answers; a speed variant passes only by matching V0.
- Not in scope: Qwen (Qwen lane), any quality change; the keep rule vs `6d` does not apply to speed rows.

### Dev verdict (written before any held-out or GitHub number; none are read in this lane)
- H1 holds for both models; H0 is rejected (section 5b, `data/answers-plan.json`, `data/speed-20261121-163449.json`).
- jina: the only safe variant is V1 (sorted batches), 1.33x faster at `0,1` with 0 dev losses.
- gte: safe singles are V1, V3, V4-512 and V4-1024; the best measured combo is V1+V3 (sorted batches + bf16), 3.3x faster at `0,1` with 0 dev losses.
- The gte bf16 speed holds only on a CPU with bf16 instructions; with AVX2 only it is 2.6x slower than V0 (section 5b).
- Unsafe (dev losses): int8 for both models, jina V4-512, V5 and V6 for both models.

Deviations from this proposal are in `experiment/20261121-105657-lab2-speed/DEVIATIONS.tsv` (5 rows, `ledger.py add`), repeated where they matter below.

## 1. Result
- Changed: new lane `P4/space-speed/`; 1090 non-test lines, 316 test lines; nothing outside the lane was edited.
- Verified: 37 tests pass, exit 0 (`logs/final-tests.out`); 27/27 mutations caught (`logs/mutate.out:28`); gate PASS (`logs/gate.out:5`).
- Blocker: none; the Space CPU's bf16 support is unknown, so the gte pick is ISA-conditional (UNPROVEN on the Space).
- Next: read `/proc/cpuinfo` flags on the Space; pick gte V1+V3 if bf16 shows, else V1+V4-512.

Line count: `wc -l` over marks.py, variants.py, sample.py, jobs.py, answers.py, tables.py, prepare.py, mutate.py, run_step.sh, drive_timed.sh, drive_timed2.sh, drive_untimed.sh and drill.sh gives 1090 total; `test_speed.py` is 316. This is over the ~500-line limit (`qf-p4-lab-common.md:50`). Nothing is left to build. The bulk is `jobs.py` (335 lines: three venvs, five variant parts, the timed-step refusals, resume and heartbeat).

## 2. Setup

### Models and files
- jina-6d: `jinaai/jina-reranker-v2-base-multilingual`, revision `9cfeff2df7d40d1b78e75e5e9cebec92a99813c9`, fp32 `model.onnx` sha256 `0ef3f7978f7bc52360864d74edc1a0e03d159af770a7767c4d5943496e616012`; fastembed 0.9.1, onnxruntime 1.32.0, batch 4, memory pool off, cap 1024 (`answers.py:17-19`).
- gte: `Alibaba-NLP/gte-reranker-modernbert-base`, revision `f7481e6055501a30fb19d090657df9ec1f79ab2c`, weight sha256 `13c533d902d6a48fa97375c6856c3e60854f9228ea760e3fc18ebde057e0cf31`; torch 2.9.1+cpu, transformers 4.57.6, tokenizers 0.22.2, batch 4, raw logit, cap 8192 (`answers.py:20-24`).
- int8 files (`prepare.py`, `data/pins.json`): jina int8 `8cd8c1ab45d7b782b4739f88c46e46ee42c0fd442dda72374627d7d3e36a38c4`; gte ONNX fp32 export `f117d31c7a86add5a7d47f669b5b31797f763ae5dd457cde5f8c9c7827bf91f8`; gte int8 `ec31ba0d322c4ad20997008fb034ee9f9a2e8fa857451f397e13eefd9addd6d4`. Method: `quantize_dynamic(weight_type=QInt8)`, defaults otherwise; optimum 2.1.0, optimum-onnx 0.1.0, onnx 1.23.2. Sizes: gte 599 MB → 151 MB; jina int8 279 MB.
- The export alone is faithful: gte `X-fp32onnx` vs V0 on gate50 has a max abs diff of 1.49e-06 (`logs/answers-table.out:10`). So the int8 error comes from quantisation, not export.
- Card quotes (scoring formula, licence) are the same as round 1 and were not re-read here: UNPROVEN in this lane. No model was downloaded in this lane, so no new card applies.
- Import hashes: 16 files in `logs/imports.sha256` (shared/rerank.py, retrieval.py, bm25.py, rerankers/scoring.py, scorecache.py, evallane.py, build_pairs.py, pairs.jsonl, pools.json, both V0 caches, …). `sha256sum -c` re-run at the end gave 16 of 16 `OK`. shared/*.py hashes equal round 1's.
- Lane venv `.venv`: Python 3.11.17, used only for the gte ONNX rows (`logs/setup-venv.log`). jina rows use `.venv-app`, gte torch rows use `rerankers/.venv`; nothing was installed into either.
- Lab CPU: AMD Ryzen 9 9950X3D, flags include `avx2 avx512f avx_vnni avx512_bf16 avx512_vnni` (`/proc/cpuinfo`). Every bf16 and int8 speed below is a "lab ISA" number.
- Network: every manifest and log records `network_calls` 0 (socket guard in `jobs.py`, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`).

### Fallbacks (each stated where it happened)
- FALLBACK:TOOL `systemd-run AllowedCPUs` → `taskset -c` inside the scope, because the user manager (`user@1000.service`) has only the `cpu memory pids` controllers. With `AllowedCPUs=0,16` the process still saw `Cpus_allowed_list 0-31`; adding `taskset -c 0,16` gave `0,16` (`logs/cpuset-evidence.txt:4-6`). Every timed step now refuses unless its CPU set equals the asked one (`marks.require_cpus`, `jobs.py:212`); each manifest records `cpus_allowed` (seen: `0-7`, `0,16`, `0-1` only).
- **Warning to the orchestrator and other lanes:** on this machine `AllowedCPUs` alone pins nothing. Any earlier "pinned 2-vCPU" timing or Space projection that relied on it ran on all 32 CPUs.
- FALLBACK:SKILL `evaluate-rag` → plain tables from `answers.py`, because the skill is not installed in this session.
- FALLBACK:SAMPLE trial sample (common rule 4: 1% by length + the 64 longest inputs) → the 60-pair, 10-band timing sample at `0,1` / 2 threads plus full-dev untimed runs for memory, because this lane times reranking only. The 6,000-pair dev runs include the longest dev inputs.

### Run safety
- Trial sized like the Space: the `0,1` and `0,16` rows of section 5b are 2-thread runs under `MemoryMax=12G` (LANE CAP, stricter than 16G) with swap off.
- Peak RSS: at most 2,281 MB in any timed step and 2,427 MB in any untimed run (`PEAK rss_mb` lines in run logs). Every row fits 16 GB with over 13 GB to spare; nothing is near the "not deployable" mark.
- No `WAITING-MEM` line was written in any run log (`rg -c WAITING-MEM`: no hit).
- Projections are in section 5b (Space at 2 threads, lab at 8 threads, both with a 20% margin).
- Power-cut drill: PASS (`logs/drill.out`). gte V2 on gate50 was killed with `kill -9` after `PROGRESS done=5`. The resume skipped the torn line (`cache: skipped torn last line 7`), kept 5 cached and rescored 45. The result equals an uninterrupted run (A 50, B 50, same keys, max abs diff 0.0). Trial folder: `runs/20261121-163637-p4-lab-trial-lab2-speed-drill`, never scored.
- Crash rule applied once: jina V2 full-dev run 1 wrote all 6,000 rows and `DONE`, but its `.exit` held 2. It was renamed `.crash` and redone (exit 0). The redo equals the crash copy exactly (6,000 pairs, max abs diff 0.0), and the crash copy is not used as evidence. The cause of exit 2 is unknown: the user journal shows no scope failure or OOM. Recorded here, not chased.
- Stopped driver: the first per-step timed driver (`drive_timed.sh`) was stopped by me while its second step waited on the lock. No timing came from the stopped step; its log is `jina-V0/logs/0_16-t1.log.stopped`. `drive_timed2.sh` took over (DEVIATIONS row 3).
- Smoke folder `runs/20261121-162809-p4-lab-trial-lab2-speed-smoke` holds one pre-taskset timing (unpinned, 0-31) and a refused no-lock run (exit 1). It is a trial folder and is never scored.

### Timing lock
- 78 timed steps over 39 rows, each step under `flock P4/.lab-timing.lock` held by its own ancestor (`marks.require_lock`, `jobs.py:211`).
- Lock wait: 72.4 min in total, up to 1,204 s for one step (`lock_wait_s` in the manifests). It is excluded from BLOCKED time by the brief.
- Start busy: at most 9.36% (limit 10). End pressure `some avg10`: at most 1.26 (limit 5). No VOID-LOAD mark.

## 3. Gate
- PASS (`logs/gate.out`). The lane's V0 re-score on the gate50 sample vs the saved V0 caches: jina max abs diff 0, gte 1.43e-06, both under 1e-4 and not flat.
- The lane's re-sort matches the 6d code path (`evallane.resort` → `shared/rerank.py`) for 120 of 120 dev questions on both models.
- Dev reproduces: jina 99/120 (saved 99), gte 101/120 (saved 101).
- Experiment gates: `new_run_dir.py` exit 0 (`logs/new_run_dir.out`); `stimulus_diff.py` exit 0 for 12 of 12 manifests (`logs/stimulus_diff.out`).

## 4. Arms
- Scope: speed variants with dev answer rows only (brief line 33). Not computed in this lane: with-alternates, held-out, GitHub, unit-hit@5, near@10, recall@50 and per-language hit@5. The keep rule vs `6d` does not apply; "safe" (0 dev losses vs its own V0, run 2 matches) replaces it.
- Per-arm answers, flips and 2-run match are in the Answer table (5b). Speed at 2 and 8 threads is in the Speed table (5b). Peak RSS is in both.

Flip table (dev, vs that model's V0; `data/answers-plan.json` `fixes_losses_detail`):

| arm | fixes (V0 miss → hit) | losses (V0 hit → miss) |
|---|---|---|
| jina V2 | R5-javascript-08 | R4-javascript-17, R4-typescript-12, R5-typescript-08 |
| jina V4-512 | - | R4-python-10 |
| jina V5 | R5-javascript-08, R5-python-02 | R4-python-12, R5-javascript-06, R5-python-04 |
| jina V6 | R5-javascript-08 | R4-tsx-15 |
| gte V2 | R5-javascript-04 | R4-tsx-02, R4-typescript-10, R4-typescript-19, R5-javascript-05, R5-javascript-07 |
| gte V5 | R4-typescript-12, R5-javascript-08 | R4-python-12, R4-tsx-07, R4-tsx-09, R4-typescript-10, R5-python-04 |
| gte V6 | R4-typescript-12, R5-javascript-08 | R4-typescript-10 |
| every other row | - | - |

Tried and learned:
- V1 (sorted batches): free speed on both models (1.3x), because less padding means less compute. fp32 scores move at most 3.84e-06.
- V2 (int8): 1.7x (jina) and 3.4x (gte) faster at `0,1`, but scores move by up to 1.0 (jina) and 1.97 (gte), costing 3 and 5 dev questions. Not safe as a drop-in.
- V3 (bf16, gte): 2.4x faster at `0,1` with 0 losses, but only with avx512_bf16. Forcing AVX2 makes it 3.6x slower than V0 (105.81 vs 29.49 s/q).
- V4 caps: jina at 512 loses 1 question for a small gain (1.09x at `0,1`). gte at 512 is safe but only 1.04x faster. gte at 1024 changes 1 pair and gains nothing.
- V5 and V6: the reranker is needed below the fusion top 20 and top 30; both lose dev questions on both models.
- Batch-mates matter for int8 and bf16. The same pairs scored in different batches move by 0.418 (jina V2), 0.699 (gte V2) and 0.066 (gte V3). The same batches give 0.0. A Space must keep batch 4 per question to match these dev numbers.

## 5. Summary table (dev only, per brief; s/query = mean of the 2 timings at `0,1`)

| arm | dev | losses | peak RSS MB | s/query 2 threads (`0,1`) | verdict |
|---|---|---|---|---|---|
| jina V0 | 99 | - | 2281 | 12.81 | baseline |
| jina V1 | 99 | 0 | 2195 | 9.66 | **safe, pick** |
| jina V2 int8 | 97 | 3 | 1413 | 7.43 (re-time) | unsafe |
| jina V4-512 | 98 | 1 | 2229 | 11.76 | unsafe |
| jina V5 / V6 | 98 / 99 | 3 / 1 | 2281 | 5.12 / 7.69 (derived) | unsafe |
| gte V0 | 101 | - | 1106 | 28.54 | baseline |
| gte V1 | 101 | 0 | 1113 | 21.92 | safe |
| gte V2 int8 | 97 | 5 | 1297 | 8.42 | unsafe |
| gte V3 bf16 | 101 | 0 | 1316 | 11.86 (lab ISA) | safe, best single |
| gte V4-512 / V4-1024 | 101 / 101 | 0 / 0 | 1098 / 1107 | 27.43 / 29.97 | safe, little or no gain |
| gte V5 / V6 | 98 / 102 | 5 / 1 | 1106 | 11.41 / 17.12 (derived) | unsafe |
| gte V1+V3 | 101 | 0 | 1317 | 8.59 (lab ISA) | **safe, combo pick if bf16** |
| gte V1+V4-512 | 101 | 0 | 1103 | 20.16 | safe, combo pick without bf16 |

## 5b. Speed, answers, picks, projection

### Speed table
Source: `tables.py speed 20261121-163449` → `data/speed-20261121-163449.json` and `data/speed-table.md`; re-times from `tables.py speed <ts-retime>` (`logs/ts-retime.txt`).
- s/query = 60-pair timed seconds / 60 x 50.
- Layouts: `0-7` = 8 threads; `0_16` = 2 threads on one core's two hyper-threads; `0_1` = 2 threads on two cores; `-AVX2` = `ONEDNN_MAX_CPU_ISA=AVX2`.
- V5 and V6 rows are derived (V0 s/pair x 20 or x 30), not timed.
- Min for 200 q uses the faster timing.

| model | variant | layout | s/q t1 | s/q t2 | ratio | marks | peak RSS MB | min for 200 q |
|---|---|---|---|---|---|---|---|---|
| jina | V0 | 0-7 | 5.31 | 5.30 | 1.003 | - | 2281 | 17.7 |
| jina | V0 | 0_16 | 23.24 | 22.38 | 1.038 | - | 2251 | 74.6 |
| jina | V0 | 0_1 | 13.21 | 12.41 | 1.065 | - | 2271 | 41.4 |
| jina | V1 | 0-7 | 4.44 | 4.39 | 1.011 | - | 2208 | 14.6 |
| jina | V1 | 0_16 | 17.05 | 17.26 | 1.012 | - | 2210 | 56.8 |
| jina | V1 | 0_1 | 9.64 | 9.67 | 1.003 | - | 2195 | 32.1 |
| jina | V2 | 0-7 | 4.61 | 4.77 | 1.035 | - | 1435 | 15.4 |
| jina | V2 | 0_16 | 10.46 | 10.72 | 1.025 | - | 1410 | 34.9 |
| jina | V2 | 0_1 | 7.39 | 9.95 | 1.346 | NOISY | 1413 | 24.6 |
| jina | V2 re-time | 0-7 | 4.90 | 5.03 | 1.027 | - | 1405 | 16.3 |
| jina | V2 re-time | 0_16 | 10.59 | 10.59 | 1.000 | - | 1424 | 35.3 |
| jina | V2 re-time | 0_1 | 7.46 | 7.40 | 1.009 | - | 1405 | 24.7 |
| jina | V3 | - | skipped | | | | | |
| jina | V4-512 | 0-7 | 5.51 | 5.27 | 1.045 | - | 2212 | 17.6 |
| jina | V4-512 | 0_16 | 20.66 | 20.83 | 1.008 | - | 2214 | 68.9 |
| jina | V4-512 | 0_1 | 11.86 | 11.66 | 1.017 | - | 2229 | 38.9 |
| jina | V5 (derived) | 0-7 / 0_16 / 0_1 | 2.12 / 9.29 / 5.29 | 2.12 / 8.95 / 4.96 | as V0 | - | 2281 | 7.1 / 29.8 / 16.5 |
| jina | V6 (derived) | 0-7 / 0_16 / 0_1 | 3.19 / 13.94 / 7.93 | 3.18 / 13.43 / 7.45 | as V0 | - | 2281 | 10.6 / 44.8 / 24.8 |
| gte | V0 | 0-7 | 8.59 | 8.82 | 1.027 | - | 1106 | 28.6 |
| gte | V0 | 0_16 | 47.64 | 47.19 | 1.010 | - | 1108 | 157.3 |
| gte | V0 | 0_1 | 28.86 | 28.21 | 1.023 | - | 1106 | 94.0 |
| gte | V0 | 0_1-AVX2 | 29.18 | 29.80 | 1.021 | - | 1106 | 97.3 |
| gte | V1 | 0-7 | 6.41 | 6.73 | 1.050 | - | 1113 | 21.4 |
| gte | V1 | 0_16 | 35.73 | 36.44 | 1.020 | - | 1114 | 119.1 |
| gte | V1 | 0_1 | 21.65 | 22.18 | 1.024 | - | 1113 | 72.2 |
| gte | V2 | 0-7 | 4.91 | 4.60 | 1.068 | - | 1287 | 15.3 |
| gte | V2 | 0_16 | 13.30 | 14.13 | 1.062 | - | 1276 | 44.3 |
| gte | V2 | 0_1 | 8.52 | 8.32 | 1.024 | - | 1297 | 27.7 |
| gte | V3 | 0-7 | 3.42 | 3.80 | 1.111 | - | 1317 | 11.4 |
| gte | V3 | 0_16 | 20.19 | 20.79 | 1.030 | - | 1318 | 67.3 |
| gte | V3 | 0_1 | 11.53 | 12.19 | 1.058 | - | 1316 | 38.4 |
| gte | V3 | 0_1-AVX2 | 102.76 | 108.85 | 1.059 | - | 1316 | 342.5 |
| gte | V4-512 | 0-7 | 7.82 | 8.49 | 1.086 | - | 1099 | 26.1 |
| gte | V4-512 | 0_16 | 44.57 | 46.24 | 1.037 | - | 1098 | 148.6 |
| gte | V4-512 | 0_1 | 26.81 | 28.04 | 1.046 | - | 1098 | 89.4 |
| gte | V4-1024 | 0-7 | 8.58 | 8.73 | 1.017 | - | 1107 | 28.6 |
| gte | V4-1024 | 0_16 | 47.83 | 49.91 | 1.044 | - | 1107 | 159.4 |
| gte | V4-1024 | 0_1 | 29.12 | 30.81 | 1.058 | - | 1107 | 97.1 |
| gte | V5 (derived) | 0-7 / 0_16 / 0_1 / 0_1-AVX2 | 3.44 / 19.05 / 11.54 / 11.67 | 3.53 / 18.87 / 11.28 / 11.92 | as V0 | - | 1106 | 11.5 / 62.9 / 37.6 / 38.9 |
| gte | V6 (derived) | 0-7 / 0_16 / 0_1 / 0_1-AVX2 | 5.15 / 28.58 / 17.31 / 17.51 | 5.29 / 28.31 / 16.93 / 17.88 | as V0 | - | 1106 | 17.2 / 94.4 / 56.4 / 58.4 |
| gte | V1+V3 | 0-7 | 2.76 | 3.34 | 1.210 | NOISY | 1317 | 9.2 |
| gte | V1+V3 | 0_16 | 15.45 | 14.74 | 1.048 | - | 1316 | 49.1 |
| gte | V1+V3 | 0_1 | 8.65 | 8.52 | 1.015 | - | 1317 | 28.4 |
| gte | V1+V3 | 0_1-AVX2 | 76.23 | 78.82 | 1.034 | - | 1316 | 254.1 |
| gte | V1+V3 re-time | 0-7 | 2.60 | 2.57 | 1.011 | - | 1317 | 8.6 |
| gte | V1+V3 re-time | 0_16 | 14.77 | 14.98 | 1.014 | - | 1316 | 49.2 |
| gte | V1+V3 re-time | 0_1 | 8.67 | 8.77 | 1.011 | - | 1316 | 28.9 |
| gte | V1+V4-512 | 0-7 | 6.22 | 6.22 | 1.000 | - | 1103 | 20.7 |
| gte | V1+V4-512 | 0_16 | 33.79 | 33.88 | 1.003 | - | 1099 | 112.6 |
| gte | V1+V4-512 | 0_1 | 20.16 | 20.16 | 1.000 | - | 1103 | 67.2 |

- jina V3 is skipped: fastembed runs an ONNX fp32 graph on onnxruntime with no bf16 switch. A bf16 ONNX graph would be a second change (new file, new kernels), not "V3 only".
- Hyper-threads vs cores: every row is 1.4x to 1.9x slower on `0,16` than on `0,1`. Which twin the Space is, is UNPROVEN.
- Not AVX2-timed: gte V1+V4-512 (fp32). gte V0 fp32 shows AVX2 costs about 3% (29.49 vs 28.54 mean), so V1+V4-512 is expected near its lab number. That is an inference, UNPROVEN.
- int8 rows need VNNI for this speed (the lab has `avx512_vnni`, `avx_vnni`); they are unsafe anyway.

### Answer table
Source: `answers.py table --plan data/plan.json`, exit 0 (`logs/answers-table.out`, `data/answers-plan.json`). Dev strict span-hit@5 on all 120 dev questions.
- Fixes and losses are vs that model's V0 (jina 99, gte 101).
- "dev500 diff" is the max abs diff vs V0 on the 500-pair seeded sample (`data/sample-dev500.json`, seed 20261121).
- "run 2" is the max abs diff of a fresh-process re-score against run 1 on the same pairs.

| model | variant | dev | fixes | losses | dev500 diff vs V0 | pairs re-scored | run 2 diff (pairs) | run 2 match |
|---|---|---|---|---|---|---|---|---|
| jina | V0 | 99 | 0 | 0 | 0 | 0 | - | - |
| jina | V1 | 99 | 0 | 0 | 0 | 500 (dev500 ≤ 1e-4 → no full re-score) | - | - |
| jina | V2 | 97 | 1 | 3 | 1.01 | 6000 | 0.0 (6000) | yes |
| jina | V4-512 | 98 | 0 | 1 | 1.51 | 2408 | 0.0 (2408) | yes |
| jina | V5 | 98 | 2 | 3 | 0 | 0 | - | - |
| jina | V6 | 99 | 1 | 1 | 0 | 0 | - | - |
| gte | V0 | 101 | 0 | 0 | 0 | 0 | - | - |
| gte | V1 | 101 | 0 | 0 | 3.84e-06 | 500 (dev500 ≤ 1e-4 → no full re-score) | - | - |
| gte | X-fp32onnx (check) | 101 | 0 | 0 | 1.49e-06 | 50 | - | - |
| gte | V2 | 97 | 1 | 5 | 1.97 | 6000 | 0.0 (6000) | yes |
| gte | V3 | 101 | 0 | 0 | 0.0758 | 6000 | 0.0 (6000) | yes |
| gte | V4-512 | 101 | 0 | 0 | 0.42 | 1821 | 0.0 (1821) | yes |
| gte | V4-1024 | 101 | 0 | 0 | 0 | 1 | 0.0 (1) | yes |
| gte | V5 | 98 | 2 | 5 | 0 | 0 | - | - |
| gte | V6 | 102 | 2 | 1 | 0 | 0 | - | - |
| gte | V1+V3 | 101 | 0 | 0 | 0.0799 | 6000 | 0.0 (6000) | yes |
| gte | V1+V4-512 | 101 | 0 | 0 | 0.42 | 6000 | 3.84e-06 (500) | yes |

- Batch-mate check (dev500 re-scored in a fresh process, so the pairs sit in other batches): jina V2 0.418, gte V2 0.699, gte V3 0.066 (`run2_batchmates` in `data/answers-plan.json`). This is why run 2 for those rows is a full-dev re-score (DEVIATIONS row 2).
- V1 rows re-score only dev500. By the pre-registered rule, a diff ≤ 1e-4 means no full re-score, so their dev count is V0's scores with dev500 laid over.
- V4 rows lay the re-scored over-cap pieces over V0 scores. Pieces at or under the cap are unchanged by construction.
- gte V4-512 and V3 keep every dev answer, but their scores do move (0.42 and 0.076). 0 dev losses does not prove 0 held-out losses, and held-out is not scored here (brief line 33).

### Picks
- jina, best safe single: **V1** (sorted batches), 9.66 s/q at `0,1` vs V0 12.81 (1.33x); 17.16 vs 22.81 at `0,16` (1.33x).
- jina, best combo: none. jina has one safe variant (V1); every other jina variant loses dev questions, so no 2-variant safe combo exists.
- gte, best safe single: **V3** (bf16), 11.86 s/q at `0,1` vs V0 28.54 (2.41x). This is lab ISA only; at AVX2 it is 105.81, which is 3.6x slower than V0.
- gte, best measured combo: **V1+V3**, 8.59 s/q at `0,1` (3.32x) and 15.10 at `0,16` (3.14x), 0 losses, run 2 match 0.0. At AVX2 it is 77.53 (2.6x slower than V0).
- gte without bf16: **V1+V4-512**, 20.16 s/q at `0,1` (1.42x) and 33.84 at `0,16` (1.40x), 0 losses, fp32 only.

### Projection: Space minutes for 200 questions (mean of the 2 timings, x 1.2 margin in brackets)

| pick | `0,1` (two cores) | `0,16` (one core, two hyper-threads) | lab 8 threads `0-7` |
|---|---|---|---|
| jina V0 | 42.7 (51.2) | 76.0 (91.2) | 17.7 (21.2) |
| jina V1 | 32.2 (38.6) | 57.2 (68.6) | 14.7 (17.7) |
| gte V0 | 95.1 (114.1) | 158.1 (189.7) | 29.0 (34.8) |
| gte V1+V3 (needs bf16) | 28.6 (34.3); re-time 29.1 (34.9) | 50.3 (60.4); re-time 49.6 (59.5) | re-time 8.6 (10.3); first row NOISY |
| gte V1+V3 without bf16 (AVX2) | 258.4 (310.1) | not timed | - |
| gte V1+V4-512 | 67.2 (80.6) | 112.8 (135.4) | 20.7 (24.8) |

- Memory: every pick peaks at 1.1-2.3 GB RSS, far under the Space's 16 GB.
- These are reranker minutes only, on the lab CPU at Space thread counts. The Space CPU model and its clock are UNPROVEN, so treat the numbers as a ranking of variants, not a Space promise.

## 6. Test Rigor Check
Command: `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider` in `P4/space-speed/` → `37 passed in 5.79s`, exit 0 (`logs/final-tests.out`).

Group counts (from the brief's speed-lane design; 20 test functions, 37 nodes):
- Middle: 12 functions, 18 nodes.
- Edge: 4 functions, 11 nodes.
- Bad: 4 functions, 8 nodes.
- The common file's keep-rule edges (5 fixes, 6 fixes in 2 languages, …) do not apply: this lane has no keep rule vs `6d`. Its "safe" rule is covered by `test_middle_fixes_and_losses_vs_v0` and the gate tests.

Every test but one was written alone, run alone and seen red before its code; test 6 went red in the same run as test 5 (a one-at-a-time slip). First red lines are in `logs/tdd.log` and the full output in `logs/red-NN.out`.

| # | test (node id `test_speed.py::<name>`) | group | break it catches | first red line |
|---|---|---|---|---|
| 1 | test_edge_ratio_noisy_cut_at_1_15 [4] | edge | NOISY off by one at 1.15 or wrong constant | `ModuleNotFoundError: No module named 'marks'` |
| 2 | test_edge_pressure_void_load_cut_at_5 [3] | edge | wrong pressure line or cut at exactly 5 | `ImportError: cannot import name 'pressure_marks'` |
| 3 | test_edge_top20_keeps_21_to_50_in_fusion_order | edge | V5 re-sorts all 50 or breaks ties against fusion order | `ModuleNotFoundError: No module named 'variants'` |
| 4 | test_edge_band_sample_equal_per_band_grouped_by_question [3] | edge | sample not equal per band or not grouped by question | `ModuleNotFoundError: No module named 'sample'` |
| 5 | test_bad_timing_without_lock_is_refused [3] | bad | timing without the lock, or a lock held by a stranger | `ImportError: cannot import name 'Refused'` |
| 6 | test_bad_lock_held_by_our_flock_parent_is_accepted | bad | real flock parent refused (device or ancestor bug) | red in the same run as test 5, not alone: `ImportError ... 'Refused'` (`logs/red-05.out:53`) |
| 7 | test_bad_cache_with_other_settings_is_never_reused [2] | bad | cache reused under other settings | `ImportError: cannot import name 'SettingsMismatch'` |
| 8 | test_middle_cache_with_same_settings_is_read_both_formats | middle | header format misread | `assert read_scores(jina, JINA_ST) == {...}` |
| 9 | test_bad_constant_scorer_fails_gate [2] | bad | a flat scorer passes the gate | `ImportError: cannot import name 'gate'` |
| 10 | test_middle_gate_passes_within_1e_4_and_reports_max_diff | middle | mean diff used, or diff not reported | `KeyError: 'pairs'` |
| 11 | test_middle_v1_sorted_batches_return_scores_in_input_order | middle | V1 scores left in sorted order | `ImportError: cannot import name 'SortedScorer'` |
| 12 | test_middle_v4_cap_picks_only_longer_pieces_and_overlays_their_scores | middle | pieces at the cap re-scored, or overlay wrong | `ImportError: cannot import name 'cap_rescore_set'` |
| 13 | test_middle_fixes_and_losses_vs_v0 | middle | fixes and losses swapped | `ImportError: cannot import name 'fixes_losses'` |
| 14 | test_middle_v6_pool_30_drops_31_to_50 | middle | V6 keeps 31-50 | passed first (code written with test 3); break proof with keep_tail ignored: `AssertionError: assert (50 == 30)` |
| 15 | test_middle_speed_row_from_two_timings | middle | s/pair shown as s/query, lower RSS kept | `ImportError: cannot import name 'speed_row'` |
| 16 | test_middle_busy_percent_of_timed_cpus_only | middle | iowait counted busy, other CPUs counted | `ImportError: cannot import name 'busy_percent'` |
| 17 | test_middle_v2_onnx_scorer_on_a_real_session | middle | graph fed inputs it lacks, cap ignored | `ImportError: cannot import name 'OnnxPairScorer'` |
| 18 | test_middle_v3_bf16_scores_differ_slightly_from_fp32 | middle | V3 silently runs fp32 | `ImportError: cannot import name 'torch_gte'` |
| 19 | test_middle_lock_device_comes_from_the_mount [3] | middle | btrfs st_dev used instead of the mount device | `ImportError: cannot import name 'mount_dev'` |
| 20 | test_middle_timed_step_requires_the_asked_cpu_set [5] | middle | a wider CPU set accepted (the AllowedCPUs bug) | `ImportError: cannot import name 'require_cpus'` |

- Tests 17 and 18 use a tiny ONNX graph built with `onnx.helper` and a tiny random `ModernBertConfig`. No real model is loaded in any unit test.

Mutation check: `.venv/bin/python -B mutate.py` → `mutations 27 caught 27`, exit 0 (`logs/mutate.out`). Each mutation goes into a temp copy; the originals are never changed.

| file | mutation | caught by |
|---|---|---|
| marks.py | NOISY at exactly 1.15; wrong NOISY constant | test 1 |
| marks.py | reads the `full` pressure line; VOID-LOAD at exactly 5 | test 2 |
| marks.py | lock held by any process counts; lock device ignored | test 5 |
| marks.py | iowait counted as busy | test 16 |
| marks.py | lower peak RSS kept; s/pair reported as s/query | test 15 |
| marks.py | wider CPU set accepted | test 20 |
| marks.py | first mount wins; mount prefix not on a folder boundary | test 19 |
| variants.py | V5 re-sorts all 50 | tests 3, 14 |
| variants.py | ties broken against fusion order | test 3 |
| variants.py | V6 keeps 31-50 | test 14 |
| variants.py | cache settings never checked | test 7 |
| variants.py | constant scorer passes the gate | test 9 |
| variants.py | gate uses the mean diff | test 10 |
| variants.py | V1 scores left in sorted order; V1 sorts longest first | test 11 |
| variants.py | V4 re-scores pieces of exactly the cap | test 12 |
| variants.py | fixes counted as losses | test 13 |
| variants.py | ONNX fed inputs the graph lacks; V4 cap ignored on the ONNX path | test 17 |
| variants.py | V3 runs fp32 | test 18 |
| sample.py | sample not grouped by question; whole questions, not equal per band | test 4 |

The exact failing test names per mutation are in `logs/mutate.out:1-27`.

## 7. Gap to 114
- No speed pick changes a dev answer: jina V1 stays at 99/120 (gap 15) and gte V1+V3 or V1+V4-512 at 101/120 (gap 13).
- These arms touch none of the P1-P9 ranking problems (`reports/ADHD-p4-rank-bias.md` section 4). They only make the current answers cheaper, which makes room on the Space for a quality arm (e.g. gte at 28.6 min per 200 questions instead of 95.1).
- gte V6 gives 102/120 (+2, −1), but it has a loss, so it is not safe. It hints that the fusion order below rank 30 helps more than gte does on some questions. Worth a quality lane, not a speed pick.

Notes:
- Before writing this report I overwrote an existing file at this path without looking at it first; its earlier content is unknown.
- Lock contention with the Qwen and gte-f2 lanes cost 72.4 min of waiting; that time is not counted as BLOCKED time.

NEXT: On the Space, run `rg -o 'avx512_bf16|amx_bf16' /proc/cpuinfo | sort -u`; any hit → gte V1+V3, none → V1+V4-512.
REPORT COMPLETE

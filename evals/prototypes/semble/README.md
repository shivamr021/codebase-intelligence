# Semble (prototype)

## What it shows

This prototype measures one public code search tool, Semble ([MinishLab/semble](https://github.com/MinishLab/semble) at commit `a1ba6c18a4b0a58a3d1a15217d64bc92678d1d9d`, version 0.7.3), on our 5 pinned repos and all 200 questions. It scores Semble with our own hit rule, so its number sits next to our saved 6d result.

- One Semble index per repo, and each question searches only its own repo. This matches our stack (`shared/retrieval.py:955-968`).
- Semble runs with every default: code only, model `minishlab/potion-code-16M-v2`, 750-character pieces, its own reranking.
- A hit is `is_hit` from `shared/retrieval.py:136-139`: right repo, right file, and one shared line with the answer.
- Our side is never rerun. `score.py` reads the saved `run-1/6d.json` and `run-1/6-base.json`.

## Setup

```bash
cd semble/
uv venv --python 3.11
uv pip install "git+https://github.com/MinishLab/semble@a1ba6c18a4b0a58a3d1a15217d64bc92678d1d9d"
HF_HOME=$PWD/hf .venv/bin/python -c "from huggingface_hub import snapshot_download; snapshot_download('minishlab/potion-code-16M-v2')"
```

The last line downloads the model one time into `semble/hf/`, revision `e9d2a44ca6a05ac6685f3b23709ea57eb7352d5b`. `requirements.txt` pins every package (`uv pip freeze`). After this step every run is offline (`HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, and a socket audit hook that counts and refuses any network call).

## Run

```bash
cd ..   # p4-chunking/
.venv-app/bin/python -I -B semble/score.py baseline                 # must print 99/23/28, exit 0
semble/run.sh semble/out/logs/trial.log 2 space -- trial            # 2 CPUs, largest repo, 20 questions
semble/run.sh semble/out/logs/full.log 8 -- full                    # all 200 questions
.venv-app/bin/python -I -B semble/score.py report "$PWD/semble/out/results-df687fc49fa9.jsonl"
```

`run.sh` runs each process under `systemd-run --user --scope -p MemoryMax=16G -p MemorySwapMax=0`. It writes `<log>.pid`, `PROGRESS` lines and `<log>.exit` for `code-models/lane_probe.py`. Results go to `out/results-<fp12>.jsonl`, one line per question, and a rerun resumes from that file.

## Result

| 80 untuned questions (GitHub 40 + held-out 40) | shared-line hit@5 |
|---|---|
| Semble | 24/80 (30%) |
| Ours 6d | 51/80 (64%) |
| Ours 6-base | 43/80 (54%) |

- On all 200 questions, Semble gets 70 and ours 6d gets 150.
- Semble often finds the right file (file hit@5: 30, 24 and 92 of 40, 40 and 120), but a different piece of it.
- Semble returns about half as much code in its top 5 (median 93 lines against our 180).
- The whole run takes 8.8 s and peaks at 336 MB.

Full tables: `out/tables.md`. Report: `/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/P4-semble.md`.

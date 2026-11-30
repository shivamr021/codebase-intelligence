#!/usr/bin/env bash
cd /home/anshu0312/personal/ai-feature-lab/p4-chunking
PY="/home/anshu0312/personal/ai-feature-lab/p4-chunking/rerankers/.venv/bin/python -B /home/anshu0312/personal/ai-feature-lab/p4-chunking/gte-f2/speed.py time"
T="python3 -B /home/anshu0312/personal/ai-feature-lab/p4-chunking/gte-f2/timed.py"
for rep in 1 2; do
  $T "8t-cpus0-7-rep$rep" 0-7 8 /home/anshu0312/personal/ai-feature-lab/p4-chunking/gte-f2/logs/speed.jsonl -- /home/anshu0312/personal/ai-feature-lab/p4-chunking/rerankers/.venv/bin/python -B /home/anshu0312/personal/ai-feature-lab/p4-chunking/gte-f2/speed.py time --threads 8
  $T "2t-ht-pair-cpus0,16-rep$rep" 0,16 2 /home/anshu0312/personal/ai-feature-lab/p4-chunking/gte-f2/logs/speed.jsonl -- /home/anshu0312/personal/ai-feature-lab/p4-chunking/rerankers/.venv/bin/python -B /home/anshu0312/personal/ai-feature-lab/p4-chunking/gte-f2/speed.py time --threads 2
  $T "2t-two-cores-cpus0,1-rep$rep" 0,1 2 /home/anshu0312/personal/ai-feature-lab/p4-chunking/gte-f2/logs/speed.jsonl -- /home/anshu0312/personal/ai-feature-lab/p4-chunking/rerankers/.venv/bin/python -B /home/anshu0312/personal/ai-feature-lab/p4-chunking/gte-f2/speed.py time --threads 2
done
ONEDNN_MAX_CPU_ISA=AVX2 $T "2t-two-cores-cpus0,1-AVX2" 0,1 2 /home/anshu0312/personal/ai-feature-lab/p4-chunking/gte-f2/logs/speed.jsonl -- /home/anshu0312/personal/ai-feature-lab/p4-chunking/rerankers/.venv/bin/python -B /home/anshu0312/personal/ai-feature-lab/p4-chunking/gte-f2/speed.py time --threads 2
echo done > /home/anshu0312/personal/ai-feature-lab/p4-chunking/gte-f2/logs/speed.exit

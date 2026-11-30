#!/usr/bin/env bash
# Timed step (qf-p4-lab2-common.md CPU rules): take the shared lab timing lock, check that CPUs
# 0-7,16-23 are under 10% busy (/proc/stat twice, 5 s apart; re-read every 60 s up to 20 min, else
# VOID-LOAD), check MemAvailable >= 20 GB, then run under a 16G cap with no swap, pinned by taskset.
# The command itself reads its scope's cpu.pressure at the end (run2.py bench).
# Usage: timed.sh <log> <cpus> <threads> <isa: native|avx2> <command...>   -> <log>, <log>.exit, <log>.manifest.json
set -u
log=$1; cpus=$2; th=$3; isa=$4; shift 4
LOCK=/home/anshu0312/personal/ai-feature-lab/p4-chunking/.lab-timing.lock
finish() { rc=$?; echo "$rc" > "$log.exit.tmp"; sync "$log.exit.tmp"; mv "$log.exit.tmp" "$log.exit"; }
trap finish EXIT
busy() {  # busy percent of CPUs 0-7,16-23 over 5 s
  snap() { awk '/^cpu[0-9]+ /{n=substr($1,4)+0; if (n<8 || (n>=16 && n<24)) {t=0; for(i=2;i<=NF;i++) t+=$i; tot+=t; idle+=$5+$6}} END {print tot, idle}' /proc/stat; }
  read -r t1 i1 < <(snap); sleep 5; read -r t2 i2 < <(snap)
  awk -v t="$((t2 - t1))" -v i="$((i2 - i1))" 'BEGIN {printf "%.1f", 100 * (t - i) / t}'
}
t0=$(date +%s)
exec 9>"$LOCK"; flock 9
wait_s=$(( $(date +%s) - t0 )); void=false
for i in $(seq 0 20); do
  b=$(busy)
  awk -v b="$b" 'BEGIN {exit !(b <= 10)}' && break
  echo "BUSY cpus=0-7,16-23 pct=$b ts=$(date +%s)" >> "$log"
  if [ "$i" -eq 20 ]; then void=true; break; fi
  sleep 60
done
avail=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
if [ "$avail" -lt $((20 * 1024 * 1024)) ]; then echo "WAITING-MEM avail_mb=$((avail / 1024)) ts=$(date +%s)" >> "$log"; exit 98; fi
env=(OMP_NUM_THREADS=$th MKL_NUM_THREADS=$th HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 R7_LOG=$log TOKENIZERS_PARALLELISM=false)
[ "$isa" = avx2 ] && env+=(ONEDNN_MAX_CPU_ISA=AVX2 MKL_ENABLE_INSTRUCTIONS=AVX2 ATEN_CPU_CAPABILITY=avx2)
start=$(date +%s)
systemd-run --user --scope --quiet --unit="qwen-r2-timed-$start-$$" -p AllowedCPUs="$cpus" -p MemoryMax=16G -p MemorySwapMax=0 \
  env "${env[@]}" taskset -c "$cpus" "$@" >> "$log" 2>&1  # AllowedCPUs alone pins nothing: no cpuset in the user manager
rc=$?
printf '{"lock_wait_s": %s, "busy_pct_start": %s, "void_load_start": %s, "cpus": "%s", "threads": %s, "isa": "%s", "mem_avail_mb": %s, "wall_s": %s, "rc": %s}\n' \
  "$wait_s" "$b" "$void" "$cpus" "$th" "$isa" "$((avail / 1024))" "$(( $(date +%s) - start ))" "$rc" > "$log.manifest.json"
exit $rc

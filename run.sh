#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c SHA256SUMS
bash scripts/build.sh
out="results/$(date +%Y%m%d-%H%M%S)"
case "${1:-full}" in
 quick) options=(--members 1 --reps 1 --threads 2);;
 scaling) options=(--members 1 --reps 5 --threads 1 2 4 7);;
 full) options=(--members 16 --reps 3 --threads "${THREADS:-4}");;
 *) echo 'Use bash run.sh quick, scaling or full'; exit 1;;
esac
echo "Running $out. Repetition 0 is an excluded warm-up. M may take several minutes."
python3 scripts/bench.py "${options[@]}" --out "$out"
bash scripts/check.sh "$out"
python3 scripts/summarize.py "$out"
cat "$out/summary.csv"
echo "PASS. Report and raw evidence are in $out"
if command -v explorer.exe >/dev/null; then (cd "$out" && explorer.exe .) || true; fi

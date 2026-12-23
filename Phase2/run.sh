#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mode=${1:-demo}
case "$mode" in
 demo|matrix|full) backend=cpu ;;
 gpu|gpu-full) backend=gpu ;;
 all) backend=all ;;
 *) echo 'Use demo, matrix, full, gpu, gpu-full or all'; exit 2 ;;
esac
mkdir -p results
out=$(mktemp -d "results/$mode-XXXXXXXX")
echo "Run folder $out"
{
  g++ --version | sed -n '1p'
  if [[ $backend != gpu ]]; then mpirun --version | sed -n '1p'; fi
  if [[ $backend != cpu ]]; then nvcc --version; nvidia-smi; fi
  bash build.sh "$backend"
  python3 -u tests/verify.py "$mode" "$out"
} 2>&1 | tee "$out/checks.txt"
python3 tests/view.py "$out"
echo "Open $out/demo.html"

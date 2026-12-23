#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p bin results
export OMP_TOOL_LIBRARIES="${OMP_TOOL_LIBRARIES:-/usr/lib/llvm-19/lib/libarcher.so}"
test -r "$OMP_TOOL_LIBRARIES"
export TSAN_OPTIONS=ignore_noninstrumented_modules=1:halt_on_error=1
export ARCHER_OPTIONS=verbose=1
export OMP_NUM_THREADS=4
for name in tests/unit.cpp src/openmp.cpp; do
  clang++-19 -O1 -g -std=c++17 -fsanitize=thread -fopenmp "$name" -o bin/race
  if [[ $name == tests/* ]]; then bin/race; else bin/race S 1 results/race; fi
done
echo "PASS Archer + ThreadSanitizer"

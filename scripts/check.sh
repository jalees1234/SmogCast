#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
out="${1:?provide a completed benchmark directory}"
{
g++ -std=c++17 -O3 tests/unit.cpp -o bin/unit
bin/unit
g++ -std=c++17 -O3 -fopenmp tests/unit.cpp -o bin/unit-omp
OMP_NUM_THREADS=4 bin/unit-omp
python3 tests/reference.py "$out"
} | tee "$out/checks.txt"

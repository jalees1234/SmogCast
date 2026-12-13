#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p bin
flags=(-std=c++17 -O3 -ffp-contract=off -Wall -Wextra -Wpedantic)
g++ "${flags[@]}" src/serial.cpp -o bin/serial
g++ "${flags[@]}" -fopenmp src/openmp.cpp -o bin/openmp

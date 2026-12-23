#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p bin
sha256sum -c inputs.sha256
flags=(-std=c++17 -O3 -ffp-contract=off -Wall -Wextra -Wpedantic)
g++ "${flags[@]}" src/serial.cpp -o bin/serial
g++ "${flags[@]}" tests/unit.cpp -o bin/unit
if [[ ${1:-cpu} != gpu ]]; then
  g++ "${flags[@]}" -fopenmp src/openmp.cpp -o bin/openmp
  g++ "${flags[@]}" -fopenmp tests/unit.cpp -o bin/unit-omp
  mpicxx "${flags[@]}" src/mpi.cpp -o bin/mpi
fi
if [[ ${1:-cpu} != cpu ]]; then
  nvcc -std=c++17 -O3 --fmad=false -arch="${CUDA_ARCH:-native}" src/cuda.cu -o bin/cuda
fi

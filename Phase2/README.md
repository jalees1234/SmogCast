# SmogCast · CC425 Phase 2

Open Overview.html for both suites. The user ran the GPU notebook on a Tesla T4. All 12 CUDA trials passed. Run python3 tests/audit.py from Phase2 to cross-check the archived hashes, reported errors and timings. See evidence/audit.txt. The numerical comparisons were performed by tests/verify.py during execution. See Verification.pdf, evidence/ and the Roman Urdu walkthrough in START-HERE.md. All commands below run in Phase2 on Linux or WSL Ubuntu as a regular user. The repository root retains Phase 1. Use the scripts in this directory for Phase 2.

## Reproduce

    sudo apt update
    sudo apt install -y build-essential python3 openmpi-bin libopenmpi-dev
    bash run.sh demo
    bash run.sh full

Demo builds from source, verifies file hashes, runs analytic tests, runs S with 16 paths, one serial and repeated four-thread and four-rank checks, then checks an independent recurrence. Full adds both tiers, negative tests, uneven work and nonuniform data. Allow several minutes. Use bash run.sh matrix for a shorter CPU suite without M16. The expected rejection tests deliberately emit errors for missing hours and zero members. Each subprocess has a 300-second watchdog. Increase it with LIMIT=900 bash run.sh full on slow machines. Use a local filesystem with about 500 MB free. Logs, matrix.csv, serial outputs and demo.html go to a fresh results directory. Demo also keeps parallel CSVs. Full deletes matching duplicates after comparison. Open the generated HTML in a browser. The CPU suite comes from an assistant Linux environment. The early driver error in evidence/cuda-build.txt is preserved as history. The successful GPU run is archived under evidence/gpu/ with its own serial timings. Compare timings only within the same host.

## GPU and diagnostic runs

Use a reserved NVIDIA GPU with a working driver, nvidia-smi, compatible host compiler and nvcc supporting -arch=native. On systems without native detection, set CUDA_ARCH to the device target. Only the GPU modes need CUDA. GPU-only modes run serial and CUDA without MPI. The all mode needs both.

    bash run.sh gpu
    bash run.sh gpu-full
    bash run.sh all

The first skips M16. gpu-full includes it. all compares all backends. No CPU emulation or silent skip. If the driver check or CUDA tests fail, keep the log and resolve the failure. Optional NVIDIA Compute Sanitizer checks after GPU build follow.

    compute-sanitizer --error-exitcode 1 --tool memcheck bin/cuda S 1 results/memcheck
    compute-sanitizer --error-exitcode 1 --tool racecheck bin/cuda S 1 results/racecheck

For OpenMP use LLVM 19 with libomp, Archer and the Clang sanitizer runtime. On Debian 13 these packages are clang-19 libomp-19-dev libclang-rt-19-dev. Confirm the Archer banner in stderr. For other installs adjust the executable name and OMP_TOOL_LIBRARIES. The preliminary GNU runtime diagnostic is included for transparency.

    bash race.sh
    g++ -g -O1 -fopenmp tests/unit.cpp -o bin/hg
    OMP_NUM_THREADS=3 valgrind --tool=helgrind bin/hg

## Individual runs after bash build.sh

    bin/serial S 5 results/base
    OMP_NUM_THREADS=4 bin/openmp S 5 results/omp
    mpirun --oversubscribe -np 4 bin/mpi S 5 results/distributed
    diff -qr results/base results/distributed

An empty diff means all files agree. For MPI each rank must see the same working directory and inputs. Use Open MPI. The flag allows oversubscription for correctness checks. A failed rank aborts the communicator. Workers print half-open path ranges to stderr. The final CSV line is tier, members, workers, setup, stencil, reduction, output, total seconds. MPI reports rank 0 and includes final communication in output. Launch, finalization and verification are outside it. Avoid inferring speedup from these tests.

## Interpretation and provenance

Phase 1 source and archived SHA-256 references come from https://github.com/jalees1234/SmogCast at 382d5ddd3eccbaa05e791a2477cc4bf7422ccaf7. The Phase 1 ZIP has rounded wind components. This directory fixes the input to the same Kaggle series at repository precision. See data/SOURCES.md for attribution, limitations and the Apache license. The holdout file is excluded from computation. Fixed inputs require no random seed. Do not resave CSVs with Excel. Numerical references are internal. The default 3 by 3 zones, uniform population, zero local source, zero decay and eastern PM proxy are modeling assumptions. For a spatial test pass a wind path, then a CSV containing zone,population,source_per_s in southwest-first row-major order, then decay per second. Historical frequencies are not calibrated probabilities.

The assignment is CC425 CCP-1 Fall 2026 by Muhammad Asim Butt. Libraries and tools include the C++17 and Python standard libraries, GCC libgomp, Open MPI, NVIDIA CUDA Runtime, LLVM Archer and ThreadSanitizer. No external solver is used.

## AI disclosure and pending approvals

ChatGPT was asked to audit the Phase 1 ZIP and GitHub project, correct discrepancies, implement Phase 2 including MPI and CUDA, create automated tests and a demo, run verification and draft documentation. ChatGPT generated code and text. The Phase 1 disclosure also applies. The written brief permits disclosed explanation and debugging and specifies instructor synthetic inputs. Obtain explicit instructor approval for these broader uses or independently implement the required work under the permitted rules and use the official inputs. Do not present generated contributions as individual student work. Each member should review, test, explain and log their own changes. Verify team size with the instructor because the Phase 1 log lists three people and the brief says four to five.

# SmogCast
CC425 Parallel and Distributed Computing CCP Fall 2026

## SmogCast Phase 1 disclosure
The team asked ChatGPT for data preparation, implementation of serial C++ and OpenMP, tests, debugging and report generation. ChatGPT generated the initial code and report. Local Ubuntu runs supply the measurements in docs/SmogCast-Phase1.pdf and evidence/. See PHASE1.md for build commands, input assumptions and citations. Earlier sample timings are excluded from the team results.

## Phase 2 review build
Start with [the Roman Urdu walkthrough](Phase2/START-HERE.md), [build and test instructions](Phase2/README.md) and [verification report](Phase2/Verification.pdf). Run the following from this repository root.

    bash Phase2/run.sh demo

The Phase2 folder is self-contained. The root scripts are retained for historical Phase 1 reproduction. ChatGPT was asked to audit Phase 1, implement Phase 2, test the code and prepare documentation. It generated code, tests, reports and evidence in an assistant environment. Course approval for AI generation and the Kaggle input substitution remains unconfirmed. The CPU tests passed. The user supplied a successful Tesla T4 run with 12 CUDA trials and seven same-host serial baselines. See [the combined dashboard](Phase2/Overview.html) and [GPU log](Phase2/evidence/gpu/checks.txt). Keep actual student commits and reviews in the existing repository.

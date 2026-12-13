# SmogCast | CC425 Phase 1
Muhammad Jalees F2023266408 · Aimen Rauf F2023266446 · Muhammad Usman Danial F2023266622

## AI disclosure and contributions
We asked ChatGPT to interpret the CCP, help locate and validate real Kaggle inputs, generate the serial and OpenMP implementations, write verification and profiling scripts, prepare the report and provide WSL setup instructions. The initial code and report are AI-generated. The included example timings were measured in the assistant’s Linux environment. Track actual team review, changes, debugging, independent tests and local results in the weekly log and Git history. Each person commits only their own work. Keep this disclosure in the repository README and update it for further help.

## Ubuntu 24.04
Run in the project root. Dependencies are bash, GNU coreutils, g++ with libgomp, git and Python 3.10+ standard library. No network downloads or pip packages needed once these are installed.

    bash run.sh quick
    bash run.sh full
    bash run.sh scaling

Quick uses one path and two threads, one timed trial. Full uses 16 paths, one warm-up then three measured trials per binary on both S and M. To change the default four threads use THREADS=2 bash run.sh full. Scaling uses one path and 1, 2, 4, 7 workers including uneven row partitions. Record oversubscription if applicable. Close heavy applications, keep power settings fixed, avoid concurrent benchmarks. Each run creates its own results directory and attempts to open it under WSL. Use Phase1.html in a browser and Print → Save as PDF, A4, disable browser headers. Submit the full run with scaling evidence separately.

For a manual build and individual forecast use

    bash scripts/build.sh
    bin/serial S 1 results/serialS data/first48.csv
    OMP_NUM_THREADS=4 bin/openmp S 1 results/parallelS data/first48.csv
    bin/serial M 16 results/serialM
    OMP_NUM_THREADS=4 bin/openmp M 16 results/parallelM

Use distinct output directories. Individual binaries print tier,members,threads,setup,stencil,reductions,output,total (seconds). The automated runner repeats cases in fixed order. Hashing is outside the timer. Each mode reuses the same output path across trials. Only matching duplicates are removed after all measured comparisons. On failure retain the directory, capture stderr and diagnose before re-running. Run tests/reference.py only after all timing trials finish. The oracle reads the retained serial files. Serial and OpenMP share a stencil, so matching each other alone would miss a shared error.

## Data and interpretation
See data/SOURCES.md for the original Kaggle URL, licence and transformations. Its scope note described the earlier data-only stage. Added two extracts of the very same dataset.csv (SHA256 as in that file). Filter time = 2023-12-19T13:00 for initial.csv and the next 48 hourly values up to 2023-12-21T13:00 for holdout.csv. Only time and pm2_5 were retained and renamed time_utc and pm25_ug_m3. The scoring script alone uses the holdout. Open-Meteo data are model estimates. No synthetic environmental observations are presented as measured data.

These 16 distinct historical windows are used as equally weighted forcing scenarios from one later common initial state. They are not contemporaneous meteorological ensemble forecasts. No actual crop-burning influx, spatial emission inventories, district masks or population raster were supplied. The eastern ghost cell takes the historical city PM only for winds from the east. All other edges use zero gradient. Baseline source and decay are zero. These explicit assumptions leave the default field invariant in y. Tied hotspots may line up at the southern edge. They are numerical rankings, not real locations.

For a separate experiment with documented external data use
    bin/serial S 16 results/geo data/lahore_768.csv my_grid.csv 0
The spatial CSV must have header zone,population,source_per_s and N² rows ordered west to east then south to north. Use IDs 1–9, aggregate nonnegative population weights and concentration increments per second. The last argument is a nonnegative loss rate per second. A dash instead of a filename selects the default geometry. Default independent checks and report assumptions are specific to the default run.

## Files to review
- src/serial.cpp and src/openmp.cpp select the build mode. src/run.hpp orchestrates timing and output. src/input.hpp enforces input checks. src/stencil.hpp updates the two fields. src/statistics.hpp reduces row-private arrays with a fixed merge order.
- stats.csv has 9 equal test regions plus region 0 (whole field) for each path and hour. Weighted equals area mean under unit weights. Zero population gives NA. hotspots.csv uses zero-based x,y with the origin at the southwest. center.csv averages the central four cells.
- map.csv holds exact probability fractions. Divide n_gt150 and n_gt250 by members. Each time index 1–48 has 120 × 120 entries. M averages each 4 × 4 block before testing strict exceedance. S uses single cells.
- timings.csv contains raw trials. summary.csv, checks.txt, machine.txt and hashes document the measurements. forecast_check.csv evaluates skill separately from numerical correctness.
- Tests use analytic constants and gradients as mathematical checks only. No unit-test fixture enters forecast runs. The serial oracle uses a separate 1D formulation valid for the default uniform-row case. Hotspot tie positions are unit tested and serial/parallel outputs compared byte for byte.

## Sources
CC425 CCP-1 Fall 2026, Muhammad Asim Butt, SmogCast formula, rubric and instructor updates as reported by the team. Kaggle and Open-Meteo sources in data/SOURCES.md. C++ standard library, GCC and GNU OpenMP https://gcc.gnu.org/onlinedocs/libgomp/ and Python standard library https://docs.python.org/3/library/. No other teams’ code is included.

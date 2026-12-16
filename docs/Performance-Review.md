# OpenMP Performance Analysis

**Project:** SmogCast – 48-Hour Lahore Smog Forecast  
**Member:** Muhammad Usman Danial  
**Registration:** F2023266622  
**Course:** Parallel and Distributed Computing

## 1. Objective

The objective of this experiment is to evaluate the performance of the OpenMP implementation against the serial implementation for S and M grid sizes.

The experiment also investigates how changing the number of OpenMP threads affects execution time, speedup and parallel efficiency.

## 2. Experimental Environment

- Processor: Intel Core i7-10510U
- Physical cores: 4
- Logical CPUs: 8
- Compiler: GCC 15.2.0
- Environment: Ubuntu on WSL2 (Microsoft Hyper-V)
- OpenMP support: Enabled through GCC

## 3. Experimental Configuration

Two types of experiments were conducted.

**Full benchmark:**
- 16 historical members
- 48-hour simulation
- Serial execution
- OpenMP execution with 4 threads
- Both S and M tiers

**Thread scaling experiment:**
- 1 historical member
- 48-hour simulation
- Serial execution
- OpenMP with 1, 2, 4 and 7 threads
- Both S and M tiers

## 4. Full Benchmark Results

The following results were obtained from the full benchmark:

| Tier | Execution Mode | Threads | Minimum Time (s) | Median Time (s) |
|---|---|---:|---:|---:|
| S | Serial | 1 | 0.560673 | 0.571178 |
| S | OpenMP | 4 | 0.389035 | 0.411737 |
| M | Serial | 1 | 22.516049 | 22.941980 |
| M | OpenMP | 4 | 12.583317 | 12.773639 |

OpenMP achieved a speedup of 1.441× for S and 1.789× for M.

The M tier demonstrated a greater performance improvement than S.

## 5. Speedup Analysis

Speedup is calculated using:

Speedup = Serial Execution Time / Parallel Execution Time

Using the measured minimum execution times:

**S tier:**

0.560673 / 0.389035 = 1.441×

**M tier:**

22.516049 / 12.583317 = 1.789×

The results indicate that OpenMP improves execution performance for both tiers. The larger M workload benefits more from parallel execution.

## 6. Parallel Efficiency

Parallel efficiency is calculated using:

Efficiency = (Speedup / Number of Threads) × 100

For the four-thread full benchmark:

**S tier:**

(1.441 / 4) × 100 = 36.03%

**M tier:**

(1.789 / 4) × 100 = 44.73%

The M tier achieves better parallel efficiency than S, indicating better utilization of the available parallel resources for this workload.

## 7. Thread Scaling Analysis

The following results were obtained from the scaling experiment.

### S Tier

| Threads | Minimum Time (s) | Speedup | Efficiency |
|---:|---:|---:|---:|
| 1 | 0.184001 | 0.930× | 92.95% |
| 2 | 0.159066 | 1.075× | 53.76% |
| 4 | 0.156013 | 1.096× | 27.41% |
| 7 | 0.169180 | 1.011× | 14.44% |

The best performance was achieved with four threads.

Increasing the thread count from four to seven increased execution time. This suggests that parallelization overhead becomes more significant for the smaller workload.

### M Tier

| Threads | Minimum Time (s) | Speedup | Efficiency |
|---:|---:|---:|---:|
| 1 | 1.494296 | 1.011× | 101.09% |
| 2 | 1.078906 | 1.400× | 70.01% |
| 4 | 0.916811 | 1.648× | 41.19% |
| 7 | 0.777226 | 1.944× | 27.77% |

The best performance was achieved with seven threads.

Unlike S, the M tier continued to improve as the number of threads increased. Its larger workload provides more opportunities for parallel execution.

The slightly greater than 100% efficiency at one thread results from timing variation between the serial and OpenMP runs. It should not be interpreted as actual parallel efficiency exceeding the theoretical limit.

## 8. Performance Observations

The experiments produced the following observations:

1. Two threads improved performance compared with one OpenMP thread for both tiers.
2. Four threads provided the best performance for the S tier.
3. Seven threads reduced performance for S compared with four threads.
4. The M tier continued improving up to seven threads.
5. OpenMP outperformed the serial implementation in the full benchmark for both S and M.

Possible reasons for performance differences include thread scheduling overhead, parallel-region overhead, workload size and memory bandwidth limitations.

These are possible explanations and were not independently measured in this experiment.

## 9. Correctness Verification

The correctness checks passed for both full and scaling benchmarks.

The following checks passed:

- Uniform values
- Signed gradients
- Emission
- Decay
- Weighting
- Ties and strict thresholds
- S tier numerical validation
- M tier numerical validation

Full benchmark maximum absolute errors:

- S: 1.9223 × 10⁻¹⁰
- M: 2.6714 × 10⁻¹⁰

Scaling benchmark maximum absolute errors:

- S: 3.8582 × 10⁻¹¹
- M: 4.6469 × 10⁻¹¹

The numerical errors were extremely small, and all reported validation checks passed.

## 10. Conclusion

The experimental results demonstrate that OpenMP improves the performance of the SmogCast simulation.

The full benchmark achieved 1.441× speedup for S and 1.789× speedup for M using four threads.

The scaling experiment showed that the optimal thread configuration depends on workload size. Four threads performed best for S, while seven threads performed best for M.

Overall, the experiments demonstrate that increasing the number of threads does not guarantee better performance for every workload. The effectiveness of parallel execution depends on the amount of computational work and the overhead associated with parallelization.

All reported results are based on actual experimental measurements collected on the test machine.

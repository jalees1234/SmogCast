# Correctness Verification Review

Name: Aimen Rauf
Student ID: F2023266446

## 1. Files Reviewed
- evidence/full/checks.txt (full numerical verification results for S and M tiers)
- evidence/full/forecast_check.csv (48-hour forecast values compared with persistence and actual held-out data)
- src/statistics.hpp (implementation of statistics, thresholds, top-20 hotspots, and map updates)

## 2. S Tier Verification
- Verification status: PASS
- Historical scenarios (members): 16
- Forecast hours: 48
- Map rows: 691,200 (120 x 120 grid = 14,400 cells per hour for 48 hours)
- Maximum absolute error: 1.922302317325375e-10 ($1.9223 \times 10^{-10}$)
- In forecast_check.csv, the S tier output starts at 64.5 at hour 1, goes up to around 79.055 at hour 15, and ends at 68.977 at hour 48.

## 3. M Tier Verification
- Verification status: PASS
- Historical scenarios (members): 16
- Forecast hours: 48
- Map rows: 691,200
- Maximum absolute error: 2.6713564693636727e-10 ($2.6714 \times 10^{-10}$)
- In forecast_check.csv, M tier values stay very close to S tier across all 48 hours, starting near 64.5 at hour 1, reaching about 79.567 at hour 15, and finishing at 68.966 at hour 48.

## 4. Numerical Error Analysis
- Both S and M tiers have very small maximum absolute errors (1.9223e-10 and 2.6714e-10), which are within normal floating-point precision limits.
- In src/statistics.hpp, the summarize() function runs row calculations in parallel using OpenMP, but merges the rows in a fixed sequential order (for (auto& row : rows)). Because of this fixed order, the final sums remain consistent regardless of how many threads are used.
- Comparing S and M columns in forecast_check.csv shows only tiny floating-point differences (for example, 64.5 vs 64.49999999999997 at hour 1), confirming that both tiers match closely.

## 5. Threshold and Hotspot Verification
- *Strict Thresholds:* In Stats::add (src/statistics.hpp), high pollution is counted using c > 150 and severe pollution using c > 250. Because strict > is used, exact boundary values (150 or 250) are not counted. The same strict checks (avg > 150 and avg > 250) are used in update_map().
- *Top-20 Hotspots and Tie-Breaking:* struct Top uses a min-heap of size 20 (greater<Spot>) storing pair<double, int> as {concentration, -cell_id}. Using -cell_id ensures that if two cells have the exact same concentration, the cell with the smaller ID is kept first.
- *Invalid Input Check:* summarize() checks !isfinite(c) || c < 0 and stops execution with an error if any negative or non-finite value is found.

## 6. Limitations Identified
- *Missing Sudden Pollution Spikes:* In forecast_check.csv, the S and M forecasts follow a smooth curve and miss sharp spikes seen in the held_out column (for example, held_out spikes to 108.3 at hour 14 and 166.7 at hour 38, while S and M stay around 79 and 70).
- *Averaging on Coarse Risk Map:* update_map() averages blocks of cells into a 120 x 120 grid (avg = sum / (q * q)). If only a few cells inside a block exceed 150 or 250, averaging them with lower surrounding cells can hide localized hotspots.
- *Hardcoded Parameters:* Values like the 9 zones, top-20 heap size, thresholds (150 and 250), and 120 x 120 map dimensions are hardcoded directly inside src/statistics.hpp.

## 7. Conclusion
All required numerical checks for both S and M tiers passed with maximum errors around $10^{-10}$ across 16 scenarios, 48 forecast hours, and 691,200 map rows. The threshold logic, tie-breaking for top-20 hotspots, and reproducible parallel summation in statistics.hpp work as expected, while the main limitation observed is the smoothing of sudden pollution peaks in the 48-hour forecast.

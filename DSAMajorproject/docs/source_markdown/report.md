---
title: "Analytical Report"
subtitle: "Case Study 126: Branch-and-Bound for Delivery Load Planning"
author: "Data Structures and Algorithm II, B.Tech CSE 2025-29, Semester III, Sprint II"
---

# 1. Summary

This report compares two exact solvers for the 0/1 knapsack problem behind delivery load planning: dynamic programming (DP), used as the correctness baseline, and depth-first branch-and-bound (B&B) with a fractional upper bound. The central question is how bound quality affects search effort. Every completed run produced the same optimal value in both methods. B&B with a good bound explored a few hundred nodes where DP performed hundreds of thousands of updates, but on strongly correlated data and on a deliberately constructed parity instance B&B lost its advantage. The recommendation is to use B&B first with a node limit and fall back to DP. The algorithm design, pseudocode and correctness argument are in the separate design document.

# 2. Experimental method

Instances come from a seeded generator (seed equals n) in six families: uncorrelated; weakly correlated (value is weight plus noise); strongly correlated (value is weight plus 10); equal ratio (value is 3 times weight); one dominant parcel; and all parcels heavier than capacity. Weights lie in 10 to 100 and capacity is half the total weight, except in the all-heavy family (capacity 50, weights at least 60). Each configuration was run 5 times and the **median** time is reported. Peak memory comes from `tracemalloc` on one extra run. B&B was capped at 2,000,000 nodes; a capped run is marked *capped* and its answer is not trusted. Every uncapped run was checked against the DP optimum, and all agreed.

**Environment.** CPython 3 on a Linux container, one thread, no tuning (`benchmark_data/environment.txt`). Absolute milliseconds depend on the machine. Node and operation counts, and the shape of the trends, do not.

# 3. Results

Times are median milliseconds. For DP the bracket is inner-loop cell updates; for B&B it is nodes explored.

| Family | n | DP ms (updates) | B&B fractional ms (nodes) | B&B sum-bound ms (nodes) | Status |
|---|---|---|---|---|---|
| uncorrelated | 20 | 1.47 (9,739) | 0.09 (72) | 6.96 (14,243) | correct |
| uncorrelated | 80 | 15.98 (164,114) | 0.31 (105) | 452 (capped) | correct / capped |
| uncorrelated | 160 | 60.4 (700,731) | 1.01 (538) | 445 (capped) | correct / capped |
| weakly corr. | 160 | 67.3 (700,731) | 2.19 (3,773) | 449 (capped) | correct / capped |
| strongly corr. | 20 | 0.73 (9,739) | 0.42 (1,124) | 157.6 (699,939) | correct |
| strongly corr. | 30 | 1.70 (21,841) | 5.54 (16,944) | 464 (capped) | correct / capped |
| strongly corr. | 40 | 4.64 (41,346) | 6.73 (11,469) | 584 (capped) | correct / capped |
| equal ratio | 40 | 3.70 (41,346) | 0.07 (66) | 705 (capped) | correct / capped |
| one dominant | 160 | 70.1 (700,416) | 0.90 (697) | 560 (capped) | correct / capped |
| all too heavy | 160 | 0.10 (0) | 0.16 (161) | 0.15 (161) | correct |

Peak memory at n = 160 (uncorrelated): DP about 877 KB, B&B about 60 KB. The complete raw data (48 rows with min, max, optimum and status) is in `benchmark_data/results.csv`.

![Left: runtime of B&B (solid) and DP (dashed) against n. Right: nodes explored with the fractional bound versus the sum bound on strongly correlated parcels.](../benchmark_data/benchmark.png)

**Reading the graph.** On the left, the DP curves rise steadily with n because their cost is n times W. The B&B curves for uncorrelated, weakly correlated and equal-ratio data sit one to two orders of magnitude below DP. The strongly correlated B&B curve climbs steeply and crosses above DP between n = 20 and n = 30. On the right, the weak sum bound needs about 700,000 nodes at n = 20 where the fractional bound needs about 1,100, and the sum bound reaches the 2,000,000 cap from n = 30. Both methods find the same answer; the only difference is the amount of searching, which shows that bound quality is what makes B&B practical.

# 4. Scenario analysis

**Easy instances (uncorrelated, weakly correlated, equal ratio, dominant parcel).** The fractional relaxation is almost integral, so a good incumbent is found quickly and most branches are cut near the root. B&B needs between about n/2 and 25 nodes per parcel, is 15 to several hundred times faster than DP, and uses about 15 times less memory at n = 160.

**Hard instance 1: strongly correlated parcels.** Ratios are nearly identical, so the relaxation says very little about which parcels to take. Nodes grow from 104 (n = 10) to 1,124 (n = 20) to 16,944 (n = 30), and B&B becomes slower than DP.

**Seed variance.** Ten additional seeds were run at n = 30 and n = 40 (`seed_variance.csv`). At n = 30 the node count ranged from 53 to 43,015 (median 5,881); at n = 40 from 340 to 597,919 (median 10,434). The cost of B&B depends strongly on the particular instance, not only on n.

**Hard instance 2: parity trap (adversarial for B&B).** All weights are even, value equals 3 times weight, and the capacity is odd. The fractional bound is always 3 times the remaining room, but every real load has even weight, so the bound can never be reached and almost nothing is pruned. B&B needed 665 nodes at n = 10, 16,682 at n = 15, 579,770 at n = 20 (230 ms), and more than 3,000,000 at n = 25 (cap reached after about 1.5 s). DP solved n = 25 in about 1.2 ms with 15,780 updates. This is the input that favours the baseline.

**Boundary case: all parcels too heavy.** Both methods finish instantly. B&B still visits n + 1 nodes while DP does no updates, so DP is slightly faster.

# 5. Interpretation and trade-offs

- **A tight bound is the whole story.** With the fractional bound, uncorrelated instances need roughly n to 5n nodes. With the weak sum bound the same instances reach the cap by n = 40.
- **B&B wins when the relaxation is nearly integral**, because the incumbent meets the bound early.
- **DP wins when the bound is loose.** Its cost depends only on n and W, so it stays small on the strongly correlated and parity instances. Its price is memory that grows with n times W and a running time that grows with the magnitude of W.
- **Unexpected result.** On the single strongly correlated instances, n = 40 needed fewer nodes (11,469) than n = 30 (16,944), which seems to contradict the trend. The seed-variance runs explain it: node counts vary by three orders of magnitude between seeds at the same n, so one instance per size is a sample, not a trend line.
- **Equal-ratio instances were easy only because the generated weights allow an exact fill of the capacity.** The parity instance has the same ratio structure and is exponential once an exact fill is impossible.
- **Theory against observation.** The worst case of B&B is exponential, yet most of the observed runs were far below it. DP's O(nW) is predictable, and the measured updates match n times W closely (700,731 updates at n = 160). Preprocessing (the sort) and solution reconstruction cost little next to the search in both methods.

# 6. Limitations

- Timing used one machine, interpreted Python and 5 repetitions per cell. Trends are reliable; absolute milliseconds are not portable.
- Capped sum-bound runs give only a lower bound on that method's effort.
- DP memory could drop to O(W) without reconstruction or with a divide-and-conquer scheme; this was not implemented.
- Only integer data was tested. Real weights in kilograms would need scaling, which changes W and therefore the DP cost.
- The experiments describe behaviour on these generators and sizes. They do not prove average-case bounds.

# 7. Recommendation

For delivery load planning, use B&B with the fractional bound as the default solver. Typical parcel data, where value loosely follows weight, produces tiny search trees and about 15 times lower memory than DP. Put a node limit on the search and fall back to DP automatically if the limit is reached or if the data is strongly correlated and W is moderate. Always check the loaded set against the capacity before dispatch.

**One limitation:** B&B has no useful worst-case guarantee, so the fallback is essential; DP is not usable if W is very large.

**One follow-up experiment:** fix n = 40 and vary the correlation noise from 0 to 100, measuring the fraction of instances that hit the node limit, to locate the point at which switching to DP pays off.

# 8. Reproducing the results

1. `cd src` and run `python3 -m unittest -v` (14 tests, all pass).
2. Run `python3 benchmark.py` to regenerate `benchmark_data/results.csv` and `environment.txt`.
3. Run `python3 extra_experiments.py` to regenerate the seed-variance file, the parity file and the graph.

Rerun on your own machine and update the environment line and the timing columns if the marker requires your own hardware.

---
title: "Algorithm Design Document"
subtitle: "Case Study 126: Branch-and-Bound for Delivery Load Planning"
author: "Data Structures and Algorithm II, B.Tech CSE 2025-29, Semester III, Sprint II"
---

# 1. Problem definition

A delivery vehicle has weight capacity W. There are n indivisible parcels; parcel i has integer weight w_i and integer value v_i. Choose the set of parcels with maximum total value whose total weight is at most W. This is the exact 0/1 knapsack problem. Parcels cannot be split, so a fractional value is never an acceptable final answer.

**Input:** lists `weights`, `values` (length n) and an integer `capacity`.

**Output:** the optimal total value and the list of parcel indices loaded.

# 2. Assumptions and constraints

- Weights, values and capacity are non-negative integers.
- Each parcel is used at most once.
- If several loads have the same optimal value, any of them may be returned. Methods are therefore compared by *value*, and each chosen set is checked for feasibility separately.
- Invalid input (unequal list lengths, negative or non-integer data, negative capacity) raises `ValueError`.

# 3. Correctness invariants and validation rules

1. **Capacity:** total weight of the chosen parcels is at most W.
2. **Consistency:** chosen indices are unique and in range, and their values add up to the reported value.
3. **Agreement:** branch-and-bound and DP report the same value on every instance, and both match a brute-force oracle for n up to 12.
4. **Input validation:** malformed input is rejected, never silently accepted.

These are enforced by `check_solution` and by the unit tests in `src/test_knapsack.py`.

# 4. Algorithms

## 4.1 Baseline: exact 0/1 dynamic programming

Let dp[c] be the best value achievable with capacity c using the parcels processed so far.

```
for each parcel i:
    for c from W down to w_i:            # descending: parcel i used once
        if dp[c - w_i] + v_i > dp[c]:
            dp[c] = dp[c - w_i] + v_i
            take[i][c] = 1
reconstruct: c = W; for i = n-1 down to 0:
    if take[i][c]: add i; c = c - w_i
```

## 4.2 Primary: depth-first branch and bound

Parcels are sorted by value-to-weight ratio, best first. A node is (next index i, remaining room, value so far, chosen set). At each node the search branches on *include* parcel i (if it fits) and *exclude* parcel i, with *include* explored first so a good incumbent appears early.

**Upper bound.** From a node, add whole parcels in ratio order while they fit, then add the fitting fraction of the first parcel that does not fit (the Dantzig fractional relaxation). This is the optimum of the problem where splitting is allowed, so it is never smaller than any whole-parcel completion of the node. It is used **only for pruning**; the incumbent is always the value of a real, feasible, whole-parcel load.

```
best = 0
stack = [(0, W, 0, [])]
while stack not empty:
    (i, room, val, chosen) = pop
    if val > best: best = val; best_set = chosen
    if i == n: continue
    if upper_bound(i, room, val) <= best: continue      # prune
    push (i+1, room, val, chosen)                        # exclude
    if w_i <= room: push (i+1, room - w_i, val + v_i, chosen + [i])   # include
```

Two weaker bounds are also implemented to measure the effect of bound quality: `sum` (value so far plus all remaining values) and `none` (capacity pruning only).

## 4.3 Data structure choices

| Operation | Structure | Reason |
|---|---|---|
| DP table | list of length W+1, plus one bytearray row per parcel | O(1) update; bytes keep reconstruction memory small |
| B&B frontier | explicit stack | depth-first order, O(n) live nodes, no recursion-depth limit |
| Parcel order | one sort by ratio, O(n log n) | makes the bound a single scan |
| Alternative considered | priority queue (best-first) | fewer nodes, but live-node count can grow exponentially |

## 4.4 Hand-worked example

Weights 10, 20, 30; values 60, 100, 120; capacity 50. Ratios are 6, 5, 4 (already sorted). Root bound: 60 + 100 + (20/30) * 120 = 240.

- Include 0, include 1: value 160, room 20. Parcel 2 does not fit, so best = 160.
- Include 0, exclude 1, include 2: value 180, so best = 180.
- Exclude 0, include 1, include 2: value 220, weight 50, so best = 220.
- Remaining branches have bound at most 220 and are pruned.

DP also returns 220, with parcels 1 and 2 loaded.

# 5. Correctness reasoning

**A valid bound never discards the optimum.** A node is pruned only when bound(node) is at most best. Since bound(node) is at least the value of every feasible completion, no completion in the pruned subtree can exceed best. Pruning on equality is also safe, since a tie cannot improve the answer.

**The answer is whole-parcel.** `best` is updated only from `val`, the sum of the values of parcels actually included within capacity. The fractional term appears only inside the bound.

**DP is correct.** The descending loop reads only entries from the previous parcel's row, so each parcel contributes at most once, and dp satisfies dp_i[c] = max(dp_{i-1}[c], dp_{i-1}[c - w_i] + v_i).

**What is guaranteed.** Both methods return the optimal value for integer data. **What is not:** B&B gives no useful running-time guarantee; DP's time depends on the numeric size of W, so it is not polynomial in the input length when W is huge; neither promises a particular optimal set when ties exist.

# 6. Time and space analysis

| Approach | Worst-case time | Space | Notes |
|---|---|---|---|
| Brute force (oracle) | O(2^n * n) | O(n) | tests only, n at most 12 |
| DP baseline | O(nW) always | O(W) + O(nW) bits | independent of data difficulty |
| B&B, fractional bound | O(2^n * n) worst; about n to 5n nodes on easy data | O(n) live nodes | O(n) bound scan per node, O(n log n) sort |
| B&B, sum bound | O(2^n * n), reached early | O(n) | loose bound, little pruning |

The operation that dominates DP is the cell update (n * W of them). The operation that dominates B&B is bound evaluation, once per node, so its cost is nodes explored times the scan length. A tight bound keeps the node count near n; a loose bound drives it toward 2^n.

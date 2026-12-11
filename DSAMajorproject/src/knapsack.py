"""Case Study 126: Branch-and-Bound for Delivery Load Planning (0/1 knapsack)."""

from dataclasses import dataclass
from itertools import combinations
import random


# ======================================================================
# 1. RESULT: what every solver returns
# ======================================================================
@dataclass
class Result:
    value: int            # total value of the chosen parcels
    chosen: list          # sorted original indices of parcels loaded
    ops: int              # work done: DP cell updates / B&B nodes / brute-force subsets
    nodes: int = 0        # B&B nodes explored (only filled by knapsack_bb)
    truncated: bool = False   # True if B&B stopped early because of node_limit


# ======================================================================
# 2. VALIDATE: reject bad input before doing any work
# ======================================================================
def validate(weights, values, cap):
    # Rule 1: every parcel needs both a weight and a value
    if len(weights) != len(values):
        raise ValueError("weights and values must have the same length")
    # Rule 2: capacity cannot be negative
    if cap < 0:
        raise ValueError("capacity must be non-negative")
    # Rule 3: all numbers must be non-negative integers (no floats, no negatives)
    for w, v in zip(weights, values):
        if not (isinstance(w, int) and isinstance(v, int)) or w < 0 or v < 0:
            raise ValueError("weights and values must be non-negative integers")


# ======================================================================
# 3. CHECK_SOLUTION: independent test that an answer is really valid
# ======================================================================
def check_solution(weights, values, cap, res):
    """Invariants: indices unique/in range, weight <= cap, value matches."""
    idx = res.chosen
    # Invariant 1: no parcel is used twice, and every index exists
    assert len(set(idx)) == len(idx) and all(0 <= i < len(weights) for i in idx)
    # Invariant 2: the load fits in the vehicle
    assert sum(weights[i] for i in idx) <= cap, "capacity violated"
    # Invariant 3: the reported value equals the real value of the chosen parcels
    assert sum(values[i] for i in idx) == res.value, "value mismatch"


# ======================================================================
# 4. BASELINE: exact 0/1 dynamic programming
#    Time O(n*W), memory O(n*W) bits (the take table is used to rebuild the set)
# ======================================================================
def knapsack_dp(weights, values, cap):
    validate(weights, values, cap)
    n = len(weights)

    # dp[c] = best value achievable using capacity c (using parcels seen so far)
    dp = [0] * (cap + 1)
    # take[i][c] = 1 if parcel i improved dp[c]; used later to rebuild the chosen set
    take = [bytearray(cap + 1) for _ in range(n)]
    ops = 0                                   # counts cell updates (the dominant work)

    for i in range(n):                        # consider parcels one by one
        w, v, row = weights[i], values[i], take[i]
        # Loop capacity DOWNWARD so dp[c - w] still belongs to the previous parcel,
        # which guarantees parcel i is used at most once (0/1, not unbounded)
        for c in range(cap, w - 1, -1):
            ops += 1
            cand = dp[c - w] + v              # value if we add parcel i here
            if cand > dp[c]:                  # adding it is better than not adding it
                dp[c] = cand
                row[c] = 1                    # remember that parcel i was taken at c

    # Reconstruction: walk parcels from last to first, following the take table
    chosen, c = [], cap
    for i in range(n - 1, -1, -1):
        if take[i][c]:                        # parcel i was part of the best load at c
            chosen.append(i)
            c -= weights[i]                   # remove its weight and continue
    return Result(dp[cap], sorted(chosen), ops)


# ======================================================================
# 5. ORACLE: brute force over all 2^n subsets (only for tiny n)
#    Independent of DP and B&B, so it can check both of them.
# ======================================================================
def knapsack_bruteforce(weights, values, cap):
    validate(weights, values, cap)
    n, best, bs = len(weights), 0, ()
    for r in range(n + 1):                    # subsets of every size 0..n
        for s in combinations(range(n), r):
            if sum(weights[i] for i in s) <= cap:       # subset must fit
                v = sum(values[i] for i in s)
                if v > best:                            # keep the best one
                    best, bs = v, s
    return Result(best, list(bs), 2 ** n)


# ======================================================================
# 6. MAIN ALGORITHM: depth-first branch and bound
# ======================================================================
def knapsack_bb(weights, values, cap, bound="fractional", node_limit=None):
    """bound: 'fractional' (Dantzig LP bound), 'sum' (weak: all remaining values),
    'none' (no pruning except capacity). node_limit stops runaway searches."""
    validate(weights, values, cap)
    n = len(weights)

    # Step A: sort parcels by value/weight ratio, best first.
    # Good parcels are tried first -> strong answer found early, bound is one greedy scan.
    # Zero-weight parcels get infinity so they come first (they are free to take).
    order = sorted(range(n), key=lambda i: (values[i] / weights[i]) if weights[i] else float("inf"),
                   reverse=True)
    W = [weights[i] for i in order]           # weights in sorted order
    V = [values[i] for i in order]            # values in sorted order

    # suffix[i] = sum of all values from sorted position i onward (used by the weak 'sum' bound)
    suffix = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        suffix[i] = suffix[i + 1] + V[i]

    # Step B: upper bound = optimistic estimate of the best this branch could reach.
    # Valid bound: never lower than any real completion, so pruning never loses the optimum.
    def ub(i, room, val):
        if bound == "none":                   # no pruning at all
            return float("inf")
        if bound == "sum":                    # weak bound: pretend every remaining parcel fits
            return val + suffix[i]
        b = val                               # 'fractional' bound (default, strongest)
        while i < n and W[i] <= room:         # take whole parcels while they fit
            room -= W[i]; b += V[i]; i += 1
        if i < n and W[i] > 0:
            b += V[i] * room / W[i]           # take a FRACTION of the next parcel: bound only,
                                              # this never becomes part of the answer
        return b

    # best = incumbent (best real load so far); best_set = which parcels give it
    best, best_set, nodes, truncated = 0, [], 0, False
    # Each stack entry is a node: (next parcel to decide, room left, value so far, chosen so far)
    stack = [(0, cap, 0, ())]

    # Step C: depth-first search over "take it / skip it" decisions
    while stack:
        i, room, val, ch = stack.pop()
        nodes += 1

        # Safety stop for runaway searches (used in the benchmark)
        if node_limit and nodes > node_limit:
            truncated = True
            break

        # Every node is a real, feasible load -> update incumbent if it is better
        if val > best:
            best, best_set = val, ch

        # All parcels decided: nothing more to branch on
        if i == n:
            continue

        # PRUNE: if even the optimistic bound cannot strictly beat the incumbent,
        # nothing in this branch can improve the answer, so skip it.
        # (<= not <, because a branch that can only tie gives nothing new)
        if ub(i, room, val) <= best:
            continue

        # Branch: push "exclude" first and "include" last, so include is popped
        # (explored) first. That dives to a good real load quickly -> more pruning.
        stack.append((i + 1, room, val, ch))                   # exclude parcel i
        if W[i] <= room:                                        # include only if it fits
            stack.append((i + 1, room - W[i], val + V[i], ch + (i,)))

    # Step D: convert sorted positions back to original parcel numbers
    chosen = sorted(order[j] for j in best_set)
    return Result(best, chosen, nodes, nodes, truncated)


# ======================================================================
# 7. INSTANCE GENERATORS: seeded, integer data (so experiments are reproducible)
#    Returns (weights, values, capacity). Capacity is half the total weight
#    unless the family says otherwise.
# ======================================================================
def gen(kind, n, seed=0, R=100):
    rng = random.Random(seed)                 # same seed -> same instance every time
    if kind == "uncorrelated":                # value has nothing to do with weight (easy)
        w = [rng.randint(10, R) for _ in range(n)]
        v = [rng.randint(10, R) for _ in range(n)]
    elif kind == "weakly":                    # value close to weight (+/- 10)
        w = [rng.randint(10, R) for _ in range(n)]
        v = [max(1, x + rng.randint(-10, 10)) for x in w]
    elif kind == "strongly":                  # value = weight + 10 (hard: weak bound)
        w = [rng.randint(10, R) for _ in range(n)]
        v = [x + 10 for x in w]
    elif kind == "equal_ratio":               # value = 3 * weight, all ratios equal (hard)
        w = [rng.randint(10, R) for _ in range(n)]
        v = [3 * x for x in w]
    elif kind == "all_heavy":                 # every parcel heavier than capacity 50 -> answer 0
        w = [rng.randint(60, R) for _ in range(n)]
        v = [rng.randint(10, R) for _ in range(n)]
        return w, v, 50
    elif kind == "dominant":                  # one very valuable, light parcel (index 0)
        w = [rng.randint(10, R) for _ in range(n)]
        v = [rng.randint(10, R) for _ in range(n)]
        w[0], v[0] = 20, 100 * n
    else:
        raise ValueError(kind)
    return w, v, sum(w) // 2


# Demo: run `python3 knapsack.py` to see both solvers agree (value 220, parcels [1, 2])
if __name__ == "__main__":
    w, v, c = [10, 20, 30], [60, 100, 120], 50
    print("DP :", knapsack_dp(w, v, c))
    print("B&B:", knapsack_bb(w, v, c))
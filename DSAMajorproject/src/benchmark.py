import os, csv, time, statistics, tracemalloc, platform, sys
from knapsack import *

LIMIT = 2_000_000
REPS = 5
OUT = os.environ.get('OUT_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'benchmark_data'))
os.makedirs(OUT, exist_ok=True)
rows = []
plan = [("uncorrelated", [20, 40, 80, 160]), ("weakly", [20, 40, 80, 160]),
        ("strongly", [10, 20, 30, 40]), ("equal_ratio", [10, 20, 30, 40]),
        ("dominant", [20, 40, 80, 160]), ("all_heavy", [20, 40, 80, 160])]

def run(fn, w, v, c):
    ts = []
    for _ in range(REPS):
        t = time.perf_counter(); r = fn(w, v, c); ts.append(time.perf_counter() - t)
    tracemalloc.start(); fn(w, v, c); _, peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
    return r, statistics.median(ts) * 1000, min(ts) * 1000, max(ts) * 1000, peak / 1024

methods = {"DP": knapsack_dp,
           "B&B fractional": lambda w, v, c: knapsack_bb(w, v, c, "fractional", LIMIT),
           "B&B sum-bound": lambda w, v, c: knapsack_bb(w, v, c, "sum", LIMIT)}
for kind, sizes in plan:
    for n in sizes:
        w, v, c = gen(kind, n, seed=n)
        opt = knapsack_dp(w, v, c).value
        for name, fn in methods.items():
            r, med, lo, hi, kb = run(fn, w, v, c)
            ok = "truncated" if r.truncated else ("correct" if r.value == opt else "WRONG")
            rows.append(dict(family=kind, n=n, capacity=c, method=name, value=r.value,
                             optimum=opt, ops_or_nodes=r.ops, median_ms=round(med, 3),
                             min_ms=round(lo, 3), max_ms=round(hi, 3), peak_kb=round(kb, 1), status=ok))
            print(rows[-1], flush=True)
with open(os.path.join(OUT, "results.csv"), "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=rows[0].keys()); wr.writeheader(); wr.writerows(rows)
with open(os.path.join(OUT, "environment.txt"), "w") as f:
    f.write(f"Python {sys.version.split()[0]} on {platform.platform()}\nprocessor: {platform.processor() or 'n/a'}\n"
            f"repetitions per cell: {REPS} (median reported); node limit: {LIMIT}\nseed = n for each instance\n")

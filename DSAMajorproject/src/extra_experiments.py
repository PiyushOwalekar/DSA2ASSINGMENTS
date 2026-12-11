"""Seed-variance study, adversarial parity instance and the benchmark graph.
Reads ../benchmark_data/results.csv (run benchmark.py first)."""
import os, csv, random, statistics, time
from knapsack import *
OUT = os.environ.get("OUT_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "benchmark_data"))
os.makedirs(OUT, exist_ok=True)

# 1. seed variance, strongly correlated parcels
out = []
for n in (30, 40):
    ns = []
    for s in range(10):
        w, v, c = gen("strongly", n, seed=100 + s)
        r = knapsack_bb(w, v, c, node_limit=3_000_000)
        assert not r.truncated and r.value == knapsack_dp(w, v, c).value
        ns.append(r.nodes)
    out.append((n, min(ns), statistics.median(ns), max(ns)))
with open(os.path.join(OUT, "seed_variance.csv"), "w") as f:
    f.write("n,min_nodes,median_nodes,max_nodes\n" + "\n".join(",".join(map(str, o)) for o in out) + "\n")

# 2. adversarial: even weights, v = 3w, odd capacity -> fractional bound unreachable
rows = []
for n in (10, 15, 20, 25):
    rng = random.Random(n)
    w = [2 * rng.randint(5, 50) for _ in range(n)]; v = [3 * x for x in w]; c = sum(w) // 2 | 1
    t = time.perf_counter(); b = knapsack_bb(w, v, c, node_limit=3_000_000); tb = (time.perf_counter() - t) * 1000
    t = time.perf_counter(); d = knapsack_dp(w, v, c); td = (time.perf_counter() - t) * 1000
    rows.append((n, c, d.value, b.value, b.nodes, b.truncated, round(tb, 1), d.ops, round(td, 2)))
with open(os.path.join(OUT, "adversarial_parity.csv"), "w") as f:
    f.write("n,capacity,dp_value,bb_value,bb_nodes,truncated,bb_ms,dp_ops,dp_ms\n" + "\n".join(",".join(map(str, r)) for r in rows) + "\n")

# 3. graph
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
data = list(csv.DictReader(open(os.path.join(OUT, "results.csv"))))
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
for fam, mk in [("uncorrelated", "o"), ("weakly", "s"), ("strongly", "^"), ("equal_ratio", "d")]:
    for meth, ls in [("B&B fractional", "-"), ("DP", "--")]:
        pts = [(int(r["n"]), float(r["median_ms"])) for r in data if r["family"] == fam and r["method"] == meth]
        ax[0].plot(*zip(*pts), ls=ls, marker=mk, label=f"{meth} / {fam}")
ax[0].set_yscale("log"); ax[0].set_xlabel("parcels n"); ax[0].set_ylabel("median time (ms, log)")
ax[0].set_title("Runtime: B&B (solid) vs DP (dashed)"); ax[0].legend(fontsize=5.5, ncol=2)
for meth in ["B&B fractional", "B&B sum-bound"]:
    pts = [(int(r["n"]), int(r["ops_or_nodes"])) for r in data if r["family"] == "strongly" and r["method"] == meth]
    ax[1].plot(*zip(*pts), marker="o", label=meth + (" (n>=30 hit 2M cap)" if "sum" in meth else ""))
ax[1].set_yscale("log"); ax[1].set_xlabel("parcels n"); ax[1].set_ylabel("nodes explored (log)")
ax[1].set_title("Bound quality, strongly correlated parcels"); ax[1].legend(fontsize=7)
plt.tight_layout(); plt.savefig(os.path.join(OUT, "benchmark.png"), dpi=160)

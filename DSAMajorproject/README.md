# DSAMajorproject: Case Study 126, Branch-and-Bound for Delivery Load Planning

DSA II, B.Tech CSE 2025-29, Semester III, Sprint II

## Folder layout
- `docs/01_Algorithm_Design_Document.docx`  problem, assumptions, invariants, pseudocode, correctness, complexity
- `docs/02_Analytical_Report.docx`  5-page report: method, results table, graph, interpretation, limitations, recommendation
- `docs/03_Presentation_4_slides.pptx`  four-slide deck
- `docs/04_Viva_Notes.md`  questions and answers for the viva
- `src/knapsack.py`  DP baseline, branch-and-bound (3 bounds), brute-force oracle, instance generators
- `src/test_knapsack.py`  14 tests (boundary, adversarial, invalid, random vs oracle)
- `src/benchmark.py`, `src/extra_experiments.py`  benchmark scripts
- `benchmark_data/`  `results.csv`, `seed_variance.csv`, `adversarial_parity.csv`, `benchmark.png`, `environment.txt`

## How to run (Python 3.9+, matplotlib only for the graph)
```
cd src
python3 -m unittest -v          # tests
python3 benchmark.py            # writes ../benchmark_data/results.csv and environment.txt (about 2 minutes)
python3 extra_experiments.py    # seed variance, parity instance, graph
```

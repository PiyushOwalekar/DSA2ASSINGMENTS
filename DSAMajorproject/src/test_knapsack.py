import random, unittest
from knapsack import *

class T(unittest.TestCase):
    def agree(self, w, v, c):
        d, b = knapsack_dp(w, v, c), knapsack_bb(w, v, c)
        check_solution(w, v, c, d); check_solution(w, v, c, b)
        self.assertEqual(d.value, b.value)
        return d, b

    def test_hand_example(self):  # classic: answer 220 (items 1,2)
        d, b = self.agree([10, 20, 30], [60, 100, 120], 50)
        self.assertEqual(d.value, 220); self.assertEqual(b.chosen, [1, 2])
    def test_empty(self): self.assertEqual(self.agree([], [], 10)[0].value, 0)
    def test_zero_capacity(self): self.assertEqual(self.agree([1, 2], [5, 6], 0)[0].value, 0)
    def test_all_too_heavy(self): self.assertEqual(self.agree([60, 70], [9, 9], 50)[0].value, 0)
    def test_all_fit(self): self.assertEqual(self.agree([1, 2, 3], [4, 5, 6], 99)[0].value, 15)
    def test_dominant_parcel(self): self.assertEqual(self.agree([20, 10, 10], [1000, 5, 5], 25)[0].value, 1000)
    def test_equal_ratio(self): self.agree([5, 4, 6, 3], [10, 8, 12, 6], 10)
    def test_exact_subset(self):
        d, _ = self.agree([3, 34, 4, 12, 5, 2], [3, 34, 4, 12, 5, 2], 9)
        self.assertEqual(d.value, 9)
    def test_zero_weight_parcel(self): self.assertEqual(self.agree([0, 5], [7, 3], 4)[0].value, 7)
    def test_fractional_trap(self):
        # fractional LP value 14 > integer optimum 10: bound must not leak into answer
        d, b = self.agree([1, 10], [4, 10], 10); self.assertIsInstance(b.value, int)
    def test_invalid(self):
        for bad in [([1], [1, 2], 5), ([-1], [1], 5), ([1], [1], -1), ([1.5], [1], 5)]:
            with self.assertRaises(ValueError): knapsack_dp(*bad)
            with self.assertRaises(ValueError): knapsack_bb(*bad)
    def test_random_vs_bruteforce(self):
        rng = random.Random(1)
        for _ in range(300):
            n = rng.randint(0, 12)
            w = [rng.randint(0, 15) for _ in range(n)]
            v = [rng.randint(0, 20) for _ in range(n)]
            c = rng.randint(0, 50)
            o = knapsack_bruteforce(w, v, c)
            d, b = self.agree(w, v, c)
            self.assertEqual(o.value, d.value)
    def test_bound_variants_agree(self):
        for kind in ["uncorrelated", "weakly", "strongly", "equal_ratio", "dominant"]:
            w, v, c = gen(kind, 14, seed=3)
            vals = {knapsack_bb(w, v, c, bound=bd).value for bd in ("fractional", "sum", "none")}
            self.assertEqual(len(vals), 1)
            self.assertEqual(vals.pop(), knapsack_dp(w, v, c).value)
    def test_never_prunes_improving_branch(self):
        for s in range(100):
            w, v, c = gen("weakly", 12, seed=s)
            self.assertEqual(knapsack_bb(w, v, c).value, knapsack_bruteforce(w, v, c).value)

if __name__ == "__main__": unittest.main()

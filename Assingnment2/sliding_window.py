import random
import sys


def slice_str(a, l, r):
    """Elements a[l..r] as '[x,y,z]'."""
    return "[" + ",".join(str(x) for x in a[l:r + 1]) + "]"


# =============================================================================
# PART A - FIXED WINDOW
# =============================================================================
def validate_a(a, k):
    """Quick sanity check: array can't be empty and K has to be between 1 and n."""
    if not a:
        raise ValueError("array must be non-empty")
    if k < 1 or k > len(a):
        raise ValueError("K must satisfy 1 <= K <= n")


def max_sum_brute(a, k):
    """Brute force: add up K elements again for every window.
    Time O(n*K), space O(1)."""
    validate_a(a, k)
    best = None
    for i in range(len(a) - k + 1):
        s = 0
        for j in range(i, i + k):
            s += a[j]
        if best is None or s > best:
            best = s
    return best


def max_sum_sliding(a, k, trace=False):
    """Sliding window: sum the first K once, then just do sum += entering - leaving.
    Time O(n)   Space O(1)"""
    validate_a(a, k)
    n = len(a)
    total = sum(a[:k])                                   # sum of the first window
    best = total
    if trace:
        print(f"{'Step':<5} {'Window':<8} {'Elements':<14} {'Update':<14} {'Sum':<6} {'Max':<6}")
        print(f"{0:<5} {'[0..' + str(k - 1) + ']':<8} {slice_str(a, 0, k - 1):<14} "
              f"{'init window':<14} {total:<6} {best:<6}")
    for step, r in enumerate(range(k, n), start=1):
        entering, leaving = a[r], a[r - k]
        total += entering - leaving                      # slide: add the new element, drop the old one
        best = max(best, total)
        if trace:
            w = f"[{r - k + 1}..{r}]"
            u = f"+{entering} -({leaving})"
            print(f"{step:<5} {w:<8} {slice_str(a, r - k + 1, r):<14} {u:<14} {total:<6} {best:<6}")
    return best


# =============================================================================
# PART B - VARIABLE WINDOW (all values NON-NEGATIVE, limit >= 0)
# Result is a tuple (length, start, end); start = end = -1 when length == 0.
# =============================================================================
def validate_b(a, limit):
    if limit < 0:
        raise ValueError("limit must be >= 0")
    if any(x < 0 for x in a):
        raise ValueError("all values must be non-negative (sliding window is invalid otherwise)")


def longest_brute(a, limit):
    """Brute force: try every start and keep extending until the sum goes over.
    Time O(n^2) in the worst case, space O(1)."""
    validate_b(a, limit)
    best = (0, -1, -1)
    for i in range(len(a)):
        s = 0
        for j in range(i, len(a)):
            s += a[j]
            if s > limit:
                break                                    # values are >= 0 so the sum can't come back down
            if j - i + 1 > best[0]:
                best = (j - i + 1, i, j)
    return best


def longest_sliding(a, limit, trace=False):
    """Sliding window: grow on the right, shrink from the left whenever sum > limit.
    Time O(n) since left and right each only move forward, space O(1)."""
    validate_b(a, limit)
    left, total, best = 0, 0, (0, -1, -1)
    if trace:
        print(f"{'R':<3} {'a[R]':<5} {'sum+=a[R]':<9} {'contraction':<24} {'window':<8} "
              f"{'sum':<7} {'len':<4} {'best':<5} {'best idx':<10}")
    for right in range(len(a)):
        total += a[right]                                # EXPAND
        after_add = total
        contr = ""
        while total > limit and left <= right:           # CONTRACT
            contr += f"-a[{left}]={a[left]} "
            total -= a[left]
            left += 1
        length = right - left + 1                        # window [left..right]
        upd = False
        if length > best[0]:                             # UPDATE
            best, upd = (length, left, right), True
        if trace:
            w = f"[{left}..{right}]" if length else "empty"
            bi = f"[{best[1]}..{best[2]}]" if best[0] else "-"
            print(f"{right:<3} {a[right]:<5} {after_add:<9} {contr or '-':<24} {w:<8} {total:<7} "
                  f"{length:<4} {best[0]:<5} {bi:<10}{' <- updated' if upd else ''}")
    return best


# =============================================================================
# TESTS
# =============================================================================
def main():
    print("=== PART A TRACE: a=[2,1,5,1,3,2], K=3 ===")
    print(f"Max sum = {max_sum_sliding([2, 1, 5, 1, 3, 2], 3, True)}\n")

    print("=== PART B TRACE: a=[1,2,1,1,3], limit=4 ===")
    r0 = longest_sliding([1, 2, 1, 1, 3], 4, True)
    print(f"Longest length = {r0[0]}, indices {r0[1]}..{r0[2]}\n")

    print("=== PART B TRACE (contraction): a=[5,1,1], limit=2 ===")
    longest_sliding([5, 1, 1], 2, True)
    print()

    # ---- Part A tests ----
    tests_a = [([2, 1, 5, 1, 3, 2], 3, 9), ([-4, -2, -7], 2, -6), ([6], 1, 6), ([1, 2, 3], 3, 6)]
    print("=== PART A TEST TABLE ===")
    print(f"{'Input':<18} {'K':<3} {'Expected':<9} {'Brute':<7} {'Window':<7} {'Status':<6}")
    fail_a = 0
    for a, k, exp in tests_a:
        b, s = max_sum_brute(a, k), max_sum_sliding(a, k)
        ok = b == exp and s == exp
        fail_a += not ok
        print(f"{slice_str(a, 0, len(a) - 1):<18} {k:<3} {exp:<9} {b:<7} {s:<7} {'PASS' if ok else 'FAIL':<6}")

    # ---- Part B tests ----
    tests_b = [([1, 2, 1, 1, 3], 4, 3), ([5, 1, 1], 2, 2), ([4, 2, 1], 0, 0), ([0, 0, 1, 0], 1, 4)]
    print("\n=== PART B TEST TABLE ===")
    print(f"{'Input':<14} {'Limit':<6} {'ExpLen':<9} {'Brute(len,idx)':<14} {'Window(len,idx)':<14} {'Status':<6}")
    fail_b = 0
    for a, lim, exp in tests_b:
        b, s = longest_brute(a, lim), longest_sliding(a, lim)
        # pass only if the length is right AND the window we returned really has sum <= limit
        wsum = sum(a[s[1]:s[2] + 1]) if s[0] else 0
        ok = b[0] == exp and s[0] == exp and wsum <= lim
        fail_b += not ok
        bs, ss = f"{b[0]},[{b[1]}..{b[2]}]", f"{s[0]},[{s[1]}..{s[2]}]"
        print(f"{slice_str(a, 0, len(a) - 1):<14} {lim:<6} {exp:<9} {bs:<14} {ss:<14} {'PASS' if ok else 'FAIL':<6}")

    # ---- Input validation tests ----
    print("\n=== VALIDATION TESTS ===")
    for label, fn in [("K>n           ", lambda: max_sum_sliding([1, 2], 3)),
                      ("K=0           ", lambda: max_sum_sliding([1, 2], 0)),
                      ("negative value", lambda: longest_sliding([1, -2, 3], 4))]:
        try:
            fn()
            print(label, "-> FAIL (not rejected)")
        except ValueError as e:
            print(f"{label} -> rejected: {e}")

    # ---- Random tests: sliding window should always match brute force ----
    random.seed(7)
    bad = 0
    for _ in range(2000):
        n = random.randint(1, 12)
        a = [random.randint(-10, 10) for _ in range(n)]
        p = [random.randint(0, 7) for _ in range(n)]
        k, lim = random.randint(1, n), random.randint(0, 14)
        bad += max_sum_brute(a, k) != max_sum_sliding(a, k)
        bad += longest_brute(p, lim)[0] != longest_sliding(p, lim)[0]
    print(f"\nRandom cross-check (2000 trials): {'MISMATCH' if bad else 'all agree'}")
    print(f"SUMMARY: Part A failures={fail_a}, Part B failures={fail_b}")
    return 1 if (fail_a or fail_b or bad) else 0


if __name__ == "__main__":
    sys.exit(main())

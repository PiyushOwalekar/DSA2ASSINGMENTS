// ============================================================================
// DSA-II Programming Assignment 2 : Sliding Window Technique   (Java)
//   Part A : maximum sum of K consecutive elements        (fixed window)
//   Part B : longest subarray with sum <= K (non-negative) (variable window)
// Compile : javac SlidingWindow.java
// Run     : java SlidingWindow
// ============================================================================
import java.util.*;

public class SlidingWindow {

    // ---------- helpers ------------------------------------------------------
    static String slice(long[] a, int l, int r) {          // elements a[l..r]
        StringBuilder sb = new StringBuilder("[");
        for (int i = l; i <= r; i++) sb.append(i > l ? "," : "").append(a[i]);
        return sb.append("]").toString();
    }

    // ========================================================================
    // PART A - FIXED WINDOW
    // ========================================================================
    // Quick sanity check: array can't be empty and K has to be between 1 and n.
    static void validateA(long[] a, int K) {
        if (a == null || a.length == 0) throw new IllegalArgumentException("array must be non-empty");
        if (K < 1 || K > a.length) throw new IllegalArgumentException("K must satisfy 1 <= K <= n");
    }

    // (1) Brute force: add up K elements again for every window.
    // Time O(n*K), space O(1).
    static long maxSumBrute(long[] a, int K) {
        validateA(a, K);
        long best = Long.MIN_VALUE;
        for (int i = 0; i + K <= a.length; i++) {
            long s = 0;
            for (int j = i; j < i + K; j++) s += a[j];
            best = Math.max(best, s);
        }
        return best;
    }

    // (2) Sliding window: sum the first K once, then just do sum += entering - leaving.
    // Time O(n)   Space O(1)
    static long maxSumSliding(long[] a, int K, boolean trace) {
        validateA(a, K);
        int n = a.length;
        long sum = 0;
        for (int i = 0; i < K; i++) sum += a[i];           // sum of the first window
        long best = sum;
        if (trace) {
            System.out.printf("%-5s %-8s %-14s %-14s %-6s %-6s%n", "Step", "Window", "Elements", "Update", "Sum", "Max");
            System.out.printf("%-5d [0..%d]   %-14s %-14s %-6d %-6d%n", 0, K - 1, slice(a, 0, K - 1), "init window", sum, best);
        }
        for (int r = K, step = 1; r < n; r++, step++) {
            long in = a[r], out = a[r - K];
            sum += in - out;                               // slide: add the new element, drop the old one
            best = Math.max(best, sum);
            if (trace) {
                String w = "[" + (r - K + 1) + ".." + r + "]";
                String u = "+" + in + " -(" + out + ")";
                System.out.printf("%-5d %-8s %-14s %-14s %-6d %-6d%n", step, w, slice(a, r - K + 1, r), u, sum, best);
            }
        }
        return best;
    }

    // ========================================================================
    // PART B - VARIABLE WINDOW (all values NON-NEGATIVE, limit >= 0)
    // ========================================================================
    static class Result {
        int len, start, end;                               // start=end=-1 if len==0
        Result(int l, int s, int e) { len = l; start = s; end = e; }
    }

    static void validateB(long[] a, long limit) {
        if (limit < 0) throw new IllegalArgumentException("limit must be >= 0");
        for (long x : a)
            if (x < 0) throw new IllegalArgumentException(
                "all values must be non-negative (sliding window is invalid otherwise)");
    }

    // (1) Brute force: try every start and keep extending until the sum goes over.
    // Time O(n^2) in the worst case, space O(1).
    static Result longestBrute(long[] a, long limit) {
        validateB(a, limit);
        Result best = new Result(0, -1, -1);
        for (int i = 0; i < a.length; i++) {
            long s = 0;
            for (int j = i; j < a.length; j++) {
                s += a[j];
                if (s > limit) break;                      // values are >= 0 so the sum can't come back down
                if (j - i + 1 > best.len) best = new Result(j - i + 1, i, j);
            }
        }
        return best;
    }

    // (2) Sliding window: grow on the right, shrink from the left whenever sum > limit.
    // Time O(n) since left and right each only move forward, space O(1).
    static Result longestSliding(long[] a, long limit, boolean trace) {
        validateB(a, limit);
        int left = 0;
        long sum = 0;
        Result best = new Result(0, -1, -1);
        if (trace)
            System.out.printf("%-3s %-5s %-9s %-24s %-8s %-7s %-4s %-5s %-10s%n", "R", "a[R]",
                "sum+=a[R]", "contraction", "window", "sum", "len", "best", "best idx");
        for (int right = 0; right < a.length; right++) {
            sum += a[right];                               // EXPAND
            long afterAdd = sum;
            StringBuilder contr = new StringBuilder();
            while (sum > limit && left <= right) {         // CONTRACT
                contr.append("-a[").append(left).append("]=").append(a[left]).append(" ");
                sum -= a[left];
                left++;
            }
            int len = right - left + 1;                    // window [left..right]
            boolean upd = false;
            if (len > best.len) { best = new Result(len, left, right); upd = true; }   // UPDATE
            if (trace) {
                String w = len > 0 ? "[" + left + ".." + right + "]" : "empty";
                String bi = best.len > 0 ? "[" + best.start + ".." + best.end + "]" : "-";
                System.out.printf("%-3d %-5d %-9d %-24s %-8s %-7d %-4d %-5d %-10s%s%n", right, a[right],
                    afterAdd, contr.length() == 0 ? "-" : contr.toString(), w, sum, len, best.len, bi,
                    upd ? " <- updated" : "");
            }
        }
        return best;
    }

    // ========================================================================
    // TESTS
    // ========================================================================
    public static void main(String[] args) {
        System.out.println("=== PART A TRACE: a=[2,1,5,1,3,2], K=3 ===");
        System.out.println("Max sum = " + maxSumSliding(new long[]{2, 1, 5, 1, 3, 2}, 3, true) + "\n");

        System.out.println("=== PART B TRACE: a=[1,2,1,1,3], limit=4 ===");
        Result r0 = longestSliding(new long[]{1, 2, 1, 1, 3}, 4, true);
        System.out.println("Longest length = " + r0.len + ", indices " + r0.start + ".." + r0.end + "\n");

        System.out.println("=== PART B TRACE (contraction): a=[5,1,1], limit=2 ===");
        longestSliding(new long[]{5, 1, 1}, 2, true);
        System.out.println();

        // ---- Part A tests ----
        long[][] aIn = {{2,1,5,1,3,2}, {-4,-2,-7}, {6}, {1,2,3}};
        int[] aK = {3, 2, 1, 3};
        long[] aExp = {9, -6, 6, 6};
        System.out.println("=== PART A TEST TABLE ===");
        System.out.printf("%-18s %-3s %-9s %-7s %-7s %-6s%n", "Input", "K", "Expected", "Brute", "Window", "Status");
        int failA = 0;
        for (int t = 0; t < aIn.length; t++) {
            long b = maxSumBrute(aIn[t], aK[t]), s = maxSumSliding(aIn[t], aK[t], false);
            boolean ok = b == aExp[t] && s == aExp[t];
            if (!ok) failA++;
            System.out.printf("%-18s %-3d %-9d %-7d %-7d %-6s%n", slice(aIn[t], 0, aIn[t].length - 1),
                aK[t], aExp[t], b, s, ok ? "PASS" : "FAIL");
        }

        // ---- Part B tests ----
        long[][] bIn = {{1,2,1,1,3}, {5,1,1}, {4,2,1}, {0,0,1,0}};
        long[] bLim = {4, 2, 0, 1};
        int[] bExp = {3, 2, 0, 4};
        System.out.println("\n=== PART B TEST TABLE ===");
        System.out.printf("%-14s %-6s %-9s %-14s %-14s %-6s%n", "Input", "Limit", "ExpLen",
            "Brute(len,idx)", "Window(len,idx)", "Status");
        int failB = 0;
        for (int t = 0; t < bIn.length; t++) {
            Result b = longestBrute(bIn[t], bLim[t]), s = longestSliding(bIn[t], bLim[t], false);
            long sum = 0;                                  // also check the window we returned really has sum <= limit
            for (int i = s.start; s.len > 0 && i <= s.end; i++) sum += bIn[t][i];
            boolean ok = b.len == bExp[t] && s.len == bExp[t] && sum <= bLim[t];
            if (!ok) failB++;
            System.out.printf("%-14s %-6d %-9d %-14s %-14s %-6s%n", slice(bIn[t], 0, bIn[t].length - 1),
                bLim[t], bExp[t], b.len + ",[" + b.start + ".." + b.end + "]",
                s.len + ",[" + s.start + ".." + s.end + "]", ok ? "PASS" : "FAIL");
        }

        // ---- Input validation tests ----
        System.out.println("\n=== VALIDATION TESTS ===");
        try { maxSumSliding(new long[]{1, 2}, 3, false); System.out.println("FAIL"); }
        catch (IllegalArgumentException e) { System.out.println("K>n            -> rejected: " + e.getMessage()); }
        try { maxSumSliding(new long[]{1, 2}, 0, false); System.out.println("FAIL"); }
        catch (IllegalArgumentException e) { System.out.println("K=0            -> rejected: " + e.getMessage()); }
        try { longestSliding(new long[]{1, -2, 3}, 4, false); System.out.println("FAIL"); }
        catch (IllegalArgumentException e) { System.out.println("negative value -> rejected: " + e.getMessage()); }

        // ---- Random tests: sliding window should always match brute force ----
        Random rng = new Random(7);
        int bad = 0;
        for (int it = 0; it < 2000; it++) {
            int n = rng.nextInt(12) + 1;
            long[] a = new long[n], p = new long[n];
            for (int i = 0; i < n; i++) { a[i] = rng.nextInt(21) - 10; p[i] = rng.nextInt(8); }
            int K = rng.nextInt(n) + 1;
            long lim = rng.nextInt(15);
            if (maxSumBrute(a, K) != maxSumSliding(a, K, false)) bad++;
            if (longestBrute(p, lim).len != longestSliding(p, lim, false).len) bad++;
        }
        System.out.println("\nRandom cross-check (2000 trials): " + (bad > 0 ? "MISMATCH" : "all agree"));
        System.out.println("SUMMARY: Part A failures=" + failA + ", Part B failures=" + failB);
        System.exit((failA > 0 || failB > 0 || bad > 0) ? 1 : 0);
    }
}

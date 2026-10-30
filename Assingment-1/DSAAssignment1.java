import java.util.*;

public class DSAAssignment1 {

    // ==================== PART A: REMOVE DUPLICATES ====================

    // Reference solution: builds a separate result list.
    static int removeDuplicatesReference(int[] a, ArrayList<Integer> result) {
        result.clear();

        for (int value : a) {
            boolean alreadyAdded = false;

            for (int x : result) {
                if (x == value) {
                    alreadyAdded = true;
                    break;
                }
            }

            if (!alreadyAdded) {
                result.add(value);
            }
        }

        return result.size();
    }

    // Optimized solution: slow/fast pointers.
    static int removeDuplicatesOptimized(int[] a) {
        if (a.length == 0) return 0;

        int slow = 0;

        for (int fast = 1; fast < a.length; fast++) {
            if (a[fast] != a[slow]) {
                slow++;
                a[slow] = a[fast];
            }
        }

        return slow + 1;
    }

    // ==================== PART B: PAIR SUM ====================

    // Brute-force solution.
    static int[] pairSumBruteForce(int[] a, int target) {
        for (int i = 0; i < a.length; i++) {
            for (int j = i + 1; j < a.length; j++) {
                if ((long) a[i] + a[j] == target) {
                    return new int[]{i, j};
                }
            }
        }

        return new int[]{-1, -1};
    }

    // Optimized opposite-end two-pointer solution.
    static int[] pairSumTwoPointers(int[] a, int target) {
        int left = 0;
        int right = a.length - 1;

        while (left < right) {
            long sum = (long) a[left] + a[right];

            if (sum == target) {
                return new int[]{left, right};
            } else if (sum < target) {
                left++;
            } else {
                right--;
            }
        }

        return new int[]{-1, -1};
    }

    static String arrayToString(int[] a, int k) {
        return Arrays.toString(Arrays.copyOf(a, k));
    }

    static String pairToString(int[] p, int[] a) {
        if (p[0] == -1) return "(-1, -1)";
        return "(" + p[0] + ", " + p[1] + ") -> values ("
                + a[p[0]] + ", " + a[p[1]] + ")";
    }

    public static void main(String[] args) {
        System.out.println("DSA-II Programming Assignment 1: Two-Pointer Technique");
        System.out.println("=========================================================\n");

        // Part A demo
        int[] a = {1, 1, 2, 2, 2, 3, 4, 4};

        ArrayList<Integer> referenceResult = new ArrayList<>();
        int kRef = removeDuplicatesReference(a, referenceResult);

        int[] optimizedArray = a.clone();
        int kOpt = removeDuplicatesOptimized(optimizedArray);

        System.out.println("PART A - Remove Duplicates from Sorted Array");
        System.out.println("Input: " + Arrays.toString(a));
        System.out.println("Reference result: " + referenceResult + ", k = " + kRef);
        System.out.println("Optimized result: " + arrayToString(optimizedArray, kOpt)
                + ", k = " + kOpt + "\n");

        // Part B demo
        int[] b = {1, 2, 4, 7, 11, 15};
        int target = 15;

        int[] brutePair = pairSumBruteForce(b, target);
        int[] twoPointerPair = pairSumTwoPointers(b, target);

        System.out.println("PART B - Pair Sum in Sorted Array");
        System.out.println("Input: " + Arrays.toString(b) + ", Target = " + target);
        System.out.println("Brute-force result: " + pairToString(brutePair, b));
        System.out.println("Two-pointer result: " + pairToString(twoPointerPair, b) + "\n");

        // Required duplicate tests
        int[][] duplicateTests = {
                {1, 1, 2, 2, 2, 3, 4, 4},
                {5},
                {},
                {-3, -3, -1, 0, 0}
        };

        System.out.println("Required Test Cases");
        System.out.println("-------------------");

        for (int t = 0; t < duplicateTests.length; t++) {
            int[] test = duplicateTests[t].clone();
            int k = removeDuplicatesOptimized(test);
            System.out.println("Duplicate Test " + (t + 1) + ": k = " + k
                    + ", prefix = " + arrayToString(test, k));
        }

        // Required pair tests
        int[][] pairTests = {
                {1, 2, 4, 7, 11, 15},
                {1, 3, 5, 8},
                {2, 4, 6},
                {1, 2, 2, 3}
        };

        int[] targets = {15, 7, 20, 4};

        for (int t = 0; t < pairTests.length; t++) {
            int[] ans = pairSumTwoPointers(pairTests[t], targets[t]);
            System.out.println("Pair Test " + (t + 1) + ": "
                    + pairToString(ans, pairTests[t]));
        }
    }
}

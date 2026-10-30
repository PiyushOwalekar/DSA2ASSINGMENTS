#include <iostream>
#include <vector>
#include <utility>
using namespace std;

// ==================== PART A: REMOVE DUPLICATES ====================

// Reference solution: builds a separate result vector.
int removeDuplicatesReference(const vector<int>& a, vector<int>& result) {
    result.clear();

    for (int value : a) {
        bool alreadyAdded = false;

        for (int x : result) {
            if (x == value) {
                alreadyAdded = true;
                break;
            }
        }

        if (!alreadyAdded) {
            result.push_back(value);
        }
    }

    return static_cast<int>(result.size());
}

// Optimized solution: slow/fast pointers.
// The input array must be sorted.
int removeDuplicatesOptimized(vector<int>& a) {
    if (a.empty()) return 0;

    int slow = 0;

    for (int fast = 1; fast < static_cast<int>(a.size()); ++fast) {
        if (a[fast] != a[slow]) {
            ++slow;
            a[slow] = a[fast];
        }
    }

    return slow + 1;
}

// ==================== PART B: PAIR SUM ====================

// Brute-force solution: checks every pair.
pair<int, int> pairSumBruteForce(const vector<int>& a, int target) {
    for (int i = 0; i < static_cast<int>(a.size()); ++i) {
        for (int j = i + 1; j < static_cast<int>(a.size()); ++j) {
            if (a[i] + a[j] == target) {
                return {i, j};
            }
        }
    }

    return {-1, -1};
}

// Optimized solution: opposite-end two pointers.
// The input array must be sorted.
pair<int, int> pairSumTwoPointers(const vector<int>& a, int target) {
    int left = 0;
    int right = static_cast<int>(a.size()) - 1;

    while (left < right) {
        long long sum = static_cast<long long>(a[left]) + a[right];

        if (sum == target) {
            return {left, right};
        } else if (sum < target) {
            ++left;   // Need a larger sum.
        } else {
            --right;  // Need a smaller sum.
        }
    }

    return {-1, -1};
}

void printVector(const vector<int>& a, int k = -1) {
    int limit = (k == -1) ? static_cast<int>(a.size()) : k;

    cout << "[";
    for (int i = 0; i < limit; ++i) {
        if (i > 0) cout << ", ";
        cout << a[i];
    }
    cout << "]";
}

void printPairResult(const pair<int, int>& p, const vector<int>& a) {
    if (p.first == -1) {
        cout << "(-1, -1)";
    } else {
        cout << "(" << p.first << ", " << p.second << ")"
             << " -> values (" << a[p.first] << ", " << a[p.second] << ")";
    }
}

int main() {
    cout << "DSA-II Programming Assignment 1: Two-Pointer Technique\n";
    cout << "=========================================================\n\n";

    // -------------------- PART A DEMO --------------------
    vector<int> a = {1, 1, 2, 2, 2, 3, 4, 4};

    vector<int> referenceResult;
    int kRef = removeDuplicatesReference(a, referenceResult);

    vector<int> optimizedArray = a;
    int kOpt = removeDuplicatesOptimized(optimizedArray);

    cout << "PART A - Remove Duplicates from Sorted Array\n";
    cout << "Input: ";
    printVector(a);
    cout << "\nReference result: ";
    printVector(referenceResult);
    cout << ", k = " << kRef << "\n";

    cout << "Optimized result: ";
    printVector(optimizedArray, kOpt);
    cout << ", k = " << kOpt << "\n\n";

    // -------------------- PART B DEMO --------------------
    vector<int> b = {1, 2, 4, 7, 11, 15};
    int target = 15;

    pair<int, int> brutePair = pairSumBruteForce(b, target);
    pair<int, int> twoPointerPair = pairSumTwoPointers(b, target);

    cout << "PART B - Pair Sum in Sorted Array\n";
    cout << "Input: ";
    printVector(b);
    cout << ", Target = " << target << "\n";

    cout << "Brute-force result: ";
    printPairResult(brutePair, b);
    cout << "\n";

    cout << "Two-pointer result: ";
    printPairResult(twoPointerPair, b);
    cout << "\n\n";

    // -------------------- REQUIRED TEST CASES --------------------
    cout << "Required Test Cases\n";
    cout << "-------------------\n";

    vector<vector<int>> duplicateTests = {
        {1, 1, 2, 2, 2, 3, 4, 4},
        {5},
        {},
        {-3, -3, -1, 0, 0}
    };

    for (size_t t = 0; t < duplicateTests.size(); ++t) {
        vector<int> test = duplicateTests[t];
        int k = removeDuplicatesOptimized(test);

        cout << "Duplicate Test " << t + 1 << ": k = " << k << ", prefix = ";
        printVector(test, k);
        cout << "\n";
    }

    vector<vector<int>> pairTests = {
        {1, 2, 4, 7, 11, 15},
        {1, 3, 5, 8},
        {2, 4, 6},
        {1, 2, 2, 3}
    };

    vector<int> targets = {15, 7, 20, 4};

    for (size_t t = 0; t < pairTests.size(); ++t) {
        pair<int, int> ans = pairSumTwoPointers(pairTests[t], targets[t]);

        cout << "Pair Test " << t + 1 << ": ";
        printPairResult(ans, pairTests[t]);
        cout << "\n";
    }

    return 0;
}

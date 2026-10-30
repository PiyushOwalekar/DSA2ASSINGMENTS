#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <climits>
#include <stdexcept>
#include <cstdio>
#include <random>

using namespace std;
typedef long long ll;

// ---------- helpers ----------------------------------------------------------
string vecStr(const vector<ll>& a) {
    string s = "[";
    for (size_t i = 0; i < a.size(); i++) s += (i ? "," : "") + to_string(a[i]);
    return s + "]";
}
string sliceStr(const vector<ll>& a, int l, int r) {          // elements a[l..r]
    string s = "[";
    for (int i = l; i <= r; i++) s += (i > l ? "," : "") + to_string(a[i]);
    return s + "]";
}

// ============================================================================
// PART A - FIXED WINDOW
// ============================================================================
// Quick sanity check: array can't be empty and K has to be between 1 and n.
void validateA(const vector<ll>& a, int K) {
    if (a.empty()) throw invalid_argument("array must be non-empty");
    if (K < 1 || K > (int)a.size())
        throw invalid_argument("K must satisfy 1 <= K <= n");
}

// (1) Brute force: add up K elements again for every window.
// Time O(n*K)  (n-K+1 windows, K additions each)   Space O(1)
ll maxSumBrute(const vector<ll>& a, int K) {
    validateA(a, K);
    int n = a.size();
    ll best = LLONG_MIN;
    for (int i = 0; i + K <= n; i++) {
        ll s = 0;
        for (int j = i; j < i + K; j++) s += a[j];
        best = max(best, s);
    }
    return best;
}

// (2) Sliding window: sum the first K once, then just do
//     sum += entering - leaving.
// Time O(n)   Space O(1)
ll maxSumSliding(const vector<ll>& a, int K, bool trace = false) {
    validateA(a, K);
    int n = a.size();
    ll sum = 0;
    for (int i = 0; i < K; i++) sum += a[i];               // sum of the first window
    ll best = sum;
    if (trace) {
        printf("%-5s %-8s %-14s %-14s %-6s %-6s\n", "Step", "Window", "Elements",
               "Update", "Sum", "Max");
        printf("%-5d [0..%d]   %-14s %-14s %-6lld %-6lld\n", 0, K - 1,
               sliceStr(a, 0, K - 1).c_str(), "init window", sum, best);
    }
    for (int r = K, step = 1; r < n; r++, step++) {
        ll in = a[r], out = a[r - K];
        sum += in - out;                                   // slide: add the new element, drop the old one
        best = max(best, sum);
        if (trace) {
            string w = "[" + to_string(r - K + 1) + ".." + to_string(r) + "]";
            string u = "+" + to_string(in) + " -(" + to_string(out) + ")";
            printf("%-5d %-8s %-14s %-14s %-6lld %-6lld\n", step, w.c_str(),
                   sliceStr(a, r - K + 1, r).c_str(), u.c_str(), sum, best);
        }
    }
    return best;
}

// ============================================================================
// PART B - VARIABLE WINDOW (all values must be NON-NEGATIVE, limit >= 0)
// ============================================================================
struct Result { int len, start, end; };                    // start=end=-1 if len==0

void validateB(const vector<ll>& a, ll limit) {
    if (limit < 0) throw invalid_argument("limit must be >= 0");
    for (ll x : a)
        if (x < 0) throw invalid_argument(
            "all values must be non-negative (sliding window is invalid otherwise)");
}

// (1) Brute force: try every start and keep extending until the sum goes over.
// Time O(n^2) in the worst case, space O(1).
Result longestBrute(const vector<ll>& a, ll limit) {
    validateB(a, limit);
    int n = a.size();
    Result best{0, -1, -1};
    for (int i = 0; i < n; i++) {
        ll s = 0;
        for (int j = i; j < n; j++) {
            s += a[j];
            if (s > limit) break;                          // values are >= 0 so the sum can't come back down
            if (j - i + 1 > best.len) best = {j - i + 1, i, j};
        }
    }
    return best;
}

// (2) Sliding window: grow on the right, shrink from the left whenever sum > limit.
// Time O(n) since left and right each only move forward, space O(1).
Result longestSliding(const vector<ll>& a, ll limit, bool trace = false) {
    validateB(a, limit);
    int n = a.size(), left = 0;
    ll sum = 0;
    Result best{0, -1, -1};
    if (trace)
        printf("%-3s %-5s %-9s %-24s %-8s %-7s %-4s %-5s %-10s\n", "R", "a[R]",
               "sum+=a[R]", "contraction", "window", "sum", "len", "best", "best idx");
    for (int right = 0; right < n; right++) {
        sum += a[right];                                   // EXPAND
        ll afterAdd = sum;
        string contr;
        while (sum > limit && left <= right) {             // CONTRACT
            contr += "-a[" + to_string(left) + "]=" + to_string(a[left]) + " ";
            sum -= a[left];
            left++;
        }
        int len = right - left + 1;                        // window [left..right]
        bool upd = false;
        if (len > best.len) { best = {len, left, right}; upd = true; }   // UPDATE
        if (trace) {
            string w = len ? "[" + to_string(left) + ".." + to_string(right) + "]" : "empty";
            string bi = best.len ? "[" + to_string(best.start) + ".." + to_string(best.end) + "]" : "-";
            printf("%-3d %-5lld %-9lld %-24s %-8s %-7lld %-4d %-5d %-10s%s\n", right,
                   a[right], afterAdd, contr.empty() ? "-" : contr.c_str(), w.c_str(),
                   sum, len, best.len, bi.c_str(), upd ? " <- updated" : "");
        }
    }
    return best;
}

// ============================================================================
// TESTS
// ============================================================================
int main() {
    puts("=== PART A TRACE: a=[2,1,5,1,3,2], K=3 ===");
    vector<ll> ex = {2, 1, 5, 1, 3, 2};
    printf("Max sum = %lld\n\n", maxSumSliding(ex, 3, true));

    puts("=== PART B TRACE: a=[1,2,1,1,3], limit=4 ===");
    vector<ll> exb = {1, 2, 1, 1, 3};
    Result r0 = longestSliding(exb, 4, true);
    printf("Longest length = %d, indices %d..%d\n\n", r0.len, r0.start, r0.end);

    puts("=== PART B TRACE (contraction): a=[5,1,1], limit=2 ===");
    longestSliding({5, 1, 1}, 2, true);
    puts("");

    // ---- Part A tests ----
    struct TA { vector<ll> a; int K; ll exp; };
    vector<TA> ta = {{{2,1,5,1,3,2},3,9}, {{-4,-2,-7},2,-6}, {{6},1,6}, {{1,2,3},3,6}};
    puts("=== PART A TEST TABLE ===");
    printf("%-18s %-3s %-9s %-7s %-7s %-6s\n", "Input", "K", "Expected", "Brute", "Window", "Status");
    int failA = 0;
    for (auto& t : ta) {
        ll b = maxSumBrute(t.a, t.K), s = maxSumSliding(t.a, t.K);
        bool ok = (b == t.exp && s == t.exp);
        failA += !ok;
        printf("%-18s %-3d %-9lld %-7lld %-7lld %-6s\n", vecStr(t.a).c_str(), t.K,
               t.exp, b, s, ok ? "PASS" : "FAIL");
    }

    // ---- Part B tests ----
    struct TB { vector<ll> a; ll lim; int exp; };
    vector<TB> tb = {{{1,2,1,1,3},4,3}, {{5,1,1},2,2}, {{4,2,1},0,0}, {{0,0,1,0},1,4}};
    puts("\n=== PART B TEST TABLE ===");
    printf("%-14s %-6s %-9s %-14s %-14s %-6s\n", "Input", "Limit", "ExpLen",
           "Brute(len,idx)", "Window(len,idx)", "Status");
    int failB = 0;
    for (auto& t : tb) {
        Result b = longestBrute(t.a, t.lim), s = longestSliding(t.a, t.lim);
        // pass only if the length is right AND the window we returned really has sum <= limit
        ll sum = 0;
        for (int i = s.start; s.len && i <= s.end; i++) sum += t.a[i];
        bool ok = b.len == t.exp && s.len == t.exp && sum <= t.lim;
        failB += !ok;
        char bb[32], ss[32];
        snprintf(bb, 32, "%d,[%d..%d]", b.len, b.start, b.end);
        snprintf(ss, 32, "%d,[%d..%d]", s.len, s.start, s.end);
        printf("%-14s %-6lld %-9d %-14s %-14s %-6s\n", vecStr(t.a).c_str(), t.lim,
               t.exp, bb, ss, ok ? "PASS" : "FAIL");
    }

    // ---- Input validation tests ----
    puts("\n=== VALIDATION TESTS ===");
    try { maxSumSliding({1, 2}, 3); puts("FAIL"); }
    catch (const exception& e) { printf("K>n            -> rejected: %s\n", e.what()); }
    try { maxSumSliding({1, 2}, 0); puts("FAIL"); }
    catch (const exception& e) { printf("K=0            -> rejected: %s\n", e.what()); }
    try { longestSliding({1, -2, 3}, 4); puts("FAIL"); }
    catch (const exception& e) { printf("negative value -> rejected: %s\n", e.what()); }

    // ---- Random tests: sliding window should always match brute force ----
    mt19937 rng(7);
    int bad = 0;
    for (int it = 0; it < 2000; it++) {
        int n = rng() % 12 + 1;
        vector<ll> a(n), p(n);
        for (int i = 0; i < n; i++) { a[i] = (ll)(rng() % 21) - 10; p[i] = rng() % 8; }
        int K = rng() % n + 1;
        ll lim = rng() % 15;
        if (maxSumBrute(a, K) != maxSumSliding(a, K)) bad++;
        if (longestBrute(p, lim).len != longestSliding(p, lim).len) bad++;
    }
    printf("\nRandom cross-check (2000 trials): %s\n", bad ? "MISMATCH" : "all agree");
    printf("SUMMARY: Part A failures=%d, Part B failures=%d\n", failA, failB);
    return (failA || failB || bad) ? 1 : 0;
}

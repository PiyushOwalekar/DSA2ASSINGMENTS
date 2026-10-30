# DSA-II Programming Assignment 1
# Two-Pointer Technique

# ==================== PART A: REMOVE DUPLICATES ====================

# Reference solution: builds a separate result list.
def remove_duplicates_reference(a):
    result = []

    for value in a:
        if value not in result:
            result.append(value)

    return result


# Optimized solution: slow/fast pointers.
# The input list must be sorted.
def remove_duplicates_optimized(a):
    if not a:
        return 0

    slow = 0

    for fast in range(1, len(a)):
        if a[fast] != a[slow]:
            slow += 1
            a[slow] = a[fast]

    return slow + 1


# ==================== PART B: PAIR SUM ====================

# Brute-force nested-loop solution.
def pair_sum_brute_force(a, target):
    for i in range(len(a)):
        for j in range(i + 1, len(a)):
            if a[i] + a[j] == target:
                return (i, j)

    return (-1, -1)


# Optimized opposite-end two-pointer solution.
# The input list must be sorted.
def pair_sum_two_pointers(a, target):
    left = 0
    right = len(a) - 1

    while left < right:
        total = a[left] + a[right]

        if total == target:
            return (left, right)
        elif total < target:
            left += 1       # Need a larger sum.
        else:
            right -= 1      # Need a smaller sum.

    return (-1, -1)


def main():
    print("DSA-II Programming Assignment 1: Two-Pointer Technique")
    print("=========================================================\n")

    # Part A demo
    a = [1, 1, 2, 2, 2, 3, 4, 4]

    reference_result = remove_duplicates_reference(a)
    optimized_array = a.copy()
    k = remove_duplicates_optimized(optimized_array)

    print("PART A - Remove Duplicates from Sorted Array")
    print("Input:", a)
    print("Reference result:", reference_result,
          ", k =", len(reference_result))
    print("Optimized result:", optimized_array[:k],
          ", k =", k, "\n")

    # Part B demo
    b = [1, 2, 4, 7, 11, 15]
    target = 15

    brute_pair = pair_sum_brute_force(b, target)
    two_pointer_pair = pair_sum_two_pointers(b, target)

    print("PART B - Pair Sum in Sorted Array")
    print("Input:", b, ", Target =", target)
    print("Brute-force result:", brute_pair)
    print("Two-pointer result:", two_pointer_pair)
    if two_pointer_pair != (-1, -1):
        i, j = two_pointer_pair
        print("Values:", (b[i], b[j]))
    print()

    # Required duplicate tests
    duplicate_tests = [
        [1, 1, 2, 2, 2, 3, 4, 4],
        [5],
        [],
        [-3, -3, -1, 0, 0]
    ]

    print("Required Test Cases")
    print("-------------------")

    for index, test in enumerate(duplicate_tests, 1):
        test_copy = test.copy()
        k = remove_duplicates_optimized(test_copy)
        print(f"Duplicate Test {index}: k = {k}, prefix = {test_copy[:k]}")

    # Required pair tests
    pair_tests = [
        ([1, 2, 4, 7, 11, 15], 15),
        ([1, 3, 5, 8], 7),
        ([2, 4, 6], 20),
        ([1, 2, 2, 3], 4)
    ]

    for index, (test, target) in enumerate(pair_tests, 1):
        ans = pair_sum_two_pointers(test, target)
        print(f"Pair Test {index}: {ans}", end="")
        if ans != (-1, -1):
            i, j = ans
            print(f" -> values ({test[i]}, {test[j]})")
        else:
            print()


if __name__ == "__main__":
    main()

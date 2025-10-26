# The time complexity is O(n) because each element is processed exactly once during the recursion.
# The space complexity is O(log n) due to the recursion depth caused by repeatedly dividing the array in half.
#  algorithmic paradigm Divide and Conquer

def find_min_max(arr):
    # base case: arr has only 1 el
    if len(arr) == 1:
        return arr[0], arr[0]
    # 2 el no need to devide
    elif len(arr) == 2:
        if arr[0] < arr[1]:
            return arr[0], arr[1]
        else:
            return arr[1], arr[0]

    # recursion
    mid = len(arr) // 2 # integer division
    left_min, left_max = find_min_max(arr[:mid])
    right_min, right_max = find_min_max(arr[mid:])

    overall_min = min(left_min, right_min)
    overall_max = max(left_max, right_max)

    return overall_min, overall_max


numbers = [12, 3, 7, 19, 0, -5, 8, 22, 4]
min_val, max_val = find_min_max(numbers)
print(f"Min: {min_val}, Max: {max_val}")

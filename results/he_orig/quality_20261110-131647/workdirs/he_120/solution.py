import heapq

def maximum(arr, k):
    """
    Given an array arr of integers and a positive integer k, return a sorted list 
    of length k with the maximum k numbers in arr.

    Example 1:

        Input: arr = [-3, -4, 5], k = 3
        Output: [-4, -3, 5]

    Example 2:

        Input: arr = [4, -4, 4], k = 2
        Output: [4, 4]

    Example 3:

        Input: arr = [-3, 2, 1, 2, -1, -2, 1], k = 1
        Output: [2]

    Note:
        1. The length of the array will be in the range of [1, 1000].
        2. The elements in the array will be in the range of [-1000, 1000].
        3. 0 <= k <= len(arr)
    """
    if k == 0:
        return []
    # Use a min-heap to keep track of the k largest elements
    heapq.heapify(arr)
    result = []
    for _ in range(k):
        result.append(heapq.heappop(arr))
    # Since we used a min-heap, the smallest of the k elements is at the front
    # So we need to reverse the result to get the sorted list in ascending order
    return result[::-1]

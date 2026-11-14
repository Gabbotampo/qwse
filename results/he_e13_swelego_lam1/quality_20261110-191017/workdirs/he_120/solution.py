import heapq

def maximum(arr, k):
    """
    Given an array arr of integers and a positive integer k, return a sorted list 
    of length k with the maximum k numbers in arr.
    """
    # Handle edge cases
    if not arr or k <= 0:
        return []
    
    if k >= len(arr):
        # Return sorted array (descending order since we want maximums)
        return sorted(arr, reverse=True)
    
    # Use heapq to efficiently find the k largest elements
    # heapq.nlargest(k, arr) returns the k largest elements in descending order
    return heapq.nlargest(k, arr)

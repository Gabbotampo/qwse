def smallest_change(arr):
    """
    Given an array arr of integers, find the minimum number of elements that
    need to be changed to make the array palindromic. A palindromic array is an array that
    is read the same backwards and forwards. In one change, you can change one element to any other element.

    For example:
    smallest_change([1,2,3,5,4,7,9,6]) == 4
    smallest_change([1, 2, 3, 4, 3, 2, 2]) == 1
    smallest_change([1, 2, 3, 2, 1]) == 0
    """
    n = len(arr)
    changes = 0
    
    # Use two pointers: left starting at 0, right starting at n-1
    left, right = 0, n - 1
    
    while left < right:
        if arr[left] != arr[right]:
            # If elements don't match, we need one change.
            # We can change either the left or the right element to match the other.
            # It doesn't matter which one we change for the count, just that we change one.
            changes += 1
            # Optional: actually update the array to reflect the change
            # arr[left] = arr[right]  # or arr[right] = arr[left]
        left += 1
        right -= 1
    
    return changes

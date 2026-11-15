def move_one_ball(arr):
    """We have an array 'arr' of N integers arr[1], arr[2], ..., arr[N].The
    numbers in the array will be randomly ordered. Your task is to determine if
    it is possible to get an array sorted in non-decreasing order by performing 
    the following operation on the given array:
        You are allowed to perform right shift operation any number of times.
    
    One right shift operation means shifting all elements of the array by one
    position in the right direction. The last element of the array will be moved to
    the starting position in the array i.e. 0th index. 

    If it is possible to obtain the sorted array by performing the above operation
    then return True else return False.
    If the given array is empty then return True.

    Note: The given list is guaranteed to have unique elements.

    For Example:
    
    move_one_ball([3, 4, 5, 1, 2])==>True
    Explanation: By performin 2 right shift operations, non-decreasing order can
                 be achieved for the given array.
    move_one_ball([3, 5, 4, 1, 2])==>False
    Explanation:It is not possible to get non-decreasing order for the given
                array by performing any number of right shift operations.
                
    """
    n = len(arr)
    if n <= 1:
        return True

    # Count the number of times an element is greater than the next element
    # in a circular manner. In a sorted circular array, there should be at most
    # one such "drop" point (where arr[i] > arr[i+1]).
    drop_count = 0

    for i in range(n):
        current = arr[i]
        next_val = arr[(i + 1) % n]
        
        if current > next_val:
            drop_count += 1

    # If drop_count is 0, the array is already sorted (e.g., [1, 2, 3])
    # If drop_count is 1, it means one right shift can fix it (e.g., [3, 1, 2])
    # If drop_count is 2 or more, it might still be sortable if the array wraps around correctly,
    # but with unique elements, having more than 1 drop usually means it's not a simple rotation.
    # However, let's verify with the logic:
    # Actually, for a circular sorted array, there should be exactly 1 drop unless it's fully sorted (0 drops).
    # But wait, consider [3, 4, 5, 1, 2]:
    # i=0: 3 < 4 (ok)
    # i=1: 4 < 5 (ok)
    # i=2: 5 > 1 (drop) -> count=1
    # i=3: 1 < 2 (ok)
    # i=4: 2 < 3 (wrap) -> ok
    # Total drops = 1. Correct.
    
    # Consider [3, 5, 4, 1, 2]:
    # i=0: 3 < 5 (ok)
    # i=1: 5 > 4 (drop) -> count=1
    # i=2: 4 > 1 (drop) -> count=2
    # i=3: 1 < 2 (ok)
    # i=4: 2 < 3 (wrap) -> ok
    # Total drops = 2. Correct.

    return drop_count <= 1

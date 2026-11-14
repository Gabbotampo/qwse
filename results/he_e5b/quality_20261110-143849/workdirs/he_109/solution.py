from typing import List

def move_one_ball(arr: List[int]) -> bool:
    if not arr:
        return True
    
    n = len(arr)
    sorted_arr = sorted(arr)
    
    # Check if the array can be rotated to match the sorted array
    for i in range(n):
        if all(arr[(i + j) % n] == sorted_arr[j] for j in range(n)):
            return True
    return False

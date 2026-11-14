from typing import List

def triples_sum_to_zero(l: List[int]) -> bool:
    """
    triples_sum_to_zero takes a list of integers as an input.
    it returns True if there are three distinct elements in the list that
    sum to zero, and False otherwise.
    """
    # Handle edge cases
    if len(l) < 3:
        return False
    
    # Sort the list to make it easier to find triplets
    l.sort()
    
    # Iterate through each element as the first element of the triplet
    for i in range(len(l) - 2):
        # Skip duplicate elements for the first element
        if i > 0 and l[i] == l[i - 1]:
            continue
            
        # Use two pointers to find the remaining two elements
        left, right = i + 1, len(l) - 1
        target = -l[i]
        
        # Move the pointers to find a valid triplet
        while left < right:
            current_sum = l[left] + l[right]
            
            if current_sum == target:
                return True
            elif current_sum < target:
                left += 1
            else:
                right -= 1
                
    return False

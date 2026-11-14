
def get_max_triples(n):
    """
    You are given a positive integer n. You have to create an integer array a of length n.
        For each i (1 ≤ i ≤ n), the value of a[i] = i * i - i + 1.
        Return the number of triples (a[i], a[j], a[k]) of a where i < j < k, 
    and a[i] + a[j] + a[k] is a multiple of 3.

    Example :
        Input: n = 5
        Output: 1
        Explanation: 
        a = [1, 3, 7, 13, 21]
        The only valid triple is (1, 7, 13).
    """
    from collections import defaultdict

    # Generate the array a
    a = [i * i - i + 1 for i in range(1, n + 1)]
    
    # Count the remainders when each element is divided by 3
    remainder_counts = defaultdict(int)
    for num in a:
        remainder_counts[num % 3] += 1
    
    # Calculate the number of valid triples based on remainder combinations
    count = 0
    
    # Case 1: All three remainders are 0
    count += remainder_counts[0] * (remainder_counts[0] - 1) * (remainder_counts[0] - 2) // 6
    
    # Case 2: All three remainders are 1
    count += remainder_counts[1] * (remainder_counts[1] - 1) * (remainder_counts[1] - 2) // 6
    
    # Case 3: All three remainders are 2
    count += remainder_counts[2] * (remainder_counts[2] - 1) * (remainder_counts[2] - 2) // 6
    
    # Case 4: One remainder of each type (0, 1, 2)
    count += remainder_counts[0] * remainder_counts[1] * remainder_counts[2]
    
    return count

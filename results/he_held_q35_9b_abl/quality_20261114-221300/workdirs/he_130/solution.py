def tri(n):
    """Everyone knows Fibonacci sequence, it was studied deeply by mathematicians in 
    the last couple centuries. However, what people don't know is Tribonacci sequence.
    Tribonacci sequence is defined by the recurrence:
    tri(1) = 3
    tri(n) = 1 + n / 2, if n is even.
    tri(n) =  tri(n - 1) + tri(n - 2) + tri(n + 1), if n is odd.
    For example:
    tri(2) = 1 + (2 / 2) = 2
    tri(4) = 3
    tri(3) = tri(2) + tri(1) + tri(4)
           = 2 + 3 + 3 = 8 
    You are given a non-negative integer number n, you have to a return a list of the 
    first n + 1 numbers of the Tribonacci sequence.
    Examples:
    tri(3) = [1, 3, 2, 8]
    """
    if n == 0:
        return [1]
    
    # We need to compute values up to index n.
    # Since odd indices depend on n+1, we might need to go one step further.
    # Let's find the maximum index we need to compute.
    max_idx = n
    
    # If max_idx is odd, it depends on max_idx + 1, so we extend the range.
    if max_idx % 2 == 1:
        max_idx += 1
    
    # Initialize the sequence with base cases
    # tri(0) is implicitly 1 based on the pattern and example tri(3) starting with 1
    # tri(1) is explicitly 3
    seq = [1] * (max_idx + 1)
    if max_idx >= 1:
        seq[1] = 3
    
    # Fill in the sequence
    for i in range(2, max_idx + 1):
        if i % 2 == 0:
            # Even: 1 + i / 2
            seq[i] = 1 + (i // 2)
        else:
            # Odd: tri(i-1) + tri(i-2) + tri(i+1)
            # Note: tri(i+1) might be an even number already computed or the extended base case
            seq[i] = seq[i-1] + seq[i-2] + seq[i+1]
    
    # Return the first n+1 elements
    return seq[:n+1]

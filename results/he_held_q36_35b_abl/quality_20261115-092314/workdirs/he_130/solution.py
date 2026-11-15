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
    
    # We need to compute tri(0), tri(1), ..., tri(n)
    # tri(0) = 1 (base case, since tri(1)=3 and tri(0) should be 1 based on examples)
    # tri(1) = 3
    # For even n: tri(n) = 1 + n / 2
    # For odd n: tri(n) = tri(n-1) + tri(n-2) + tri(n+1)
    
    # The challenge is that for odd n, tri(n) depends on tri(n+1), which is even.
    # So we can compute even-indexed values directly, and odd-indexed values using the recurrence.
    
    # Let's think about this more carefully.
    # tri(0) = 1
    # tri(1) = 3
    # tri(2) = 1 + 2/2 = 2
    # tri(3) = tri(2) + tri(1) + tri(4)
    # tri(4) = 1 + 4/2 = 3
    # So tri(3) = 2 + 3 + 3 = 8
    
    # For general odd n: tri(n) = tri(n-1) + tri(n-2) + tri(n+1)
    # tri(n+1) is even, so tri(n+1) = 1 + (n+1)/2
    
    # Let's build up the sequence from 0 to n.
    # We need tri(0) through tri(n).
    # For even indices, we can compute directly.
    # For odd indices, we need tri(n+1) which is even.
    
    # Approach: compute all values iteratively.
    # We'll create an array of size n+2 to handle tri(n+1) when needed.
    
    tri_vals = [0] * (n + 2)
    tri_vals[0] = 1
    tri_vals[1] = 3
    
    # For even indices up to n+1, compute directly
    # For odd indices, we need to be careful about the dependency on tri(n+1)
    
    # Let's first compute all even-indexed values up to n+1
    for i in range(0, n + 2, 2):
        tri_vals[i] = 1 + i // 2
    
    # Now compute odd-indexed values
    # For odd i, tri(i) = tri(i-1) + tri(i-2) + tri(i+1)
    # tri(i-1) is even, tri(i-2) is odd (or 0 if i=1), tri(i+1) is even
    for i in range(1, n + 1, 2):
        tri_vals[i] = tri_vals[i - 1] + tri_vals[i - 2] + tri_vals[i + 1]
    
    return tri_vals[:n + 1]

def even_odd_count(num):
    """Given an integer. return a tuple that has the number of even and odd digits respectively.

     Example:
        even_odd_count(-12) ==> (1, 1)
        even_odd_count(123) ==> (1, 2)
    """
    # Convert number to string, handling negative sign if present
    num_str = str(num)
    
    even_count = 0
    odd_count = 0
    
    for digit in num_str:
        # Skip the negative sign if it exists (first character if negative)
        if digit == '-' and even_count == 0 and odd_count == 0:
            continue
            
        if int(digit) % 2 == 0:
            even_count += 1
        else:
            odd_count += 1
            
    return (even_count, odd_count)

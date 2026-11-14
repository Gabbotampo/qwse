def max_fill(grid, capacity):
    import math
    from collections import deque

    # Flatten the grid to count total water units
    total_water = sum(sum(row) for row in grid)
    
    # Calculate the number of bucket fills needed
    return math.ceil(total_water / capacity)

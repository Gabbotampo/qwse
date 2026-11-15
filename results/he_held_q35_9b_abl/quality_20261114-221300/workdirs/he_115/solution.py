def max_fill(grid, capacity):
    import math

    total_water = 0
    for row in grid:
        total_water += sum(row)

    if capacity == 0:
        return 0

    return math.ceil(total_water / capacity)

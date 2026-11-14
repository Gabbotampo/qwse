def pluck(arr):
    min_val = float('inf')
    min_index = -1
    for i, num in enumerate(arr):
        if num % 2 == 0:
            if num < min_val:
                min_val = num
                min_index = i
            elif num == min_val:
                if i < min_index:
                    min_index = i
    if min_val == float('inf'):
        return []
    else:
        return [min_val, min_index]

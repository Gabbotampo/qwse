def pluck(arr):
    min_value = float('inf')
    min_index = -1
    for index, value in enumerate(arr):
        if value % 2 == 0:
            if value < min_value:
                min_value = value
                min_index = index
            elif value == min_value:
                if index < min_index:
                    min_index = index
    if min_index == -1:
        return []
    else:
        return [min_value, min_index]

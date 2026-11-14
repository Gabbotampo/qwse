def strange_sort_list(lst):
    '''
    Given list of integers, return list in strange order.
    Strange sorting, is when you start with the minimum value,
    then maximum of the remaining integers, then minimum and so on.

    Examples:
    strange_sort_list([1, 2, 3, 4]) == [1, 4, 2, 3]
    strange_sort_list([5, 5, 5, 5]) == [5, 5, 5, 5]
    strange_sort_list([]) == []
    '''
    if not lst:
        return []
    
    result = []
    temp = lst.copy()
    toggle = True  # True for min, False for max
    
    while temp:
        if toggle:
            val = min(temp)
        else:
            val = max(temp)
        result.append(val)
        temp.remove(val)
        toggle = not toggle
    
    return result

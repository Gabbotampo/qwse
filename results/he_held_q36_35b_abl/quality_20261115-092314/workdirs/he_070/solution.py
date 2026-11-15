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
    remaining = lst[:]
    toggle_min = True  # Start with minimum
    
    while remaining:
        if toggle_min:
            # Find and remove the minimum
            min_val = min(remaining)
            result.append(min_val)
            remaining.remove(min_val)
        else:
            # Find and remove the maximum
            max_val = max(remaining)
            result.append(max_val)
            remaining.remove(max_val)
        toggle_min = not toggle_min
    
    return result

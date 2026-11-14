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
    while temp:
        # Get minimum
        min_val = min(temp)
        result.append(min_val)
        temp.remove(min_val)
        if not temp:
            break
        # Get maximum
        max_val = max(temp)
        result.append(max_val)
        temp.remove(max_val)
    return result

import heapq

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
    left = 0
    right = len(lst) - 1
    lst = sorted(lst)
    
    while left <= right:
        result.append(lst[left])
        left += 1
        if left <= right:
            result.append(lst[right])
            right -= 1
    
    return result

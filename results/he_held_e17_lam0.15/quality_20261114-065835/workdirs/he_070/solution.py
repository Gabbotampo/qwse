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
    lst = heapq.heapify(lst)
    
    while lst:
        # Pop the smallest
        min_val = heapq.heappop(lst)
        result.append(min_val)
        if lst:
            # Pop the largest from the remaining
            max_val = -heapq.heappop(lst)
            result.append(max_val)
    
    return result

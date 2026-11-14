def is_sorted(lst):
    '''
    Given a list of numbers, return whether or not they are sorted
    in ascending order. If list has more than 1 duplicate of the same
    number, return False. Assume no negative numbers and only integers.
    '''
    for i in range(len(lst) - 1):
        if lst[i] > lst[i + 1]:
            return False
        if lst[i] == lst[i + 1]:
            # Check if there's more than one duplicate
            count = 0
            for j in range(i, len(lst)):
                if lst[j] == lst[i]:
                    count += 1
                    if count > 1:
                        return False
    return True

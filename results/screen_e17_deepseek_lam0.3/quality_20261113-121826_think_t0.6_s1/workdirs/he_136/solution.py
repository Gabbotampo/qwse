def largest_smallest_integers(lst):
    negatives = []
    positives = []
    for num in lst:
        if num < 0:
            negatives.append(num)
        elif num > 0:
            positives.append(num)
    a = max(negatives) if negatives else None
    b = min(positives) if positives else None
    return (a, b)

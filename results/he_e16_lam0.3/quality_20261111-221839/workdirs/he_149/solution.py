from typing import List

def sorted_list_sum(lst: List[str]) -> List[str]:
    filtered = [s for s in lst if len(s) % 2 == 0]
    filtered.sort(key=lambda x: (len(x), x))
    return filtered

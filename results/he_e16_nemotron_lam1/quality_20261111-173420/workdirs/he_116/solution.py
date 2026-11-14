import math

def sort_array(arr):
    def count_ones(n):
        return bin(n & 0x7FFFFFFF).count('1')
    
    return sorted(arr, key=lambda x: (count_ones(x), x))

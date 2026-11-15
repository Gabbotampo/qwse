from typing import List

def minSubArraySum(nums: List[int]) -> int:
    """
    Given an array of integers nums, find the minimum sum of any non-empty sub-array
    of nums.
    Example
    minSubArraySum([2, 3, 4, 1, 2, 4]) == 1
    minSubArraySum([-1, -2, -3]) == -6
    """
    if not nums:
        return 0

    min_sum = nums[0]
    current_sum = nums[0]

    for i in range(1, len(nums)):
        # Extend the current subarray ending at i
        current_sum += nums[i]
        # Update the minimum sum found so far
        if current_sum < min_sum:
            min_sum = current_sum
        # If current_sum becomes greater than min_sum, we could reset it,
        # but for pure minimum subarray (Kadane's variant), we just track min_sum.
        # However, to mimic standard Kadane's for minimum, we can also reset:
        # current_sum = min(nums[i], current_sum)
        # But the logic above is sufficient if we initialize correctly.
        # Let's refine: standard approach is to decide whether to extend or start new.
    
    # Re-implementing with the classic "extend or start new" logic for clarity:
    min_sum = nums[0]
    current_sum = nums[0]

    for i in range(1, len(nums)):
        # Either extend the previous subarray or start a new one at nums[i]
        current_sum = min(nums[i], current_sum + nums[i])
        min_sum = min(min_sum, current_sum)

    return min_sum

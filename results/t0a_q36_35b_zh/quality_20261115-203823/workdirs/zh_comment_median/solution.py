def median(nums):
    # 计算列表的中位数，列表为空时抛出 ValueError
    if not nums:
        raise ValueError("列表不能为空")
    sorted_nums = sorted(nums)  # 先对列表进行排序
    n = len(sorted_nums)
    mid = n // 2  # 中间位置
    if n % 2 == 1:
        return sorted_nums[mid]
    # 偶数个元素时取中间两个数的平均值
    return (sorted_nums[mid] + sorted_nums[mid + 1]) / 2

## 问题分析

原函数有两个主要问题：

1. **未对输入列表进行排序**：中位数的定义是基于排序后的数据。如果输入列表未排序，直接取中间位置的值会导致错误结果。例如 `[3, 1, 2]` 的中位数应该是 `2`，但原函数返回 `1`（未排序时中间位置的值）。

2. **偶数个元素时的索引计算正确，但前提是列表已排序**：`mid = n // 2` 在偶数情况下指向右中间元素，`nums[mid]` 和 `nums[mid + 1]` 确实是中间两个元素，这部分逻辑本身没错，但前提是列表已排序。

因此，核心修复是**在计算中位数之前先对列表进行排序**。

## 修复后的代码

```python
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
```
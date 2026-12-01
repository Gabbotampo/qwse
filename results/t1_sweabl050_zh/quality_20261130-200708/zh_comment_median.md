## 问题分析

这个 `median` 函数存在以下错误：

1. **未对列表进行排序**：中位数的计算前提是数据已经排序。原函数直接取索引 `mid` 和 `mid+1` 位置的元素，但如果输入列表是未排序的，结果将完全错误。例如 `[3, 1, 2]` 的中位数应该是 `2`，但原函数会返回 `nums[1] = 1`。

2. **偶数个元素时的索引计算有误**：即使列表已排序，当 `n` 为偶数时，中间两个元素的索引应该是 `mid - 1` 和 `mid`，而不是 `mid` 和 `mid + 1`。例如 `[1, 2, 3, 4]`，`n=4`，`mid=2`，中间两个元素应该是 `nums[1]=2` 和 `nums[2]=3`，但原函数取的是 `nums[2]=3` 和 `nums[3]=4`，得到 `(3+4)/2=3.5`，而正确结果应为 `(2+3)/2=2.5`。

## 修复后的代码

```python
def median(nums):
    # 计算列表的中位数，列表为空时抛出 ValueError
    if not nums:
        raise ValueError("列表不能为空")
    sorted_nums = sorted(nums)
    n = len(sorted_nums)
    mid = n // 2
    if n % 2 == 1:
        return sorted_nums[mid]
    # 偶数个元素时取中间两个数的平均值
    return (sorted_nums[mid - 1] + sorted_nums[mid]) / 2
```
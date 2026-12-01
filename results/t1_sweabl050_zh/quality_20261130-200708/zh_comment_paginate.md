## 问题原因

原代码存在两个主要问题：

1. **起始索引计算错误**：`start = page * per_page` 当 `page=1` 时，`start=per_page`，这跳过了前 `per_page` 个元素（索引 0 到 per_page-1）。正确的起始索引应该是 `(page - 1) * per_page`，这样 `page=1` 时 `start=0`。

2. **缺少边界检查**：当 `page < 1` 时没有抛出 `ValueError`；当 `page` 超出有效范围时，虽然切片操作不会报错，但应该返回空列表。此外，`per_page` 为非正数时也没有抛出 `ValueError`。

## 修复后的代码

```python
def paginate(items, page, per_page):
    # 页码从 1 开始；per_page 必须为正数，否则抛出 ValueError
    # 页码超出范围时返回空列表，page 小于 1 时抛出 ValueError
    if per_page <= 0:
        raise ValueError("per_page must be a positive number")
    if page < 1:
        raise ValueError("page must be at least 1")
    
    start = (page - 1) * per_page
    end = start + per_page
    
    # 如果起始索引已经超出列表长度，返回空列表
    if start >= len(items):
        return []
    
    return items[start:end]
```
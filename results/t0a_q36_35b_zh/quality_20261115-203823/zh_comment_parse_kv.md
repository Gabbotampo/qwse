## 问题分析

原函数存在以下几个问题：

1. **键或值两边有空格时未去除**：题目要求"键和值两边的空格都要去掉"，但原代码直接拆分，没有 `strip()`。
2. **空片段未跳过**：当字符串以分号开头、结尾，或连续分号时，`split(";")` 会产生空字符串 `""`，此时 `"".split("=")` 返回 `['']`，解包时 `key, value = ['']` 会报错（因为只有一个元素，无法解包为两个变量）。
3. **值中可能包含等号**：例如 `url=http://a.cn/?x=1`，如果直接用 `split("=")` 只按第一个等号拆分，这是正确的（`split("=")` 默认最多拆一次？不，`split("=")` 会拆所有等号，返回多个元素）。实际上 `part.split("=")` 当值中有等号时会返回多于两个元素，导致解包失败。应该用 `split("=", 1)` 限制只拆第一个等号。

## 修复后的代码

```python
def parse_kv(text):
    # 把 "键=值" 对按分号拆开，返回字典
    result = {}
    for part in text.split(";"):
        part = part.strip()
        if not part:  # 跳过空片段
            continue
        key, value = part.split("=", 1)  # 只按第一个等号拆分，值中可含等号
        result[key.strip()] = value.strip()
    return result
```
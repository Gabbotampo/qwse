## 问题分析

原函数存在以下几个问题：

1. **未去除键和值两端的空格**：题目要求"键和值两边的空格都要去掉"，但原代码直接拆分，没有 `strip()`。
2. **未跳过空片段**：当字符串以分号开头、结尾或连续分号时，`split(";")` 会产生空字符串 `""`，对空字符串调用 `split("=")` 会抛出 `ValueError`（因为找不到 `=`）。
3. **`split("=")` 只拆分第一个 `=`**：如果值中包含 `=`（如 `url=http://a.cn/?x=1`），`split("=")` 默认只拆第一个，这是正确的。但更安全的做法是用 `split("=", 1)` 明确只拆第一个。

## 修复后的代码

```python
def parse_kv(text):
    # 把 "键=值" 对按分号拆开，返回字典
    result = {}
    for part in text.split(";"):
        part = part.strip()
        if not part:  # 跳过空片段
            continue
        key, value = part.split("=", 1)  # 只拆分第一个等号
        result[key.strip()] = value.strip()
    return result
```
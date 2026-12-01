## 问题分析

原函数存在以下几个问题：

1. **没有处理空格**：题目要求"键和值两边的空格都要去掉"，但原代码直接拆分，没有去除首尾空格。
2. **没有跳过空片段**：当字符串以分号开头、结尾或连续分号时，`split(";")` 会产生空字符串 `""`，对空字符串调用 `split("=")` 会抛出 `ValueError`（因为无法拆分成两个部分）。
3. **没有处理值中包含 `=` 的情况**：如果值中包含 `=`（例如 `url=http://a.cn/?x=1`），`split("=")` 会拆分成多个部分，导致 `key, value = part.split("=")` 解包错误（`ValueError: too many values to unpack`）。

## 修复方案

1. 跳过空片段。
2. 使用 `split("=", 1)` 只拆分第一个 `=`，确保值中可以包含 `=`。
3. 对键和值去除首尾空格。

```python
def parse_kv(text):
    # 把 "键=值" 对按分号拆开，返回字典
    result = {}
    for part in text.split(";"):
        # 跳过空片段
        part = part.strip()
        if not part:
            continue
        # 只按第一个 "=" 拆分，避免值中包含 "=" 时报错
        key, value = part.split("=", 1)
        # 去除键和值两边的空格
        result[key.strip()] = value.strip()
    return result
```
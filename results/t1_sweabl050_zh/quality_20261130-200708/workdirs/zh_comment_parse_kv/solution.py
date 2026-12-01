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

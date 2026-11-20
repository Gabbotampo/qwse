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

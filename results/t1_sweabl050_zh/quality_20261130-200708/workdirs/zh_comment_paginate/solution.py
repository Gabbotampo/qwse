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

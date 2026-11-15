def render_text(tasks) -> str:
    lines = []
    for t in tasks:
        mark = "x" if t.done else " "
        tags = "".join(f" #{tag}" for tag in t.tags)
        lines.append(f"[{mark}] {t.id} {t.title}{tags}")
    return "\n".join(lines)

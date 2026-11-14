import json

def render_text(tasks) -> str:
    lines = []
    for t in tasks:
        mark = "x" if t.done else " "
        tags = "".join(f" #{tag}" for tag in t.tags)
        lines.append(f"[{mark}] {t.id} {t.title}{tags}")
    return "\n".join(lines)

def render_json(tasks) -> str:
    data = []
    for t in tasks:
        data.append({
            "id": t.id,
            "title": t.title,
            "done": t.done,
            "tags": t.tags
        })
    data.sort(key=lambda x: x["id"])
    return json.dumps(data, indent=2)
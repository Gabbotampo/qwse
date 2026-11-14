from .aggregate import count_by_level, top_messages, unique_messages
from .parse import parse_lines


def build_report(lines, top: int = 3) -> dict:
    records = parse_lines(lines)
    return {"records": len(records), "distinct": len(unique_messages(records)),
            "levels": count_by_level(records), "top": top_messages(records, top)}

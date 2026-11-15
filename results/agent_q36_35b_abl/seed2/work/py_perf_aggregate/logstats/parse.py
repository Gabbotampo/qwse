from collections import namedtuple

Record = namedtuple("Record", "ts level msg")
LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR")


def parse_line(line: str):
    """'2026-01-01T10:00:00 INFO message text' -> Record, or None for malformed lines."""
    parts = line.rstrip("\n").split(" ", 2)
    if len(parts) != 3 or parts[1] not in LEVELS:
        return None
    return Record(*parts)


def parse_lines(lines):
    return [r for r in map(parse_line, lines) if r is not None]

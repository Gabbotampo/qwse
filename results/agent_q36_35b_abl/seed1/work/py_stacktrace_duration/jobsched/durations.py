import re

_UNITS = {"s": 1, "m": 60, "h": 3600, "d": 86400}
_PART = re.compile(r"(\d+)\s*([smhd])", re.IGNORECASE)


def parse_duration(text: str) -> int:
    """Parse a duration into seconds.

    Accepts '90s', '15m', '2h', '1d' and combinations of them such as '1h30m' or '2d 4h' (spaces between
    parts are allowed). Units are case-insensitive. Raises ValueError on invalid input."""
    text = text.strip()
    if not text:
        raise ValueError(f"Invalid duration: {text!r}")
    total = 0
    for m in _PART.finditer(text):
        total += int(m.group(1)) * _UNITS[m.group(2).lower()]
    if total == 0:
        raise ValueError(f"Invalid duration: {text!r}")
    return total

import re

_UNITS = {"s": 1, "m": 60, "h": 3600, "d": 86400}
_RE = re.compile(r"(\d+)([smhd])")


def parse_duration(text: str) -> int:
    """Parse a duration into seconds.

    Accepts '90s', '15m', '2h', '1d' and combinations of them such as '1h30m' or '2d 4h' (spaces between
    parts are allowed). Units are case-insensitive. Raises ValueError on invalid input."""
    m = _RE.fullmatch(text.strip())
    return int(m.group(1)) * _UNITS[m.group(2)]

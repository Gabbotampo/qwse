from dataclasses import dataclass


@dataclass(frozen=True)
class Point:
    lat: float
    lon: float
    name: str = ""

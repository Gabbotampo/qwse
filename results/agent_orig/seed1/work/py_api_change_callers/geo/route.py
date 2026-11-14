from .distance import haversine


def route_length(points) -> float:
    """Total length in km of the path through the points, in order."""
    total = 0.0
    for a, b in zip(points, points[1:]):
        total += haversine(Point(a.lat, a.lon), Point(b.lat, b.lon))
    return total


def longest_leg(points):
    """(index, km) of the longest leg; index i is the leg from points[i] to points[i + 1]."""
    legs = [haversine(Point(a.lat, a.lon), Point(b.lat, b.lon)) for a, b in zip(points, points[1:])]
    if not legs:
        raise ValueError("need at least two points")
    i = max(range(len(legs)), key=legs.__getitem__)
    return i, legs[i]

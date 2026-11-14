from . import distance


def nearest(origin, candidates):
    if not candidates:
        return None
    return min(candidates, key=lambda c: distance.haversine(Point(origin.lat, origin.lon), Point(c.lat, c.lon)))


def within(origin, candidates, km: float) -> list:
    """Candidates at most km away from origin, nearest first."""
    pairs = [(distance.haversine(Point(origin.lat, origin.lon), Point(c.lat, c.lon)), c) for c in candidates]
    return [c for dist, c in sorted(pairs, key=lambda x: x[0]) if dist <= km]

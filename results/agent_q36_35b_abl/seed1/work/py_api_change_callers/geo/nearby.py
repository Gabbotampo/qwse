from . import distance


def nearest(origin, candidates):
    if not candidates:
        return None
    return min(candidates, key=lambda c: distance.haversine(origin, c))


def within(origin, candidates, km: float) -> list:
    """Candidates at most km away from origin, nearest first."""
    pairs = [(distance.haversine(origin, c), c) for c in candidates]
    return [c for dist, c in sorted(pairs, key=lambda x: x[0]) if dist <= km]

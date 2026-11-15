from .api import NotFound, fetch_user


def plan_report(ids) -> dict:
    """Count active users per plan."""
    counts = {}
    for uid in ids:
        try:
            user = fetch_user(uid)
        except NotFound:
            continue
        counts[user["plan"]] = counts.get(user["plan"], 0) + 1
    return counts

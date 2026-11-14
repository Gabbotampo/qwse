from . import api


def plan_report(ids) -> dict:
    """Count active users per plan."""
    counts = {}
    for uid in ids:
        try:
            user = api.fetch_user(uid)
        except api.NotFound:
            continue
        counts[user["plan"]] = counts.get(user["plan"], 0) + 1
    return counts

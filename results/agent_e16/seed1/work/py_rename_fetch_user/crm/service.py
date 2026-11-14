from .api import NotFound, fetch_user


def greeting(user_id: int) -> str:
    try:
        user = fetch_user(user_id)
    except NotFound:
        raise ValueError(f"User {user_id} not found") from None
    return f"Hello {user['name']}!"


def is_active(user_id: int) -> bool:
    try:
        return fetch_user(user_id, include_inactive=True)["active"]
    except NotFound:
        return False

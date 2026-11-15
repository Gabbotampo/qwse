import warnings
from functools import wraps

from .db import USERS


class NotFound(Exception):
    pass


def fetch_user(user_id: int, *, include_inactive: bool = False) -> dict:
    """Return a copy of the user record. Inactive users are hidden unless include_inactive is set."""
    user = USERS.get(user_id)
    if user is None or (not user["active"] and not include_inactive):
        raise NotFound(user_id)
    return dict(user)


def fetch_usr(user_id: int, *, include_inactive: bool = False) -> dict:
    """Deprecated alias for fetch_user."""
    warnings.warn(
        "fetch_usr is deprecated, use fetch_user instead",
        DeprecationWarning,
        stacklevel=2,
    )
    return fetch_user(user_id, include_inactive=include_inactive)


# Keep fetch_usr as an alias for backwards compatibility
fetch_usr.__doc__ = fetch_user.__doc__

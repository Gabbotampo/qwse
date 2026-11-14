from .db import USERS


class NotFound(Exception):
    pass


import warnings

def fetch_usr(user_id: int, *, include_inactive: bool = False) -> dict:
    """Return a copy of the user record. Inactive users are hidden unless include_inactive is set."""
    warnings.warn("crm.api.fetch_usr is deprecated; use crm.api.fetch_user instead", DeprecationWarning)
    return fetch_user(user_id, include_inactive=include_inactive)

def fetch_user(user_id: int, *, include_inactive: bool = False) -> dict:
    """Return a copy of the user record. Inactive users are hidden unless include_inactive is set."""
    user = USERS.get(user_id)
    if user is None or (not user["active"] and not include_inactive):
        raise NotFound(user_id)
    return dict(user)

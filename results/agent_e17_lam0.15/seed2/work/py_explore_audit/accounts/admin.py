from .audit import AUDIT
from .constants import ADMIN_PURGE
from .users import delete_user


def purge_user(store: dict, user_id: int, admin: str) -> None:
    """Hard delete requested by an administrator."""
    delete_user(store, user_id)
    AUDIT.write(ADMIN_PURGE, f"{admin}:{user_id}")

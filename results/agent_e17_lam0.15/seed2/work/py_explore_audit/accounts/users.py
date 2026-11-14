import logging

from . import events
from .constants import USER_CREATED, USER_REMOVED

log = logging.getLogger(__name__)


def create_user(store: dict, user_id: int, email: str) -> None:
    store[user_id] = {"email": email}
    events.publish(USER_CREATED, {"id": user_id})


def delete_user(store: dict, user_id: int) -> None:
    user = store.pop(user_id)
    log.info("user deleted: %s", user_id)
    events.publish(USER_REMOVED, {"id": user_id, "email": user["email"]})

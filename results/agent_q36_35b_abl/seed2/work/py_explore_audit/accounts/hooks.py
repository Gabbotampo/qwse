from .audit import AUDIT
from .constants import USER_CREATED, USER_REMOVED
from .events import subscribe

_NAMES = {"created": "ACCT_OPENED", "removed": "ACCT_CLOSED", "renamed": "ACCT_RENAMED"}


def _event_for(kind: str) -> str:
    return _NAMES[kind]


@subscribe(USER_CREATED)
def on_user_created(payload):
    AUDIT.write(_event_for("created"), payload["id"])


@subscribe(USER_REMOVED)
def on_user_removed(payload):
    if payload.get("soft"):
        return
    AUDIT.write(_event_for("removed"), payload["id"])

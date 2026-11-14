import json
from pathlib import Path

from .models import Task


class Storage:
    def __init__(self, path):
        self.path = Path(path)

    def load(self) -> list:
        if not self.path.exists():
            return []
        return [Task(**t) for t in json.loads(self.path.read_text())]

    def save(self, tasks: list) -> None:
        self.path.write_text(json.dumps([t.__dict__ for t in tasks], indent=1))

    def next_id(self, tasks: list) -> int:
        return max((t.id for t in tasks), default=0) + 1

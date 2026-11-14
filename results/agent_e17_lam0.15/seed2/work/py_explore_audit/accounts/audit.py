class AuditLog:
    def __init__(self):
        self.entries = []

    def write(self, event: str, subject) -> None:
        self.entries.append((event, subject))


AUDIT = AuditLog()

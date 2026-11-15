from dataclasses import dataclass


@dataclass
class Job:
    name: str
    every: int          # seconds
    last_run: float = 0.0

    def due(self, now: float) -> bool:
        return now - self.last_run >= self.every

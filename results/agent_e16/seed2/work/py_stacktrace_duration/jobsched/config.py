from .durations import parse_duration
from .jobs import Job


def load_jobs(config: list) -> list:
    """config: list of {"name": str, "every": duration string}."""
    jobs = []
    for item in config:
        jobs.append(Job(name=item["name"], every=parse_duration(item["every"])))
    return jobs

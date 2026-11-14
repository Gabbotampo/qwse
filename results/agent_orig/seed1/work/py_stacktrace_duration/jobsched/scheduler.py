class Scheduler:
    def __init__(self, jobs):
        self.jobs = list(jobs)

    def run_due(self, now: float, runner) -> list:
        ran = []
        for job in self.jobs:
            if job.due(now):
                runner(job)
                job.last_run = now
                ran.append(job.name)
        return ran

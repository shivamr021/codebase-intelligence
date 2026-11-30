"""Test utilities: a fake clock and a fake gradio_client Client/Job pair (the real submit/status/done shape)."""
from types import SimpleNamespace


class FakeClock:
    """Seconds as a float. sleep() advances time and fires done-callbacks at the exact finish moment."""

    def __init__(self, now=0.0):
        self.now, self.jobs = now, []

    def __call__(self):
        return self.now

    def sleep(self, dt):
        target = self.now + dt
        for job in self.jobs:
            if not job.fired and job.submitted_at + job.done_at <= target:
                self.now = job.submitted_at + job.done_at
                job.fired = True
                for fn in job.callbacks:
                    fn(job)
        self.now = target


class FakeJob:
    def __init__(self, clock, reply, processing_at, done_at):
        self.clock, self.reply, self.processing_at, self.done_at = clock, reply, processing_at, done_at
        self.submitted_at, self.callbacks, self.fired = clock.now, [], False
        clock.jobs.append(self)

    def elapsed(self):
        return self.clock.now - self.submitted_at

    def status(self):
        if self.elapsed() < self.processing_at:
            code = "PENDING"
        elif self.elapsed() < self.done_at:
            code = "PROCESSING"
        else:
            code = "FINISHED"
        return SimpleNamespace(code=SimpleNamespace(name=code))

    def done(self):
        return self.elapsed() >= self.done_at

    def add_done_callback(self, fn):
        self.callbacks.append(fn)

    def result(self):
        assert self.done(), "result() read before the job finished"
        return self.reply


class FakeSpace:
    """Stands in for gradio_client.Client: records each submit, returns a FakeJob with a canned reply."""

    def __init__(self, clock, reply, processing_at=0.0, done_at=1.0):
        self.clock, self.reply, self.processing_at, self.done_at, self.seen = clock, reply, processing_at, done_at, []

    def submit(self, *args, api_name):
        self.seen.append((api_name, args))
        return FakeJob(self.clock, self.reply, self.processing_at, self.done_at)

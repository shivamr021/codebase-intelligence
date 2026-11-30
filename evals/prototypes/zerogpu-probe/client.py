"""Call/timing client for the probe Space (gradio_client.Client.submit shape) with the queue split."""
import time
from collections import namedtuple
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
Call = namedtuple("Call", "scores e2e_s gradio_wait_s grab_s gpu_s rest_s overhead_s queue_share hour_ist")


class ReplyError(RuntimeError):
    """The Space's reply cannot be trusted."""


def call_question(space, model, query, ids, texts, clock=time.perf_counter, sleep=time.sleep, poll_s=0.1,
                  now=lambda: datetime.now(timezone.utc)):
    """One call. e2e = send to the job's done-callback (exact, not poll-rounded). Gradio wait = send to the first
    poll that shows PROCESSING (resolution poll_s). Grab wait and in-function seconds come from the Space's reply."""
    hour = now().astimezone(IST).hour
    t0 = clock()
    job = space.submit(model, query, ids, texts, api_name="/rerank")
    finished, seen = [], None
    job.add_done_callback(lambda _f: finished.append(clock()))
    while not finished:
        if seen is None and job.status().code.name == "PROCESSING":
            seen = clock()
        if not finished:
            sleep(poll_s)
    e2e = finished[0] - t0
    reply = job.result()
    if len(reply["scores"]) != len(ids):
        raise ReplyError(f"{len(reply['scores'])} scores for {len(ids)} pairs")
    if list(reply["ids"]) != list(ids):
        raise ReplyError("reply pair order differs from the request")
    wait = rest = share = None  # PROCESSING never seen: the split is unknown, not guessed
    if seen is not None:
        wait = seen - t0
        rest = e2e - wait - reply["grab_s"] - reply["gpu_s"]
        share = (wait + reply["grab_s"]) / e2e
    return Call(reply["scores"], e2e, wait, reply["grab_s"], reply["gpu_s"], rest, e2e - reply["gpu_s"], share, hour)


def summarize(values):
    """Median, p90 (nearest rank: the ceil(0.9*n)-th smallest) and max."""
    v = sorted(values)
    n = len(v)
    mid = (v[(n - 1) // 2] + v[n // 2]) / 2
    return {"median": mid, "p90": v[-(-9 * n // 10) - 1], "max": v[-1]}

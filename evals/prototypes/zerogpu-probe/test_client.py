"""Call/timing client: one call = one question = its 50 pairs; replies are checked before any number is kept."""
from datetime import datetime, timezone

import pytest

from client import ReplyError, call_question
from fakes import FakeClock, FakeSpace

IDS = ["p1", "p2", "p3"]
TEXTS = ["alpha", "beta", "gamma"]


def run(reply, processing_at=0.0, done_at=1.0, now=None):
    clock = FakeClock()
    space = FakeSpace(clock, reply, processing_at, done_at)
    when = now or (lambda: datetime(2026, 11, 21, 8, 35, tzinfo=timezone.utc))
    got = call_question(space, "gte", "how does X work", IDS, TEXTS, clock=clock, sleep=clock.sleep, poll_s=0.125, now=when)
    return got, space


def test_queue_split_wall_seconds_hour_and_request_are_recorded():
    """Catches: a wrong request, wrong span for the Gradio wait (send to first PROCESSING), a rest that is not
    e2e minus the three parts, a queue share that leaves out the GPU grab wait, or a UTC hour reported as IST."""
    reply = {"ids": IDS, "scores": [0.5, -1.25, 2.0], "gpu_s": 2.5, "grab_s": 0.5}
    got, space = run(reply, processing_at=0.375, done_at=4.0)
    assert got.scores == [0.5, -1.25, 2.0]
    assert got.e2e_s == 4.0
    assert got.gradio_wait_s == 0.375
    assert got.grab_s == 0.5
    assert got.gpu_s == 2.5
    assert got.rest_s == 0.625       # 4.0 - 0.375 - 0.5 - 2.5
    assert got.overhead_s == 1.5     # 4.0 - 2.5
    assert got.queue_share == 0.21875  # (0.375 + 0.5) / 4.0
    assert got.hour_ist == 14        # 08:35 UTC = 14:05 IST
    assert space.seen == [("/rerank", ("gte", "how does X work", IDS, TEXTS))]


def test_reply_with_fewer_scores_than_pairs_raises():
    """Catches: a silently truncated reply that zip() would pair with the first ids and report as a full question."""
    reply = {"ids": IDS, "scores": [0.5, -1.25], "gpu_s": 0.5, "grab_s": 0.25}
    with pytest.raises(ReplyError, match="2 scores for 3 pairs"):
        run(reply)


def test_reply_with_pairs_in_another_order_raises():
    """Catches: scores matched to the wrong chunks because the Space reordered (e.g. sorted by length) its batch."""
    reply = {"ids": ["p2", "p1", "p3"], "scores": [0.5, -1.25, 2.0], "gpu_s": 0.5, "grab_s": 0.25}
    with pytest.raises(ReplyError, match="order"):
        run(reply)


def test_summary_median_p90_and_max_use_nearest_rank_p90():
    """Catches: p90 taken as max, or as an interpolated value, or the median taken from an unsorted list."""
    from client import summarize
    shuffled = [7, 1, 20, 12, 3, 18, 9, 15, 5, 11, 2, 19, 8, 14, 4, 17, 10, 13, 6, 16]  # 1..20
    assert summarize(shuffled) == {"median": 10.5, "p90": 18, "max": 20}   # p90 = 18th of 20 (ceil(0.9*20))
    assert summarize([6, 2, 4, 1, 5, 3]) == {"median": 3.5, "p90": 6, "max": 6}  # n=6: ceil(5.4)=6th


def test_call_finished_before_any_poll_saw_processing_leaves_gradio_wait_unknown():
    """Catches: a crash (None minus float) that burns a measured call's quota, or a made-up wait that skews the split."""
    reply = {"ids": IDS, "scores": [0.5, -1.25, 2.0], "gpu_s": 0.5, "grab_s": 0.25}
    got, _ = run(reply, processing_at=0.0625, done_at=0.0625)  # done before the first poll after submit
    assert got.e2e_s == 0.0625
    assert got.gradio_wait_s is None and got.rest_s is None and got.queue_share is None

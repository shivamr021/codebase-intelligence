"""lane_probe: is a heavy lane alive? Two reads 60 s apart over <log>, <log>.pid, <log>.exit.
Run from code-models/: PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider test_lane_probe.py

Fixture: a temp log; a fake /proc reader (pid -> start time, None = no such process) and a fake
clock, so no real process or sleep is used.
"""
import os
import tempfile
import unittest

PID, START = 4242, 987654


class Lane:
    def __init__(self, pid_line=f"{PID} {START}\n"):
        self.tmp = tempfile.TemporaryDirectory()
        self.log = os.path.join(self.tmp.name, "6d-1")
        open(self.log, "w").close()
        if pid_line is not None:
            with open(self.log + ".pid", "w") as fh:
                fh.write(pid_line)

    def say(self, line):
        with open(self.log, "a") as fh:
            fh.write(line + "\n")


def proc(table):
    return lambda pid: table.get(pid)


class TestProbe(unittest.TestCase):
    # Break: RUNNING from more log lines instead of a larger done, or from the second read alone.
    def test_done_grows_10_to_14_with_the_same_pid_and_start_time_is_running(self):
        import lane_probe
        lane = Lane()
        lane.say("PROGRESS phase=load ts=1000")
        lane.say("PROGRESS done=10 total=200 ts=1050")
        first = lane_probe.read(lane.log, proc({PID: START}), now=1060)
        lane.say("PROGRESS done=14 total=200 ts=1100")
        second = lane_probe.read(lane.log, proc({PID: START}), now=1120)
        verdict, evidence = lane_probe.verdict(first, second)
        self.assertEqual(verdict, "RUNNING")
        self.assertIn("done 10->14", evidence)

    # Break: a verdict from one look (a lane that printed done=10 once and then hung looks alive).
    def test_one_read_alone_is_unknown_even_with_a_done_line(self):
        import lane_probe
        lane = Lane()
        lane.say("PROGRESS done=10 total=200 ts=1050")
        first = lane_probe.read(lane.log, proc({PID: START}), now=1060)
        self.assertEqual(lane_probe.verdict(first)[0], "UNKNOWN")

    # Break: a quiet memory wait (done unchanged) read as STALLED.
    def test_done_unchanged_but_a_waiting_mem_line_newer_than_read_1_is_waiting_mem(self):
        import lane_probe
        lane = Lane()
        lane.say("PROGRESS done=10 total=200 ts=1050")
        first = lane_probe.read(lane.log, proc({PID: START}), now=1060)
        lane.say("WAITING-MEM avail_mb=9000 ts=1090")
        second = lane_probe.read(lane.log, proc({PID: START}), now=1120)
        self.assertEqual(lane_probe.verdict(first, second)[0], "WAITING-MEM")

    # Break: liveness from the pid alone; a pid the kernel gave to another process passes.
    def test_pid_alive_with_another_start_time_is_dead(self):
        import lane_probe
        lane = Lane()
        lane.say("PROGRESS done=10 total=200 ts=1050")
        first = lane_probe.read(lane.log, proc({PID: START + 1}), now=1060)
        lane.say("PROGRESS done=14 total=200 ts=1100")  # a done that grows must not rescue a reused pid
        second = lane_probe.read(lane.log, proc({PID: START + 1}), now=1120)
        self.assertEqual(lane_probe.verdict(first, second)[0], "DEAD")


if __name__ == "__main__":
    unittest.main()

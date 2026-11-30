"""Space app core: picks the model's scorer, scores one question's pairs, echoes the ids, times the GPU span."""
import sys

sys.path.insert(0, "space")
from app_core import serve  # noqa: E402


class FakeScorer:
    def __init__(self, scores):
        self.scores, self.calls = scores, []

    def __call__(self, query, texts):
        self.calls.append((query, list(texts)))
        return list(self.scores)


class Clock:
    def __init__(self, *ticks):
        self.ticks = list(ticks)

    def __call__(self):
        return self.ticks.pop(0)


def test_serve_uses_the_named_models_scorer_echoes_ids_and_times_gpu_grab_and_scoring():
    """Catches: the wrong model's scorer used, ids not echoed (client cannot detect reordering), a GPU-grab wait that
    is not entry-to-first-line-inside-GPU, or in-function timing that includes the grab wait."""
    gte, jina = FakeScorer([0.5, -1.0]), FakeScorer([9.0, 9.0])
    out = serve({"jina": jina, "gte": gte}, "gte", "why", ["a", "b"], ["t1", "t2"],
                entered_at=1000.0, clock=Clock(10.0, 11.75), now=lambda: 1000.625)
    assert out == {"ids": ["a", "b"], "scores": [0.5, -1.0], "gpu_s": 1.75, "grab_s": 0.625}
    assert gte.calls == [("why", ["t1", "t2"])]
    assert jina.calls == []

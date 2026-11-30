"""Space request handling without torch or gradio, so it can be tested with fake scorers."""
import time


def serve(scorers, model, query, ids, texts, entered_at, clock=time.perf_counter, now=time.time):
    """Runs as the first lines inside the @spaces.GPU function. `entered_at` (time.time) was read in the plain
    handler before the GPU request, so now() - entered_at is the GPU grab wait; gpu_s times only the scoring."""
    grab_s = now() - entered_at
    t0 = clock()
    scores = scorers[model](query, texts)
    return {"ids": list(ids), "scores": list(scores), "gpu_s": clock() - t0, "grab_s": grab_s}

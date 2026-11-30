import time, json
from gradio_client import Client
from huggingface_hub import get_token
c = Client('shivamr021/p4-zerogpu-probe', token=get_token(), verbose=False)
out = []
for i in range(12):
    t = time.perf_counter(); fin = []
    job = c.submit(api_name='/info'); job.add_done_callback(lambda _f: fin.append(time.perf_counter()))
    while not fin: time.sleep(0.02)
    out.append(round(fin[0] - t, 3))
print(sorted(out)); print('NOOP-ROUNDTRIP-S', out)

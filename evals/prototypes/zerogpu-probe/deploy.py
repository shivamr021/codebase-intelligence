"""Outward step 1: create the one allowed Space (private, Gradio, ZeroGPU), upload space/, wait until RUNNING.
  deploy.py create|wait   (prints stage only; the token is never read or printed here)"""
import sys
import time

from huggingface_hub import HfApi

REPO = "shivamr021/p4-zerogpu-probe"
api = HfApi()

if sys.argv[1] == "create":
    api.create_repo(REPO, repo_type="space", space_sdk="gradio", space_hardware="zero-a10g", private=True, exist_ok=False)
    api.upload_folder(folder_path="space", repo_id=REPO, repo_type="space",
                      ignore_patterns=["__pycache__", "*.pyc"])
    info = api.space_info(REPO)
    print("created private=", info.private, "hardware=", info.runtime.hardware if info.runtime else None)
else:
    last = None
    for _ in range(120):
        rt = api.get_space_runtime(REPO)
        if rt.stage != last:
            print("stage", rt.stage, "hardware", rt.hardware, flush=True)
            last = rt.stage
        if rt.stage in ("RUNNING", "RUNTIME_ERROR", "BUILD_ERROR", "CONFIG_ERROR", "NO_APP_FILE"):
            break
        time.sleep(15)

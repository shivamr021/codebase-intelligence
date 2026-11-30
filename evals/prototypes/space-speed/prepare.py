"""Setup (lane .venv, untimed, never scored): ONNX int8 by dynamic quantisation (V2) for both models, then
pins (sha256 of every model file this lane loads) -> data/pins.json.
  jina: the pinned fastembed model.onnx -> models/jina-int8/onnx/model.onnx (+ the snapshot's tokenizer files,
        so fastembed loads it with specific_model_path and the same tokenizer and input limit)
  gte:  optimum export (models/gte-onnx-fp32, logs/export-gte.log) -> models/gte-int8/model.onnx"""
import hashlib
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
P4 = os.path.dirname(HERE)
JINA_SNAP = os.path.join(P4, "shared/data/models/models--jinaai--jina-reranker-v2-base-multilingual/snapshots/"
                         "9cfeff2df7d40d1b78e75e5e9cebec92a99813c9")
GTE_FP32 = os.path.join(HERE, "models", "gte-onnx-fp32")
JINA_INT8 = os.path.join(HERE, "models", "jina-int8")
GTE_INT8 = os.path.join(HERE, "models", "gte-int8")


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def quantize(src, dst):
    from onnxruntime.quantization import QuantType, quantize_dynamic
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(dst):
        tmp = dst + ".tmp.onnx"
        quantize_dynamic(src, tmp, weight_type=QuantType.QInt8)
        os.replace(tmp, dst)


def main():
    quantize(os.path.join(JINA_SNAP, "onnx", "model.onnx"), os.path.join(JINA_INT8, "onnx", "model.onnx"))
    for f in ("config.json", "special_tokens_map.json", "tokenizer.json", "tokenizer_config.json"):
        shutil.copyfile(os.path.join(JINA_SNAP, f), os.path.join(JINA_INT8, f))
    quantize(os.path.join(GTE_FP32, "model.onnx"), os.path.join(GTE_INT8, "model.onnx"))
    for f in ("config.json", "special_tokens_map.json", "tokenizer.json", "tokenizer_config.json"):
        shutil.copyfile(os.path.join(GTE_FP32, f), os.path.join(GTE_INT8, f))
    from importlib.metadata import version
    pins = {"jina_fp32_onnx": sha_file(os.path.join(JINA_SNAP, "onnx", "model.onnx")),
            "jina_int8_onnx": sha_file(os.path.join(JINA_INT8, "onnx", "model.onnx")),
            "gte_fp32_onnx": sha_file(os.path.join(GTE_FP32, "model.onnx")),
            "gte_int8_onnx": sha_file(os.path.join(GTE_INT8, "model.onnx")),
            "quantize": "onnxruntime.quantization.quantize_dynamic(weight_type=QInt8), defaults otherwise",
            "versions": {k: version(k) for k in ("onnxruntime", "onnx", "optimum", "optimum-onnx", "torch", "transformers")}}
    os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
    tmp = os.path.join(HERE, "data", ".pins.json.tmp")
    with open(tmp, "w") as fh:
        json.dump(pins, fh, indent=1)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, os.path.join(HERE, "data", "pins.json"))
    print(json.dumps(pins))


if __name__ == "__main__":
    main()

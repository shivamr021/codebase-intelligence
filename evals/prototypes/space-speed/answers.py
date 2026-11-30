"""Lane qf-p4-lab2-speed answers (P4/.venv-app; rerankers/ and shared/ imported read only). Untimed.
  answers.py gate  --jina C --gte C       V0 re-scored on gate50 vs the saved V0 caches (1e-4); re-sort checks
  answers.py table --plan data/plan.json  answer rows: dev strict span-hit@5, fixes/losses vs V0, diff on dev500"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P4 = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(P4, "rerankers"))
import variants  # noqa: E402

JINA_V0 = "/home/anshu0312/worktrees/.lane-reports/quality-fix/prototypes/reports/replay-scratch/scores-70ee21e7ff95.jsonl"
GTE_V0 = os.path.join(P4, "shared/data/runs/20261121-082311-p4-lab-gte-6d/scores-gte-6d-4d192fe85064.jsonl")
JINA_V0_ST = {"model_onnx_sha256": "0ef3f7978f7bc52360864d74edc1a0e03d159af770a7767c4d5943496e616012",
              "model": "models--jinaai--jina-reranker-v2-base-multilingual", "revision": "9cfeff2df7d40d1b78e75e5e9cebec92a99813c9",
              "batch": 4, "mem_pool": "off", "threads": 8, "fastembed": "0.9.1", "onnxruntime": "1.32.0", "max_length": 1024}
GTE_V0_ST = {"arm": "gte-6d", "batch": 4, "device": "cpu", "dtype": "float32", "instruction": None, "max_length": 8192,
             "model": "Alibaba-NLP/gte-reranker-modernbert-base", "onnx_mem_pool": "n/a (torch, not ONNX)",
             "revision": "f7481e6055501a30fb19d090657df9ec1f79ab2c", "score": "raw logit", "threads": 8,
             "runtime": {"tokenizers": "0.22.2", "torch": "2.9.1+cpu", "transformers": "4.57.6"},
             "weight_sha256": "13c533d902d6a48fa97375c6856c3e60854f9228ea760e3fc18ebde057e0cf31"}
SAVED_DEV = {"jina": 99, "gte": 101}  # 6d-3 run-1 (P4-r7-replay.md:8-20); gte-6d run-1 JSON dev strict5


def pairs_index():
    """{(q, id): sha256 of text} and the dev key list, streamed from rerankers/data/pairs.jsonl."""
    h, dev = {}, []
    with open(os.path.join(P4, "rerankers", "data", "pairs.jsonl")) as fh:
        for line in fh:
            p = json.loads(line)
            h[(p["q"], p["id"])] = p["h"]
            if p["part"] == "dev":
                dev.append((p["q"], p["id"]))
    return h, dev


def by_id(scores_qh, h, keys):
    return {k: scores_qh[(k[0], h[k])] for k in keys if (k[0], h[k]) in scores_qh}


def v0(model, h, keys):
    path, st = (JINA_V0, JINA_V0_ST) if model == "jina" else (GTE_V0, GTE_V0_ST)
    got = by_id(variants.read_scores(path, st), h, keys)
    if len(got) != len(keys):
        raise SystemExit(f"BRIEF-WRONG {path}:1 observed={len(keys) - len(got)} of {len(keys)} pairs missing")
    return got


def cache(path):
    """A lane cache (settings header, (q, id) rows) -> {(q, id): score}; its header is its own settings."""
    with open(path) as fh:
        st = json.loads(fh.readline())["settings"]
    rows = variants.read_scores(path, st)  # keyed (q, h)
    out = {}
    with open(path) as fh:
        next(fh)
        for line in fh:
            r = json.loads(line)
            out[(r["q"], r["id"])] = rows[(r["q"], r["h"])]
    return out, st


class Dev:
    def __init__(self):
        from build_pairs import query_sets
        from evallane import hits5, resort
        self.hits5, self.resort = hits5, resort
        self.qs = query_sets()["dev"]
        self.pools = json.load(open(os.path.join(P4, "rerankers", "data", "pools.json")))["pools"]
        self.texts = {}
        with open(os.path.join(P4, "rerankers", "data", "pairs.jsonl")) as fh:
            for line in fh:
                p = json.loads(line)
                self.texts[p["id"]] = p["text"]

    def hits(self, scores, k=50, keep_tail=True):
        """{qid: strict span-hit@5} after the lane's re-sort (rerank_top) of each saved pool."""
        ranked = {}
        for x in self.qs:
            pool = self.pools[x["id"]]
            ent = {e["id"]: e for e in pool}
            ids = variants.rerank_top([e["id"] for e in pool], {e["id"]: scores[(x["id"], e["id"])] for e in pool[:k]},
                                      k, keep_tail)
            ranked[x["id"]] = [ent[i] for i in ids]
        return self.hits5(self.qs, ranked), ranked

    def official(self, scores):
        """The 6d code path (evallane.resort -> shared/rerank.py rerank_saved) on the same scores."""
        return self.resort(self.qs, self.pools, self.texts, scores)


def cmd_gate(a):
    h, dev = pairs_index()
    out = {}
    for model, path in (("jina", a.jina), ("gte", a.gte)):
        new, st = cache(path)
        ref = v0(model, h, list(new))
        res = variants.gate(new, ref)
        out[model] = dict(res, cache=path, threads=st["threads"])
        print(f"gate {model}: {res['pairs']} pairs max_abs_diff {res['max_abs_diff']:.3g} flat {res['flat']} -> "
              f"{'PASS' if res['ok'] else 'FAIL'}")
    d = Dev()
    for model in ("jina", "gte"):
        s = v0(model, h, dev)
        hits, ranked = d.hits(s)
        off = d.official(s)
        same = sum([e["id"] for e in ranked[x["id"]]] == [e["id"] for e in off[x["id"]]] for x in d.qs)
        n = sum(hits.values())
        out[model + "_resort"] = {"same_order_as_6d_path": same, "dev": n, "saved_dev": SAVED_DEV[model]}
        print(f"resort {model}: lane order == 6d path order {same}/120; dev {n}/120 (saved {SAVED_DEV[model]})")
        if same != 120 or n != SAVED_DEV[model]:
            out["fail"] = True
    ok = all(out[m]["ok"] for m in ("jina", "gte")) and not out.get("fail")
    print("GATE " + ("PASS" if ok else "FAIL -> BRIEF-WRONG"))
    with open(os.path.join(HERE, "logs", "gate.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    return 0 if ok else 1


def keys_of(name):
    return [tuple(k) for k in json.load(open(os.path.join(HERE, "data", f"sample-{name}.json")))["pairs"]]


def max_diff(a, b, keys):
    return max(abs(a[k] - b[k]) for k in keys)


def cmd_table(a):
    """One answer row per plan entry. kind: v0 | full (run1 covers all dev) | overlay (run1 laid over V0) |
    resort (V0 scores, rerank_top k / keep_tail). run2 (optional) re-scored the same or the dev500 keys."""
    h, dev = pairs_index()
    d = Dev()
    d500 = keys_of("dev500")
    base, base_hits, rows = {}, {}, []
    for e in json.load(open(a.plan)):
        m = e["model"]
        if m not in base:
            base[m] = v0(m, h, dev)
            base_hits[m] = d.hits(base[m])[0]
        s, run1, run2 = base[m], None, None
        if e["kind"] in ("full", "overlay"):
            run1, st = cache(e["run1"])
            s = run1 if e["kind"] == "full" else variants.overlay(base[m], run1)
            missing = [k for k in dev if k not in s]
            if missing:
                raise SystemExit(f"{e['run1']}: {len(missing)} dev pairs missing")
        hits = d.hits(s, e.get("k", 50), e.get("keep_tail", True))[0]
        fixes, losses = variants.fixes_losses(base_hits[m], hits)
        row = {"model": m, "variant": e["variant"], "kind": e["kind"], "dev": sum(hits.values()), "fixes": fixes,
               "losses": losses, "dev500_max_abs_diff_vs_v0": max_diff(s, base[m], d500),
               "rescored_pairs": len(run1) if run1 else 0}
        if e.get("run2"):
            r2, _ = cache(e["run2"])
            shared = [k for k in r2 if k in (run1 or {})]
            row["run2"] = {"pairs": len(shared), "max_abs_diff": max_diff(r2, run1, shared),
                           "match": max_diff(r2, run1, shared) <= 1e-4, "file": e["run2"]}
        if e.get("run2_batchmates"):  # dev500 only: same pairs, other batch-mates
            rb, _ = cache(e["run2_batchmates"])
            row["run2_batchmates"] = {"pairs": len(rb), "max_abs_diff": max_diff(rb, run1, list(rb)), "file": e["run2_batchmates"]}
        rows.append(row)
        r2 = row.get("run2", {})
        print(f"{m} {e['variant']}: dev {row['dev']}/120 fixes {len(fixes)} losses {len(losses)} "
              f"dev500 diff {row['dev500_max_abs_diff_vs_v0']:.3g} rescored {row['rescored_pairs']} "
              f"run2 {r2.get('max_abs_diff', '-')} {r2.get('match', '-')}")
    with open(os.path.join(HERE, "data", f"answers-{os.path.basename(a.plan)}"), "w") as fh:
        json.dump({"rows": rows, "fixes_losses_detail": {r["variant"] + "@" + r["model"]: [r["fixes"], r["losses"]] for r in rows}}, fh, indent=1)
    return 0


def cmd_sample_diff(a):
    """V1 rule: run1 scored only dev500; its max abs diff vs V0 on those keys (full dev re-score only if > 1e-4)."""
    h, dev = pairs_index()
    for path in a.files.split(","):
        r1, st = cache(path)
        b = v0(st["model_key"], h, list(r1))
        print(f"{path}: {len(r1)} pairs max_abs_diff vs V0 {max_diff(r1, b, list(r1)):.3g}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("gate", "table", "sample-diff"))
    ap.add_argument("--files")
    ap.add_argument("--jina")
    ap.add_argument("--gte")
    ap.add_argument("--plan")
    a = ap.parse_args()
    sys.exit({"gate": cmd_gate, "table": cmd_table, "sample-diff": cmd_sample_diff}[a.what](a))

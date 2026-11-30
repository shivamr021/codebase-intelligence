"""The P5 run driver (seam S-RUN, PF section I), part 1: the guard and the bar. No model is called here.
guard(...)  `MANIFEST-r9.json` hashes, a green P1-P5 test log, the gate, and the one index (QAD20: the manifest's
            `index_sha256` is index.py's sha256 now, each repo's fresh unit pass fingerprint is its units-n
            `units_sha256`); else prints `BLOCKED not-fixed <what>` and stops. Never opens the old units-<repo>.json lists.
bar(parts)  the six-part bar, fixed before run 1: `KEEP-CANDIDATE` only when all six hold, else `NOT KEPT` naming each
            failed part; prints the dev sign-test p.
fresh_store(path)  run 2's `Vectors` store: `BLOCKED store-not-empty` on a path that exists, else empty, never seeded.
--guard-only --manifest P --test-log P --gate P --units-dir P --data P  prints `GUARD OK`.
Part 2, the same flags plus --out D [--baselines P]: PF section I steps 2-7 in a new folder D: baselines check, row N
(index.build_row_n) and its gate (index.gate_n), embed, score N and N-raw, freeze, run 2 from a fresh store, bar.
Run under run.sh; information lines (e* `mixed-run`, by language, widened, free-line causes) never enter the bar."""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.realpath(os.path.join(HERE, "..", "..", "shared"))
if SHARED not in sys.path:
    sys.path.append(SHARED)
import retrieval as R  # noqa: E402
from retrieval import sign_test, units_fingerprint  # noqa: E402

INDEX = os.path.join(HERE, "index.py")
GATE_KEYS = ("test_files_indexed", "test_signal_failures", "lost_library_lines", "line_mismatch", "gap18")
GREEN = re.compile(r"^=*\s*([1-9]\d*) passed in \d+(\.\d+)?s(\s*\([\d:]+\))?\s*=*$")  # all passed, at least one
SETS = ("dev", "heldout", "github")
FREE = ("between", "sweep")  # free-line pieces (coverage.py:277, :292)
RUNS = os.path.join(SHARED, "data", "runs")
E_STAR = {"dev": os.path.join(RUNS, "20261122-205222-p4-swap-index", "step-e.json"),  # PF I: R/step-e.json
          "github": os.path.join(RUNS, "20261123-152446-p4-swap-coverage", "row-e.json")}  # and RUN/row-e.json
VEC_TOL, SCORE_TOL = 1e-5, 1e-4
_MODS = {}


def _load(name):
    """index.py or rescore.py of this folder, loaded by path once (index.py:23-27)."""
    if name not in _MODS:
        spec = importlib.util.spec_from_file_location(f"lane_run_{name}", os.path.join(HERE, f"{name}.py"))
        _MODS[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_MODS[name])
    return _MODS[name]


def _sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _stop(what):
    print(f"BLOCKED not-fixed {what}")
    raise SystemExit(1)


def _manifest(path):
    """The manifest document; every file it lists, named relative to it, re-hashed now."""
    try:
        doc = _json(path)
        files = doc["files"]
    except (OSError, ValueError, KeyError, TypeError) as err:
        _stop(f"manifest {path}: {err!r}")
    if not isinstance(files, dict) or not files:
        _stop(f"manifest {path}: no `files` map")
    folder = os.path.dirname(os.path.abspath(path))
    for name, want in sorted(files.items()):
        got = os.path.join(folder, name)
        if not os.path.isfile(got):
            _stop(f"manifest {name} is missing")
        if _sha(got) != want:
            _stop(f"manifest {name} sha256 differs")
    return doc


def _test_log(path):
    """The P1-P5 pytest log's summary (last non-blank) line says only `N passed`, N > 0."""
    try:
        with open(path, encoding="utf-8") as fh:
            lines = [x.strip() for x in fh.read().splitlines() if x.strip()]
    except OSError as err:
        _stop(f"test-log {path}: {err!r}")
    if not lines or not GREEN.match(lines[-1]):
        _stop(f"test-log summary is not all passed: {lines[-1] if lines else '(empty)'!r}")


def _gate(path):
    """The gate result holds 0 for each of its five counts."""
    try:
        doc = _json(path)
        bad = [f"{k}={doc.get(k)!r}" for k in GATE_KEYS if doc.get(k) != 0]
    except (OSError, ValueError, AttributeError) as err:
        _stop(f"gate {path}: {err!r}")
    if bad:
        _stop("gate " + " ".join(bad))


def _index(doc, units_dir, data):
    """QAD20: the manifest froze against index.py as it is now, and each repo's fresh unit pass gives its units-n
    fingerprint. The units come from index.units_n only; no old units-<repo>.json list is opened."""
    if doc.get("index_sha256") != _sha(INDEX):
        _stop("index index_sha256 differs from sha256 of index.py now")
    units = doc.get("units")
    if not isinstance(units, dict) or not units:
        _stop("index no `units` map of repos")
    ix = _load("index")
    for repo, pin in sorted(units.items()):
        path = os.path.join(units_dir, f"units-n-{repo}.json")
        if not os.path.isfile(path) or _sha(path) != pin:
            _stop(f"index units-n-{repo}.json is missing or its sha256 differs from the pin")
        try:
            want = _json(path)["units_sha256"]
        except (ValueError, KeyError, TypeError) as err:
            _stop(f"index units-n-{repo}.json holds no units_sha256: {err!r}")
        fresh = units_fingerprint([(repo, {"units": ix.units_n(os.path.join(data, repo), repo)})])
        if fresh != want:
            _stop(f"index units_sha256 of {repo}: fresh unit pass {fresh[:12]} != units-n {str(want)[:12]}")


def guard(manifest, test_log, gate, units_dir, data):
    """Returns None when every check holds; else prints one `BLOCKED not-fixed <what>` line and raises SystemExit."""
    doc = _manifest(manifest)
    _test_log(test_log)
    _gate(gate)
    _index(doc, units_dir, data)


def _fails(parts):
    """(part, why) for each of the six parts that does not hold; a missing or malformed part fails."""
    checks = {
        "gate": lambda g: [f"{k}={g.get(k)!r}" for k in GATE_KEYS if g.get(k) != 0],
        "questions": lambda q: ([] if q.get("manifest_ok") is True else [f"manifest_ok={q.get('manifest_ok')!r}"])
        + [f"{k}={q.get(k)!r}" for k in ("test_golds", "unread") if q.get(k) != 0 or isinstance(q.get(k), bool)],
        "github": lambda s: [] if s["N"] >= s["base"] else [f"N={s['N']} < base={s['base']}"],
        "dev": lambda s: [] if s["losses"] <= s["fixes"] else [f"losses={s['losses']} > fixes={s['fixes']}"],
        "heldout": lambda s: [] if s["N"] >= s["base"] else [f"N={s['N']} < base={s['base']}"],
        "run2": lambda s: [] if s["flips"] == 0 else [f"flips={s['flips']}"],
    }
    out = []
    for part, check in checks.items():
        try:
            why = check(parts[part])
        except (KeyError, TypeError, AttributeError) as err:
            why = [f"malformed {err!r}"]
        if why:
            out.append((part, why))
    return out


def bar(parts):
    """PF section I bar over the six parts (`gate`, `questions`, `github`, `dev`, `heldout`, `run2`)."""
    dev = parts.get("dev") if isinstance(parts, dict) else None
    if isinstance(dev, dict) and isinstance(dev.get("fixes"), int) and isinstance(dev.get("losses"), int):
        print(f"SIGN-TEST dev fixes={dev['fixes']} losses={dev['losses']} p={sign_test(dev['fixes'], dev['losses']):.4g}")
    fails = _fails(parts if isinstance(parts, dict) else {})
    if not fails:
        return "KEEP-CANDIDATE"
    return "NOT KEPT " + "; ".join(f"{part} ({', '.join(why)})" for part, why in fails)


def fresh_store(path, settings=None):
    """Run 2's store (PF:36): a `Vectors` (coverage.py:385-427) with no R/freeze start cache and nothing to resume, so
    every vector it returns is embedded in this process. A path that exists already stops the run untouched."""
    if os.path.lexists(path):
        print(f"BLOCKED store-not-empty {path}")
        raise SystemExit(1)
    import base64
    import numpy as np
    C = _load("index").C
    store = object.__new__(C.Vectors)  # its __init__ would seed 19953 R/freeze vectors (coverage.py:393-396)
    store.np, store.b64, store.path, store.v, store.app, store.seeded, store.reused = np, base64, path, {}, None, 0, 0
    C.E.W.write_safe(path, json.dumps({"settings": settings}, sort_keys=True) + "\n")  # header as coverage.py:397-399
    return store


def _meta(E):
    """RUN's run metadata (coverage.py:679-681): E.start under run.sh (LANE_LOG set: socket guard, pid, heartbeat);
    outside it, the same pins and settings only."""
    meta = E.start() if os.environ.get("LANE_LOG") else {"pins_before": E.pins(), "settings": E.settings()}
    meta.setdefault("lane_code", {})["fixplan"] = {f: _sha(os.path.join(HERE, f)) for f in sorted(os.listdir(HERE))
                                                  if f.endswith((".py", ".sh"))}
    return meta


def _baselines(path, doc):
    """Step 2: 6d* (`baselines-r9.json`, rescore.py --write-baselines) hashed before N is scored, and per set whether
    its gold is the frozen file this run reads (sha256 equal to the manifest pin)."""
    try:
        base = _json(path)
        same = {s: base["gold"][s]["sha256"] == doc["files"].get(f"queries-r9-{s}.json") for s in SETS}
        print(f"BASELINES sha256 {_sha(path)} {path} " + " ".join(f"{s}={base['sets'][s]['hits']}" for s in SETS))
    except (OSError, ValueError, KeyError, TypeError) as err:
        print(f"BLOCKED baselines {path}: {err!r}")
        raise SystemExit(1)
    print("BASELINES gold " + " ".join(f"{s}={'frozen' if v else 'DIFFERS'}" for s, v in same.items()), flush=True)
    return base, same


def _row_n(ix, repos, data):
    """Step 3: row N from index.build_row_n only, gated by index.gate_n; the five counts summed over repos, line-mismatch
    with free-line pieces off (PF I bar 1)."""
    pieces, gate, free = [], dict.fromkeys(GATE_KEYS, 0), {}
    for repo in repos:
        root = os.path.join(data, repo)
        got = ix.build_row_n(root, repo)
        full, off = ix.gate_n(root, got), ix.gate_n(root, [p for p in got if p["kind"] not in FREE])
        for k, v in zip(GATE_KEYS, (len(full["test_files_indexed"]), len(full["test_signal_failures"]),
                                    sum(full["lost"].values()), off["lost"]["line-mismatch"], full["gap18"])):
            gate[k] += v
        free[repo] = {k: sum(p["kind"] == k for p in got) for k in FREE}
        pieces += got
    return pieces, gate, free


def _questions(folder, repos, ix, data):
    """The frozen r9 sets; a record without repo, question and gold span, or outside the index, is never scored."""
    need, qs, bad, test_golds = ("repo", "question", "file", "start_line", "end_line"), {}, {}, 0
    for s in SETS:
        recs = _json(os.path.join(folder, f"queries-r9-{s}.json"))["queries"]
        ok = [all(k in q for k in need) and q["repo"] in repos for q in recs]
        qs[s], bad[s] = [q for q, y in zip(recs, ok) if y], [q.get("id") for q, y in zip(recs, ok) if not y]
        test_golds += sum(not ix.L.is_library_file(f, os.path.join(data, q["repo"]))
                          for q in qs[s] for f in [q["file"]] + [alt[0] for alt in q.get("alternates", [])])
        if bad[s]:
            print(f"UNSCORABLE {s} {len(bad[s])} {bad[s][:10]}")
    return qs, bad, test_golds


def _score(E, chunks, qs, store, qvec, offsets, cache, meta):
    """Steps 5 and run 2: E.search then E.jina with its own cache, as RUN's score_row (coverage.py:470-474)."""
    found = E.search(chunks, qs, store, qvec.__getitem__, offsets)
    scores, ranked, facts = E.jina(qs, found["fused"], found["texts"], cache, meta)
    return found, scores, ranked, facts


def _diff(a, b):
    import numpy as np
    return max((float(np.max(np.abs(np.asarray(x, float) - np.asarray(y, float)))) for x, y in zip(a, b)), default=0.0)


def _run2(E, ix, RS, a, repos, every, meta, offsets):
    """Step 6b: row N rebuilt, every vector embedded again into a fresh store, a new jina cache; stops on a changed
    freeze, other texts or fused lists, or vectors past 1e-5. A flip: hit@5 changes or a score moves past 1e-4."""
    import numpy as np
    folder = os.path.join(a.out, "freeze")
    files = _json(os.path.join(folder, "manifest.json"))["files"]
    for name, digest in files.items():
        if _sha(os.path.join(folder, name)) != digest:
            print(f"BLOCKED frozen {name} changed")
            raise SystemExit(4)
    one = {n[:-5]: _json(os.path.join(folder, n)) for n in files if n.endswith(".json")}
    os.makedirs(os.path.join(a.out, "run-2"))
    store = fresh_store(os.path.join(a.out, "run-2", "vectors.jsonl"), meta["settings"]["embed"])
    pieces = [p for repo in repos for p in ix.build_row_n(os.path.join(a.data, repo), repo)]
    query = R.app_embedder()[1]
    qvec = {x["question"]: query(x["question"]) for x in every}
    found, scores, ranked, _ = _score(E, pieces, every, store, qvec, offsets,
                                      os.path.join(a.out, "run-2", "jina-cache.jsonl"), meta)
    checks = {"same_texts": list(dict.fromkeys(p["text"] for p in pieces)) == one["texts"],
              "same_fused": found["fused"] == one["fused"], "seeded": store.seeded, "reused": store.reused,
              "vector_max_diff": _diff(store(one["texts"]), np.load(os.path.join(folder, "vectors.npy"))),
              "query_max_diff": _diff([qvec[q] for q in one["query-vectors"]], one["query-vectors"].values())}
    if not (checks["same_texts"] and checks["same_fused"]) or max(checks["vector_max_diff"],
                                                                  checks["query_max_diff"]) > VEC_TOL:
        print(f"BLOCKED (nondeterminism) {checks}")
        raise SystemExit(4)
    flips = sorted(q["id"] for q in every if RS.hit(ranked[q["id"]], q, True) != RS.hit(one["ranked"][q["id"]], q, True)
                   or _diff([scores[q["id"]]], [one["scores"][q["id"]]]) > SCORE_TOL)
    print(f"RUN 2 flips {len(flips)} {flips[:10]} {checks}", flush=True)
    return flips


def _parts(gate, test_golds, base, same, qs, bad, hits, flips):
    """The six bar parts; a side whose gold is not the baselines' gold, with 0 common questions or an unscorable
    record, is not comparable, which the bar names as malformed."""
    parts = {"gate": gate, "questions": {"manifest_ok": True, "test_golds": test_golds, "unread": 0},  # questions.py:305
             "run2": {"flips": len(flips)}}
    for s in SETS:
        main = base["sets"][s]["main"]
        common = [q["id"] for q in qs[s] if isinstance(main.get(q["id"]), bool)]
        why = ("gold differs from baselines-r9.json" if not same[s] else f"{len(bad[s])} unscorable" if bad[s]
               else "0 common questions" if not common else None)
        if why:
            print(f"PART {s} not comparable: {why}")
            parts[s] = {"not_comparable": why}
        elif s == "dev":
            parts[s] = {"fixes": sum(hits[q][0] and not main[q] for q in common),
                        "losses": sum(main[q] and not hits[q][0] for q in common)}
        else:
            parts[s] = {"N": sum(hits[q][0] for q in common), "base": sum(main[q] for q in common)}
    return parts


def _info(RS, doc, base, qs, hits):
    """Information only (PF I): N vs N-raw, new questions, by language, widened ids, e* labelled mixed-run."""
    for s in SETS:
        main, lang = base["sets"][s]["main"], {}
        common = [q for q in qs[s] if isinstance(main.get(q["id"]), bool)]
        for q in common:
            row = lang.setdefault(q.get("language"), [0, 0, 0])
            row[0], row[1], row[2] = row[0] + hits[q["id"]][0], row[1] + main[q["id"]], row[2] + 1
        new = [q["id"] for q in qs[s] if q["id"].endswith("-r9")]
        print(f"SCORE {s} common N={sum(hits[q['id']][0] for q in common)} N-raw={sum(hits[q['id']][1] for q in common)}"
              f" 6d*={sum(main[q['id']] for q in common)} of {len(common)}; new N={sum(hits[q][0] for q in new)} of"
              f" {len(new)}; by language [N, 6d*, n] {json.dumps(lang, sort_keys=True)}")
        print(f"WIDENED {s} " + json.dumps({q: [hits[q][0], base["sets"][s]["widened"].get(q)]
                                            for q in doc.get("widened", []) if q in hits and q in main}))
        if s in E_STAR:
            saved = _json(E_STAR[s])["ranked"]
            both = [q for q in common if q["id"] in saved]
            print(f"E-STAR mixed-run {s} e*={sum(RS.hit(saved[q['id']], q, True) for q in both)}"
                  f" N={sum(hits[q['id']][0] for q in both)} of {len(both)}")


def _run(a, doc):
    """PF section I steps 2-7 (guard already held)."""
    import numpy as np
    ix, RS = _load("index"), _load("rescore")
    E, repos = ix.C.E, sorted(doc["units"])
    if os.path.lexists(a.out):
        print(f"BLOCKED out-exists {a.out}")
        return 1
    os.makedirs(a.out)
    meta = _meta(E)
    base, same = _baselines(a.baselines, doc)
    pieces, gate, free = _row_n(ix, repos, a.data)
    print(f"GATE-N {json.dumps(gate)} pieces {len(pieces)}\nFREE-LINES {json.dumps(free)}", flush=True)
    E.publish(os.path.join(a.out, "gate-n.json"), {"gate": gate, "free_lines": free, "pieces": len(pieces)})
    if any(gate.values()):
        print(f"BLOCKED gate {gate}")
        return 1
    qs, bad, test_golds = _questions(os.path.dirname(os.path.abspath(a.manifest)), repos, ix, a.data)
    every, offsets = [q for s in SETS for q in qs[s]], ix._tools()[1]
    store = ix.C.Vectors(os.path.join(a.out, "vectors.jsonl"), meta["settings"]["embed"])  # run 1: RUN's store
    texts = list(dict.fromkeys(p["text"] for p in pieces))
    print(f"EMBED texts {len(texts)} seeded {store.seeded} reused {store.reused}", flush=True)
    store(texts)
    query = R.app_embedder()[1]
    qvec = {x["question"]: query(x["question"]) for x in every}
    found, scores, ranked, facts = _score(E, pieces, every, store, qvec, offsets, os.path.join(a.out, "jina-cache.jsonl"),
                                          meta)
    hits = {q["id"]: (RS.hit(ranked[q["id"]], q, True), RS.hit(ranked[q["id"]], q, False)) for q in every}
    os.makedirs(os.path.join(a.out, "freeze"))
    frozen = {"vectors.npy": E.publish_npy(os.path.join(a.out, "freeze", "vectors.npy"),
                                           np.asarray(store(texts), dtype=np.float32))}
    for name, part in (("texts", texts), ("query-vectors", {q: list(map(float, v)) for q, v in qvec.items()}),
                       ("fused", found["fused"]), ("scores", scores), ("ranked", ranked)):
        frozen[f"{name}.json"] = E.publish(os.path.join(a.out, "freeze", f"{name}.json"), part)
    print(f"FREEZE {E.publish(os.path.join(a.out, 'freeze', 'manifest.json'), {'files': frozen})} {frozen}", flush=True)
    flips = _run2(E, ix, RS, a, repos, every, meta, offsets)
    verdict = bar(_parts(gate, test_golds, base, same, qs, bad, hits, flips))
    _info(RS, doc, base, qs, hits)
    out = dict(E.finish(meta), verdict=verdict, gate=gate, jina=facts, hits=hits, flips=flips)
    print(f"VERDICT {verdict}\nRESULT sha256 {E.publish(os.path.join(a.out, 'result.json'), out)}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--guard-only", action="store_true")
    for flag in ("--manifest", "--test-log", "--gate", "--units-dir", "--data"):
        ap.add_argument(flag, required=True)
    ap.add_argument("--out", help="new run folder for steps 2-7")
    ap.add_argument("--baselines", default=os.path.join(HERE, "baselines-r9.json"))
    a = ap.parse_args(argv)
    guard(a.manifest, a.test_log, a.gate, a.units_dir, a.data)
    print("GUARD OK", flush=True)
    if a.guard_only:
        return 0
    if not a.out:
        print("BLOCKED no --out run folder")
        return 2
    return _run(a, _json(a.manifest))


if __name__ == "__main__":
    sys.exit(main())

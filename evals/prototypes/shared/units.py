"""P4 round 3: the units the app really makes, taken from the app itself.

Runs in p4-chunking/.venv-app (the app's pins, requirements.txt:6-9). Imports the
app's walker and chunker read-only from APP_ROOT; never edits the app.
Writes shared/data/units-<repo>.json: every unit _chunk_by_ast emits, with its
tree-sitter node type and its token count (pinned tokenizer, 2 special tokens).
Run from p4-chunking/: .venv-app/bin/python shared/units.py --repo-dir shared/data/flask --name flask
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
APP_ROOT = "/home/anshu0312/worktrees/codebase-intelligence"
TOK_REPO = "Qdrant/bge-small-en-v1.5-onnx-Q"  # fastembed 0.9.1 onnx_embedding.py:77
TOK_REV = "aa8f8b060edb00e03bfdd08813a2949946c8ba55"
TOK_DIR = os.path.join(HERE, "data", f"tokenizer-{TOK_REV}")
DEFAULT_MAX_FILES = 5000  # owner ruling 1: raised only inside this process


def short_commit(path):
    proc = subprocess.run(["git", "-C", path, "rev-parse", "--short=12", "HEAD"], capture_output=True, text=True)
    return proc.stdout.strip() if proc.returncode == 0 and os.path.isdir(os.path.join(path, ".git")) else None


def load_app(max_files):
    """The app's walker and chunker modules, MAX_FILES set by env before config loads."""
    os.environ["MAX_FILES"] = str(max_files)
    sys.path.insert(0, APP_ROOT)
    from core.ingestion import chunker, walker
    if walker.MAX_FILES != max_files:
        raise RuntimeError(f"MAX_FILES override did not land: walker sees {walker.MAX_FILES}")
    # Mirror of the approved app fix (branch qf/tsx-grammar), in this process only.
    chunker.LANGUAGE_MAP["tsx"] = chunker.TSX_LANGUAGE
    chunker.CHUNK_NODE_TYPES["tsx"] = chunker.CHUNK_NODE_TYPES["typescript"]
    return walker, chunker


def tsx_error_files(sources, chunker):
    """How many .tsx sources have ERROR nodes under each grammar."""
    counts = {"tsx_files": len(sources), "typescript": 0, "tsx": 0}
    for grammar in ("typescript", "tsx"):
        parser = chunker._get_parser(grammar)
        counts[grammar] = sum(parser.parse(s.encode("utf-8")).root_node.has_error for s in sources)
    return counts


def load_counter(tokenizer_path):
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file(tokenizer_path)
    tok.no_truncation()
    tok.no_padding()
    return lambda text: len(tok.encode(text).ids)


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def repo_units(repo_dir, walker, chunker, count_tokens):
    """(indexed file count, units) for one repo, exactly as the app chunks it."""
    node_types = []
    real_extract = chunker._extract_name

    def recording_extract(node, source_bytes, language):  # called once per emitted unit (chunker.py:281)
        node_types.append(node.type)
        return real_extract(node, source_bytes, language)

    chunker._extract_name = recording_extract
    files = walker.walk_repo(repo_dir)
    units, tsx_sources = [], []
    try:
        for info in files:
            with open(info["path"], encoding="utf-8", errors="replace") as fh:  # as chunk_file, chunker.py:439
                source = fh.read()
            if not source.strip():
                continue
            language = info["language"]
            if info["rel_path"].endswith(".tsx"):
                language = "tsx"
                tsx_sources.append(source)
            lines = source.split("\n")
            del node_types[:]
            for chunk in chunker._chunk_by_ast(source, language, info["rel_path"]):
                units.append({"file": info["rel_path"], "language": language, "node_type": None,
                              "name": chunk["name"], "start_line": chunk["start_line"],
                              "end_line": chunk["end_line"]})
                units[-1]["tokens"] = count_tokens("\n".join(lines[chunk["start_line"] - 1:chunk["end_line"]]))
            for unit, node_type in zip(units[len(units) - len(node_types):], node_types):
                unit["node_type"] = node_type
    finally:
        chunker._extract_name = real_extract
    units.sort(key=lambda u: (u["file"], u["start_line"], -u["end_line"], u["name"]))
    return len(files), units, tsx_error_files(tsx_sources, chunker)


def compare_tokenizer(units_files, sample, repo_dir=None):
    """Stored lab counts against the tokenizer fastembed itself loads from TOK_DIR
    (preprocessor_utils.py:74), truncation turned off to see the full count."""
    from pathlib import Path

    from fastembed.common.preprocessor_utils import load_tokenizer
    app_tok, _ = load_tokenizer(Path(TOK_DIR))
    truncating = app_tok.truncation["max_length"]
    app_tok.no_truncation()
    app_tok.no_padding()
    pool = []
    for path in units_files:
        with open(path) as fh:
            data = json.load(fh)
        pool += [(repo_dir or data["repo_dir"], u) for u in data["units"]]
    picks = [pool[i * len(pool) // sample] for i in range(sample)] if len(pool) > sample else pool
    differing, over = [], 0
    for root, unit in picks:
        with open(os.path.join(root, unit["file"]), encoding="utf-8", errors="replace") as fh:
            lines = fh.read().split("\n")
        count = len(app_tok.encode("\n".join(lines[unit["start_line"] - 1:unit["end_line"]])).ids)
        over += count > truncating
        if count != unit["tokens"]:
            differing.append(f"{unit['file']}:{unit['name']}:{unit['start_line']}")
    return {"sampled": len(picks), "differ": len(differing), "differing": differing,
            "app_truncation_max_length": truncating, "sampled_over_truncation": over}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-dir")
    ap.add_argument("--name")
    ap.add_argument("--out")
    ap.add_argument("--max-files", type=int, default=DEFAULT_MAX_FILES)
    ap.add_argument("--tokenizer", default=os.path.join(TOK_DIR, "tokenizer.json"))
    ap.add_argument("--compare", nargs="+", metavar="UNITS_JSON")
    ap.add_argument("--sample", type=int, default=50)
    args = ap.parse_args(argv)
    if args.compare:
        print(json.dumps(compare_tokenizer(args.compare, args.sample, args.repo_dir)))
        return
    walker, chunker = load_app(args.max_files)
    files, units, tsx_errors = repo_units(os.path.abspath(args.repo_dir), walker, chunker,
                                          load_counter(args.tokenizer))
    data = {"repo": args.name, "repo_dir": os.path.abspath(args.repo_dir), "repo_commit": short_commit(args.repo_dir),
            "app_root": APP_ROOT, "app_commit": short_commit(APP_ROOT), "max_files": args.max_files,
            "tokenizer": {"repo": TOK_REPO, "revision": TOK_REV, "sha256": sha256(args.tokenizer)},
            "files": files, "tsx_error_files": tsx_errors, "units": units}
    out = args.out or os.path.join(HERE, "data", f"units-{args.name}.json")
    with open(out, "w") as fh:
        json.dump(data, fh, indent=1)
    print(f"{args.name}: {files} files, {len(units)} units, "
          f"{sum(u['tokens'] > 512 for u in units)} over 512 tokens -> {out}")


if __name__ == "__main__":
    main()

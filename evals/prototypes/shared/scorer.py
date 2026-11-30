"""Shared P4 scorer: scores any line splitter against the 5 rules and the 9 P4 cases.

A splitter is a function (source, unit_start, unit_end, limit) -> [(start_line, end_line, text)].
Lines are 1-based and split on "\\n" only (P4-B2). Imports: stdlib, tokenizers,
tree-sitter, tree-sitter-python, rich only, so every round-2 venv can import it.
"""
import json
import os
import time

import tree_sitter_python
from tokenizers import Tokenizer
from tree_sitter import Language, Parser

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Copied from the app, commit 5667733 (never edited there):
#   core/ingestion/walker.py:51-114 (skip lists, is_test_file), :117-231 (walk_repo filters)
#   core/ingestion/chunker.py:123,127 (MAX/MIN_CHUNK_CHARS), :190-302 (_chunk_by_ast)
# Only the Python grammar: both corpus repos hold no .js/.ts/.jsx/.tsx files.
# ---------------------------------------------------------------------------
SKIP_DIRS = {"node_modules", "__pycache__", ".git", ".github", "venv", "env", ".venv", "dist",
             "build", ".next", ".nuxt", "coverage", ".pytest_cache", "migrations", "static",
             "assets", "public", "vendor"}
SKIP_SUFFIXES = (".min.js", ".min.css", ".lock", ".map", "_pb2.py", ".generated.ts")
SKIP_FILENAMES = {"package-lock.json", "yarn.lock", "poetry.lock", "Pipfile.lock", "setup.py", "conftest.py"}
MAX_FILE_BYTES = 50_000
MAX_CHUNK_CHARS = 3000
MIN_CHUNK_CHARS = 50


def walk_python_files(repo_dir):
    """Python files the app's walker keeps, in walk order."""
    found = []
    for dirpath, dirs, filenames in os.walk(repo_dir):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for name in filenames:
            low = name.lower()
            if name in SKIP_FILENAMES or low.startswith("test_") or low.endswith("_test.py"):
                continue
            if name.endswith(SKIP_SUFFIXES) or not name.endswith(".py"):
                continue
            path = os.path.join(dirpath, name)
            if 0 < os.path.getsize(path) <= MAX_FILE_BYTES:
                found.append(path)
    return found


_PARSER = Parser(Language(tree_sitter_python.language()))


def function_units(source):
    """(start_line, end_line) of every function_definition the app would chunk."""
    data = source.encode("utf-8")
    units, stack = [], [_PARSER.parse(data).root_node]
    while stack:
        node = stack.pop()
        if node.type == "function_definition":
            text = data[node.start_byte:node.end_byte].decode("utf-8", errors="replace")
            if len(text) >= MIN_CHUNK_CHARS:
                units.append((node.start_point[0] + 1, node.end_point[0] + 1))
        stack.extend(node.children)
    return units


def make_char_cut():
    """Today's path: the unit's lines, cut at 3000 characters plus a marker."""
    def split(source, unit_start, unit_end, limit):
        text = "\n".join(source.split("\n")[unit_start - 1:unit_end])
        if len(text) > MAX_CHUNK_CHARS:
            text = text[:MAX_CHUNK_CHARS] + "\n... [truncated]"
        return [(unit_start, unit_end, text)]
    return split


def offsets_to_chunks(source, offsets):
    """Round-2 adapter: [(start_off, end_off)] character offsets (end exclusive)
    -> [(start_line, end_line, text)]. One trailing "\\n" is dropped from the text,
    so a chunk that ends with its last line's break still maps to that line.
    The text is never rebuilt from lines, so rule 2 can still fail."""
    chunks = []
    for start_off, end_off in offsets:
        text = source[start_off:end_off]
        if text.endswith("\n"):
            text = text[:-1]
        start_line = source.count("\n", 0, start_off) + 1
        chunks.append((start_line, start_line + text.count("\n"), text))
    return chunks


# ---------------------------------------------------------------------------
# The 9 P4 cases (cases.json, rows from P4-impl.md:35-43).
# ---------------------------------------------------------------------------
def load_cases():
    with open(os.path.join(HERE, "cases.json")) as fh:
        return json.load(fh)


def _line(spec):
    if isinstance(spec, int):
        return " ".join("w" for _ in range(spec))
    if isinstance(spec, list):
        return " ".join("x" * n for n in spec)
    return spec


def case_source(case_id):
    """(source text, (unit_start, unit_end)) built from the case's line spec."""
    case = next(c for c in load_cases()["cases"] if c["id"] == case_id)
    return "\n".join(_line(s) for s in case["lines"]), tuple(case["unit"])


# ---------------------------------------------------------------------------
# Tokens: the model's own tokenizer.json, truncation off, 2 special tokens kept.
# ---------------------------------------------------------------------------
def load_tokenizer(path):
    tok = Tokenizer.from_file(path)
    tok.no_truncation()
    tok.no_padding()
    return lambda text: len(tok.encode(text).ids)


class Scorer:
    """Scores one splitter on one repo (rules 1-3) or on the 9 P4 cases."""

    def __init__(self, count_tokens, limit):
        self.count_tokens = count_tokens
        self.limit = limit

    def score_unit(self, splitter, source, unit_start, unit_end):
        """Per-unit facts: covered lines and lines cut short."""
        lines = source.split("\n")
        chunks = splitter(source, unit_start, unit_end, self.limit)
        covered, cut_short, wrong, over, unsplittable, tokens = set(), set(), 0, 0, 0, []
        for start, end, text in chunks:
            # Rule 1: tokens include the 2 special tokens. One line over the
            # limit cannot be split, so it is counted apart (P4-B1 ruling).
            tokens.append(self.count_tokens(text))
            if tokens[-1] > self.limit:
                if start == end:
                    unsplittable += 1
                else:
                    over += 1
            # Rule 2: the splitter's own text against the file's lines at its reported range.
            wrong += text != "\n".join(lines[start - 1:end])
            for offset, piece in enumerate(text.split("\n")):
                line_no = start + offset
                if line_no > end or not 1 <= line_no <= len(lines):
                    break
                real = lines[line_no - 1]
                if piece == real:
                    covered.add(line_no)
                elif real.startswith(piece):
                    covered.add(line_no)  # partly cut line still counts (sweep.py:30)
                    cut_short.add(line_no)
        unit = set(range(unit_start, unit_end + 1))
        return {"chunks": chunks, "lost": len(unit - covered), "cut_short": len(cut_short & unit),
                "wrong_lines": wrong, "over_limit": over, "unsplittable_lines": unsplittable,
                "tokens": tokens, "max_tokens": max(tokens, default=0)}

    def score_repo(self, splitter, repo_dir):
        """Rules 1-3 over every function unit of the repo's walked Python files."""
        t0 = time.time()
        keys = ("lost", "cut_short", "wrong_lines", "over_limit", "unsplittable_lines")
        total = dict.fromkeys(keys, 0)
        files = units = oversized = losing = 0
        tokens = []
        for path in walk_python_files(repo_dir):
            files += 1
            with open(path, encoding="utf-8", errors="replace") as fh:
                source = fh.read()
            lines = source.split("\n")
            for unit_start, unit_end in function_units(source):
                units += 1
                oversized += self.count_tokens("\n".join(lines[unit_start - 1:unit_end])) > self.limit
                fact = self.score_unit(splitter, source, unit_start, unit_end)
                for k in keys:
                    total[k] += fact[k]
                losing += fact["lost"] > 0
                tokens.extend(fact["tokens"])
        tokens.sort()
        return {"files": files, "units": units, "oversized_units": oversized, "chunks": len(tokens),
                "over_limit": total["over_limit"], "unsplittable_lines": total["unsplittable_lines"],
                "max_tokens": tokens[-1] if tokens else 0,
                "median_tokens": tokens[len(tokens) // 2] if tokens else 0,  # as tokens.py:21
                "wrong_lines": total["wrong_lines"], "lines_lost": total["lost"],
                "units_losing_lines": losing, "lines_cut_short": total["cut_short"],
                "seconds": round(time.time() - t0, 2)}

    def run_cases(self, make_splitter):
        """The 9 P4 cases with the fake word tokenizer; one result dict per case."""
        spec = load_cases()
        results = []
        for case in spec["cases"]:
            source, (unit_start, unit_end) = case_source(case["id"])
            splitter = make_splitter(count_words, case["overlap"])
            chunks = splitter(source, unit_start, unit_end, spec["limit"])
            lines = source.split("\n")
            got = [[s, e] for s, e, _ in chunks]
            bad_text = [f"{s}-{e}" for s, e, t in chunks if t != "\n".join(lines[s - 1:e])]
            if got != case["expected"]:
                reason = "windows differ from the row"
            elif bad_text:
                reason = "window text is not the file's lines: " + ", ".join(bad_text)
            else:
                reason = ""
            results.append({"id": case["id"], "group": case["group"], "case": case["case"],
                            "expected": case["expected"], "actual": got,
                            "passed": not reason, "reason": reason})
        return results


def count_words(text):
    """Fake tokenizer for the 9 cases: 1 word = 1 token, plus 2 special tokens."""
    return len(text.split()) + 2


# ---------------------------------------------------------------------------
# Round 3: units from the app (units.py writes data/units-<repo>.json).
# ---------------------------------------------------------------------------
def judge(case_id, group, title, source, unit, expected, chunks):
    """One case row: windows against the hand-derived row, then each window's text."""
    lines = source.split("\n")
    got = [[s, e] for s, e, _ in chunks]
    bad_text = [f"{s}-{e}" for s, e, t in chunks if t != "\n".join(lines[s - 1:e])]
    reason = ("windows differ from the row" if got != expected else
              "window text is not the file's lines: " + ", ".join(bad_text) if bad_text else "")
    return {"id": case_id, "group": group, "case": title, "expected": expected, "actual": got,
            "passed": not reason, "reason": reason}


def run_twins(make_splitter, language, count_tokens):
    """The 9 real-code twins of one language, each at its own hand-set limit.
    make_splitter(count_tokens, overlap, language) -> splitter."""
    spec, rows = load_cases(), []
    cases = {c["id"]: c for c in spec["cases"]}
    for twin in spec["twins"]:
        if twin["language"] != language:
            continue
        base = cases[twin["base"]]
        source = "\n".join(twin["lines"])
        try:
            chunks = make_splitter(count_tokens, twin["overlap"], language)(
                source, twin["unit"][0], twin["unit"][1], twin["limit"])
        except Exception as exc:  # a library fault is a failed row, never a crash of the run
            rows.append({"id": twin["id"], "group": base["group"], "case": base["case"], "expected": twin["expected"],
                         "actual": [], "passed": False, "reason": f"splitter raised {type(exc).__name__}: {exc}"[:160]})
            continue
        rows.append(judge(twin["id"], base["group"], base["case"], source, twin["unit"], twin["expected"], chunks))
    return rows


class WrongCommit(ValueError):
    """A unit list built at another app commit than the one being measured."""


def load_units(path, app_commit):
    with open(path) as fh:
        data = json.load(fh)
    if data["app_commit"] != app_commit:
        raise WrongCommit(f"{path} was built at app {data['app_commit']}, not {app_commit}")
    return data


LANGUAGES = ("python", "javascript", "typescript", "tsx")
R3_REPOS = ("requests", "flask", "chartjs", "zod", "excalidraw")
APP_ROOT = "/home/anshu0312/worktrees/codebase-intelligence"
R3_TOKENIZER = os.path.join(HERE, "data", "tokenizer-aa8f8b060edb00e03bfdd08813a2949946c8ba55", "tokenizer.json")


def app_head():
    import subprocess
    return subprocess.run(["git", "-C", APP_ROOT, "rev-parse", "--short=12", "HEAD"],
                          capture_output=True, text=True, check=True).stdout.strip()


def load_corpus(data_dir, repos, app_commit):
    """{language: (units, {"<repo>/<file>": text})}; unit files are keyed by repo too."""
    corpus = {lang: ([], {}) for lang in LANGUAGES}
    for repo in repos:
        data = load_units(os.path.join(data_dir, f"units-{repo}.json"), app_commit)
        for u in data["units"]:
            units, sources = corpus[u["language"]]
            key = f"{repo}/{u['file']}"
            if key not in sources:
                with open(os.path.join(data_dir, repo, u["file"]), encoding="utf-8", errors="replace") as fh:
                    sources[key] = fh.read()
            units.append(dict(u, file=key))
    return corpus


def score_language(splitter, units, sources, count_tokens, limit):
    """Rules 1-3 over the units above the limit, plus the round-3 numbers, over the
    final chunks the app would store: windows for units over the limit, one chunk
    of the unit's own lines for the rest. `sources` maps file -> text."""
    t0 = time.time()
    scorer = Scorer(count_tokens, limit)
    keys = ("lost", "cut_short", "wrong_lines", "over_limit", "unsplittable_lines")
    total = dict.fromkeys(keys, 0)
    line_owners, ids = {}, {}
    over = losing = without_name = 0
    tokens = []
    for number, u in enumerate(units):
        source = sources[u["file"]]
        if u["tokens"] > limit:
            over += 1
            fact = scorer.score_unit(splitter, source, u["start_line"], u["end_line"])
            for k in keys:
                total[k] += fact[k]
            losing += fact["lost"] > 0
            chunks = fact["chunks"]
            tokens.extend(fact["tokens"])
            without_name += sum(u["name"] not in text for _, _, text in chunks[1:])
        else:
            chunks = [(u["start_line"], u["end_line"], None)]
        for start, end, _ in chunks:
            key = (u["file"], u["name"], start)  # embedder.py:83, repo and commit fixed per run
            ids[key] = ids.get(key, 0) + 1
            for line in range(start, end + 1):
                line_owners.setdefault((u["file"], line), set()).add(number)
    tokens.sort()
    return {"units": len(units), "units_over": over, "chunks": sum(ids.values()),
            "over_limit": total["over_limit"], "unsplittable_lines": total["unsplittable_lines"],
            "max_tokens": tokens[-1] if tokens else 0, "wrong_lines": total["wrong_lines"],
            "lines_lost": total["lost"], "units_losing_lines": losing, "lines_cut_short": total["cut_short"],
            "repeated_lines": sum(len(owners) > 1 for owners in line_owners.values()),
            "id_collisions": sum(n for n in ids.values() if n > 1),
            "windows_without_name": without_name, "seconds": round(time.time() - t0, 2)}


# ---------------------------------------------------------------------------
# Round 3 run: every strategy x every language, twice; one printer for all 4 candidates.
# A strategy has .name and .factory(count_tokens, overlap, language).
# ---------------------------------------------------------------------------
R3_ROWS = (("Rule 1: chunks over limit", "over_limit"), ("Rule 1: max tokens", "max_tokens"),
           ("Unsplittable single lines", "unsplittable_lines"), ("Rule 2: chunks with wrong lines", "wrong_lines"),
           ("Rule 3: unit lines lost", "lines_lost"), ("Rule 3: units losing lines", "units_losing_lines"),
           ("Lines cut short", "lines_cut_short"), ("Repeated lines (across units)", "repeated_lines"),
           ("ID collisions (chunks sharing file:name:start)", "id_collisions"),
           ("Windows without the unit name (after the first)", "windows_without_name"),
           ("Units the library raised on", "raised"), ("Chunks (all units)", "chunks"), ("Seconds", "seconds"))


def run_r3(strategies, corpus, count_tokens, limit=512):
    run = {}
    for s in strategies:
        run[s.name] = {"words": Scorer(count_words, 18).run_cases(lambda c, o, s=s: s.factory(c, o, "python"))}
        for lang in LANGUAGES:
            units, sources = corpus[lang]
            split = s.factory(count_tokens, 0, lang)
            facts = score_language(split, units, sources, count_tokens, limit)
            facts["raised"] = getattr(split, "raised", 0)
            run[s.name][lang] = {"twins": run_twins(s.factory, lang, count_tokens), "facts": facts}
    return run


def r3_without_seconds(run):
    flat = []
    for name, res in run.items():
        flat += [(name, "words", c["id"], c["actual"], c["passed"]) for c in res["words"]]
        for lang in LANGUAGES:
            flat += [(name, lang, c["id"], c["actual"], c["passed"]) for c in res[lang]["twins"]]
            flat += [(name, lang, k, v) for k, v in res[lang]["facts"].items() if k != "seconds"]
    return flat


def _bar(good, total, width=20):
    from rich.text import Text
    pct = good / total if total else 0
    color = "green" if pct >= 0.8 else "yellow" if pct >= 0.5 else "red"
    return Text(f"{'X' * round(pct * width)}{'.' * (width - round(pct * width))}  {good}/{total}  ({int(pct * 100)}%)",
                style=color)


def print_r3(console, strategies, run, differ, corpus_info):
    from rich.panel import Panel
    from rich.rule import Rule
    from rich.table import Table
    names = [s.name for s in strategies]
    pf = lambda ok: "PASS" if ok else "FAIL"  # noqa: E731
    for lang in LANGUAGES:
        info = corpus_info[lang]
        console.print(Rule(f"[bold yellow]{lang}: 9 real-code twins, before ({names[0]}) / after ({names[1]})"
                           "[/bold yellow]", style="yellow"))
        t = Table(title=f"Case Report ({lang})", show_lines=True)
        for col in ["#", "Case", "Before", "After", "Delta", *names[2:]]:
            t.add_column(col)
        reg = fix = 0
        rows = [run[n][lang]["twins"] for n in names]
        for i, b in enumerate(rows[0]):
            a = rows[1][i]
            delta = "REGRESSED ✗" if b["passed"] and not a["passed"] else "FIXED ✓" if a["passed"] and not b["passed"] else "same"
            reg += delta.startswith("REG")
            fix += delta.startswith("FIX")
            t.add_row(b["id"], b["case"], pf(b["passed"]), pf(a["passed"]), delta, *(pf(r[i]["passed"]) for r in rows[2:]))
        console.print(t)
        for n in names:
            console.print(f"  {n:<24}: {sum(c['passed'] for c in run[n][lang]['twins'])}/9 twins passed")
        console.print(f"  Regressions (before PASS → after FAIL) : {reg}")
        console.print(f"  Fixes       (before FAIL → after PASS) : {fix}")
        failed = [(n, c) for n in names for c in run[n][lang]["twins"] if not c["passed"]]
        if failed:
            console.print(Rule(f"[bold red]Failure Details ({lang})[/bold red]", style="red"))
            for n, c in failed:
                console.print(f"[bold]{c['id']}[/bold] ({n})  Expected: {c['expected']}  Got: {c['actual']}  "
                              f"Failed Reason: {c['reason']}")
        console.print(Rule(f"[bold yellow]{lang}: app units over 512 tokens[/bold yellow]", style="yellow"))
        console.print(f"  {info['units']} units, {info['over']} over 512 tokens, from {', '.join(info['repos'])}"
                      + (f"; .tsx files with ERROR nodes: TypeScript grammar {info['tsx_errors']['typescript']}/"
                         f"{info['tsx_errors']['tsx_files']}, TSX grammar {info['tsx_errors']['tsx']}/"
                         f"{info['tsx_errors']['tsx_files']}" if lang == "tsx" else ""))
        t = Table(show_lines=True)
        t.add_column("Measure", style="bold")
        for n in names:
            t.add_column(n, justify="right")
        for label, key in R3_ROWS:
            t.add_row(label, *(str(run[n][lang]["facts"][key]) for n in names))
        console.print(t)
        for n in names:
            f = run[n][lang]["facts"]
            console.print(f"  {n:<24} over-limit units losing no line", _bar(f["units_over"] - f["units_losing_lines"],
                                                                              f["units_over"]))
    console.print(Rule("[bold yellow]Overall Summary[/bold yellow]", style="yellow"))
    console.print("  Repeat runs: " + ("[bold green]stable[/bold green] (run 1 = run 2, seconds excluded)"
                                       if not differ else f"[bold red]{differ} outputs differ[/bold red]"))
    summary = Table(title="Results per language: twins passed | over / wrong / lost / repeated / collisions / no-name",
                    show_lines=True)
    summary.add_column("Strategy", style="bold cyan")
    summary.add_column("9 word cases")
    for lang in LANGUAGES:
        summary.add_column(lang)
    faults = {}
    for n in names:
        res = run[n]
        faults[n] = sum(res[lang]["facts"][k] for lang in LANGUAGES for k in ("over_limit", "wrong_lines", "lines_lost"))
        summary.add_row(n, f"{sum(c['passed'] for c in res['words'])}/9", *(
            "{}/9 | {over_limit} / {wrong_lines} / {lines_lost} / {repeated_lines} / {id_collisions} / "
            "{windows_without_name}".format(sum(c["passed"] for c in res[lang]["twins"]), **res[lang]["facts"])
            for lang in LANGUAGES))
    console.print(summary)
    twins = {n: sum(c["passed"] for lang in LANGUAGES for c in run[n][lang]["twins"]) for n in names}
    best = min(names, key=lambda n: (faults[n], -twins[n]))
    console.print(Panel(f"[bold green]Verdict:[/bold green] [bold cyan]{best}[/bold cyan] has {faults[best]} rule 1-3 "
                        f"faults over the 4 languages and passes {twins[best]}/36 twins. "
                        + "; ".join(f"{n}: {faults[n]} faults, {twins[n]}/36" for n in names if n != best) + ".",
                        title="[bold yellow]Conclusion[/bold yellow]", border_style="yellow"))


def main_r3(strategies, title, data_dir=os.path.join(HERE, "data")):
    """Round-3 entry point for every candidate's main.py --r3."""
    from rich.console import Console
    from rich.panel import Panel
    console = Console(width=200)
    commit = app_head()
    corpus = load_corpus(data_dir, R3_REPOS, commit)
    info = {lang: {"units": len(corpus[lang][0]), "over": sum(u["tokens"] > 512 for u in corpus[lang][0]),
                   "repos": sorted({u["file"].split("/")[0] for u in corpus[lang][0]})} for lang in LANGUAGES}
    tsx = {"tsx_files": 0, "typescript": 0, "tsx": 0}
    for repo in R3_REPOS:
        with open(os.path.join(data_dir, f"units-{repo}.json")) as fh:
            for k, v in json.load(fh)["tsx_error_files"].items():
                tsx[k] += v
    info["tsx"]["tsx_errors"] = tsx
    console.print(Panel(f"[bold]P4 round 3: {title}[/bold]\nApp units (app {commit}) in 4 languages, scored on rules 1-3, "
                        "repeats, ID collisions, missing names and 36 real-code twins.\n"
                        f"2 runs × {len(strategies)} strategies × 4 languages × (9 twins + app units over 512 tokens)",
                        expand=False))
    count_tokens = load_tokenizer(R3_TOKENIZER)
    first, second = run_r3(strategies, corpus, count_tokens), run_r3(strategies, corpus, count_tokens)
    differ = sum(a != b for a, b in zip(r3_without_seconds(first), r3_without_seconds(second)))
    print_r3(console, strategies, first, differ, info)
    return first, differ

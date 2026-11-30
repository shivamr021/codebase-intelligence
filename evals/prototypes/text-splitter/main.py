"""P4 round 2: semantic-text-splitter CodeSplitter, scored by shared/scorer.py.

Run: text-splitter/.venv/bin/python text-splitter/main.py (from p4-chunking/)
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shared"))

import tree_sitter_javascript  # noqa: E402
import tree_sitter_python  # noqa: E402
import tree_sitter_typescript  # noqa: E402
from semantic_text_splitter import CodeSplitter  # noqa: E402

from rich.console import Console  # noqa: E402
from rich.panel import Panel  # noqa: E402
from rich.rule import Rule  # noqa: E402
from rich.table import Table  # noqa: E402

from scorer import Scorer, count_words, load_tokenizer, offsets_to_chunks  # noqa: E402

DATA = os.path.join(HERE, "..", "shared", "data")


def repo_counter():
    """The model's own tokenizer.json, truncation off, 2 special tokens kept."""
    return load_tokenizer(os.path.join(DATA, "tokenizer.json"))


def snap_to_lines(source, start, end):
    """Move start back to its line's start and end on to its line's end."""
    start = source.rfind("\n", 0, start) + 1
    if end > start and source[end - 1] != "\n":
        end = source.find("\n", end)
        end = len(source) if end == -1 else end
    return start, end


GRAMMARS = {"python": tree_sitter_python.language, "javascript": tree_sitter_javascript.language,
            "typescript": tree_sitter_typescript.language_typescript, "tsx": tree_sitter_typescript.language_tsx}


def grammar(language):
    """The tree-sitter grammar for one app language; an unknown name raises KeyError."""
    return GRAMMARS[language]()


def make_splitter(count_tokens, overlap, snap=False, trim=False, language="python"):
    """Library chunks of one unit, as full-file line ranges.

    `overlap` is in lines; the library counts overlap in tokens, so 0 is
    always passed (P4-E4 is a library limit, never faked)."""
    def split(source, unit_start, unit_end, limit):
        lines = source.split("\n")
        base = sum(len(line) + 1 for line in lines[:unit_start - 1])  # characters, not bytes
        text = "\n".join(lines[unit_start - 1:unit_end])
        lib = CodeSplitter.from_callback(grammar(language), count_tokens, limit, 0, trim)
        offsets = [(base + off, base + off + len(piece)) for off, piece in lib.chunk_indices(text)]
        if snap:
            offsets = [snap_to_lines(source, s, e) for s, e in offsets]
        return offsets_to_chunks(source, offsets)
    return split


def _load_baseline():
    """line-windows/main.py by file path; a unique name, since ours is main.py too."""
    path = os.path.join(HERE, "..", "line-windows", "main.py")
    spec = importlib.util.spec_from_file_location("p4_line_windows_main", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BASELINE = _load_baseline()
REPOS = ("requests", "flask")
MODEL_LIMIT = 512  # BAAI/bge-small-en-v1.5 window, 2 special tokens included
console = Console()


class TextSplitterRaw:
    """After (headline): the library's offsets as given."""
    name = "text-splitter raw"

    @staticmethod
    def factory(count_tokens, overlap, language="python"):
        return make_splitter(count_tokens, overlap, language=language)


class TextSplitterSnapped:
    """The library's offsets moved out to whole lines (rule 2 true by construction)."""
    name = "text-splitter snapped"

    @staticmethod
    def factory(count_tokens, overlap, language="python"):
        return make_splitter(count_tokens, overlap, snap=True, language=language)


STRATEGIES = (BASELINE.LineWindowStrategy, TextSplitterRaw, TextSplitterSnapped)


def run_all(count_tokens, repo_dirs, limit=MODEL_LIMIT):
    """One full run: 9 cases (count_words) and every repo (count_tokens) per strategy."""
    cases = Scorer(count_words, limit=18)
    repo = Scorer(count_tokens, limit=limit)
    return {s.name: {"cases": cases.run_cases(s.factory),
                     "repos": {r: repo.score_repo(s.factory(count_tokens, 0), d) for r, d in repo_dirs.items()}}
            for s in STRATEGIES}


def print_results(run, differ):
    names = [s.name for s in STRATEGIES]
    before, after = run[names[0]], run[names[1]]

    console.print(Rule("[bold yellow]9 P4 cases: before (line windows) / after (text-splitter raw)[/bold yellow]",
                       style="yellow"))
    table = Table(title="Case Report", show_lines=True)
    for col in ("#", "Case", "Before", "After", "Delta", "Snapped"):
        table.add_column(col, justify="left" if col in ("#", "Case") else "center")
    pf = lambda ok: "[bold green]PASS[/bold green]" if ok else "[bold red]FAIL[/bold red]"  # noqa: E731
    regressions = fixes = 0
    for b, a, sn in zip(before["cases"], after["cases"], run[names[2]]["cases"]):
        if b["passed"] and not a["passed"]:
            delta, regressions = "[bold red]REGRESSED ✗[/bold red]", regressions + 1
        elif a["passed"] and not b["passed"]:
            delta, fixes = "[bold green]FIXED ✓[/bold green]", fixes + 1
        else:
            delta = "[dim]same[/dim]"
        table.add_row(b["id"], b["case"], pf(b["passed"]), pf(a["passed"]), delta, pf(sn["passed"]))
    console.print(table)
    for name in names:
        n = sum(c["passed"] for c in run[name]["cases"])
        console.print(f"  {name:<22}: {n}/{len(run[name]['cases'])} passed")
    console.print(f"  Regressions (before PASS → after FAIL) : {regressions}")
    console.print(f"  Fixes       (before FAIL → after PASS) : {fixes}")

    failed = [(name, c) for name in names for c in run[name]["cases"] if not c["passed"]]
    if failed:
        console.print(Rule("[bold red]Failure Details[/bold red]", style="red"))
        for name, c in failed:
            console.print(f"\n[bold]{c['id']}[/bold] ({name})")
            console.print(f"  [dim]Expected:[/dim] {c['expected']}")
            console.print(f"  [dim]Got:     [/dim] {c['actual']}")
            console.print(f"  [bold red]Failed Reason:[/bold red] {c['reason']}")
        console.print()

    rows = (("Rule 1: chunks over limit", "over_limit"), ("Rule 1: max tokens", "max_tokens"),
            ("Unsplittable single lines", "unsplittable_lines"),
            ("Rule 2: chunks with wrong lines", "wrong_lines"),
            ("Rule 3: function lines lost", "lines_lost"), ("Rule 3: functions losing lines", "units_losing_lines"),
            ("Lines cut short", "lines_cut_short"), ("Chunks", "chunks"),
            ("Median tokens", "median_tokens"), ("Seconds", "seconds"))
    for repo in before["repos"]:
        console.print(Rule(f"[bold yellow]Repo: {repo} (limit {MODEL_LIMIT} tokens)[/bold yellow]", style="yellow"))
        facts = {name: run[name]["repos"][repo] for name in names}
        first = facts[names[0]]
        console.print(f"  {first['files']} files, {first['units']} functions, "
                      f"{first['oversized_units']} over {MODEL_LIMIT} tokens")
        t = Table(show_lines=True)
        t.add_column("Measure", style="bold")
        for name in names:
            t.add_column(name, justify="right")
        for label, key in rows:
            t.add_row(label, *(str(facts[name][key]) for name in names))
        console.print(t)
        for name in names:
            f = facts[name]
            console.print(f"  {name:<22} chunks within limit   ", BASELINE.score_bar(f["chunks"] - f["over_limit"], f["chunks"]))
            console.print(f"  {name:<22} chunks with right lines", BASELINE.score_bar(f["chunks"] - f["wrong_lines"], f["chunks"]))

    console.print(Rule("[bold yellow]Overall Summary[/bold yellow]", style="yellow"))
    console.print("  Repeat runs: " + ("[bold green]stable[/bold green] (run 1 = run 2, seconds excluded)"
                                       if not differ else f"[bold red]{differ} outputs differ[/bold red]"))
    console.print("  Library overlap counts tokens, not lines: 0 is passed, so P4-E4 cannot pass (library limit).")
    console.print("  Snapped: rule 2 is true by construction; rule 1 can fail and is counted.")
    summary = Table(title="Results", show_lines=True)
    summary.add_column("Strategy", style="bold cyan")
    summary.add_column("Cases passed", justify="center")
    for repo in before["repos"]:
        summary.add_column(f"{repo}: over / wrong / lost", justify="center")
    faults = {}
    for name in names:
        res = run[name]
        faults[name] = sum(f["over_limit"] + f["wrong_lines"] + f["lines_lost"] for f in res["repos"].values())
        summary.add_row(name, f"{sum(c['passed'] for c in res['cases'])}/{len(res['cases'])}",
                        *(f"{f['over_limit']} / {f['wrong_lines']} / {f['lines_lost']}" for f in res["repos"].values()))
    console.print(summary)
    passed = {name: sum(c["passed"] for c in run[name]["cases"]) for name in names}
    best = min(names, key=lambda n: (faults[n], -passed[n]))
    verdict = (f"[bold green]Verdict:[/bold green] [bold cyan]{best}[/bold cyan] wins with "
               f"{faults[best]} rule 1-3 faults on the repos and {passed[best]}/9 cases. "
               + "; ".join(f"{n}: {faults[n]} faults, {passed[n]}/9" for n in names if n != best) + ".")
    console.print(Panel(verdict, title="[bold yellow]Conclusion[/bold yellow]", border_style="yellow"))


def without_seconds(run):
    return [(name, c["id"], c["actual"], c["passed"]) for name, res in run.items() for c in res["cases"]] + \
           [(name, r, k, v) for name, res in run.items() for r, facts in res["repos"].items()
            for k, v in facts.items() if k != "seconds"]


def r4_chunks(out_dir=DATA, repos=None):
    """Round 4: text-splitter snapped chunks of every app unit, written once for the
    retrieval check (shared/retrieval.py), arm 4."""
    import json
    import retrieval
    from scorer import R3_TOKENIZER
    count_tokens = load_tokenizer(R3_TOKENIZER)
    repo_units = [(r, d) for r, d in retrieval.load_repo_units(DATA) if repos is None or r in repos]
    read = lambda repo, file: retrieval.read_source(DATA, repo, file)  # noqa: E731
    doc = retrieval.build_arm("text-splitter-snapped", repo_units, read, TextSplitterSnapped.factory, count_tokens)
    with open(os.path.join(out_dir, "r4-chunks-text-splitter-snapped.json"), "w") as fh:
        json.dump(doc, fh)
    print(f"text-splitter-snapped: {doc['units']} units -> {len(doc['chunks'])} chunks, {doc['seconds']} s")


def main():
    if "--r4-chunks" in sys.argv:
        return r4_chunks()
    if "--r3" in sys.argv:
        from scorer import main_r3
        return main_r3(STRATEGIES, "semantic-text-splitter CodeSplitter")
    console.print(Panel("[bold]P4 chunking: semantic-text-splitter CodeSplitter[/bold]\n"
                        "Line-window baseline against the library's raw and line-snapped offsets, "
                        "scored on rules 1-3 and the 9 P4 cases.\n"
                        f"2 runs × {len(STRATEGIES)} strategies × (9 cases + {len(REPOS)} repos)", expand=False))
    count_tokens = repo_counter()
    repo_dirs = {r: os.path.join(DATA, r) for r in REPOS}
    first, second = run_all(count_tokens, repo_dirs), run_all(count_tokens, repo_dirs)
    differ = sum(a != b for a, b in zip(without_seconds(first), without_seconds(second)))
    print_results(first, differ)


if __name__ == "__main__":
    main()

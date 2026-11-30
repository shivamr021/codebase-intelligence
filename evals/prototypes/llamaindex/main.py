"""P4 round 2: LlamaIndex CodeSplitter, scored by shared/scorer.py.

Compares our line-window baseline (before) with LlamaIndex CodeSplitter
(after) on the 9 P4 cases and on two real repos, in two modes: raw (the
library's text as given) and snapped (each chunk widened to whole lines).
Runs everything twice and checks the runs match.
Run from p4-chunking/: llamaindex/.venv/bin/python llamaindex/main.py
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shared"))

from llama_index.core.node_parser import CodeSplitter  # noqa: E402
from rich.console import Console  # noqa: E402
from rich.panel import Panel  # noqa: E402
from rich.rule import Rule  # noqa: E402
from rich.table import Table  # noqa: E402
from rich.text import Text  # noqa: E402

from scorer import Scorer, count_words, load_tokenizer, offsets_to_chunks  # noqa: E402

DATA = os.path.join(HERE, "..", "shared", "data")
REPOS = ("requests", "flask")
MODEL_LIMIT = 512  # BAAI/bge-small-en-v1.5 window, 2 special tokens included
CASE_LIMIT = 18
console = Console()

# The baseline's file is also called main.py, so load it by path under its own name.
_spec = importlib.util.spec_from_file_location("p4_line_windows", os.path.join(HERE, "..", "line-windows", "main.py"))
line_windows = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(line_windows)


class ChunkNotFound(LookupError):
    """A library chunk that is not in the unit text where it must be."""


def map_offsets(text, pieces):
    """[(start, end)] of each piece in `text`, searched in order at or after the
    previous piece's end (never the library's find() from 0, interface.py:110)."""
    offsets, pos = [], 0
    for number, piece in enumerate(pieces, 1):
        found = text.find(piece, pos)
        if found < 0:
            raise ChunkNotFound(f"chunk {number} of {len(pieces)} ({piece[:40]!r}) is not in the "
                                f"unit at or after offset {pos}; no guess is made")
        offsets.append((found, found + len(piece)))
        pos = found + len(piece)
    return offsets


def size_hook(count_tokens):
    """CodeSplitter sizes by len(tokenizer(text)) (code.py:188-192): a list as long
    as the scorer's own count, 2 special tokens included (P4-E7)."""
    return lambda text: [None] * count_tokens(text)


def snap_to_lines(source, start, end):
    """Start moved back to its line's start, end moved on to its line's end."""
    line_end = source.find("\n", end)
    return source.rfind("\n", 0, start) + 1, len(source) if line_end < 0 else line_end


LANGUAGE_NAMES = {"python": "python", "javascript": "javascript", "typescript": "typescript", "tsx": "tsx"}


def language_name(language):
    """tree-sitter-language-pack name for one app language; an unknown name raises KeyError."""
    return LANGUAGE_NAMES[language]


def make_splitter(count_tokens, overlap, snap=False, language="python"):
    """CodeSplitter on the unit's own lines; offsets mapped back to the full file.
    snap=True widens each chunk to whole lines (rule 2 true by construction).
    `overlap` is not passed on: the library never reads chunk_lines_overlap
    (code.py:169-234) and rejects 0 (gt=0), so P4-E4 is a library limit."""
    libraries = {}

    def split(source, unit_start, unit_end, limit):
        lines = source.split("\n")
        unit_offset = sum(len(line) + 1 for line in lines[:unit_start - 1])
        unit_text = "\n".join(lines[unit_start - 1:unit_end])
        if limit not in libraries:
            libraries[limit] = CodeSplitter(language=language_name(language), count_mode="token", max_tokens=limit,
                                            tokenizer=size_hook(count_tokens))
        try:
            pieces = libraries[limit].split_text(unit_text)
        except ValueError:  # parse error at the first child (code.py:301-315)
            split.raised += 1
            return []  # no line-window fallback: the scorer counts the lines as lost
        offsets = [(unit_offset + s, unit_offset + e) for s, e in map_offsets(unit_text, pieces)]
        if snap:
            offsets = [snap_to_lines(source, s, e) for s, e in offsets]
        return offsets_to_chunks(source, offsets)
    split.raised = 0
    return split


def score_repos(count_tokens, data_dir, repos, limit):
    """{mode: {repo: rules 1-3 facts + units whose parse raised}} for raw and snapped."""
    scorer, rows = Scorer(count_tokens, limit=limit), {}
    for mode, snap in (("raw", False), ("snapped", True)):
        rows[mode] = {}
        for repo in repos:
            split = make_splitter(count_tokens, 0, snap=snap)
            facts = scorer.score_repo(split, os.path.join(data_dir, repo))
            rows[mode][repo] = dict(facts, raised=split.raised)
    return rows


class LlamaRawStrategy:
    """After: CodeSplitter text as the library gives it (headline number)."""
    name = "LlamaIndex raw"
    mode = "raw"

    @staticmethod
    def factory(count_tokens, overlap, language="python"):
        return make_splitter(count_tokens, overlap, language=language)


class LlamaSnappedStrategy:
    """CodeSplitter chunks widened to whole lines: rule 2 true by construction."""
    name = "LlamaIndex snapped"
    mode = "snapped"

    @staticmethod
    def factory(count_tokens, overlap, language="python"):
        return make_splitter(count_tokens, overlap, snap=True, language=language)


BASELINE = line_windows.LineWindowStrategy
STRATEGIES = (BASELINE, LlamaRawStrategy, LlamaSnappedStrategy)


def run_all(count_tokens):
    """One full run: 9 cases and 2 repos for the baseline and both library modes."""
    cases = Scorer(count_words, limit=CASE_LIMIT)
    rows = score_repos(count_tokens, DATA, REPOS, MODEL_LIMIT)
    base = Scorer(count_tokens, limit=MODEL_LIMIT)
    repos = {BASELINE.name: {r: dict(base.score_repo(BASELINE.factory(count_tokens, 0), os.path.join(DATA, r)),
                                     raised="-") for r in REPOS}}
    repos.update({s.name: rows[s.mode] for s in STRATEGIES[1:]})
    run = {}
    for s in STRATEGIES:
        made = []  # every splitter run_cases builds, to count case units whose parse raised

        def factory(count, overlap, s=s, made=made):
            made.append(s.factory(count, overlap))
            return made[-1]
        run[s.name] = {"cases": cases.run_cases(factory), "repos": repos[s.name],
                       "cases_raised": sum(getattr(m, "raised", 0) for m in made)}
    return run


def without_seconds(run):
    return [(name, c["id"], c["actual"], c["passed"]) for name, res in run.items() for c in res["cases"]] + \
           [(name, "cases_raised", res["cases_raised"]) for name, res in run.items()] + \
           [(name, r, k, v) for name, res in run.items() for r, facts in res["repos"].items()
            for k, v in facts.items() if k != "seconds"]


def print_results(run, differ):
    before, after = run[BASELINE.name], run[LlamaRawStrategy.name]

    console.print(Rule("[bold yellow]9 P4 cases: before (line windows) / after (LlamaIndex raw)[/bold yellow]",
                       style="yellow"))
    table = Table(title="Case Report", show_lines=True)
    for col in ("#", "Case", "Before", "After", "Snapped", "Delta"):
        table.add_column(col, justify="left" if col in ("#", "Case") else "center")
    pf = lambda ok: "[bold green]PASS[/bold green]" if ok else "[bold red]FAIL[/bold red]"  # noqa: E731
    regressions = fixes = 0
    snapped = run[LlamaSnappedStrategy.name]["cases"]
    for b, a, s in zip(before["cases"], after["cases"], snapped):
        if b["passed"] and not a["passed"]:
            delta, regressions = "[bold red]REGRESSED ✗[/bold red]", regressions + 1
        elif a["passed"] and not b["passed"]:
            delta, fixes = "[bold green]FIXED ✓[/bold green]", fixes + 1
        else:
            delta = "[dim]same[/dim]"
        table.add_row(b["id"], b["case"], pf(b["passed"]), pf(a["passed"]), pf(s["passed"]), delta)
    console.print(table)
    for s in STRATEGIES:
        n = sum(c["passed"] for c in run[s.name]["cases"])
        console.print(f"  {s.name:<19}: {n}/{len(run[s.name]['cases'])} passed, "
                      f"{run[s.name]['cases_raised']} case units whose parse raised")
    console.print(f"  Regressions (before PASS → after FAIL) : {regressions}")
    console.print(f"  Fixes       (before FAIL → after PASS) : {fixes}")

    failed = [(s.name, c) for s in STRATEGIES for c in run[s.name]["cases"] if not c["passed"]]
    if failed:
        console.print(Rule("[bold red]Failure Details[/bold red]", style="red"))
        for name, c in failed:
            console.print(f"\n[bold]{c['id']}[/bold] ({name})")
            console.print(f"  [dim]Expected:[/dim] {c['expected']}")
            console.print(f"  [dim]Got:     [/dim] {c['actual']}")
            console.print(f"  [bold red]Failed Reason:[/bold red] {c['reason']}")
        console.print()

    for repo in REPOS:
        console.print(Rule(f"[bold yellow]Repo: {repo} (limit {MODEL_LIMIT} tokens)[/bold yellow]", style="yellow"))
        facts = {s.name: run[s.name]["repos"][repo] for s in STRATEGIES}
        first = facts[BASELINE.name]
        console.print(f"  {first['files']} files, {first['units']} functions, "
                      f"{first['oversized_units']} over {MODEL_LIMIT} tokens")
        t = Table(show_lines=True)
        t.add_column("Measure", style="bold")
        for s in STRATEGIES:
            t.add_column(s.name, justify="right")
        rows = (("Rule 1: chunks over limit", "over_limit"), ("Rule 1: max tokens", "max_tokens"),
                ("Unsplittable single lines", "unsplittable_lines"),
                ("Rule 2: chunks with wrong lines", "wrong_lines"),
                ("Rule 3: function lines lost", "lines_lost"), ("Rule 3: functions losing lines", "units_losing_lines"),
                ("Lines cut short", "lines_cut_short"), ("Units whose parse raised", "raised"),
                ("Chunks", "chunks"), ("Median tokens", "median_tokens"), ("Seconds", "seconds"))
        for label, key in rows:
            t.add_row(label, *(str(facts[s.name][key]) for s in STRATEGIES))
        console.print(t)
        for s in STRATEGIES:
            f = facts[s.name]
            console.print(f"  {s.name:<19} chunks with the file's exact lines  ",
                          line_windows.score_bar(f["chunks"] - f["wrong_lines"], f["chunks"]))
            console.print(f"  {s.name:<19} chunks within limit                 ",
                          line_windows.score_bar(f["chunks"] - f["over_limit"], f["chunks"]))

    console.print(Rule("[bold yellow]Overall Summary[/bold yellow]", style="yellow"))
    console.print("  Repeat runs: " + ("[bold green]stable[/bold green] (run 1 = run 2, seconds excluded)"
                                       if not differ else f"[bold red]{differ} outputs differ[/bold red]"))
    console.print("  Overlap: CodeSplitter never reads chunk_lines_overlap, so P4-E4 gets overlap 0 (library limit).")
    summary = Table(title="Results", show_lines=True)
    summary.add_column("Strategy", style="bold cyan")
    summary.add_column("Cases passed", justify="center")
    for repo in REPOS:
        summary.add_column(f"{repo}: over / wrong / lost", justify="center")
    for s in STRATEGIES:
        res = run[s.name]
        summary.add_row(s.name, f"{sum(c['passed'] for c in res['cases'])}/{len(res['cases'])}",
                        *(f"{res['repos'][r]['over_limit']} / {res['repos'][r]['wrong_lines']} / "
                          f"{res['repos'][r]['lines_lost']}" for r in REPOS))
    console.print(summary)

    def faults(s):
        return sum(run[s.name]["repos"][r][k] for r in REPOS for k in ("over_limit", "wrong_lines", "lines_lost"))

    best = min(STRATEGIES, key=lambda s: (faults(s), -sum(c["passed"] for c in run[s.name]["cases"])))
    verdict = (f"[bold green]Verdict:[/bold green] [bold cyan]{best.name}[/bold cyan] wins with "
               f"{faults(best)} rule 1-3 faults on the repos. LlamaIndex raw: {faults(LlamaRawStrategy)} faults, "
               f"{sum(c['passed'] for c in after['cases'])}/{len(after['cases'])} cases; snapped: "
               f"{faults(LlamaSnappedStrategy)} faults; line windows: {faults(BASELINE)} faults.")
    console.print(Panel(verdict, title="[bold yellow]Conclusion[/bold yellow]", border_style="yellow"))


def main():
    if "--r3" in sys.argv:
        from scorer import main_r3
        return main_r3(STRATEGIES, "LlamaIndex CodeSplitter")
    console.print(Panel("[bold]P4 chunking: LlamaIndex CodeSplitter[/bold]\n"
                        "Line windows against CodeSplitter (raw and snapped), scored on rules 1-3 and the 9 P4 cases.\n"
                        f"2 runs × {len(STRATEGIES)} strategies × (9 cases + {len(REPOS)} repos)", expand=False))
    count_tokens = load_tokenizer(os.path.join(DATA, "tokenizer.json"))
    first, second = run_all(count_tokens), run_all(count_tokens)
    differ = sum(a != b for a, b in zip(without_seconds(first), without_seconds(second)))
    print_results(first, differ)


if __name__ == "__main__":
    main()

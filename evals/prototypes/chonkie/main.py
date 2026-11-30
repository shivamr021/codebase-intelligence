"""P4 round 2: Chonkie CodeChunker, scored by shared/scorer.py.

Compares our line-window baseline (before) with Chonkie's raw offsets (after) on
the 9 P4 cases and on two real repos, and also scores a "snapped" mode that
widens each chunk to whole lines. Runs everything twice and checks the runs match.
Run: .venv/bin/python main.py
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shared"))

from chonkie import CodeChunker  # noqa: E402
from rich.console import Console  # noqa: E402
from rich.panel import Panel  # noqa: E402
from rich.rule import Rule  # noqa: E402
from rich.table import Table  # noqa: E402
from rich.text import Text  # noqa: E402

from scorer import Scorer, count_words, load_tokenizer, offsets_to_chunks  # noqa: E402

DATA = os.path.join(HERE, "..", "shared", "data")
REPOS = ("requests", "flask")
MODEL_LIMIT = 512  # BAAI/bge-small-en-v1.5 window, 2 special tokens included
console = Console()

# The baseline's file is also named main.py, so load it under its own name.
_spec = importlib.util.spec_from_file_location("line_windows_main", os.path.join(HERE, "..", "line-windows", "main.py"))
line_windows = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(line_windows)


def unit_span(source, unit_start, unit_end):
    """(character offset of the unit in the file, the unit's text)."""
    lines = source.split("\n")
    start = sum(len(line) + 1 for line in lines[:unit_start - 1])
    return start, "\n".join(lines[unit_start - 1:unit_end])


def byte_to_char(data, byte_off):
    """Character offset of a UTF-8 byte offset inside `data` (the unit's bytes)."""
    if byte_off < len(data) and data[byte_off] & 0xC0 == 0x80:  # 10xxxxxx = continuation byte
        raise ValueError(f"byte offset {byte_off} falls inside a multi-byte character")
    return len(data[:byte_off].decode("utf-8"))


def to_file_offsets(source, unit_start, unit_end, byte_spans):
    """Library byte spans inside the unit -> character offsets in the full file."""
    base, text = unit_span(source, unit_start, unit_end)
    data = text.encode("utf-8")
    return [(base + byte_to_char(data, s), base + byte_to_char(data, e)) for s, e in byte_spans]


def snap_to_lines(source, offsets):
    """Move each start back to its line's start and each end on to its line's end."""
    snapped = []
    for start, end in offsets:
        start = source.rfind("\n", 0, start) + 1
        if end > 0 and source[end - 1] != "\n":
            line_end = source.find("\n", end)
            end = len(source) if line_end == -1 else line_end
        snapped.append((start, end))
    return snapped


LANGUAGE_NAMES = {"python": "python", "javascript": "javascript", "typescript": "typescript", "tsx": "tsx"}


def language_name(language):
    """tree-sitter-language-pack name for one app language; an unknown name raises KeyError."""
    return LANGUAGE_NAMES[language]


def make_splitter(count_tokens, overlap, snap=False, build=CodeChunker, language="python"):
    """Chonkie CodeChunker sized by our own counter. Chonkie has no line overlap,
    so `overlap` is not used (P4-E4 is a library limit, never faked)."""
    chunkers = {}

    def split(source, unit_start, unit_end, limit):
        if limit not in chunkers:
            chunkers[limit] = build(tokenizer=count_tokens, chunk_size=limit, language=language_name(language))
        _, text = unit_span(source, unit_start, unit_end)
        spans = [(c.start_index, c.end_index) for c in chunkers[limit].chunk(text)]
        offsets = to_file_offsets(source, unit_start, unit_end, spans)
        return offsets_to_chunks(source, snap_to_lines(source, offsets) if snap else offsets)
    return split


class LineWindowStrategy:
    """Before: our baseline, whole-line windows (line-windows/main.py)."""
    name = "Line windows"
    factory = staticmethod(line_windows.make_splitter)


class ChonkieRawStrategy:
    """After (headline): Chonkie's offsets as given."""
    name = "Chonkie raw"

    @staticmethod
    def factory(count_tokens, overlap, language="python"):
        return make_splitter(count_tokens, overlap, language=language)


class ChonkieSnappedStrategy:
    """Chonkie's chunks widened to whole lines. Rule 2 holds by construction."""
    name = "Chonkie snapped"

    @staticmethod
    def factory(count_tokens, overlap, language="python"):
        return make_splitter(count_tokens, overlap, snap=True, language=language)


STRATEGIES = (LineWindowStrategy, ChonkieRawStrategy, ChonkieSnappedStrategy)
MODES = {"raw": ChonkieRawStrategy, "snapped": ChonkieSnappedStrategy}


def run_repos(count_tokens, repo_dirs, limit):
    """{mode: {repo: facts}} for both Chonkie modes."""
    scorer = Scorer(count_tokens, limit=limit)
    return {mode: {name: scorer.score_repo(s.factory(count_tokens, 0), path) for name, path in repo_dirs.items()}
            for mode, s in MODES.items()}


def run_all(count_tokens):
    """One full run: 9 cases and 2 repos for every strategy."""
    cases = Scorer(count_words, limit=18)
    repo = Scorer(count_tokens, limit=MODEL_LIMIT)
    return {s.name: {"cases": cases.run_cases(s.factory),
                     "repos": {r: repo.score_repo(s.factory(count_tokens, 0), os.path.join(DATA, r)) for r in REPOS}}
            for s in STRATEGIES}


without_seconds = line_windows.without_seconds
score_bar = line_windows.score_bar


def print_cases(run):
    before, after = run[LineWindowStrategy.name], run[ChonkieRawStrategy.name]
    console.print(Rule("[bold yellow]9 P4 cases: before (line windows) / after (Chonkie raw)[/bold yellow]", style="yellow"))
    table = Table(title="Case Report", show_lines=True)
    for col in ("#", "Case", "Before", "After", "Delta", "Snapped"):
        table.add_column(col, justify="left" if col in ("#", "Case") else "center")
    pf = lambda ok: "[bold green]PASS[/bold green]" if ok else "[bold red]FAIL[/bold red]"  # noqa: E731
    regressions = fixes = 0
    for b, a, s in zip(before["cases"], after["cases"], run[ChonkieSnappedStrategy.name]["cases"]):
        if b["passed"] and not a["passed"]:
            delta, regressions = "[bold red]REGRESSED ✗[/bold red]", regressions + 1
        elif a["passed"] and not b["passed"]:
            delta, fixes = "[bold green]FIXED ✓[/bold green]", fixes + 1
        else:
            delta = "[dim]same[/dim]"
        table.add_row(b["id"], b["case"], pf(b["passed"]), pf(a["passed"]), delta, pf(s["passed"]))
    console.print(table)
    for s in STRATEGIES:
        n = sum(c["passed"] for c in run[s.name]["cases"])
        console.print(f"  {s.name:<17}: {n}/{len(run[s.name]['cases'])} passed")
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
            if c["id"] == "P4-E4" and name != LineWindowStrategy.name:
                console.print("  [dim]Library limit: Chonkie has no line overlap; overlap=2 is not used.[/dim]")
        console.print()


def print_repos(run):
    for repo in REPOS:
        console.print(Rule(f"[bold yellow]Repo: {repo} (limit {MODEL_LIMIT} tokens)[/bold yellow]", style="yellow"))
        facts = {s.name: run[s.name]["repos"][repo] for s in STRATEGIES}
        first = facts[STRATEGIES[0].name]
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
                ("Lines cut short", "lines_cut_short"), ("Chunks", "chunks"),
                ("Median tokens", "median_tokens"), ("Seconds", "seconds"))
        for label, key in rows:
            t.add_row(label, *(str(facts[s.name][key]) for s in STRATEGIES))
        console.print(t)
        for s in STRATEGIES:
            f = facts[s.name]
            console.print(f"  {s.name:<17} chunks within limit  ", score_bar(f["chunks"] - f["over_limit"], f["chunks"]))
            console.print(f"  {s.name:<17} chunks with right lines", score_bar(f["chunks"] - f["wrong_lines"], f["chunks"]))


def print_results(run, differ):
    print_cases(run)
    print_repos(run)
    console.print(Rule("[bold yellow]Overall Summary[/bold yellow]", style="yellow"))
    console.print("  Repeat runs: " + ("[bold green]stable[/bold green] (run 1 = run 2, seconds excluded)"
                                       if not differ else f"[bold red]{differ} outputs differ[/bold red]"))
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

    def clean(name):
        rp = run[name]["repos"]
        return all(rp[r]["over_limit"] == rp[r]["wrong_lines"] == rp[r]["lines_lost"] == 0 for r in REPOS)

    def score(name):
        return (clean(name), sum(c["passed"] for c in run[name]["cases"]))

    winner = max((s.name for s in STRATEGIES), key=score)
    raw = run[ChonkieRawStrategy.name]
    verdict = (f"[bold green]Verdict:[/bold green] [bold cyan]{winner}[/bold cyan] wins with "
               f"{score(winner)[1]}/9 cases and rules 1-3 {'met' if clean(winner) else 'not met'} on both repos. "
               f"Chonkie raw: {score(ChonkieRawStrategy.name)[1]}/9 cases; over / wrong / lost = "
               + "; ".join(f"{r} {raw['repos'][r]['over_limit']} / {raw['repos'][r]['wrong_lines']} / "
                           f"{raw['repos'][r]['lines_lost']}" for r in REPOS) + ".")
    console.print(Panel(verdict, title="[bold yellow]Conclusion[/bold yellow]", border_style="yellow"))


def main():
    import chonkie
    if "--r3" in sys.argv:
        from scorer import main_r3
        return main_r3(STRATEGIES, f"Chonkie CodeChunker {chonkie.__version__}")
    console.print(Panel(f"[bold]P4 chunking: Chonkie CodeChunker {chonkie.__version__}[/bold]\n"
                        "Line windows (before) against Chonkie raw offsets (after) and Chonkie snapped to lines, "
                        "scored on rules 1-3 and the 9 P4 cases.\n"
                        f"2 runs × {len(STRATEGIES)} strategies × (9 cases + {len(REPOS)} repos)", expand=False))
    count_tokens = load_tokenizer(os.path.join(DATA, "tokenizer.json"))
    first, second = run_all(count_tokens), run_all(count_tokens)
    differ = sum(a != b for a, b in zip(without_seconds(first), without_seconds(second)))
    print_results(first, differ)


if __name__ == "__main__":
    main()

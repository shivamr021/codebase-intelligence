"""P4 baseline: our own line-window splitter, scored by shared/scorer.py.

Compares today's char-cut path (before) with line windows (after) on the 9 P4
cases and on two real repos. Runs everything twice and checks the runs match.
Run: ../.venv/bin/python main.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "shared"))

from rich.console import Console  # noqa: E402
from rich.panel import Panel  # noqa: E402
from rich.rule import Rule  # noqa: E402
from rich.table import Table  # noqa: E402
from rich.text import Text  # noqa: E402

from scorer import Scorer, count_words, load_tokenizer, make_char_cut  # noqa: E402

DATA = os.path.join(HERE, "..", "shared", "data")
REPOS = ("requests", "flask")
MODEL_LIMIT = 512  # BAAI/bge-small-en-v1.5 window, 2 special tokens included
console = Console()


def make_splitter(count_tokens, overlap, language=None):
    """Greedy whole-line windows: grow each window while its text fits the limit.
    `language` is taken so every candidate has one signature; lines need no grammar."""
    def split(source, unit_start, unit_end, limit):
        lines = source.split("\n")
        chunks, start = [], unit_start
        while start <= unit_end:
            end = start
            while end < unit_end and count_tokens("\n".join(lines[start - 1:end + 1])) <= limit:
                end += 1
            chunks.append((start, end, "\n".join(lines[start - 1:end])))
            if end == unit_end:
                break
            # Repeat `overlap` lines, but always move forward (P4-B1: no endless loop).
            start = max(end + 1 - overlap, start + 1)
        return chunks
    return split


class CharCutStrategy:
    """Before: today's chunker.py path, one chunk per function cut at 3000 characters."""
    name = "Char cut (today)"

    @staticmethod
    def factory(count_tokens, overlap, language="python"):
        return make_char_cut()


class LineWindowStrategy:
    """After: whole-line windows sized by the model's own tokenizer."""
    name = "Line windows"

    @staticmethod
    def factory(count_tokens, overlap, language="python"):
        return make_splitter(count_tokens, overlap, language)


STRATEGIES = (CharCutStrategy, LineWindowStrategy)


def run_all(count_tokens):
    """One full run: 9 cases and 2 repos for every strategy."""
    cases = Scorer(count_words, limit=18)
    repo = Scorer(count_tokens, limit=MODEL_LIMIT)
    return {s.name: {"cases": cases.run_cases(s.factory),
                     "repos": {r: repo.score_repo(s.factory(count_tokens, 0), os.path.join(DATA, r))
                               for r in REPOS}}
            for s in STRATEGIES}


def without_seconds(run):
    return [(name, c["id"], c["actual"], c["passed"]) for name, res in run.items() for c in res["cases"]] + \
           [(name, r, k, v) for name, res in run.items() for r, facts in res["repos"].items()
            for k, v in facts.items() if k != "seconds"]


def score_bar(good, total, width=20):
    """Colored bar as in prototypes-ai evals/main.py:69-75."""
    pct = good / total if total else 0
    filled = round(pct * width)
    color = "green" if pct >= 0.8 else "yellow" if pct >= 0.5 else "red"
    return Text(f"{'X' * filled}{'.' * (width - filled)}  {good}/{total}  ({int(pct * 100)}%)", style=color)


def print_results(run, differ):
    before, after = (run[s.name] for s in STRATEGIES)

    console.print(Rule("[bold yellow]9 P4 cases: before / after[/bold yellow]", style="yellow"))
    table = Table(title="Case Report", show_lines=True)
    for col in ("#", "Case", "Before", "After", "Delta"):
        table.add_column(col, justify="left" if col in ("#", "Case") else "center")
    pf = lambda ok: "[bold green]PASS[/bold green]" if ok else "[bold red]FAIL[/bold red]"  # noqa: E731
    regressions = fixes = 0
    for b, a in zip(before["cases"], after["cases"]):
        if b["passed"] and not a["passed"]:
            delta, regressions = "[bold red]REGRESSED ✗[/bold red]", regressions + 1
        elif a["passed"] and not b["passed"]:
            delta, fixes = "[bold green]FIXED ✓[/bold green]", fixes + 1
        else:
            delta = "[dim]same[/dim]"
        table.add_row(b["id"], b["case"], pf(b["passed"]), pf(a["passed"]), delta)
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
        console.print()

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
    lw = after["repos"]
    clean = all(lw[r]["over_limit"] == 0 and lw[r]["wrong_lines"] == 0 and lw[r]["lines_lost"] == 0 for r in REPOS)
    passed = sum(c["passed"] for c in after["cases"])
    verdict = (f"[bold green]Verdict:[/bold green] [bold cyan]Line windows[/bold cyan] pass "
               f"[bold green]{passed}/{len(after['cases'])}[/bold green] cases and lose "
               f"{' / '.join(str(lw[r]['lines_lost']) for r in REPOS)} function lines "
               f"(char cut: {' / '.join(str(before['repos'][r]['lines_lost']) for r in REPOS)})."
               + ("" if clean else " [bold red]Rules 1-3 are not all met on the repos.[/bold red]"))
    console.print(Panel(verdict, title="[bold yellow]Conclusion[/bold yellow]", border_style="yellow"))


def r4_chunks(out_dir=DATA, repos=None):
    """Round 4: the line-window chunks of every app unit, written once for the retrieval
    check (shared/retrieval.py): arm 2 as cut, arm 3 the same windows with a name header."""
    import json
    import retrieval
    from scorer import R3_TOKENIZER
    count_tokens = load_tokenizer(R3_TOKENIZER)
    repo_units = [(r, d) for r, d in retrieval.load_repo_units(DATA) if repos is None or r in repos]
    read = lambda repo, file: retrieval.read_source(DATA, repo, file)  # noqa: E731
    for arm, header in (("line-windows", False), ("line-windows+name", True)):
        doc = retrieval.build_arm(arm, repo_units, read, LineWindowStrategy.factory, count_tokens, header=header)
        with open(os.path.join(out_dir, f"r4-chunks-{arm}.json"), "w") as fh:
            json.dump(doc, fh)
        print(f"{arm}: {doc['units']} units -> {len(doc['chunks'])} chunks, {doc['seconds']} s")


def r6_chunks(out_dir=DATA, step="6a"):
    """Round 6 step 6a: round 4's line-windows+name arm with each unit's round 6 name
    (shared/data/r6-names.json) put on the units list before chunking; written once.
    Step 6a-all: the same, with the name header on every chunk of a renamed unit."""
    import json
    import retrieval
    from scorer import R3_TOKENIZER
    out = os.path.join(out_dir, f"r6-chunks-{step}.json")
    if os.path.exists(out):
        raise FileExistsError(f"{out} exists; it is written once")
    count_tokens = load_tokenizer(R3_TOKENIZER)
    repo_units = retrieval.apply_names(retrieval.load_repo_units(DATA), retrieval.load_json(os.path.join(DATA, "r6-names.json")))
    read = lambda repo, file: retrieval.read_source(DATA, repo, file)  # noqa: E731
    arm = {"6a": "line-windows+name+names", "6a-all": "line-windows+names-everywhere"}[step]
    doc = retrieval.build_arm(arm, repo_units, read, LineWindowStrategy.factory, count_tokens, header=True,
                              header_all=step == "6a-all")
    with open(out, "w") as fh:
        json.dump(doc, fh)
    print(f"{step}: {doc['units']} units -> {len(doc['chunks'])} chunks, {doc['seconds']} s")


def main():
    if "--r4-chunks" in sys.argv:
        return r4_chunks()
    if "--r6-chunks" in sys.argv:
        return r6_chunks(step="6a-all" if "6a-all" in sys.argv else "6a")
    if "--r3" in sys.argv:
        from scorer import main_r3
        return main_r3(STRATEGIES, "line-window baseline")
    console.print(Panel("[bold]P4 chunking: line-window baseline[/bold]\n"
                        "Today's char cut against whole-line token windows, scored on rules 1-3 and the 9 P4 cases.\n"
                        f"2 runs × {len(STRATEGIES)} strategies × (9 cases + {len(REPOS)} repos)", expand=False))
    count_tokens = load_tokenizer(os.path.join(DATA, "tokenizer.json"))
    first, second = run_all(count_tokens), run_all(count_tokens)
    differ = sum(a != b for a, b in zip(without_seconds(first), without_seconds(second)))
    print_results(first, differ)


if __name__ == "__main__":
    main()

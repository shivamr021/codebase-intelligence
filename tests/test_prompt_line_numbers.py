"""tests/test_prompt_line_numbers.py — linefix red tests, seam A: format_chunks_for_prompt(chunks).
Law (owner contract, BRIEF-LINEFIX-RED.md): text line i of a chunk is shown as `N| text` (any padding, `|` or `:`),
N = start_line + i; header unchanged; `... [truncated]` and the empty tail of a text ending "\n" get no number.
Oracle: `lines = source.split("\n")`; truth for N is lines[N-1]; first line of an AST chunk only needs endswith."""
import copy, random, re  # noqa: E401
import pytest
from core.ingestion.chunker import chunk_file
from core.llm.prompts import format_chunks_for_prompt

NUM = re.compile(r"^\s*(\d+)\s*[|:] (.*)$")
MARK = "... [truncated]"

def blocks(prompt):  # [(header, rows)]; row = (number, text), MARK, or ("RAW", line) for an unnumbered line
    assert prompt.startswith("--- File: "), prompt[:80]
    out = []
    for line in prompt.split("\n"):
        m = NUM.match(line)
        if line.startswith("--- File: "):
            out.append((line, []))
        else:
            out[-1][1].append(MARK if line == MARK else (int(m[1]), m[2]) if m else ("RAW", line))
    for _, rows in out:
        while rows and rows[-1] == ("RAW", ""): rows.pop()  # the "\n\n" between chunks  # noqa: E701
    return out

def chunk(lines, s, e, kind="function"):
    return {"text": "\n".join(lines[s - 1:e]), "file_path": "src/m.py", "chunk_type": kind, "name": "f", "start_line": s, "end_line": e}

def want(lines, s, e):
    return [(n, lines[n - 1]) for n in range(s, e + 1)]

def file_chunks(tmp_path, text, newline="\n"):
    path = tmp_path / "m.py"
    path.write_bytes(text.replace("\n", newline).encode())  # as tests/test_chunker.py:10
    return chunk_file({"path": str(path), "rel_path": "src/m.py", "language": "python", "size": 1})

def long_fn(pre):  # `pre` setting lines, then a 71-line function: def at pre+1, step k at pre+1+k, return at pre+71
    return [f'SETTING_{k:02d} = "on"' for k in range(1, pre + 1)] + ["def long_job(v_000):"] + [f"    v_{k:03d} = v_{k - 1:03d} + {k}" for k in range(1, 70)] + ["    return v_069", ""]

@pytest.mark.parametrize("pre, deep, text", [(39, 105, "    v_065 = v_064 + 65"), (6, 75, "    v_068 = v_067 + 68")])
def test_line_deep_in_long_chunk_shows_its_file_number(pre, deep, text):
    # Break: no numbers (today); counter from 1 or start_line-1, so line `deep` sits under another number.
    lines = long_fn(pre)
    [(_, rows)] = blocks(format_chunks_for_prompt([chunk(lines, pre + 1, pre + 71)]))
    assert (deep, text) in rows and rows == want(lines, pre + 1, pre + 71)

# class at 4, method at 5, step k at 5+k (k=1..64), return at 70
LEDGER = ("import os\n\n\nclass Ledger:\n    def settle(self, w_000):\n"
          + "".join(f"        w_{k:03d} = w_{k - 1:03d} * 2 + {k}\n" for k in range(1, 65)) + "        return w_064\n")

@pytest.mark.parametrize("name, start, first", [("settle", 5, "def settle(self, w_000):"), ("Ledger", 4, "class Ledger:")])
def test_chunk_file_method_and_class_show_real_numbers(tmp_path, name, start, first):
    # Break: no numbers (today); counter off by one on an indented method whose text starts mid-line (chunker.py:255).
    lines = LEDGER.split("\n")
    [c] = [c for c in file_chunks(tmp_path, LEDGER) if c["name"] == name]
    assert (c["start_line"], c["end_line"]) == (start, 70)
    [(_, rows)] = blocks(format_chunks_for_prompt([c]))
    assert rows[0] == (start, first) and lines[start - 1].endswith(first)
    assert (68, "        w_063 = w_062 * 2 + 63") in rows and rows[1:] == want(lines, start + 1, 70)

SRC = [f"    total_{k:02d} = compute(total_{k - 1:02d}, {k})" for k in range(1, 13)]  # file lines 1..12

@pytest.mark.parametrize("s, e, first, last", [
    (1, 4, "    total_01 = compute(total_00, 1)", "    total_04 = compute(total_03, 4)"),
    (7, 7, "    total_07 = compute(total_06, 7)", "    total_07 = compute(total_06, 7)"),
    (1, 1, "    total_01 = compute(total_00, 1)", "    total_01 = compute(total_00, 1)"),
    (9, 12, "    total_09 = compute(total_08, 9)", "    total_12 = compute(total_11, 12)"),
])
def test_first_last_and_one_line_chunks_numbered_from_start_line(s, e, first, last):
    # Break: no numbers (today); counting from 0 or start_line-1; the last line dropped or a one-line chunk skipped.
    [(_, rows)] = blocks(format_chunks_for_prompt([chunk(SRC, s, e)]))
    assert (rows[0], rows[-1]) == ((s, first), (e, last)) and rows == want(SRC, s, e)

@pytest.mark.parametrize("spans", [((9, 11), (2, 4)), ((1, 3), (4, 6), (10, 12))])
def test_each_chunk_in_one_prompt_numbered_from_its_own_start(spans):
    # Break: no numbers (today); one counter shared across chunks, or reset to 1 per chunk.
    got = blocks(format_chunks_for_prompt([chunk(SRC, s, e) for s, e in spans]))
    assert [rows[0][0] for _, rows in got] == [s for s, _ in spans]
    assert [rows for _, rows in got] == [want(SRC, s, e) for s, e in spans]

def test_blank_lines_and_crlf_file_keep_numbers(tmp_path):
    # Break: no numbers (today); blank lines skipped by the counter; `\r\n` counted twice or `\r` left in shown text.
    gap = {**chunk(SRC, 1, 1), "text": "def gap():\n    a = 1\n\n\n    b = 2\n    return a + b", "start_line": 30, "end_line": 35}
    [(_, rows)] = blocks(format_chunks_for_prompt([gap]))
    assert rows == [(30, "def gap():"), (31, "    a = 1"), (32, ""), (33, ""), (34, "    b = 2"), (35, "    return a + b")]
    lf, crlf = file_chunks(tmp_path, LEDGER), file_chunks(tmp_path, LEDGER, newline="\r\n")
    assert format_chunks_for_prompt(crlf) == format_chunks_for_prompt(lf)
    [settle] = [rows for h, rows in blocks(format_chunks_for_prompt(crlf)) if "settle" in h]
    assert settle[1:] == want(LEDGER.split("\n"), 6, 70)

FN = "def {0}(items):\n    total = sum(len(str(item)) for item in items)\n    return total\n"
MODULE_SRC = FN.format("first") + "".join(f'SETTING_{k:03d} = "value-{k:03d}"\n' for k in range(1, 6)) + FN.format("last")
RAW_SRC = "".join(f'print("bootstrap step {k:02d} of the setup script runs now")\n' for k in range(1, 61))

@pytest.mark.parametrize("src, kind, spans", [(MODULE_SRC, "module", [(4, 8)]), (RAW_SRC, "raw", [(1, 50), (51, 60)])])
def test_module_and_raw_fallback_chunks_numbered_like_ast_chunks(tmp_path, src, kind, spans):
    # Break: no numbers (today); numbering wired only for function/class chunks, or raw chunks counted from 0.
    cs = [c for c in file_chunks(tmp_path, src) if c["chunk_type"] == kind]
    assert [(c["start_line"], c["end_line"]) for c in cs] == spans
    got = blocks(format_chunks_for_prompt(cs))
    assert [rows for _, rows in got] == [want(src.split("\n"), s, e) for s, e in spans]

def test_cut_chunk_shows_numbered_kept_lines_then_bare_marker_and_no_phantom_tail():
    # Break: no numbers (today); the marker numbered as line 7; empty text or a trailing "\n" shown as a numbered empty line.
    cut = dict(chunk(SRC, 3, 6), text=chunk(SRC, 3, 6)["text"] + "\n... [truncated]")
    empty = dict(chunk(SRC, 8, 8), text="")
    tail = dict(chunk(SRC, 10, 11), text=chunk(SRC, 10, 11)["text"] + "\n")
    got = [rows for _, rows in blocks(format_chunks_for_prompt([cut, empty, tail]))]
    assert got[0][-2:] == [(6, "    total_06 = compute(total_05, 6)"), MARK]
    assert got == [want(SRC, 3, 6) + [MARK], [], want(SRC, 10, 11)]

@pytest.mark.parametrize("spans", [((2, 5),), ((9, 12), (1, 1))])
def test_format_leaves_input_chunk_dicts_unchanged(spans):
    # GUARD (green today): bites if the fix writes numbers into chunk['text'] (prompts.py:516), leaking into ids/embeddings.
    cs = [chunk(SRC, s, e) for s, e in spans]
    before = copy.deepcopy(cs)
    assert format_chunks_for_prompt(cs) and cs == before

@pytest.mark.parametrize("seed", [20261201, None], ids=["seeded", "unseeded"])
def test_property_number_n_shows_file_line_n(seed):
    # Break: any drift of the counter (from 1, start-1, shared, skipping blanks) over random sizes and start lines.
    # FALLBACK:PROPERTY hypothesis->seeded stdlib random because the runner venv has no hypothesis.
    seed = random.randrange(2**32) if seed is None else seed
    rng, reach = random.Random(seed), {"deep": 0, "blank": 0, "start1": 0}
    pool = ["", "    pass", "    x = y  # note", "\tif ok: z()", "def g(a):", "    return a"]
    for _ in range(200):
        s, n = rng.choice([1, rng.randint(2, 5000)]), rng.randint(1, 90)
        lines = [rng.choice(pool) for _ in range(s - 1 + n - 1)] + ["    return a"]  # last line never empty
        reach["deep"] += n >= 60; reach["blank"] += "" in lines[s - 1:]; reach["start1"] += s == 1
        [(_, rows)] = blocks(format_chunks_for_prompt([chunk(lines, s, s + n - 1)]))
        assert rows == want(lines, s, s + n - 1), f"seed={seed} s={s} n={n}"
    assert min(reach.values()) >= 20, reach

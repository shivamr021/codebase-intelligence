"""tests/test_prompt_headed_pieces.py — linefix-header tests, seam A: real titled pieces → format_chunks_for_prompt.
Law (BRIEF-LINEFIX-HEADER.md): a stored piece's text starts with the title `<file> :: <name>` while start_line is its
first CODE line. The title is shown with no number; code line i after it shows start_line + i, its real file line.
Pieces come from the real chunker + core.ingestion.windows on temp files; expected rows are hand-derived literals."""
import copy, re  # noqa: E401
import pytest
from core.ingestion.chunker import chunk_file
from core.ingestion.windows import headed_windows, unit_pieces
from core.llm.prompts import format_chunks_for_prompt

NUM = re.compile(r"^\s*(\d+)\s*[|:] (.*)$")

def blocks(prompt):  # [(header, rows)]; row = (number, text) or ("RAW", line) for an unnumbered line
    out = []
    for line in prompt.split("\n"):
        m = NUM.match(line)
        if line.startswith("--- File: "):
            out.append((line, []))
        elif line or out[-1][1]:
            out[-1][1].append((int(m[1]), m[2]) if m else ("RAW", line))
    for _, rows in out:
        while rows and rows[-1] == ("RAW", ""): rows.pop()  # the "\n\n" between chunks  # noqa: E701
    return out

def write(tmp_path, name, text):  # one temp source file as the ingest file list describes it
    path = tmp_path / name
    path.write_text(text)
    return {"path": str(path), "rel_path": f"src/{name}", "language": "python", "size": 1}

def pieces(*files):  # the real ingest path: chunker units -> headed windows (api/routes/ingest.py:642)
    return list(headed_windows((c for f in files for c in chunk_file(f)), list(files)))

# def at line 4, step k at line 4+k (k=1..30), return at line 35
JOBS = "import os\n\n\ndef long_job(v_000):\n" + "".join(f"    v_{k:03d} = v_{k - 1:03d} + {k}\n" for k in range(1, 31)) + "    return v_030\n"

def job_piece(tmp_path):
    [p] = [p for p in pieces(write(tmp_path, "jobs.py", JOBS)) if p["name"] == "long_job"]
    assert (p["start_line"], p["end_line"]) == (4, 35)  # one window: the whole unit
    return p


def test_headed_deep_line_real_number(tmp_path):
    # Break: the title line takes the number start_line, so every code line shows its real number + 1 (prompts.py:523).
    [(_, rows)] = blocks(format_chunks_for_prompt([job_piece(tmp_path)]))
    assert (32, "    v_028 = v_027 + 28") in rows
    assert (33, "    v_029 = v_028 + 29") in rows


def test_headed_title_unnumbered_first_line_is_start(tmp_path):
    # Break: title numbered as start_line (first code line then shows 5), or the title dropped from the prompt.
    [(header, rows)] = blocks(format_chunks_for_prompt([job_piece(tmp_path)]))
    assert header == "--- File: src/jobs.py | Function: long_job | Lines: 4-35 ---"
    assert rows[:2] == [("RAW", "src/jobs.py :: long_job"), (4, "def long_job(v_000):")]
    assert rows[-1] == (35, "    return v_030") and len(rows) == 33  # title + 32 code lines 4..35


def test_second_window_of_one_unit(tmp_path):
    # Break: a later window numbered from the unit's start, or its title numbered (code then shows 16 for line 15).
    [unit] = [c for c in chunk_file(write(tmp_path, "jobs.py", JOBS)) if c["name"] == "long_job"]
    by_lines = lambda text: len(text.split("\n"))  # noqa: E731 — limit 12 lines = title + 11 code lines per window
    windows = unit_pieces(unit, JOBS.split("\n"), count=by_lines, limit=12)
    assert [(w["start_line"], w["end_line"]) for w in windows] == [(4, 14), (15, 25), (26, 35)]
    [(header, rows)] = blocks(format_chunks_for_prompt([windows[1]]))
    assert header.endswith("| Lines: 15-25 ---")
    assert rows[:2] == [("RAW", "src/jobs.py :: long_job"), (15, "    v_011 = v_010 + 11")]
    assert rows[-1] == (25, "    v_021 = v_020 + 21") and len(rows) == 12


# def at line 1 (15 chars), step k at line 1+k, each 59 chars: 15 + 49*60 = 2955 <= 3000 < 3015, so the chunker keeps 1..50
BIG = "def big(a_000):\n" + "".join(f"    a_{k:03d} = a_{k - 1:03d} + {k:03d}  # {'x' * 32}\n" for k in range(1, 80)) + "    return a_079\n"

def test_chunker_cut_unit_last_line_real(tmp_path):
    # Break: the last kept line of a cut unit shows 51 (title numbered), past the piece's own Lines range (T2 shape).
    big = [p for p in pieces(write(tmp_path, "big.py", BIG)) if p["name"] == "big"]
    last = big[-1]
    assert last["end_line"] == 81 and "[truncated]" not in last["text"]
    [(header, rows)] = blocks(format_chunks_for_prompt([last]))
    assert header.endswith(f"| Lines: {last['start_line']}-81 ---")
    assert rows[-1] == (81, "    return a_079")
    assert rows[0] == ("RAW", "src/big.py :: big")


def test_two_headed_pieces_own_start(tmp_path):
    # Break: one running counter across pieces, or only the first piece's title left unnumbered.
    tiny = write(tmp_path, "tiny.py", "X = 1\ndef tiny(y):\n    return y + 1  # long enough for the 50-char floor\n")
    got = [p for p in pieces(write(tmp_path, "jobs.py", JOBS), tiny) if p["name"] in ("long_job", "tiny")]
    [(_, job_rows), (tiny_header, tiny_rows)] = blocks(format_chunks_for_prompt(got))
    assert job_rows[1] == (4, "def long_job(v_000):") and job_rows[-1] == (35, "    return v_030")
    assert tiny_header == "--- File: src/tiny.py | Function: tiny | Lines: 2-3 ---"
    assert tiny_rows == [("RAW", "src/tiny.py :: tiny"), (2, "def tiny(y):"),
                         (3, "    return y + 1  # long enough for the 50-char floor")]


def test_headed_one_line_at_line_1(tmp_path):
    # Break: the title takes 1 and the only code line shows 2; or a one-line text loses its only code line.
    one = write(tmp_path, "one.py", "def one(): return 'a one-line unit over the fifty-char floor'\n\nZ = 2\n")
    [p] = [p for p in pieces(one) if p["name"] == "one"]
    assert (p["start_line"], p["end_line"]) == (1, 1)
    [(_, rows)] = blocks(format_chunks_for_prompt([p]))
    assert rows == [("RAW", "src/one.py :: one"), (1, "def one(): return 'a one-line unit over the fifty-char floor'")]


def untitled(first):  # a hand-built chunk with no title line: text is file lines 10..12 of src/a.py
    return {"text": f"{first}\nbeta = 2\ngamma = 3", "file_path": "src/a.py", "chunk_type": "module", "name": "f",
            "start_line": 10, "end_line": 12}

def test_untitled_chunk_numbering_unchanged():
    # Break: the fix always skips the first text line, so an untitled chunk loses line 10 or numbers from 11.
    [(_, rows)] = blocks(format_chunks_for_prompt([untitled("alpha = 1")]))
    assert rows == [(10, "alpha = 1"), (11, "beta = 2"), (12, "gamma = 3")]


@pytest.mark.parametrize("first", ["src/other.py :: f", "src/a.py :: g", 'label = "src/a.py :: f"'])
def test_lookalike_title_stays_numbered(first):
    # Break: the fix drops any first line holding " :: " (or only checks the name), so real code line 10 vanishes.
    [(_, rows)] = blocks(format_chunks_for_prompt([untitled(first)]))
    assert rows == [(10, first), (11, "beta = 2"), (12, "gamma = 3")]


def test_format_keeps_title_in_chunk_text(tmp_path):
    # Break: the formatter strips the title by reassigning chunk["text"]; stored text feeds ids and embeddings.
    p = job_piece(tmp_path)
    before = copy.deepcopy(p)
    format_chunks_for_prompt([p])
    assert p == before and p["text"].startswith("src/jobs.py :: long_job\ndef long_job(v_000):\n")

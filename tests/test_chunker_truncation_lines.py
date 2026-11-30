"""tests/test_chunker_truncation_lines.py — linefix red tests, seam B: chunk_file(file_info) on files in tmp_path.
Law (owner ruling 2026-12-01): a node over 3000 chars keeps its leading whole lines whose "\n"-join is <= 3000, then
"\n... [truncated]"; end_line = file line of the last kept line; a first line alone over 3000 is kept whole.
Oracle: `lines = source.split("\n")`; kept text = "\n".join(lines[start-1:end]); expected numbers are hand literals."""
import re
import pytest
from core.ingestion.chunker import chunk_file
from core.llm.prompts import format_chunks_for_prompt

MARK = "\n... [truncated]"
FN = "def {0}(items):\n    total = sum(len(str(item)) for item in items)\n    return total\n"

def file_chunks(tmp_path, text):
    path = tmp_path / "m.py"
    path.write_bytes(text.encode())
    return chunk_file({"path": str(path), "rel_path": "src/m.py", "language": "python", "size": 1})

def huge(pad):  # def at line 3 (15 chars), item k at line 3+k (17+pad chars), k=1..100, return at 104
    return "import os\n\ndef huge(seed):\n" + "".join(f"    item_{k:03d} = '{'q' * pad}'\n" for k in range(1, 101)) + "    return seed\n"

def assert_prompt_ends_at(c, end):  # header end and the last numbered line both name `end`
    header, *rows = format_chunks_for_prompt([c]).split("\n")
    assert header.endswith(f"| Lines: {c['start_line']}-{end} ---"), header
    assert re.match(rf"^\s*{end}\s*[|:] ", rows[-2]) and rows[-1] == "... [truncated]", rows[-2:]

# joined length of kept lines = 15 + 44*67 = 2963; 15 + 58*51 = 2973; 15 + 199*15 = 3000 (boundary: <= 3000 kept)
@pytest.mark.parametrize("pad, end, last", [(26, 70, 67), (40, 54, 51), (181, 18, 15)])
def test_cut_function_keeps_whole_lines_and_end_line_names_last_kept(tmp_path, pad, end, last):
    # Break: text cut mid-line at char 3000 and end_line left at node end 104 (today, chunker.py:269, 274).
    lines = huge(pad).split("\n")
    [c] = [c for c in file_chunks(tmp_path, huge(pad)) if c["name"] == "huge"]
    assert lines[end - 1] == f"    item_{last:03d} = '{'q' * pad}'"
    assert len("\n".join(lines[2:end])) <= 3000 < len("\n".join(lines[2:end + 1]))  # hand literals self-check
    assert (c["start_line"], c["end_line"], c["text"]) == (3, end, "\n".join(lines[2:end]) + MARK)
    assert_prompt_ends_at(c, end)

@pytest.mark.parametrize("n_args", [400, 1000])  # def line = 9 + 9*n_args chars: 3609 and 9009
def test_first_line_over_3000_chars_is_kept_whole_with_end_line_equal_start(tmp_path, n_args):
    # Break: the one long line cut at char 3000 and end_line left at 4 (today); or the chunk dropped as "no line fits".
    def_line = "def wide(" + ", ".join(f"arg_{i:03d}" for i in range(n_args)) + "):"
    assert len(def_line) == 9 + 9 * n_args
    [c] = [c for c in file_chunks(tmp_path, f"import os\n\n{def_line}\n    return arg_000\n") if c["name"] == "wide"]
    assert (c["start_line"], c["end_line"], c["text"]) == (3, 3, def_line + MARK)
    assert_prompt_ends_at(c, 3)

# 50 consts of `width` chars, lines 4..53, one module piece; m lines join to m*width+m-1: 42*69+41=2939 (43: 3009); 30*99+29=2999 (31: 3099)
@pytest.mark.parametrize("width, end", [(69, 45), (99, 33)])
def test_cut_module_chunk_keeps_whole_lines_and_end_line_names_last_kept(tmp_path, width, end):
    # Break: module text cut mid-line at char 3000 and end_line left at 53 (today, chunker.py:360, 367).
    consts = [f'CONST_{k:03d} = "{"z" * (width - 14)}"' for k in range(1, 51)]
    src = FN.format("first") + "\n".join(consts) + "\n" + FN.format("last")
    assert len(consts[0]) == width and src.split("\n")[end - 1] == consts[end - 4]
    [c] = [c for c in file_chunks(tmp_path, src) if c["chunk_type"] == "module"]
    assert (c["start_line"], c["end_line"], c["text"]) == (4, end, "\n".join(consts[:end - 3]) + MARK)
    assert_prompt_ends_at(c, end)

@pytest.mark.parametrize("src, name, text", [
    ("import os\n\ndef small(seed):\n    alpha = seed + 1\n    return alpha * 2\n", "small", "def small(seed):\n    alpha = seed + 1\n    return alpha * 2"),
    ("class Box:\n    def open(self, key):\n        self.state = key\n        return self.state\n", "open", "def open(self, key):\n        self.state = key\n        return self.state")])
def test_chunk_text_is_the_raw_source_slice_without_number_prefix(tmp_path, src, name, text):
    # GUARD (green today): bites if the fix writes line numbers into chunk text (chunker.py:255), changing ids and embeddings.
    [c] = [c for c in file_chunks(tmp_path, src) if c["name"] == name]
    assert c["text"] == text

@pytest.mark.parametrize("pad", [26, 181])
def test_cut_off_body_lines_do_not_become_module_chunks(tmp_path, pad):
    # GUARD (green today): bites if coverage uses the shortened span (chunker.py:331), indexing the cut-off body twice.
    assert [(c["chunk_type"], c["name"]) for c in file_chunks(tmp_path, huge(pad))] == [("function", "huge")]

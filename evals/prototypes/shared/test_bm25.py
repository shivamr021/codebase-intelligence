"""Tests for the round-5 keyword arm (style: prototypes-ai hitl/test_main.py).

Each test names the break it catches. Expected values are hand-worked literals,
never computed by bm25.py. Runs in .venv-app (the app's pins + rich + rank-bm25).
"""
import unittest


def chunk(start, end, text, file="src/a.py", repo="r1", name="f"):
    return {"repo": repo, "file": file, "name": name, "start_line": start, "end_line": end, "text": text}


A = chunk(1, 2, "def getUserName(): return self.first")
C = chunk(3, 3, "user.name = value")
D = chunk(4, 5, "def load_config(): pass")
E = chunk(6, 7, "class HttpServer: pass")
F = chunk(8, 8, "x = 1")


class TestCodeTokens(unittest.TestCase):
    """Edge: BM25 finds a camelCase identifier from its split parts."""

    def test_a_camel_case_identifier_is_found_from_its_split_parts(self):
        # Break: identifiers kept whole only (getUserName never matches "get user name"),
        # split only (the exact name stops matching), case kept (User != user), or snake_case
        # not split. Hand tokens: whole lowercased, then its parts when it has 2 or more.
        from bm25 import BM25Index, code_tokens
        self.assertEqual(code_tokens("getUserName load_config HTTPServer x2"),
                         ["getusername", "get", "user", "name", "load_config", "load", "config",
                          "httpserver", "http", "server", "x2"])
        # Hand count, 5 chunks, k1 1.5, b 0.75, idf = ln((5 - n + 0.5) / (n + 0.5)):
        #   lengths A 8, C 3, D 5, E 5, F 2 -> avgdl 4.6. Query tokens how, do, i, get, the, user, name.
        #   get only in A (n 1): idf 1.0986; user, name in A and C (n 2): idf 0.3365 each.
        #   tf 1 factor 2.5 / (1 + 1.5 (0.25 + 0.75 dl / 4.6)): A 0.750, C 1.185.
        #   A = (1.0986 + 0.673) x 0.750 = 1.33; C = 0.673 x 1.185 = 0.80; D, E, F score 0 and are not returned.
        index = BM25Index([A, C, D, E, F])
        self.assertEqual([c["start_line"] for c in index.search("how do I get the user name", k=10)], [1, 3])


class TestSharedIdentifiers(unittest.TestCase):
    """Edge (round 5): the identifier rule behind the copy count and the keyword-fairness subset."""

    def test_only_code_shaped_tokens_and_the_unit_name_copied_whole_count_as_shared(self):
        # Break: every English word of the code counted (self, skip), split parts counted as a
        # copy ("user name" for getUserName), matching case-blind (view for View), or the unit's
        # own plain name missed. Hand: code-shaped = holds _ or $ or a digit or an inner capital;
        # in the question whole: getUserName, init_every_request; View is the unit name; x2 is
        # not in the question; "user name" and "self" do not count.
        from bm25 import shared_identifiers
        code = "def getUserName(self):\n    self.init_every_request = x2\n    return View()"
        question = "Why does getUserName skip init_every_request, and is the user name kept by View or view?"
        self.assertEqual(shared_identifiers(question, code, "View"), ["View", "getUserName", "init_every_request"])
        self.assertEqual(shared_identifiers("how is the user name read?", code, "View"), [])
        # self and return are plain words of the code: neither code-shaped nor the unit name.
        self.assertEqual(shared_identifiers("does self return the user name?", code, "View"), [])


if __name__ == "__main__":
    unittest.main()

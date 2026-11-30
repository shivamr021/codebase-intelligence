"""ScoreStore: read-only replay cache + the lane's own new cache; only NEW pairs are appended, to the new file."""
import hashlib
import json

from lt_cache import ScoreStore

FP = "fp-x"


def sha(t):
    return hashlib.sha256(t.encode()).hexdigest()


def test_new_middle_old_scores_are_read_missing_pairs_are_listed_and_added_pairs_land_only_in_the_new_file(tmp_path):
    old, new = tmp_path / "old.jsonl", tmp_path / "new.jsonl"
    old.write_text(json.dumps({"header": {}, "fp": FP}) + "\n" + json.dumps({"q": "q1", "h": sha("t1"), "s": 0.25}) + "\n")
    before = old.read_bytes()
    st = ScoreStore(str(old), str(new), FP, {"batch": 4})
    assert st.get("q1", "t1") == 0.25
    assert st.missing("q1", ["t1", "t2", "t2"]) == ["t2"]        # unique, in order
    st.add("q1", "t2", 1.5, label="L1")
    assert st.get("q1", "t2") == 1.5
    assert old.read_bytes() == before                              # old cache untouched
    lines = new.read_text().splitlines()
    assert json.loads(lines[0]) == {"header": {"batch": 4}, "fp": FP}
    assert json.loads(lines[1]) == {"q": "q1", "h": sha("t2"), "s": 1.5, "label": "L1"}
    again = ScoreStore(str(old), str(new), FP, {"batch": 4})       # restart: new pair survives
    assert again.get("q1", "t2") == 1.5 and again.missing("q1", ["t1", "t2"]) == []

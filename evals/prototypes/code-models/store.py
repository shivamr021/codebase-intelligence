"""Vector store on disk, keyed by sha256 of model revision + role + prefix + text.

The embed scripts write it (code-models/.venv); the wrapper reads it (.venv-app). A missing key is
refused, never embedded at read time. Files: index.json (key -> row and what the key was made of)
and vectors.npy (float32 rows)."""
import hashlib
import json
import os

import numpy as np


class MissingVector(KeyError):
    """No stored vector for this model revision, role, prefix and text."""


class StaleVector(ValueError):
    """A stored entry does not belong to the text (or model, role, prefix) it is keyed by."""


def _sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def store_key(model_rev, role, prefix, text):
    return _sha("\0".join((model_rev, role, prefix, text)))


class VectorStore:
    def __init__(self, root):
        self.root = root
        self.index, self.rows = {}, []
        path = os.path.join(root, "index.json")
        if os.path.exists(path):
            with open(path) as fh:
                self.index = json.load(fh)
            self.rows = list(np.load(os.path.join(root, "vectors.npy")))

    def __len__(self):
        return len(self.index)

    def __contains__(self, key):
        return key in self.index

    def put(self, model_rev, role, prefix, text, vec):
        key = store_key(model_rev, role, prefix, text)
        entry = {"model_rev": model_rev, "role": role, "prefix_sha256": _sha(prefix), "text_sha256": _sha(text)}
        if key in self.index:
            self.rows[self.index[key]["row"]] = np.asarray(vec, dtype=np.float32)
        else:
            self.index[key] = dict(entry, row=len(self.rows))
            self.rows.append(np.asarray(vec, dtype=np.float32))
        return key

    def get(self, model_rev, role, prefix, text):
        key = store_key(model_rev, role, prefix, text)
        entry = self.index.get(key)
        if entry is None:
            raise MissingVector(f"no stored {role} vector for model {model_rev} and text sha256 {_sha(text)[:12]}")
        made_of = {"model_rev": model_rev, "role": role, "prefix_sha256": _sha(prefix), "text_sha256": _sha(text)}
        bad = [k for k, v in made_of.items() if entry[k] != v]
        if bad:
            raise StaleVector(f"stored entry {key[:12]} does not match its key on {', '.join(bad)}")
        return np.asarray(self.rows[entry["row"]], dtype=np.float32)

    def flush(self):
        os.makedirs(self.root, exist_ok=True)
        np.save(os.path.join(self.root, "vectors.npy"), np.stack(self.rows) if self.rows else np.zeros((0, 0), np.float32))
        with open(os.path.join(self.root, "index.json"), "w") as fh:
            json.dump(self.index, fh)

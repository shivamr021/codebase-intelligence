"""P4 round 6 step 6a: a name for every unit the app calls `anonymous`, read from its binding.

The app names a unit by the first identifier child of its node (core/ingestion/chunker.py:165-189),
so an arrow function is `anonymous` however it is bound. Here the units of one file are found
again in the app's own parse (same grammar, same node types, same 50-character floor, same order),
and each anonymous one takes the name of what binds it. Runs in .venv-app (the app's tree-sitter).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)


class UnitsDiffer(ValueError):
    """The app's parse of a file no longer gives the stored units."""


_CHUNKER = []


def _chunker():
    if not _CHUNKER:
        import retrieval
        retrieval._app_path()
        from core.ingestion import chunker
        _CHUNKER.append(chunker)
    return _CHUNKER[0]


def _text(node, src):
    return src[node.start_byte:node.end_byte].decode("utf-8", errors="replace")


def unit_nodes(source, language, file):
    """The app's unit nodes of one file, in the order of its unit list (units.py:97)."""
    chunker = _chunker()
    app_language = "typescript" if language == "tsx" else language
    src = source.encode("utf-8")
    root = chunker._get_parser(app_language, file).parse(src).root_node
    types = chunker.CHUNK_NODE_TYPES.get(app_language, set())
    found, stack = [], [root]
    while stack:  # the app's own walk (chunker.py:247-302)
        node = stack.pop()
        if node.type in types and len(_text(node, src)) >= chunker.MIN_CHUNK_CHARS:
            found.append((node, chunker._extract_name(node, src, app_language)))
        stack.extend(node.children)
    found.sort(key=lambda f: (f[0].start_point[0], -f[0].end_point[0], f[1]))
    return found, src


def _field(node, name):
    return node.child_by_field_name(name)


FIELDS = {"public_field_definition": "name", "field_definition": "property"}  # class field node -> its name field


WRAPPERS = {f"{react}{w}" for w in ("memo", "forwardRef", "useCallback") for react in ("", "React.")}


TEST_CALLS = {"describe", "it", "test"}  # and their member forms: it.only, test.skip, ...


def _callee(call, src):
    """The called function's text, `React.memo` or `arr.map` included."""
    return _text(_field(call, "function"), src)


def file_stem(file):
    """`src/Card.test.tsx` -> `Card`: the file name up to its first dot."""
    return os.path.basename(file).split(".")[0]


def _callee_last(call, src):
    """`rows.map` -> `map`; `setTimeout` -> `setTimeout`; anything else -> its node type."""
    fn = _field(call, "function")
    if fn.type == "member_expression":
        return _text(_field(fn, "property"), src)
    return _text(fn, src) if fn.type == "identifier" else fn.type


def binding_name(node, src, file, enclosing=lambda: None):
    """(name, rule) for one anonymous unit node, or ("anonymous", <why>) when no rule applies.
    `enclosing()` gives the final name of the nearest unit around the node (None at top level)."""
    parent = node.parent
    if parent.type == "export_statement":  # export default () => ...
        return file_stem(file), "export default"
    if parent.type == "variable_declarator" and _field(parent, "value") == node:
        return _text(_field(parent, "name"), src), "const"
    if parent.type == "pair" and _field(parent, "value") == node:
        return _text(_field(parent, "key"), src).strip("'\"`"), "property"
    if parent.type in FIELDS and _field(parent, "value") == node:  # TypeScript and JavaScript class fields
        return _text(_field(parent, FIELDS[parent.type]), src), "class field"
    call = parent.parent if parent.type == "arguments" else None
    if call is not None and call.type == "call_expression" and _callee(call, src) in WRAPPERS:
        while (call.parent.type == "arguments" and call.parent.parent.type == "call_expression"
               and _callee(call.parent.parent, src) in WRAPPERS):  # memo(forwardRef(() => ...))
            call = call.parent.parent
        binder = call.parent
        if binder.type == "variable_declarator" and _field(binder, "value") == call:
            return _text(_field(binder, "name"), src), "wrapper"
        if binder.type == "export_statement":  # export default memo(() => ...)
            return file_stem(file), "export default"
    elif call is not None and call.type == "call_expression" and _callee(call, src).split(".")[0] in TEST_CALLS:
        first = parent.named_children[0]
        if first.type in ("string", "template_string") and first != node:
            return _text(first, src)[1:-1], "test"
    if call is not None and call.type == "call_expression":  # rows.map(() => ...)
        return f"{enclosing() or file_stem(file)}.{_callee_last(call, src)} callback", "callback"
    if parent.type == "arrow_function":  # (a) => (b) => ...: the inner arrow, not in the rule
        return "anonymous", "curried"
    return "anonymous", f"other:{parent.type}"


def name_units(units, source):
    """The units of one file, each with `name` (its binding's name when the app said `anonymous`),
    `app_name` (the app's name, which every gate and hit rule keys on) and `name_rule`."""
    if not units:
        return []
    found, src = unit_nodes(source, units[0]["language"], units[0]["file"])
    got = [(n.start_point[0] + 1, n.end_point[0] + 1, name) for n, name in found]
    want = [(x["start_line"], x["end_line"], x["name"]) for x in units]
    if got != want:
        raise UnitsDiffer(f"{units[0]['file']}: the app's parse gives other units than the stored list")
    key = lambda n: (n.start_byte, n.end_byte, n.type)  # noqa: E731
    final, out = {}, []

    def enclosing(node):
        up = node.parent
        while up is not None and key(up) not in final:
            up = up.parent
        return final[key(up)] if up is not None else None
    for x, (node, _) in zip(units, found):  # list order puts every enclosing unit first
        if x["name"] == "anonymous":
            name, rule = binding_name(node, src, x["file"], lambda: enclosing(node))
        else:
            name, rule = x["name"], "app"
        final[key(node)] = name
        out.append(dict(x, name=name, app_name=x["name"], name_rule=rule))
    return out


def name_counts(named):
    """How many units the app called anonymous, how many got a name, and each rule's count."""
    anon = [x for x in named if x["app_name"] == "anonymous"]
    rules = {}
    for x in anon:
        rules[x["name_rule"]] = rules.get(x["name_rule"], 0) + 1
    still = sum(x["name"] == "anonymous" for x in anon)
    return {"app_anonymous": len(anon), "renamed": len(anon) - still, "still_anonymous": still,
            "rules": dict(sorted(rules.items()))}


def write_names(data_dir, out_path):
    """Every unit of every repo with its round 6 name, in units-<repo>.json order, written once."""
    import json
    import retrieval
    if os.path.exists(out_path):
        raise FileExistsError(f"{out_path} exists; it is written once")
    doc = {"app_commit": retrieval.UNITS_APP_COMMIT, "row": ["file", "start_line", "end_line", "app_name", "name", "rule"],
           "repos": {}}
    for repo, data in retrieval.load_repo_units(data_dir):
        by_file = {}
        for x in data["units"]:
            by_file.setdefault(x["file"], []).append(x)
        named = []  # units-<repo>.json is sorted by file first, so this keeps its order
        for file, units in by_file.items():
            named += name_units(units, retrieval.read_source(data_dir, repo, file))
        rows = [[x["file"], x["start_line"], x["end_line"], x["app_name"], x["name"], x["name_rule"]] for x in named]
        retrieval.apply_names([(repo, data)], {"repos": {repo: {"units": rows}}})  # same units, same order
        doc["repos"][repo] = {"counts": name_counts(named), "units": rows}
    doc["counts"] = name_counts([dict(app_name=r[3], name=r[4], name_rule=r[5])
                                 for v in doc["repos"].values() for r in v["units"]])
    with open(out_path, "w") as fh:
        json.dump(doc, fh)
    return doc


if __name__ == "__main__":
    import retrieval
    d = write_names(retrieval.DATA, os.path.join(retrieval.DATA, "r6-names.json"))
    print(d["counts"])

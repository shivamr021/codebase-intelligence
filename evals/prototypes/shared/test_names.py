"""Tests for round 6 step 6a: a name for every unit the app calls `anonymous`, read from its binding.

Each test names the break it catches. Expected names are hand-read from the fixture source,
never computed by names.py. Runs in .venv-app: the app's own tree-sitter 0.21 grammars parse.
"""
import unittest


def u(start, end, name="anonymous", file="src/api.js", language="javascript", tokens=100):
    return {"file": file, "language": language, "node_type": "arrow_function", "name": name,
            "start_line": start, "end_line": end, "tokens": tokens}


def names(units, source):
    from names import name_units
    return [(x["name"], x["app_name"]) for x in name_units(units, source)]


CONST_SRC = """const fetchUserProfile = async () => {
  const response = await fetch('/api/user/profile');
  return response.json();
};

function load() {
  return fetchUserProfile().then(render);
}
"""


class TestNameForms(unittest.TestCase):
    """Edge (round 6): each binding form the brief names gives the unit its bound name."""

    def test_an_arrow_bound_by_const_takes_the_variable_name_and_a_named_unit_keeps_its_name(self):
        # Break: the name read from the wrong node (the arrow's own children hold no name),
        # a named unit renamed too, or app_name not kept. Hand-read: lines 1-4 are the arrow bound
        # to `fetchUserProfile` (app: anonymous); lines 6-8 are `function load` (app: load).
        got = names([u(1, 4), dict(u(6, 8, name="load"), node_type="function_declaration")], CONST_SRC)
        self.assertEqual(got, [("fetchUserProfile", "anonymous"), ("load", "load")])

    def test_an_arrow_as_an_object_property_takes_the_key_and_a_quoted_key_loses_its_quotes(self):
        # Break: the pair rule missing (both stay anonymous), the key's quotes kept ("'on-save'"),
        # or the value side read instead of the key. Hand-read: lines 2-4 are `handlers.onClick`,
        # lines 5-7 the quoted key 'on-save'; the object itself is no unit.
        src = ("const handlers = {\n"
               "  onClick: (event) => {\n    event.preventDefault(); event.target.blur();\n  },\n"
               "  'on-save': (event) => {\n    event.stopPropagation(); event.target.blur();\n  },\n"
               "};\n")
        self.assertEqual(names([u(2, 4), u(5, 7)], src), [("onClick", "anonymous"), ("on-save", "anonymous")])

    def test_an_arrow_as_a_class_field_takes_the_field_name_private_hash_included_in_ts_and_js(self):
        # Break: only the TypeScript node (public_field_definition) handled, so the JavaScript
        # field_definition stays anonymous; the `#` of a private field dropped (it would collide
        # with a public `reset`); or the class's own name given to its fields. Hand-read: class Store
        # lines 1-8 (app: Store), `handleChange` lines 2-4, `#reset` lines 5-7.
        body = ("  handleChange = (value) => {\n    this.value = value; this.notify(value);\n  };\n"
                "  #reset = () => {\n    this.value = ''; this.notify(this.value);\n  };\n")
        ts = "class Store {\n" + body.replace("(value)", "(value: string)") + "}\n"
        js = "class Store {\n" + body + "}\n"
        for language, src in (("typescript", ts), ("javascript", js)):
            units = [dict(u(1, 8, name="Store", file="src/store.ts", language=language), node_type="class_declaration"),
                     u(2, 4, file="src/store.ts", language=language), u(5, 7, file="src/store.ts", language=language)]
            self.assertEqual(names(units, src), [("Store", "Store"), ("handleChange", "anonymous"), ("#reset", "anonymous")],
                             language)

    def test_an_arrow_wrapped_by_memo_forward_ref_or_use_callback_takes_the_name_the_wrapper_is_bound_to(self):
        # Break: wrappers named as plain callbacks ("Form.useCallback callback"), the `React.` member
        # form missed, or only one wrapper level climbed (memo(forwardRef(...)) would stay unnamed).
        # Hand-read (TSX): Button 1-3 (memo), Input 4-6 (React.forwardRef), function Form 7-12,
        # onSubmit 8-10 (useCallback inside Form), Field 13-15 (memo around forwardRef).
        # Added after mutant N12 survived: Routed 16-18 is memo inside withRouter, which is no
        # wrapper, so memo is bound to no name and the other-callback rule gives "ui.memo callback".
        src = ("const Button = memo(({ label }: Props) => {\n  return <button className=\"btn\">{label}</button>;\n});\n"
               "const Input = React.forwardRef((props, ref) => {\n  return <input ref={ref} {...props} />;\n});\n"
               "function Form() {\n  const onSubmit = useCallback((event) => {\n"
               "    event.preventDefault(); save(event.target);\n  }, []);\n  return <form onSubmit={onSubmit} />;\n}\n"
               "const Field = memo(forwardRef((props, ref) => {\n  return <input ref={ref} {...props} />;\n}));\n"
               "const Routed = withRouter(memo((props) => {\n  return <Page route={props.route} {...props} />;\n}));\n")
        tsx = lambda s, e, name="anonymous": u(s, e, name=name, file="src/ui.tsx", language="tsx")  # noqa: E731
        got = names([tsx(1, 3), tsx(4, 6), dict(tsx(7, 12, "Form"), node_type="function_declaration"), tsx(8, 10),
                     tsx(13, 15), tsx(16, 18)], src)
        self.assertEqual([n for n, _ in got], ["Button", "Input", "Form", "onSubmit", "Field", "ui.memo callback"])

    def test_a_describe_it_or_test_callback_takes_its_first_string_argument(self):
        # Break: test callbacks named as plain callbacks ("Store.it callback"), the quotes or
        # backticks kept, the `.only` member form missed, or the second argument read.
        # Hand-read: describe('Store') 1-8, it.only('resets the value to empty') 2-4,
        # test(`keeps the value`) 5-7.
        src = ("describe('Store', () => {\n"
               "  it.only('resets the value to empty', () => {\n"
               "    expect(store.reset()).toBe(''); expect(store.size).toBe(0);\n  });\n"
               "  test(`keeps the value`, async () => {\n"
               "    expect(await store.load()).toBe('x'); expect(store.size).toBe(1);\n  });\n"
               "});\n")
        ts = lambda s, e: u(s, e, file="src/store.test.ts", language="typescript")  # noqa: E731
        self.assertEqual([n for n, _ in names([ts(1, 8), ts(2, 4), ts(5, 7)], src)],
                         ["Store", "resets the value to empty", "keeps the value"])

    def test_an_anonymous_default_export_takes_the_file_stem_bare_or_inside_a_wrapper(self):
        # Break: the stem taken with its folder or extension ("src/ThemeToggle.tsx"), only the last
        # suffix dropped ("Card.test"), or a wrapped default export (memo) left unnamed.
        # Hand-read: ThemeToggle.tsx lines 1-3 -> "ThemeToggle"; Card.test.tsx lines 1-3 -> "Card".
        bare = "export default (props: Props) => {\n  return <button onClick={props.toggle}>{props.label}</button>;\n};\n"
        wrapped = "export default memo((props: Props) => {\n  return <section className=\"card\">{props.children}</section>;\n});\n"
        got = [names([u(1, 3, file=f, language="tsx")], s)[0][0]
               for f, s in (("src/ThemeToggle.tsx", bare), ("src/Card.test.tsx", wrapped))]
        self.assertEqual(got, ["ThemeToggle", "Card"])

    def test_another_callback_takes_its_enclosing_units_name_and_the_callee_or_the_file_stem_at_top_level(self):
        # Break: the parent read as the nearest node instead of the nearest unit, the parent's app
        # name used when it was renamed ("anonymous.forEach callback"), the whole callee text kept
        # ("rows.map"), or a top-level callback left unnamed. Hand-read (src/cart.js):
        #   function renderRows 1-5; its rows.map arrow 2-4 -> "renderRows.map callback";
        #   items.reduce arrow 6-8 at top level -> "cart.reduce callback";
        #   const load arrow 9-13 -> "load"; its items.forEach arrow 10-12 -> "load.forEach callback".
        src = ("function renderRows(rows) {\n  return rows.map((row) => {\n"
               "    return `<tr><td>${row.id}</td><td>${row.label}</td></tr>`;\n  });\n}\n"
               "const total = items.reduce((sum, item) => {\n  return sum + item.price * item.quantity + item.tax;\n}, 0);\n"
               "const load = () => {\n  items.forEach((item) => {\n"
               "    console.log(item.id, item.label, item.price, item.tax);\n  });\n};\n")
        js = lambda s, e, name="anonymous": u(s, e, name=name, file="src/cart.js")  # noqa: E731
        got = names([dict(js(1, 5, "renderRows"), node_type="function_declaration"), js(2, 4), js(6, 8), js(9, 13),
                     js(10, 12)], src)
        self.assertEqual([n for n, _ in got], ["renderRows", "renderRows.map callback", "cart.reduce callback", "load",
                                              "load.forEach callback"])

    def test_a_curried_inner_arrow_stays_anonymous_and_is_counted_as_curried(self):
        # Break: the inner arrow given the outer binding's name (two units would share "makeAdder"),
        # given a callback name, or left out of the count. Hand-read: both arrows span lines 1-3; the
        # app's walk lists the outer first. Outer -> makeAdder (const); inner -> anonymous (curried).
        # Counts: 2 units the app called anonymous, 1 renamed, 1 still anonymous with rule "curried".
        from names import name_counts, name_units
        src = "const makeAdder = (base) => (value) => {\n  return base + value + offset + scale * factor;\n};\n"
        got = name_units([u(1, 3), u(1, 3)], src)
        self.assertEqual([(x["name"], x["name_rule"]) for x in got], [("makeAdder", "const"), ("anonymous", "curried")])
        self.assertEqual(name_counts(got), {"app_anonymous": 2, "renamed": 1, "still_anonymous": 1,
                                            "rules": {"const": 1, "curried": 1}})


    def test_a_stored_unit_list_the_apps_parse_no_longer_gives_is_refused(self):
        # Break: names zipped onto a stale unit list (a unit's lines moved, so every later name
        # lands on the wrong unit). Hand fixture: CONST_SRC's arrow is lines 1-4; a stored list
        # saying 1-5 must raise UnitsDiffer.
        from names import UnitsDiffer, name_units
        with self.assertRaises(UnitsDiffer):
            name_units([u(1, 5), dict(u(6, 8, name="load"), node_type="function_declaration")], CONST_SRC)


if __name__ == "__main__":
    unittest.main()

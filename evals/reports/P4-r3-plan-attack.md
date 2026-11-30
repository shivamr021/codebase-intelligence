# P4 round 3 plan: attack results and fixed plan

Date: 2026-11-19. Method: /adhd, 5 isolated read-only branches (attacker, 3am on-call, auditor, inversion, remove-the-assumption), 30 ideas in total. I checked every finding marked "checked" below against the code myself.

FALLBACK:APPROACH 3 deepen agents → inline deepen, because the top findings were already checked against the code and their fixes are direct.

## What was wrong with the plan

The plan said "add JS and TS repos, rewrite the cases as real code, re-run". That would have given numbers that look complete but measure almost nothing for JS and TS.

### Cluster 1: the scorer only sees Python (blocker)

- Checked: the lab finds functions only by the Python node type `function_definition` (`p4-chunking/shared/scorer.py:53-59`), and it only walks `.py` files (`scorer.py:33,42`).
- Result: a JS or TS repo gives 0 units, so every splitter "passes" with 0 lost lines. Two empty runs also match, so the stop bar would be met with nothing measured. Found by 4 of 5 branches.
- The app chunks many more unit types: JS `function_declaration`, `class_declaration`, `method_definition`, `arrow_function`; TS adds `interface_declaration` and `type_alias_declaration` (`codebase-intelligence/core/ingestion/chunker.py:98-117`). Python classes are units too (`chunker.py:101`), and the lab skips them.
- Fix: take the units from the app itself. Import the app's `walk_repo` and `_chunk_by_ast` from a pinned app commit, and do not hand-port them. P4's inputs are then every unit the app emits that goes over 512 tokens.

### Cluster 2: the app reads files differently from what the lab would assume

- Checked: `.tsx` files are parsed with the plain TypeScript grammar (`walker.py:42`), and `.jsx` with the JavaScript grammar (`walker.py:41`). `TSX_LANGUAGE` is built (`chunker.py:76`) but never placed in `LANGUAGE_MAP` (`chunker.py:80-84`). JSX syntax inside TS-grammar parses can produce error nodes, so TSX units may be cut wrong before P4 even runs.
- Checked: the app skips `.min.js` and `.generated.ts` (`walker.py:77-84`) and tests named `.test.js/.test.ts/.spec.js/.spec.ts` (`walker.py:107-113`). It does not skip `.test.tsx`, `.spec.tsx` or `.test.jsx`. The lab's file walk is a Python-only copy (`scorer.py:24-42`).
- Not checked (one branch said so): production loads the model tokenizer from the fastembed cache (`vectors.py:31,52`). The lab downloads `tokenizer.json` from the unpinned `main` branch (checked: `fetch_corpus.sh:19`).
- Fix: score TSX the way the app really parses it, and count the parse error nodes per file. Pin the tokenizer revision, record its sha256, and compare token counts with the app's cache on a sample. The TSX grammar bug is an app bug, not a splitter question: DEFER:P4-tsx-grammar.

### Cluster 3: the test cases cannot just be "rewritten as real code"

- Checked: the 9 cases are scored with a fake tokenizer that counts words (`scorer.py:197,214`). `foo(bar,baz)` counts as 1 token. The edge cases are tuned to that math (limit 18 = 16 words + 2).
- Rewriting them as real code under the word counter proves nothing about real tokens. Switching them to the real tokenizer breaks their exact edge math.
- Fix: keep the 9 word cases for the rule math. Add one real-code twin per case per language (Python, JS, TS, TSX), scored with the real tokenizer, with expected windows worked out by hand and checked by a test.

### Cluster 4: things the rules never measure

- Checked: after the app emits a class chunk, it still walks into the class and emits each method as well (`chunker.py:293-300`). A long class windowed by P4 repeats every method's lines in two sets of windows. JS arrow functions nest the same way. Rule 3 (no lost lines) cannot see repeats.
- Checked: the chunk ID is `repo:file:name:start_line:commit` (`embedder.py:83`). Two units with the same name on the same start line (for example nested anonymous arrows on one line) share an ID, so one silently overwrites the other in storage.
- Checked: the chunk's name sits only in the stored metadata, and the embedded text is the raw slice (`chunker.py:281-289`). So every window after the first has no function name or signature in what gets searched.
- Fix: add 3 numbers per language: repeated lines, ID collisions, and windows whose text lacks the unit's name.

### Cluster 5: corpus that cannot tell splitters apart

- A small JS or TS repo with no function over 512 tokens makes every splitter tie.
- Fix: each language needs a floor of at least 10 over-limit units, else pick another pinned repo. Record the pins and the counts.

## Out of scope for the lab (left where it is)

- Answer quality. The P4 brief already gates that with a retrieval sign test inside the app (`P4-impl.md:71`). The lab only adds the "window lacks its name" number as an early warning.
- Top-k crowding by one function's windows (`retriever.py:110-128`, not checked) and re-index ID churn: both belong to later app pieces, DEFER:P4-topk-crowding.

## Traps flagged

- "Minified JS lines can never fit under 512": the app already skips `.min.js` (`walker.py:78`). The branch read only SKIP_DIRS. This is logged as hallucination-pack case `subagent-denies-skip-rule-from-wrong-list`.

## Fixed round 3 plan (one lane, steps in order)

1. Pin the app commit, and import its `walk_repo` and `_chunk_by_ast` as the oracle for files and units.
2. Pin 1 JS, 1 TS and 1 TSX/JSX repo, each with at least 10 over-limit units. Pin the tokenizer revision and sha256.
3. Keep the 9 word cases, and add 36 real-code twins (9 cases x 4 languages) with hand-checked expected windows.
4. Add the numbers for repeated lines, ID collisions, missing name and TSX parse errors. Tests first for each.
5. Re-run all 4 splitters twice per language. Write per-language tables into `p4-chunking/REPORT.md` and update the README table.

Stop bar: every splitter has a per-language table from 2 matching runs, every language meets its 10-unit floor, and the report ends with `REPORT COMPLETE`.

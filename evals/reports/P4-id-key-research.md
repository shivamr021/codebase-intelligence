# P4: ID keys for nested anonymous functions

Status: CBM, SCIP and sourcerer-mcp are checked against real source. Kythe, stack-graphs and tree-sitter chunkers are NOT checked (marked unchecked below).

Question: how do code-indexing tools give unique, stable IDs to nested anonymous functions that share file, name, start line and end line?
Our ID today: md5(repo:file:name:start_line:commit) at /home/anshu0312/worktrees/codebase-intelligence/core/embeddings/embedder.py:83.

## Table

| Tool | ID scheme | Source cite | Unique for same-line nested anonymous? | Stable across unrelated edits? | Fits our chunk fields? |
|---|---|---|---|---|---|
| codebase-memory-mcp (CBM) v0.12.1 | Qualified name: project + path segments (extension stripped) + function name. No line, no column, no enclosing function. One node per qualified name. | src/pipeline/fqn.c:125-160 (cbm_pipeline_fqn_compute); internal/cbm/extract_defs.c:7618 (def.qualified_name); src/graph_buffer/graph_buffer.c:496 and :1287-1350 (node_by_qn lookup, upsert, deterministic tie-break) in https://github.com/DeusData/codebase-memory-mcp | No. Anonymous arrows are not indexed at all: a name is only taken from a parent variable_declarator, public_field_definition, field_definition or pair (extract_defs.c:714-743, call at :1288). Same-name nested named functions collapse onto one node. | Yes for the qn itself (no line in it). But collisions silently drop all but one survivor. | Fits (file + name), but it is a drop policy, not a fix. We need to keep both chunks. |
| SCIP / scip-typescript | Fallback "local N" symbol, N = per-document sequential counter. Local symbols only live inside one Document. | scip.proto:157, :179, :188-189 in https://github.com/sourcegraph/scip ; src/ScipSymbol.ts:19-20, src/FileIndexer.ts:45, :790-800 in https://github.com/sourcegraph/scip-typescript | Yes. Every unnamed node gets the next counter value, so same-line nesting is unique. | No (inferred from the code, not run). N depends on traversal order, so any earlier new local symbol in the file shifts all later N. | Needs a new field (a counter per file) and recomputation. Fits poorly for cross-run stable IDs. |
| sourcerer-mcp (main, fetched 2026-11-19) | ID = file + "::" + path. Named nodes: path = parent path + "::" + name. Unnamed nodes (or name query fails): path = xxhash64 of the node text. Any repeat path in the same level gets "-2", "-3"... in visit order. Whole file is removed and re-added on every reindex. | internal/parser/parser.go:54-57 (ID), :98-113 (resolvePath counter), :265-310 (per-level usedPaths), :337-353 (extractHashedNode, xxhash), :355-380 (buildChunkPath); internal/index/index.go:114 (Remove file), :127 (ID: chunk.ID()) in https://github.com/st3v3nmw/sourcerer-mcp | Yes. Outer and inner text differ, so hashes differ; byte-identical twins fall back to the "-2" counter. | Mostly. Text hash survives edits elsewhere in the file. The "-N" suffix and named-twin suffix depend on visit order (inferred, not run). | Fits: we already store name and text. This is candidate A plus a tie-break counter. |
| Kythe / stack-graphs / argyph-parse / qex-core / LlamaIndex CodeSplitter | UNCHECKED. Not fetched. | none | unchecked | unchecked | unchecked |

## Probe evidence (CBM v0.12.1, fresh dir /tmp/claude-1000/cbm-probe, probe project deleted after)

- nested.ts had `export const make = (s) => () => {...}` over lines 1-3, a one-line twin, and `[() => 1, () => 2]`.
- Result: only `make` (Function, 1-3) and `make2` (Function, 5-5) plus `x` (Variable, 7-7). Every inner or anonymous arrow was dropped.
- dup.ts had two functions `a` and `b`, each holding a nested named function `inner`.
- Result: one `inner` node (6-6) with 2 incoming call edges. The two inners merged into one qn.
- Command: mcp__codebase-memory-mcp__index_repository mode=full, then search_graph; delete_project removed only tmp-claude-1000-cbm-probe (status deleted).

## What this means for us

- sourcerer-mcp solves it with fields we already store: a hash of the node text, plus a counter only for exact twins.
- CBM avoids the problem by not indexing anonymous nodes and by merging same-name collisions. That would lose chunks, like candidate C does.
- SCIP solves uniqueness with a counter, which is unique but not stable across edits.

## Candidate fit against our fields (file, name, start_line, end_line, text, no column)

- A) hash of chunk text: no new field, stable across edits elsewhere in the file. Outer chunk text contains the inner text, so the two differ. Weak spot: two byte-identical arrows on the same start line still collide.
- B) start column: stable across edits on other lines, unique for any two distinct nodes starting at different columns. Needs a new field. Raw byte offset is unique but shifts on every earlier edit, so it is not stable.
- C) end line only: already shown to leave 20 losses.

## Recommendation (CBM, SCIP and sourcerer-mcp verified)

A now, the sourcerer-mcp way: add a short hash of the chunk text to the ID key. It needs no new field and survives unrelated edits. For byte-identical twins, add a "-2" style counter (or start column, B) only if the data shows them.

Next step: apply candidate A to lane A round 5 and lane B's failing-test brief, after the owner's go.

REPORT COMPLETE (Kythe, stack-graphs, tree-sitter chunkers unchecked)

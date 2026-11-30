# P4: what four rounds taught us about the app, and the round 5 plan

Written 2026-11-19 from the round 1-4 reports, the owner's books and InboxZen's search design docs.

## 1. What we learned about the app

- The app cuts every chunk at 3000 characters (`core/ingestion/chunker.py:123`). In requests and flask this drops 152 and 229 function lines (`P4-r1-harness.md:21,28`).
- The search model reads only 512 tokens. Anything after that is invisible to search (`P4-r3b-languages.md:43`).
- A chunk's ID is built from file, name and start line, but not end line (`core/embeddings/embedder.py:83`). Chunks that share a start line overwrite each other: 20 lost today, 148 with line windows, 5596 with text-splitter (`P4-r4-retrieval.md:66,73`).
- Chunks carry no function name. Adding the name raised top-5 hits from 47 to 53 of 80 (`P4-r4-retrieval.md:23`).
- `.tsx` files used the wrong grammar. Fixed and merged into `qf/P10` today (commit `8626c8b`).
- The file walker skips `.test.ts` but not `.test.tsx`, `.spec.tsx` or `.test.jsx` (`P4-r3-plan-attack.md:21`).
- A class chunk and each of its method chunks repeat the same lines (`P4-r3-plan-attack.md:33`).
- Of the splitters tried, only our own line windows never cut inside a line or lost lines, in all 4 languages (`P4-r3b-languages.md:65-73`). Text-splitter and Chonkie cut inside lines; LlamaIndex lost lines and crashed on some files (`p4-chunking/REPORT.md:139-145`).
- Round 4's win for the app today (56 of 80) is suspect: the scoring credited text the model never read (`P4-r4-retrieval.md:21-22`).

## 2. What the books say

- Split code with language-aware splitters, and keep each chunk under the model's token limit. Source: Huyen, *AI Engineering*, ch6, PDF p582-584; *LLM Engineer's Handbook* PDF p253.
- Add a short header to each chunk, such as the title or file and function name. Source: Huyen PDF p588-589.
- Small-to-big: search on a small piece, then hand back the whole function. Source: *LLM Engineer's Handbook* PDF p226.
- Mix keyword search with meaning-based search, and merge the two ranked lists (reciprocal rank fusion). Keyword search catches exact names like `EADDRNOTAVAIL`. Source: Huyen PDF p573, p579-580; Handbook PDF p232-233.
- Start from a keyword-only baseline, and check with shuffled results that search actually matters. Source: `~/.claude/skills/llm-field-lessons/references/chapters/ch02-rag.md:8-11`.
- Neither book warns that embedding models silently cut long text. We found that ourselves.

Page numbers are PDF page indexes, not printed pages.

## 3. What InboxZen already decided (July design docs, `outlook-main/docs/fable/`)

- Split only when search misses enough answers AND at least 30% of the misses come from cut-off text (`FABLE_SIGNOFFS.md:63-66`).
- Mark every cut-off chunk, so reports can count the losses (`FABLE_SIGNOFFS.md:68`).
- Mixed search: keyword plus vector, merged with RRF K=60 (`SEMANTIC_ASK_RUNTIME.md:136-141`).
- A question counts only if every right answer is in the results; decide only at 100+ questions (`EVAL_SPEC.md:485`).
- Any change to how text is split gets a new version name, so old and new indexes never mix (`EVAL_SPEC.md:511-518`).
- No InboxZen scan report on chunking exists; these are design docs.

## 4. Round 5 plan (needs the owner's go)

Lane A, prototype only (`/home/anshu0312/personal/ai-feature-lab/p4-chunking/`):
1. Strict rule: re-score the saved round 4 runs so a hit counts only text the model actually read (after the 3000-char cut and the 512-token cut).
2. Collision-free IDs in the prototype (file, name, start line AND end line), then re-run.
3. New arms from the books and InboxZen: keyword-only (BM25); line windows + name, mixed with keyword search via RRF K=60; small-to-big (search name-header windows, return the whole function).
4. Grow the question set from 80 to at least 100, so the result clears InboxZen's bar.
5. Count truncation-class misses, to apply InboxZen's 30% rule.

Lane B, app (separate worktree, test-first):
1. Write a failing test showing two chunks with the same start line overwrite each other.
2. Show the red test to the owner before any fix.
3. Note: changing the ID changes every stored ID, so existing indexes need a full re-index.

## 5. Lesson added 2026-11-24: check past rounds before proposing an idea

- What happened: after the dev-miss audit, the orchestrator recommended whole-unit pieces and a reranker blend for round 8.
- Both had already failed: the rank and score blends in the round 7 replay (`P4-r7-replay.md:162-169`), and returning the whole function lost 10 span hits (`P4-r5-strategy.md:170`).
- The locale-name idea it also floated had fixed nothing before (`P4-lab-locale-tie.md:59`).
- Why: neither the dev-miss brief nor the orchestrator searched earlier round reports before recommending.
- Rule from now on: every new plan lists the ideas already tried and their results, and an independent lane checks the plan against history.

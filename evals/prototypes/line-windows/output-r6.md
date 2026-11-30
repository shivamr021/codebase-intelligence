# P4 round 6 output (printed by `shared/retrieval.py --print-r6`, one section per step, in run order)

## Step 6-base

```
╭────────────────────────────────────────────────────────────────────────────────────────╮
│ P4 round 6, step 6-base                                                                │
│ one change: depth (top 50 saved, recall@10/20/50, held-out scored) on round 5's hybrid │
│ 2 runs × 1 arms × (120 dev + 40 held-out queries); top 50 saved                        │
╰────────────────────────────────────────────────────────────────────────────────────────╯
  app HEAD 85d985a596b2; queries-r5.json sha256 c7f29ed7516489f3; queries-r6-heldout.json sha256 7a5aee2ba2132b67; chunks r4-chunks-line-windows+name.json sha256 f8868e262dbb769c; threads {'EMBED_THREADS': '8', 
'OMP_NUM_THREADS': '8'}; network_calls 0; gates passed
─────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), python: 30 queries, strict span-hit@5 ────────────────────────────────────────────────────────────────────────────────
                                       Scores (dev set (120 frozen), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     8 / 13 / 0.665 │   3 / 12 / 0.437 │ 11 / 25 / 0.551 │    27 / 28 / 29 │     8 / 13 / 0.676 │   9 / 12 / 0.697 │ 17 / 25 / 0.686 │    28 / 30 / 30 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
───────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), python): 6-base strict span-hit@5 misses ──────────────────────────────────────────────────────────────────────
R4-python-12 (6-base)  Expected: src/requests/adapters.py:661-663 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:455-510 (get_connection_with_tls_context) read to 510, unit-hit rank none  Failed 
Reason: a hit at rank 19, below rank 5
R4-python-14 (6-base)  Expected: src/requests/models.py:812-816 in the read lines of a top-5 piece  Got: top 1 src/requests/sessions.py:370-392 (rebuild_method) read to 392, unit-hit rank 7  Failed Reason: no top-50 
piece's read lines overlap the answer
R5-python-01 (6-base)  Expected: src/flask/cli.py:191-192 in the read lines of a top-5 piece  Got: top 1 src/flask/cli.py:120-175 (find_app_by_string) read to 175, unit-hit rank 1  Failed Reason: a hit at rank 9, below 
rank 5
R5-python-02 (6-base)  Expected: src/requests/models.py:958-959 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:138-139 (StreamConsumedError) read to 139, unit-hit rank 10  Failed Reason: a hit 
at rank 9, below rank 5
R5-python-04 (6-base)  Expected: src/requests/cookies.py:89-93 in the read lines of a top-5 piece  Got: top 1 src/requests/sessions.py:237-278 (resolve_redirects) read to 278, unit-hit rank 7  Failed Reason: a hit at 
rank 24, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), javascript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                     Scores (dev set (120 frozen), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     9 / 12 / 0.700 │   9 / 13 / 0.744 │ 18 / 25 / 0.722 │    26 / 28 / 28 │     7 / 11 / 0.590 │   3 / 12 / 0.495 │ 10 / 23 / 0.542 │    27 / 28 / 29 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
─────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), javascript): 6-base strict span-hit@5 misses ────────────────────────────────────────────────────────────────────
R4-javascript-03 (6-base)  Expected: src/core/core.scale.js:174-177 in the read lines of a top-5 piece  Got: top 1 src/core/core.config.js:40-53 (determineAxis) read to 53, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R4-javascript-16 (6-base)  Expected: src/core/core.scale.js:185-197 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:345-378 (update) read to 378, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R4-javascript-17 (6-base)  Expected: src/core/core.layouts.js:392-403 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:85-103 (buildLayoutBoxes) read to 103, unit-hit rank 2  Failed Reason: a hit 
at rank 6, below rank 5
R5-javascript-04 (6-base)  Expected: src/core/core.animation.js:67-72 in the read lines of a top-5 piece  Got: top 1 src/core/core.animations.js:73-132 (Animations) read to 132, unit-hit rank none  Failed Reason: a hit 
at rank 15, below rank 5
R5-javascript-06 (6-base)  Expected: src/core/core.controller.js:376-379 in the read lines of a top-5 piece  Got: top 1 src/types/layout.d.ts:5-65 (LayoutItem) read to 65, unit-hit rank 6  Failed Reason: a hit at rank 
13, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), typescript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                     Scores (dev set (120 frozen), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     5 / 10 / 0.515 │    4 / 8 / 0.391 │  9 / 18 / 0.453 │    22 / 24 / 25 │      6 / 9 / 0.528 │    4 / 8 / 0.401 │ 10 / 17 / 0.464 │    22 / 25 / 25 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXX........  18/30  (60%)
─────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), typescript): 6-base strict span-hit@5 misses ────────────────────────────────────────────────────────────────────
R4-typescript-06 (6-base)  Expected: packages/zod/src/v4/core/registries.ts:37-41 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:695-718 (finalize) read to 718, unit-hit rank 9 
Failed Reason: a hit at rank 9, below rank 5
R4-typescript-09 (6-base)  Expected: packages/bench/init.ts:15-19 in the read lines of a top-5 piece  Got: top 1 packages/bench/metabench.ts:174-180 (anonymous) read to 180, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R4-typescript-10 (6-base)  Expected: src/helpers/helpers.canvas.ts:237-243 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.curve.ts:186-223 (_updateBezierControlPoints) read to 223, unit-hit rank none 
Failed Reason: a hit at rank 41, below rank 5
R4-typescript-14 (6-base)  Expected: packages/element/src/arrows/focus.ts:499-501 in the read lines of a top-5 piece  Got: top 1 packages/element/src/arrows/focus.ts:271-340 (anonymous) read to 340, unit-hit rank 5  
Failed Reason: a hit at rank 6, below rank 5
R4-typescript-18 (6-base)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/checks.ts:568-585 (anonymous) read to 585, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R4-typescript-20 (6-base)  Expected: packages/excalidraw/snapping.ts:932-940 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/snapping.ts:446-504 (anonymous) read to 504, unit-hit rank 6  Failed Reason:
a hit at rank 7, below rank 5
R5-typescript-01 (6-base)  Expected: packages/zod/src/v4/locales/eo.ts:70-72 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/util.ts:1059-1080 (parsedType) read to 1080, unit-hit rank none  Failed
Reason: no top-50 piece's read lines overlap the answer
R5-typescript-02 (6-base)  Expected: src/elements/element.arc.ts:17-21 in the read lines of a top-5 piece  Got: top 1 src/elements/element.arc.ts:41-57 (clipArc) read to 57, unit-hit rank 7  Failed Reason: a hit at rank 
7, below rank 5
R5-typescript-05 (6-base)  Expected: packages/element/src/duplicate.ts:559-564 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.duplicate.ts:419-476 (AppDuplicate) read to 476, unit-hit 
rank 6  Failed Reason: a hit at rank 17, below rank 5
R5-typescript-07 (6-base)  Expected: packages/zod/src/v4/locales/gu.ts:105-109 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v3/ZodError.ts:63-66 (ZodInvalidUnionDiscriminatorIssue) read to 66, unit-hit
rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-typescript-08 (6-base)  Expected: src/elements/element.point.ts:62-65 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:1196-1239 (_handleEvent) read to 1239, unit-hit rank none  Failed 
Reason: a hit at rank 13, below rank 5
R5-typescript-10 (6-base)  Expected: packages/zod/src/v4/locales/fr.ts:69-69 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:5-29 (anonymous) read to 29, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
───────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), tsx: 30 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                        Scores (dev set (120 frozen), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     8 / 11 / 0.622 │    5 / 9 / 0.431 │ 13 / 20 / 0.527 │    22 / 22 / 27 │     8 / 13 / 0.680 │   6 / 13 / 0.551 │ 14 / 26 / 0.616 │    27 / 28 / 29 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXX.......  20/30  (66%)
─────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), tsx): 6-base strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────
R4-tsx-04 (6-base)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/github-star-pill.tsx:8-10 (GitHubMark) read to 10, unit-hit rank 1  
Failed Reason: a hit at rank 25, below rank 5
R4-tsx-07 (6-base)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/types.ts:27-45 (ChatMessage) read 
to 45, unit-hit rank 5  Failed Reason: a hit at rank 24, below rank 5
R4-tsx-09 (6-base)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionFlip.test.tsx:83-128 (anonymous) read to 128, unit-hit rank 
none  Failed Reason: a hit at rank 25, below rank 5
R4-tsx-10 (6-base)  Expected: packages/docs/app/blog//page.tsx:45-50 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/blog-toc.tsx:25-57 (BlogToc) read to 57, unit-hit rank 6  Failed Reason: a hit 
at rank 43, below rank 5
R4-tsx-13 (6-base)  Expected: packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:573-616 
(anonymous) read to 616, unit-hit rank 2  Failed Reason: a hit at rank 6, below rank 5
R4-tsx-14 (6-base)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/scroller.tsx:7-31 (Scroller) read to 31, unit-hit rank 3  Failed Reason: a
hit at rank 35, below rank 5
R4-tsx-15 (6-base)  Expected: packages/element/tests/resize.test.tsx:1349-1355 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.wrap.ts:351-396 (rewrap) read to 395, unit-hit rank 5  
Failed Reason: a hit at rank 10, below rank 5
R5-tsx-01 (6-base)  Expected: packages/excalidraw/actions/actionDeleteSelected.tsx:311-316 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.selection.ts:498-504 (SelectionChangeOptions) 
read to 504, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-tsx-03 (6-base)  Expected: packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/hyperlink/Hyperlink.tsx:345-362 (anonymous) read 
to 362, unit-hit rank 5  Failed Reason: no top-50 piece's read lines overlap the answer
R5-tsx-09 (6-base)  Expected: packages/excalidraw/actions/actionFlip.test.tsx:156-158 in the read lines of a top-5 piece  Got: top 1 packages/element/src/transform.ts:1024-1084 (anonymous) read to 1079, unit-hit rank 
none  Failed Reason: no top-50 piece's read lines overlap the answer
─────────────────────────────────────────────────────────────────────────────────── held-out (40), python: 10 queries, strict span-hit@5 ───────────────────────────────────────────────────────────────────────────────────
                                        Scores (held-out (40), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     2 / 4 / 0.535 │   1 / 4 / 0.500 │   3 / 8 / 0.518 │     9 / 10 / 10 │     2 / 3 / 0.529 │   2 / 4 / 0.533 │   4 / 7 / 0.531 │     9 / 10 / 10 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXX....  8/10  (80%)
───────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), python): 6-base strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R6-python-02 (6-base)  Expected: src/requests/models.py:544-546 in the read lines of a top-5 piece  Got: top 1 src/requests/utils.py:810-860 (should_bypass_proxies) read to 860, unit-hit rank none  Failed Reason: a hit 
at rank 11, below rank 5
R6-python-07 (6-base)  Expected: src/flask/sansio/blueprints.py:306-314 in the read lines of a top-5 piece  Got: top 1 src/flask/sansio/blueprints.py:214-261 (Blueprint) read to 258, unit-hit rank 7  Failed Reason: a hit
at rank 7, below rank 5
───────────────────────────────────────────────────────────────────────────────── held-out (40), javascript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                      Scores (held-out (40), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     1 / 2 / 0.325 │   3 / 3 / 0.629 │   4 / 5 / 0.477 │       8 / 9 / 9 │     0 / 2 / 0.160 │   2 / 4 / 0.600 │   2 / 6 / 0.380 │       8 / 9 / 9 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXX..........  5/10  (50%)
─────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), javascript): 6-base strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────
R6-javascript-01 (6-base)  Expected: src/core/core.defaults.js:130-140 in the read lines of a top-5 piece  Got: top 1 src/scales/scale.time.js:199-262 (TimeScale) read to 262, unit-hit rank none  Failed Reason: a hit at 
rank 15, below rank 5
R6-javascript-02 (6-base)  Expected: src/core/core.controller.js:490-492 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:624-674 (Chart) read to 673, unit-hit rank 10  Failed Reason: a hit at 
rank 8, below rank 5
R6-javascript-04 (6-base)  Expected: src/plugins/plugin.title.js:35-38 in the read lines of a top-5 piece  Got: top 1 src/platform/platform.dom.js:213-224 (entries) read to 224, unit-hit rank none  Failed Reason: no 
top-50 piece's read lines overlap the answer
R6-javascript-09 (6-base)  Expected: src/core/core.scale.js:860-869 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:762-822 (Scale) read to 822, unit-hit rank 2  Failed Reason: a hit at rank 7, 
below rank 5
R6-javascript-10 (6-base)  Expected: src/core/core.scale.js:609-611 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:634-673 (fit) read to 673, unit-hit rank 6  Failed Reason: a hit at rank 6, below 
rank 5
───────────────────────────────────────────────────────────────────────────────── held-out (40), typescript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                      Scores (held-out (40), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     2 / 2 / 0.400 │   0 / 1 / 0.095 │   2 / 3 / 0.248 │       4 / 6 / 7 │     2 / 3 / 0.467 │   0 / 2 / 0.195 │   2 / 5 / 0.331 │       6 / 7 / 8 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXX..............  3/10  (30%)
─────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), typescript): 6-base strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────
R6-typescript-01 (6-base)  Expected: packages/zod/src/v4/locales/ms.ts:55-60 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ckb.ts:52-96 (anonymous) read to 95, unit-hit rank none  Failed 
Reason: a hit at rank 15, below rank 5
R6-typescript-02 (6-base)  Expected: packages/common/debug.ts:84-94 in the read lines of a top-5 piece  Got: top 1 packages/common/debug.ts:38-45 (anonymous) read to 45, unit-hit rank 3  Failed Reason: a hit at rank 7, 
below rank 5
R6-typescript-03 (6-base)  Expected: packages/bench/memory/own-props.ts:21-24 in the read lines of a top-5 piece  Got: top 1 packages/bench/memory/own-props.ts:38-46 (describe) read to 46, unit-hit rank 1  Failed Reason:
a hit at rank 14, below rank 5
R6-typescript-05 (6-base)  Expected: packages/zod/src/v4/locales/th.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/checks.ts:435-455 (anonymous) read to 455, unit-hit rank none  Failed 
Reason: a hit at rank 49, below rank 5
R6-typescript-07 (6-base)  Expected: packages/zod/src/v4/locales/nl.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:137-165 (anonymous) read to 165, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R6-typescript-08 (6-base)  Expected: packages/excalidraw/renderer/staticSvgScene.ts:935-937 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/scene/export.ts:1145-1188 (anonymous) read to 1188, unit-hit 
rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-typescript-09 (6-base)  Expected: packages/zod/src/v4/locales/ta.ts:55-62 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ckb.ts:52-96 (anonymous) read to 95, unit-hit rank 7  Failed Reason:
no top-50 piece's read lines overlap the answer
──────────────────────────────────────────────────────────────────────────────────── held-out (40), tsx: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────────
                                          Scores (held-out (40), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                          
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     0 / 1 / 0.100 │   1 / 2 / 0.300 │   1 / 3 / 0.200 │       3 / 4 / 6 │     0 / 0 / 0.033 │   0 / 3 / 0.207 │   0 / 3 / 0.120 │       4 / 4 / 6 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXX..............  3/10  (30%)
────────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), tsx): 6-base strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────────
R6-tsx-01 (6-base)  Expected: excalidraw-app/components/TopErrorBoundary.tsx:63-72 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/LibraryMenuHeaderContent.tsx:163-219 (anonymous) read to 
216, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-02 (6-base)  Expected: packages/excalidraw/tests/elementLocking.test.tsx:69-72 in the read lines of a top-5 piece  Got: top 1 packages/element/src/dragElements.ts:155-184 (anonymous) read to 184, unit-hit rank 
none  Failed Reason: a hit at rank 37, below rank 5
R6-tsx-03 (6-base)  Expected: packages/excalidraw/tests/dragCreate.test.tsx:519-529 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.textTool.ts:315-379 (AppTextTool) read to 379, 
unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-04 (6-base)  Expected: packages/element/tests/frame.test.tsx:114-114 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/frame.test.tsx:1596-1635 (anonymous) read to 1634, unit-hit rank 5  Failed
Reason: a hit at rank 13, below rank 5
R6-tsx-06 (6-base)  Expected: packages/excalidraw/actions/actionProperties.test.tsx:74-84 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/dragCreate.test.tsx:236-276 (anonymous) read to 276, 
unit-hit rank none  Failed Reason: a hit at rank 26, below rank 5
R6-tsx-09 (6-base)  Expected: packages/excalidraw/components/Stats/stats.test.tsx:556-559 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/ConvertElementTypePopup.tsx:161-194 (anonymous) read
to 194, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-10 (6-base)  Expected: packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:152-163 
(anonymous) read to 163, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
──────────────────────────────────────────────────────────────────────────────────────────────── Totals and facts (6-base) ─────────────────────────────────────────────────────────────────────────────────────────────────
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃        ┃ dev span-hit@5 run 1 / run ┃                ┃                          ┃ held-out span-hit@5 run 1  ┃                     ┃ held-out span              ┃                           ┃ seconds per query (not     ┃
┃ Arm    ┃ 2                          ┃ dev unit-hit@5 ┃ dev span recall@10/20/50 ┃ / run 2                    ┃ held-out unit-hit@5 ┃ recall@10/20/50            ┃ median top-5 tokens (dev) ┃ compared)                  ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ 6-base │ 88 / 88                    │ 91             │ 97 / 102 / 109           │ 19 / 19                    │ 21                  │ 24 / 29 / 32               │ 2024.0                    │ 0.849                      │
└────────┴────────────────────────────┴────────────────┴──────────────────────────┴────────────────────────────┴─────────────────────┴────────────────────────────┴───────────────────────────┴────────────────────────────┘
  facts run 1: {'chunks': 14396, 'with_header': 2551, 'stored': 14385, 'merged': 11}
  top 10 vs round 5's saved top 10: run 1 0 queries differ, run 2 0 differ
  Repeat runs: stable (run 1 = run 2, seconds excluded)
╭─────────────────────────────────────────────────────────────────────────────────────────────────────── Conclusion ───────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ Verdict: 6-base: dev span-hit@5 88/120, held-out 19/40.                                                                                                                                                                  │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## Step 6a (against 6-base)

Command: `.venv-app/bin/python shared/retrieval.py --print-r6 6a shared/data/runs/20261119-183218-p4-r6-6a 6-base shared/data/runs/20261119-181439-p4-r6-base 0.05`, exit 0.

```
╭────────────────────────────────────────────────────────────────────────────────────────────╮
│ P4 round 6, step 6a against 6-base                                                         │
│ one change: names (each anonymous unit takes its binding's name before chunking) on 6-base │
│ 2 runs × 2 arms × (120 dev + 40 held-out queries); top 50 saved                            │
╰────────────────────────────────────────────────────────────────────────────────────────────╯
  app HEAD 85d985a596b2; queries-r5.json sha256 c7f29ed7516489f3; queries-r6-heldout.json sha256 7a5aee2ba2132b67; chunks r6-chunks-6a.json sha256 9d5fcb5db64baa46; threads {'EMBED_THREADS': '8', 'OMP_NUM_THREADS': '8'};
network_calls 0; gates passed
─────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), python: 30 queries, strict span-hit@5 ────────────────────────────────────────────────────────────────────────────────
                                          Case Report (dev set (120 frozen), python)                                          
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                             ┃ 6-base ┃ 6a   ┃ Delta ┃ 6a span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-python-01 │ inside │ flask/src/flask/views.py:44-45                     │ PASS   │ PASS │ same  │ 3                     │
│ R4-python-02 │ inside │ requests/src/requests/models.py:196-197            │ PASS   │ PASS │ same  │ 2                     │
│ R4-python-03 │ inside │ flask/src/flask/json/provider.py:38-39             │ PASS   │ PASS │ same  │ 1                     │
│ R4-python-04 │ past   │ requests/docs/_themes/flask_theme_support.py:65-65 │ PASS   │ PASS │ same  │ 3                     │
│ R4-python-05 │ inside │ flask/src/flask/wrappers.py:33-43                  │ PASS   │ PASS │ same  │ 1                     │
│ R4-python-06 │ past   │ requests/src/requests/sessions.py:500-503          │ PASS   │ PASS │ same  │ 2                     │
│ R4-python-07 │ past   │ flask/src/flask/templating.py:108-120              │ PASS   │ PASS │ same  │ 5                     │
│ R4-python-08 │ inside │ requests/src/requests/structures.py:27-36          │ PASS   │ PASS │ same  │ 1                     │
│ R4-python-09 │ past   │ flask/src/flask/blueprints.py:94-95                │ PASS   │ PASS │ same  │ 1                     │
│ R4-python-10 │ past   │ requests/src/requests/adapters.py:226-237          │ PASS   │ PASS │ same  │ 3                     │
│ R4-python-11 │ inside │ flask/src/flask/ctx.py:271-273                     │ PASS   │ PASS │ same  │ 3                     │
│ R4-python-12 │ inside │ requests/src/requests/adapters.py:661-663          │ FAIL   │ FAIL │ same  │ 19                    │
│ R4-python-13 │ inside │ flask/src/flask/sansio/app.py:622-628              │ PASS   │ PASS │ same  │ 2                     │
│ R4-python-14 │ past   │ requests/src/requests/models.py:812-816            │ FAIL   │ FAIL │ same  │ none                  │
│ R4-python-15 │ past   │ flask/src/flask/sansio/scaffold.py:110-126         │ PASS   │ PASS │ same  │ 4                     │
│ R4-python-16 │ past   │ requests/src/requests/help.py:115-123              │ PASS   │ PASS │ same  │ 2                     │
│ R4-python-17 │ past   │ flask/src/flask/json/provider.py:176-179           │ PASS   │ PASS │ same  │ 2                     │
│ R4-python-18 │ past   │ requests/src/requests/auth.py:190-197              │ PASS   │ PASS │ same  │ 3                     │
│ R4-python-19 │ inside │ flask/src/flask/helpers.py:440-444                 │ PASS   │ PASS │ same  │ 1                     │
│ R4-python-20 │ inside │ requests/src/requests/sessions.py:211-214          │ PASS   │ PASS │ same  │ 1                     │
│ R5-python-01 │ past   │ flask/src/flask/cli.py:191-192                     │ FAIL   │ FAIL │ same  │ 9                     │
│ R5-python-02 │ inside │ requests/src/requests/models.py:958-959            │ FAIL   │ FAIL │ same  │ 9                     │
│ R5-python-03 │ inside │ flask/src/flask/testing.py:130-133                 │ PASS   │ PASS │ same  │ 1                     │
│ R5-python-04 │ past   │ requests/src/requests/cookies.py:89-93             │ FAIL   │ FAIL │ same  │ 24                    │
│ R5-python-05 │ past   │ flask/src/flask/sansio/blueprints.py:98-102        │ PASS   │ PASS │ same  │ 1                     │
│ R5-python-06 │ past   │ requests/src/requests/adapters.py:360-363          │ PASS   │ PASS │ same  │ 1                     │
│ R5-python-07 │ past   │ flask/src/flask/sessions.py:162-169                │ PASS   │ PASS │ same  │ 2                     │
│ R5-python-08 │ inside │ requests/src/requests/models.py:293-295            │ PASS   │ PASS │ same  │ 5                     │
│ R5-python-09 │ inside │ flask/src/flask/config.py:69-73                    │ PASS   │ PASS │ same  │ 1                     │
│ R5-python-10 │ inside │ requests/tests/testserver/server.py:61-65          │ PASS   │ PASS │ same  │ 1                     │
└──────────────┴────────┴────────────────────────────────────────────────────┴────────┴──────┴───────┴───────────────────────┘
  6a: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                       Scores (dev set (120 frozen), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     8 / 13 / 0.665 │   3 / 12 / 0.437 │ 11 / 25 / 0.551 │    27 / 28 / 29 │     8 / 13 / 0.676 │   9 / 12 / 0.697 │ 17 / 25 / 0.686 │    28 / 30 / 30 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6a     │     8 / 13 / 0.665 │   3 / 12 / 0.437 │ 11 / 25 / 0.551 │    27 / 28 / 29 │     8 / 13 / 0.676 │   9 / 12 / 0.697 │ 17 / 25 / 0.686 │    28 / 30 / 30 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
  6a                   span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
─────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), python): 6a strict span-hit@5 misses ────────────────────────────────────────────────────────────────────────
R4-python-12 (6a)  Expected: src/requests/adapters.py:661-663 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:455-510 (get_connection_with_tls_context) read to 510, unit-hit rank none  Failed 
Reason: a hit at rank 19, below rank 5
R4-python-14 (6a)  Expected: src/requests/models.py:812-816 in the read lines of a top-5 piece  Got: top 1 src/requests/sessions.py:370-392 (rebuild_method) read to 392, unit-hit rank 7  Failed Reason: no top-50 piece's 
read lines overlap the answer
R5-python-01 (6a)  Expected: src/flask/cli.py:191-192 in the read lines of a top-5 piece  Got: top 1 src/flask/cli.py:120-175 (find_app_by_string) read to 175, unit-hit rank 1  Failed Reason: a hit at rank 9, below rank 
5
R5-python-02 (6a)  Expected: src/requests/models.py:958-959 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:138-139 (StreamConsumedError) read to 139, unit-hit rank 10  Failed Reason: a hit at 
rank 9, below rank 5
R5-python-04 (6a)  Expected: src/requests/cookies.py:89-93 in the read lines of a top-5 piece  Got: top 1 src/requests/sessions.py:237-278 (resolve_redirects) read to 278, unit-hit rank 7  Failed Reason: a hit at rank 
24, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), javascript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                             Case Report (dev set (120 frozen), javascript)                                              
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                    ┃ 6-base ┃ 6a   ┃ Delta ┃ 6a span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-javascript-01 │ past   │ chartjs/src/scales/scale.time.js:273-277                  │ PASS   │ PASS │ same  │ 1                     │
│ R4-javascript-02 │ inside │ excalidraw/scripts/release.js:53-59                       │ PASS   │ PASS │ same  │ 2                     │
│ R4-javascript-03 │ inside │ chartjs/src/core/core.scale.js:174-177                    │ FAIL   │ FAIL │ same  │ none                  │
│ R4-javascript-04 │ past   │ excalidraw/scripts/woff2/woff2-vite-plugins.js:77-92      │ PASS   │ PASS │ same  │ 1                     │
│ R4-javascript-05 │ past   │ chartjs/src/scales/scale.timeseries.js:92-98              │ PASS   │ PASS │ same  │ 1                     │
│ R4-javascript-06 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:156-159 │ PASS   │ PASS │ same  │ 1                     │
│ R4-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:352-357          │ PASS   │ PASS │ same  │ 1                     │
│ R4-javascript-08 │ inside │ excalidraw/scripts/woff2/woff2-vite-plugins.js:16-18      │ PASS   │ PASS │ same  │ 1                     │
│ R4-javascript-09 │ past   │ chartjs/src/plugins/plugin.tooltip.js:926-932             │ PASS   │ PASS │ same  │ 1                     │
│ R4-javascript-10 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:84-91   │ PASS   │ PASS │ same  │ 1                     │
│ R4-javascript-11 │ inside │ chartjs/src/controllers/controller.bar.js:579-587         │ PASS   │ PASS │ same  │ 1                     │
│ R4-javascript-12 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:103-111 │ PASS   │ PASS │ same  │ 1                     │
│ R4-javascript-13 │ inside │ chartjs/src/core/core.controller.js:126-132               │ PASS   │ PASS │ same  │ 1                     │
│ R4-javascript-14 │ inside │ chartjs/src/elements/element.bar.js:148-154               │ PASS   │ PASS │ same  │ 2                     │
│ R4-javascript-15 │ inside │ chartjs/src/plugins/plugin.decimation.js:220-234          │ PASS   │ PASS │ same  │ 1                     │
│ R4-javascript-16 │ inside │ chartjs/src/core/core.scale.js:185-197                    │ FAIL   │ FAIL │ same  │ none                  │
│ R4-javascript-17 │ past   │ chartjs/src/core/core.layouts.js:392-403                  │ FAIL   │ FAIL │ same  │ 6                     │
│ R4-javascript-18 │ past   │ chartjs/src/controllers/controller.doughnut.js:100-118    │ PASS   │ PASS │ same  │ 2                     │
│ R4-javascript-19 │ inside │ chartjs/src/core/core.controller.js:136-137               │ PASS   │ PASS │ same  │ 1                     │
│ R4-javascript-20 │ past   │ chartjs/src/elements/element.line.js:333-342              │ PASS   │ PASS │ same  │ 2                     │
│ R5-javascript-01 │ inside │ chartjs/src/plugins/plugin.tooltip.js:811-814             │ PASS   │ PASS │ same  │ 1                     │
│ R5-javascript-02 │ past   │ chartjs/src/plugins/plugin.decimation.js:276-277          │ PASS   │ PASS │ same  │ 3                     │
│ R5-javascript-03 │ past   │ chartjs/src/plugins/plugin.decimation.js:137-142          │ PASS   │ PASS │ same  │ 2                     │
│ R5-javascript-04 │ inside │ chartjs/src/core/core.animation.js:67-72                  │ FAIL   │ FAIL │ same  │ 15                    │
│ R5-javascript-05 │ inside │ chartjs/src/plugins/plugin.legend.js:305-308              │ PASS   │ PASS │ same  │ 2                     │
│ R5-javascript-06 │ past   │ chartjs/src/core/core.controller.js:376-379               │ FAIL   │ FAIL │ same  │ 13                    │
│ R5-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:79-84            │ PASS   │ PASS │ same  │ 1                     │
│ R5-javascript-08 │ past   │ chartjs/src/plugins/plugin.tooltip.js:536-543             │ PASS   │ PASS │ same  │ 2                     │
│ R5-javascript-09 │ past   │ chartjs/src/core/core.scale.js:680-682                    │ PASS   │ PASS │ same  │ 1                     │
│ R5-javascript-10 │ inside │ chartjs/src/core/core.scale.js:710-717                    │ PASS   │ PASS │ same  │ 2                     │
└──────────────────┴────────┴───────────────────────────────────────────────────────────┴────────┴──────┴───────┴───────────────────────┘
  6a: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                     Scores (dev set (120 frozen), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     9 / 12 / 0.700 │   9 / 13 / 0.744 │ 18 / 25 / 0.722 │    26 / 28 / 28 │     7 / 11 / 0.590 │   3 / 12 / 0.495 │ 10 / 23 / 0.542 │    27 / 28 / 29 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6a     │     8 / 12 / 0.667 │   8 / 13 / 0.700 │ 16 / 25 / 0.683 │    26 / 28 / 28 │     7 / 11 / 0.590 │   4 / 12 / 0.528 │ 11 / 23 / 0.559 │    27 / 28 / 29 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
  6a                   span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
───────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), javascript): 6a strict span-hit@5 misses ──────────────────────────────────────────────────────────────────────
R4-javascript-03 (6a)  Expected: src/core/core.scale.js:174-177 in the read lines of a top-5 piece  Got: top 1 src/core/core.config.js:40-53 (determineAxis) read to 53, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R4-javascript-16 (6a)  Expected: src/core/core.scale.js:185-197 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:345-378 (update) read to 378, unit-hit rank none  Failed Reason: no top-50 piece's 
read lines overlap the answer
R4-javascript-17 (6a)  Expected: src/core/core.layouts.js:392-403 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:85-103 (buildLayoutBoxes) read to 103, unit-hit rank 2  Failed Reason: a hit at 
rank 6, below rank 5
R5-javascript-04 (6a)  Expected: src/core/core.animation.js:67-72 in the read lines of a top-5 piece  Got: top 1 src/core/core.animations.js:73-132 (Animations) read to 132, unit-hit rank none  Failed Reason: a hit at 
rank 15, below rank 5
R5-javascript-06 (6a)  Expected: src/core/core.controller.js:376-379 in the read lines of a top-5 piece  Got: top 1 src/types/layout.d.ts:5-65 (LayoutItem) read to 65, unit-hit rank 6  Failed Reason: a hit at rank 13, 
below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), typescript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                                   Case Report (dev set (120 frozen), typescript)                                                   
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                             ┃ 6-base ┃ 6a   ┃ Delta   ┃ 6a span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-typescript-01 │ past   │ chartjs/src/helpers/helpers.config.ts:98-106                       │ PASS   │ PASS │ same    │ 2                     │
│ R4-typescript-02 │ inside │ excalidraw/packages/excalidraw/components/App.duplicate.ts:292-304 │ PASS   │ PASS │ same    │ 2                     │
│ R4-typescript-03 │ inside │ zod/packages/tsc/generate.ts:66-67                                 │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-04 │ inside │ chartjs/src/helpers/helpers.config.ts:138-145                      │ PASS   │ PASS │ same    │ 2                     │
│ R4-typescript-05 │ past   │ excalidraw/packages/element/src/dragElements.ts:99-104             │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-06 │ inside │ zod/packages/zod/src/v4/core/registries.ts:37-41                   │ FAIL   │ FAIL │ same    │ 9                     │
│ R4-typescript-07 │ past   │ chartjs/src/elements/element.arc.ts:448-464                        │ PASS   │ PASS │ same    │ 5                     │
│ R4-typescript-08 │ inside │ excalidraw/packages/element/src/transform.ts:692-701               │ PASS   │ PASS │ same    │ 2                     │
│ R4-typescript-09 │ past   │ zod/packages/bench/init.ts:15-19                                   │ FAIL   │ FAIL │ same    │ none                  │
│ R4-typescript-10 │ past   │ chartjs/src/helpers/helpers.canvas.ts:237-243                      │ FAIL   │ FAIL │ same    │ 41                    │
│ R4-typescript-11 │ past   │ excalidraw/packages/excalidraw/components/App.flowchart.ts:165-165 │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-12 │ inside │ zod/packages/zod/src/v4/locales/sv.ts:6-12                         │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-13 │ past   │ chartjs/src/core/core.adapters.ts:57-62                            │ PASS   │ PASS │ same    │ 2                     │
│ R4-typescript-14 │ past   │ excalidraw/packages/element/src/arrows/focus.ts:499-501            │ FAIL   │ PASS │ FIXED ✓ │ 3                     │
│ R4-typescript-15 │ inside │ zod/packages/zod/src/v4/core/json-schema-processors.ts:430-437     │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-16 │ past   │ chartjs/src/elements/element.arc.ts:183-189                        │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-17 │ inside │ excalidraw/packages/excalidraw/scene/export.ts:367-377             │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-18 │ inside │ zod/packages/zod/src/v4/locales/km.ts:6-12                         │ FAIL   │ FAIL │ same    │ none                  │
│ R4-typescript-19 │ past   │ chartjs/src/helpers/helpers.extras.ts:129-131                      │ PASS   │ PASS │ same    │ 2                     │
│ R4-typescript-20 │ inside │ excalidraw/packages/excalidraw/snapping.ts:932-940                 │ FAIL   │ FAIL │ same    │ 6                     │
│ R5-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/eo.ts:70-72                        │ FAIL   │ PASS │ FIXED ✓ │ 2                     │
│ R5-typescript-02 │ inside │ chartjs/src/elements/element.arc.ts:17-21                          │ FAIL   │ FAIL │ same    │ 7                     │
│ R5-typescript-03 │ inside │ excalidraw/packages/excalidraw/components/App.wheel.ts:43-50       │ PASS   │ PASS │ same    │ 1                     │
│ R5-typescript-04 │ inside │ zod/packages/zod/src/v4/locales/ja.ts:6-12                         │ PASS   │ PASS │ same    │ 2                     │
│ R5-typescript-05 │ past   │ excalidraw/packages/element/src/duplicate.ts:559-564               │ FAIL   │ PASS │ FIXED ✓ │ 5                     │
│ R5-typescript-06 │ inside │ excalidraw/packages/excalidraw/components/App.selection.ts:568-573 │ PASS   │ PASS │ same    │ 2                     │
│ R5-typescript-07 │ past   │ zod/packages/zod/src/v4/locales/gu.ts:105-109                      │ FAIL   │ FAIL │ same    │ 41                    │
│ R5-typescript-08 │ inside │ chartjs/src/elements/element.point.ts:62-65                        │ FAIL   │ FAIL │ same    │ 13                    │
│ R5-typescript-09 │ past   │ excalidraw/packages/excalidraw/actions/actionStyles.ts:162-170     │ PASS   │ PASS │ same    │ 4                     │
│ R5-typescript-10 │ past   │ zod/packages/zod/src/v4/locales/fr.ts:69-69                        │ FAIL   │ FAIL │ same    │ 26                    │
└──────────────────┴────────┴────────────────────────────────────────────────────────────────────┴────────┴──────┴─────────┴───────────────────────┘
  6a: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 3
                                     Scores (dev set (120 frozen), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     5 / 10 / 0.515 │    4 / 8 / 0.391 │  9 / 18 / 0.453 │    22 / 24 / 25 │      6 / 9 / 0.528 │    4 / 8 / 0.401 │ 10 / 17 / 0.464 │    22 / 25 / 25 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6a     │     5 / 10 / 0.528 │   3 / 11 / 0.399 │  8 / 21 / 0.463 │    24 / 25 / 28 │      6 / 9 / 0.528 │   4 / 10 / 0.445 │ 10 / 19 / 0.487 │    23 / 26 / 26 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXX........  18/30  (60%)
  6a                   span-hit@5 all  XXXXXXXXXXXXXX......  21/30  (70%)
───────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), typescript): 6a strict span-hit@5 misses ──────────────────────────────────────────────────────────────────────
R4-typescript-06 (6a)  Expected: packages/zod/src/v4/core/registries.ts:37-41 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:695-718 (finalize) read to 718, unit-hit rank 9  
Failed Reason: a hit at rank 9, below rank 5
R4-typescript-09 (6a)  Expected: packages/bench/init.ts:15-19 in the read lines of a top-5 piece  Got: top 1 packages/bench/metabench.ts:174-180 (run.on callback.map callback) read to 180, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R4-typescript-10 (6a)  Expected: src/helpers/helpers.canvas.ts:237-243 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.curve.ts:186-223 (_updateBezierControlPoints) read to 223, unit-hit rank none  
Failed Reason: a hit at rank 41, below rank 5
R4-typescript-18 (6a)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/checks.ts:568-585 (anonymous) read to 585, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R4-typescript-20 (6a)  Expected: packages/excalidraw/snapping.ts:932-940 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/snapping.ts:446-504 (getGapSnaps) read to 504, unit-hit rank 6  Failed Reason: a
hit at rank 6, below rank 5
R5-typescript-02 (6a)  Expected: src/elements/element.arc.ts:17-21 in the read lines of a top-5 piece  Got: top 1 src/elements/element.arc.ts:41-57 (clipArc) read to 57, unit-hit rank 7  Failed Reason: a hit at rank 7, 
below rank 5
R5-typescript-07 (6a)  Expected: packages/zod/src/v4/locales/gu.ts:105-109 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v3/ZodError.ts:63-66 (ZodInvalidUnionDiscriminatorIssue) read to 66, unit-hit 
rank none  Failed Reason: a hit at rank 41, below rank 5
R5-typescript-08 (6a)  Expected: src/elements/element.point.ts:62-65 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:1196-1239 (_handleEvent) read to 1239, unit-hit rank none  Failed Reason: a 
hit at rank 13, below rank 5
R5-typescript-10 (6a)  Expected: packages/zod/src/v4/locales/fr.ts:69-69 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:5-29 (error) read to 29, unit-hit rank none  Failed Reason: a hit 
at rank 26, below rank 5
───────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), tsx: 30 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                         Case Report (dev set (120 frozen), tsx)                                                         
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                         ┃ 6-base ┃ 6a   ┃ Delta   ┃ 6a span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-tsx-01 │ past   │ excalidraw/packages/excalidraw/tests/pixelSnap.test.tsx:248-254                │ PASS   │ PASS │ same    │ 2                     │
│ R4-tsx-02 │ past   │ zod/packages/docs/components/platinum.tsx:41-47                                │ PASS   │ PASS │ same    │ 1                     │
│ R4-tsx-03 │ past   │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:224-237         │ PASS   │ PASS │ same    │ 1                     │
│ R4-tsx-04 │ inside │ zod/packages/docs/components/github-star-pill.tsx:4-6                          │ FAIL   │ FAIL │ same    │ 25                    │
│ R4-tsx-05 │ inside │ excalidraw/packages/excalidraw/tests/fitToContent.test.tsx:276-280             │ PASS   │ PASS │ same    │ 1                     │
│ R4-tsx-06 │ inside │ zod/packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32                         │ PASS   │ PASS │ same    │ 3                     │
│ R4-tsx-07 │ past   │ excalidraw/packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109  │ FAIL   │ FAIL │ same    │ 24                    │
│ R4-tsx-08 │ past   │ zod/packages/docs/app/og.png/route.tsx:81-89                                   │ PASS   │ PASS │ same    │ 3                     │
│ R4-tsx-09 │ inside │ excalidraw/packages/excalidraw/tests/flip.test.tsx:860-872                     │ FAIL   │ FAIL │ same    │ 24                    │
│ R4-tsx-10 │ inside │ zod/packages/docs/app/blog//page.tsx:45-50                                     │ FAIL   │ FAIL │ same    │ 43                    │
│ R4-tsx-11 │ inside │ excalidraw/packages/excalidraw/tests/onDuplicate.test.tsx:154-162              │ PASS   │ PASS │ same    │ 2                     │
│ R4-tsx-12 │ inside │ zod/packages/docs/components/silver.tsx:29-34                                  │ PASS   │ PASS │ same    │ 1                     │
│ R4-tsx-13 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 │ FAIL   │ PASS │ FIXED ✓ │ 4                     │
│ R4-tsx-14 │ past   │ zod/packages/docs/components/blog-toc.tsx:76-78                                │ FAIL   │ FAIL │ same    │ 35                    │
│ R4-tsx-15 │ past   │ excalidraw/packages/element/tests/resize.test.tsx:1349-1355                    │ FAIL   │ PASS │ FIXED ✓ │ 1                     │
│ R4-tsx-16 │ inside │ zod/packages/docs/app/blog/page.tsx:8-10                                       │ PASS   │ PASS │ same    │ 1                     │
│ R4-tsx-17 │ past   │ excalidraw/packages/excalidraw/tests/search.test.tsx:89-94                     │ PASS   │ PASS │ same    │ 4                     │
│ R4-tsx-18 │ inside │ zod/packages/docs/components/blog-toc.tsx:50-53                                │ PASS   │ PASS │ same    │ 1                     │
│ R4-tsx-19 │ past   │ excalidraw/excalidraw-app/ExcalidrawPlusIframeExport.tsx:147-150               │ PASS   │ PASS │ same    │ 1                     │
│ R4-tsx-20 │ inside │ zod/packages/docs/components/bronze.tsx:3-8                                    │ PASS   │ PASS │ same    │ 1                     │
│ R5-tsx-01 │ past   │ excalidraw/packages/excalidraw/actions/actionDeleteSelected.tsx:311-316        │ FAIL   │ FAIL │ same    │ none                  │
│ R5-tsx-02 │ past   │ zod/packages/docs/components/gold.tsx:46-53                                    │ PASS   │ PASS │ same    │ 1                     │
│ R5-tsx-03 │ inside │ excalidraw/packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159      │ FAIL   │ FAIL │ same    │ none                  │
│ R5-tsx-04 │ past   │ excalidraw/packages/excalidraw/tests/excalidraw.test.tsx:476-488               │ PASS   │ PASS │ same    │ 1                     │
│ R5-tsx-05 │ past   │ excalidraw/packages/excalidraw/components/Sidebar/Sidebar.test.tsx:128-139     │ PASS   │ PASS │ same    │ 3                     │
│ R5-tsx-06 │ inside │ excalidraw/packages/excalidraw/components/FilledButton.tsx:61-65               │ PASS   │ PASS │ same    │ 1                     │
│ R5-tsx-07 │ inside │ excalidraw/packages/excalidraw/tests/stickyNotes.test.tsx:804-809              │ PASS   │ PASS │ same    │ 1                     │
│ R5-tsx-08 │ inside │ excalidraw/excalidraw-app/share/ShareDialog.tsx:202-205                        │ PASS   │ PASS │ same    │ 2                     │
│ R5-tsx-09 │ past   │ excalidraw/packages/excalidraw/actions/actionFlip.test.tsx:156-158             │ FAIL   │ FAIL │ same    │ 26                    │
│ R5-tsx-10 │ inside │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:661-664 │ PASS   │ PASS │ same    │ 1                     │
└───────────┴────────┴────────────────────────────────────────────────────────────────────────────────┴────────┴──────┴─────────┴───────────────────────┘
  6a: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 2
                                        Scores (dev set (120 frozen), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     8 / 11 / 0.622 │    5 / 9 / 0.431 │ 13 / 20 / 0.527 │    22 / 22 / 27 │     8 / 13 / 0.680 │   6 / 13 / 0.551 │ 14 / 26 / 0.616 │    27 / 28 / 29 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6a     │     8 / 11 / 0.622 │   6 / 11 / 0.511 │ 14 / 22 / 0.567 │    22 / 22 / 28 │     8 / 12 / 0.667 │   7 / 12 / 0.619 │ 15 / 24 / 0.643 │    26 / 28 / 29 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXX.......  20/30  (66%)
  6a                   span-hit@5 all  XXXXXXXXXXXXXXX.....  22/30  (73%)
───────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), tsx): 6a strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R4-tsx-04 (6a)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/github-star-pill.tsx:8-10 (GitHubMark) read to 10, unit-hit rank 1  
Failed Reason: a hit at rank 25, below rank 5
R4-tsx-07 (6a)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/types.ts:27-45 (ChatMessage) read to 
45, unit-hit rank 2  Failed Reason: a hit at rank 24, below rank 5
R4-tsx-09 (6a)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionFlip.test.tsx:83-128 (flipping arrowheads) read to 128, unit-hit 
rank none  Failed Reason: a hit at rank 24, below rank 5
R4-tsx-10 (6a)  Expected: packages/docs/app/blog//page.tsx:45-50 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/blog-toc.tsx:25-57 (BlogToc) read to 57, unit-hit rank 6  Failed Reason: a hit at 
rank 43, below rank 5
R4-tsx-14 (6a)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/scroller.tsx:7-31 (Scroller) read to 31, unit-hit rank 3  Failed Reason: a hit
at rank 35, below rank 5
R5-tsx-01 (6a)  Expected: packages/excalidraw/actions/actionDeleteSelected.tsx:311-316 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.selection.ts:498-504 (SelectionChangeOptions) read 
to 504, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-tsx-03 (6a)  Expected: packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/hyperlink/Hyperlink.tsx:345-362 (anonymous) read to 
362, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-tsx-09 (6a)  Expected: packages/excalidraw/actions/actionFlip.test.tsx:156-158 in the read lines of a top-5 piece  Got: top 1 packages/element/src/transform.ts:1024-1084 (convertToExcalidrawElements) read to 1078, 
unit-hit rank none  Failed Reason: a hit at rank 26, below rank 5
─────────────────────────────────────────────────────────────────────────────────── held-out (40), python: 10 queries, strict span-hit@5 ───────────────────────────────────────────────────────────────────────────────────
                                          Case Report (held-out (40), python)                                           
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                       ┃ 6-base ┃ 6a   ┃ Delta ┃ 6a span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-python-01 │ inside │ flask/src/flask/debughelpers.py:163-169      │ PASS   │ PASS │ same  │ 3                     │
│ R6-python-02 │ past   │ requests/src/requests/models.py:544-546      │ FAIL   │ FAIL │ same  │ 11                    │
│ R6-python-03 │ inside │ flask/src/flask/testing.py:59-63             │ PASS   │ PASS │ same  │ 1                     │
│ R6-python-04 │ inside │ requests/src/requests/auth.py:169-170        │ PASS   │ PASS │ same  │ 5                     │
│ R6-python-05 │ inside │ flask/src/flask/json/tag.py:278-280          │ PASS   │ PASS │ same  │ 1                     │
│ R6-python-06 │ past   │ requests/src/requests/cookies.py:259-265     │ PASS   │ PASS │ same  │ 2                     │
│ R6-python-07 │ inside │ flask/src/flask/sansio/blueprints.py:306-314 │ FAIL   │ FAIL │ same  │ 7                     │
│ R6-python-08 │ past   │ requests/src/requests/adapters.py:448-453    │ PASS   │ PASS │ same  │ 2                     │
│ R6-python-09 │ past   │ flask/src/flask/sessions.py:352-365          │ PASS   │ PASS │ same  │ 2                     │
│ R6-python-10 │ past   │ requests/src/requests/utils.py:214-223       │ PASS   │ PASS │ same  │ 1                     │
└──────────────┴────────┴──────────────────────────────────────────────┴────────┴──────┴───────┴───────────────────────┘
  6a: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                        Scores (held-out (40), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     2 / 4 / 0.535 │   1 / 4 / 0.500 │   3 / 8 / 0.518 │     9 / 10 / 10 │     2 / 3 / 0.529 │   2 / 4 / 0.533 │   4 / 7 / 0.531 │     9 / 10 / 10 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6a     │     2 / 4 / 0.535 │   1 / 4 / 0.500 │   3 / 8 / 0.518 │     9 / 10 / 10 │     2 / 3 / 0.529 │   2 / 4 / 0.533 │   4 / 7 / 0.531 │     9 / 10 / 10 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXX....  8/10  (80%)
  6a                   span-hit@5 all  XXXXXXXXXXXXXXXX....  8/10  (80%)
─────────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), python): 6a strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────────
R6-python-02 (6a)  Expected: src/requests/models.py:544-546 in the read lines of a top-5 piece  Got: top 1 src/requests/utils.py:810-860 (should_bypass_proxies) read to 860, unit-hit rank none  Failed Reason: a hit at 
rank 11, below rank 5
R6-python-07 (6a)  Expected: src/flask/sansio/blueprints.py:306-314 in the read lines of a top-5 piece  Got: top 1 src/flask/sansio/blueprints.py:214-261 (Blueprint) read to 258, unit-hit rank 7  Failed Reason: a hit at 
rank 7, below rank 5
───────────────────────────────────────────────────────────────────────────────── held-out (40), javascript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                             Case Report (held-out (40), javascript)                                             
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                            ┃ 6-base ┃ 6a   ┃ Delta ┃ 6a span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-javascript-01 │ past   │ chartjs/src/core/core.defaults.js:130-140         │ FAIL   │ FAIL │ same  │ 16                    │
│ R6-javascript-02 │ inside │ chartjs/src/core/core.controller.js:490-492       │ FAIL   │ FAIL │ same  │ 8                     │
│ R6-javascript-03 │ past   │ chartjs/src/core/core.scale.js:1196-1202          │ PASS   │ PASS │ same  │ 1                     │
│ R6-javascript-04 │ inside │ chartjs/src/plugins/plugin.title.js:35-38         │ FAIL   │ FAIL │ same  │ none                  │
│ R6-javascript-05 │ inside │ chartjs/src/core/core.animator.js:81-84           │ PASS   │ PASS │ same  │ 1                     │
│ R6-javascript-06 │ inside │ chartjs/src/plugins/plugin.tooltip.js:173-174     │ PASS   │ PASS │ same  │ 3                     │
│ R6-javascript-07 │ past   │ chartjs/src/controllers/controller.bar.js:345-350 │ PASS   │ PASS │ same  │ 1                     │
│ R6-javascript-08 │ past   │ chartjs/src/core/core.config.js:106-110           │ PASS   │ PASS │ same  │ 1                     │
│ R6-javascript-09 │ past   │ chartjs/src/core/core.scale.js:860-869            │ FAIL   │ FAIL │ same  │ 7                     │
│ R6-javascript-10 │ inside │ chartjs/src/core/core.scale.js:609-611            │ FAIL   │ FAIL │ same  │ 6                     │
└──────────────────┴────────┴───────────────────────────────────────────────────┴────────┴──────┴───────┴───────────────────────┘
  6a: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                      Scores (held-out (40), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     1 / 2 / 0.325 │   3 / 3 / 0.629 │   4 / 5 / 0.477 │       8 / 9 / 9 │     0 / 2 / 0.160 │   2 / 4 / 0.600 │   2 / 6 / 0.380 │       8 / 9 / 9 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6a     │     1 / 2 / 0.325 │   3 / 3 / 0.629 │   4 / 5 / 0.477 │       8 / 9 / 9 │     0 / 2 / 0.160 │   2 / 4 / 0.600 │   2 / 6 / 0.380 │       8 / 9 / 9 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXX..........  5/10  (50%)
  6a                   span-hit@5 all  XXXXXXXXXX..........  5/10  (50%)
───────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), javascript): 6a strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R6-javascript-01 (6a)  Expected: src/core/core.defaults.js:130-140 in the read lines of a top-5 piece  Got: top 1 src/scales/scale.time.js:199-262 (TimeScale) read to 262, unit-hit rank none  Failed Reason: a hit at rank
16, below rank 5
R6-javascript-02 (6a)  Expected: src/core/core.controller.js:490-492 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:624-674 (Chart) read to 673, unit-hit rank 10  Failed Reason: a hit at rank 
8, below rank 5
R6-javascript-04 (6a)  Expected: src/plugins/plugin.title.js:35-38 in the read lines of a top-5 piece  Got: top 1 src/platform/platform.dom.js:213-224 (entries) read to 224, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R6-javascript-09 (6a)  Expected: src/core/core.scale.js:860-869 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:762-822 (Scale) read to 822, unit-hit rank 2  Failed Reason: a hit at rank 7, below 
rank 5
R6-javascript-10 (6a)  Expected: src/core/core.scale.js:609-611 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:634-673 (fit) read to 673, unit-hit rank 6  Failed Reason: a hit at rank 6, below rank
5
───────────────────────────────────────────────────────────────────────────────── held-out (40), typescript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                      Case Report (held-out (40), typescript)                                                      
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                            ┃ 6-base ┃ 6a   ┃ Delta   ┃ 6a span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/ms.ts:55-60                       │ FAIL   │ FAIL │ same    │ 14                    │
│ R6-typescript-02 │ past   │ excalidraw/packages/common/debug.ts:84-94                         │ FAIL   │ PASS │ FIXED ✓ │ 5                     │
│ R6-typescript-03 │ inside │ zod/packages/bench/memory/own-props.ts:21-24                      │ FAIL   │ FAIL │ same    │ 14                    │
│ R6-typescript-04 │ inside │ excalidraw/packages/excalidraw/charts/charts.helpers.ts:340-343   │ PASS   │ PASS │ same    │ 1                     │
│ R6-typescript-05 │ inside │ zod/packages/zod/src/v4/locales/th.ts:79-79                       │ FAIL   │ FAIL │ same    │ none                  │
│ R6-typescript-06 │ past   │ excalidraw/packages/excalidraw/animatedTrail.ts:98-106            │ PASS   │ PASS │ same    │ 3                     │
│ R6-typescript-07 │ inside │ zod/packages/zod/src/v4/locales/nl.ts:79-79                       │ FAIL   │ FAIL │ same    │ none                  │
│ R6-typescript-08 │ past   │ excalidraw/packages/excalidraw/renderer/staticSvgScene.ts:935-937 │ FAIL   │ FAIL │ same    │ none                  │
│ R6-typescript-09 │ past   │ zod/packages/zod/src/v4/locales/ta.ts:55-62                       │ FAIL   │ FAIL │ same    │ none                  │
│ R6-typescript-10 │ inside │ excalidraw/packages/element/src/embeddable.ts:218-218             │ PASS   │ PASS │ same    │ 2                     │
└──────────────────┴────────┴───────────────────────────────────────────────────────────────────┴────────┴──────┴─────────┴───────────────────────┘
  6a: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 1
                                      Scores (held-out (40), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     2 / 2 / 0.400 │   0 / 1 / 0.095 │   2 / 3 / 0.248 │       4 / 6 / 7 │     2 / 3 / 0.467 │   0 / 2 / 0.195 │   2 / 5 / 0.331 │       6 / 7 / 8 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6a     │     1 / 2 / 0.300 │   0 / 2 / 0.107 │   1 / 4 / 0.203 │       4 / 6 / 6 │     2 / 3 / 0.467 │   0 / 2 / 0.189 │   2 / 5 / 0.328 │       6 / 7 / 7 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXX..............  3/10  (30%)
  6a                   span-hit@5 all  XXXXXXXX............  4/10  (40%)
───────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), typescript): 6a strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R6-typescript-01 (6a)  Expected: packages/zod/src/v4/locales/ms.ts:55-60 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/eo.ts:48-86 (error) read to 84, unit-hit rank none  Failed Reason: a hit
at rank 14, below rank 5
R6-typescript-03 (6a)  Expected: packages/bench/memory/own-props.ts:21-24 in the read lines of a top-5 piece  Got: top 1 packages/bench/memory/own-props.ts:38-46 (describe) read to 46, unit-hit rank 1  Failed Reason: a 
hit at rank 14, below rank 5
R6-typescript-05 (6a)  Expected: packages/zod/src/v4/locales/th.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/checks.ts:435-455 (checks.$constructor callback) read to 455, unit-hit rank
none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-typescript-07 (6a)  Expected: packages/zod/src/v4/locales/nl.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:137-165 (anonymous) read to 165, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R6-typescript-08 (6a)  Expected: packages/excalidraw/renderer/staticSvgScene.ts:935-937 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/scene/export.ts:1145-1188 (exportToSvg) read to 1188, unit-hit 
rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-typescript-09 (6a)  Expected: packages/zod/src/v4/locales/ta.ts:55-62 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ckb.ts:52-96 (error) read to 95, unit-hit rank 9  Failed Reason: no 
top-50 piece's read lines overlap the answer
──────────────────────────────────────────────────────────────────────────────────── held-out (40), tsx: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────────
                                                              Case Report (held-out (40), tsx)                                                              
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                              ┃ 6-base ┃ 6a   ┃ Delta ┃ 6a span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-tsx-01 │ inside │ excalidraw/excalidraw-app/components/TopErrorBoundary.tsx:63-72                     │ FAIL   │ FAIL │ same  │ none                  │
│ R6-tsx-02 │ inside │ excalidraw/packages/excalidraw/tests/elementLocking.test.tsx:69-72                  │ FAIL   │ FAIL │ same  │ 42                    │
│ R6-tsx-03 │ past   │ excalidraw/packages/excalidraw/tests/dragCreate.test.tsx:519-529                    │ FAIL   │ FAIL │ same  │ 22                    │
│ R6-tsx-04 │ past   │ excalidraw/packages/element/tests/frame.test.tsx:114-114                            │ FAIL   │ FAIL │ same  │ 17                    │
│ R6-tsx-05 │ past   │ excalidraw/packages/excalidraw/tests/hostAbstraction.test.tsx:263-270               │ PASS   │ PASS │ same  │ 1                     │
│ R6-tsx-06 │ past   │ excalidraw/packages/excalidraw/actions/actionProperties.test.tsx:74-84              │ FAIL   │ FAIL │ same  │ 36                    │
│ R6-tsx-07 │ inside │ excalidraw/excalidraw-app/collab/Collab.tsx:173-176                                 │ PASS   │ PASS │ same  │ 2                     │
│ R6-tsx-08 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:619-620      │ PASS   │ PASS │ same  │ 2                     │
│ R6-tsx-09 │ inside │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:556-559              │ FAIL   │ FAIL │ same  │ none                  │
│ R6-tsx-10 │ inside │ excalidraw/packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 │ FAIL   │ FAIL │ same  │ none                  │
└───────────┴────────┴─────────────────────────────────────────────────────────────────────────────────────┴────────┴──────┴───────┴───────────────────────┘
  6a: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                          Scores (held-out (40), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                          
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     0 / 1 / 0.100 │   1 / 2 / 0.300 │   1 / 3 / 0.200 │       3 / 4 / 6 │     0 / 0 / 0.033 │   0 / 3 / 0.207 │   0 / 3 / 0.120 │       4 / 4 / 6 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6a     │     0 / 1 / 0.100 │   1 / 2 / 0.300 │   1 / 3 / 0.200 │       3 / 4 / 7 │     0 / 1 / 0.040 │   0 / 2 / 0.179 │   0 / 3 / 0.109 │       4 / 4 / 7 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXX..............  3/10  (30%)
  6a                   span-hit@5 all  XXXXXX..............  3/10  (30%)
──────────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), tsx): 6a strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────────
R6-tsx-01 (6a)  Expected: excalidraw-app/components/TopErrorBoundary.tsx:63-72 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionClipboard.tsx:59-107 (perform) read to 107, unit-hit rank 
none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-02 (6a)  Expected: packages/excalidraw/tests/elementLocking.test.tsx:69-72 in the read lines of a top-5 piece  Got: top 1 packages/element/src/dragElements.ts:155-184 (dragSelectedElements) read to 184, unit-hit 
rank none  Failed Reason: a hit at rank 42, below rank 5
R6-tsx-03 (6a)  Expected: packages/excalidraw/tests/dragCreate.test.tsx:519-529 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.textTool.ts:315-379 (AppTextTool) read to 379, unit-hit 
rank none  Failed Reason: a hit at rank 22, below rank 5
R6-tsx-04 (6a)  Expected: packages/element/tests/frame.test.tsx:114-114 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/wrap.test.tsx:690-726 (frames) read to 726, unit-hit rank 7  Failed Reason:
a hit at rank 17, below rank 5
R6-tsx-06 (6a)  Expected: packages/excalidraw/actions/actionProperties.test.tsx:74-84 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/stickyNotes.test.tsx:680-725 (sticky notes) read to 725, 
unit-hit rank none  Failed Reason: a hit at rank 36, below rank 5
R6-tsx-09 (6a)  Expected: packages/excalidraw/components/Stats/stats.test.tsx:556-559 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/ConvertElementTypePopup.tsx:161-194 
(ConvertElementTypePopup) read to 194, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-10 (6a)  Expected: packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:152-163 
(handleAiRepairClick) read to 163, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
────────────────────────────────────────────────────────────────────────────────────────────────── Totals and facts (6a) ───────────────────────────────────────────────────────────────────────────────────────────────────
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃        ┃ dev span-hit@5 run 1 / run ┃                ┃                          ┃ held-out span-hit@5 run 1  ┃                     ┃ held-out span              ┃                           ┃ seconds per query (not     ┃
┃ Arm    ┃ 2                          ┃ dev unit-hit@5 ┃ dev span recall@10/20/50 ┃ / run 2                    ┃ held-out unit-hit@5 ┃ recall@10/20/50            ┃ median top-5 tokens (dev) ┃ compared)                  ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ 6-base │ 88 / 88                    │ 91             │ 97 / 102 / 109           │ 19 / 19                    │ 21                  │ 24 / 29 / 32               │ 2024.0                    │ 0.849                      │
├────────┼────────────────────────────┼────────────────┼──────────────────────────┼────────────────────────────┼─────────────────────┼────────────────────────────┼───────────────────────────┼────────────────────────────┤
│ 6a     │ 93 / 93                    │ 91             │ 99 / 103 / 113           │ 20 / 20                    │ 21                  │ 24 / 29 / 32               │ 2029.5                    │ 2.198                      │
└────────┴────────────────────────────┴────────────────┴──────────────────────────┴────────────────────────────┴─────────────────────┴────────────────────────────┴───────────────────────────┴────────────────────────────┘
  facts run 1: {'chunks': 14396, 'with_header': 2551, 'stored': 14396, 'merged': 0}
  Repeat runs: stable (run 1 = run 2, seconds excluded)
                                                                      Keep rule (QAD19, sign-test bar p < 0.05)                                                                      
┏━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━┓
┃ Step ┃ dev flips run 1 (step hit, base miss / reverse) ┃ dev flips run 2 ┃ net flips ┃ sign test p ┃ languages won ┃ held-out hits step / base (run 1) ┃ held-out flips ┃ verdict ┃
┡━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━┩
│ 6a   │ 5 / 0                                           │ 5 / 0           │ 5         │ 0.062500    │ 2             │ 20 / 19                           │ 1 / 0          │ dropped │
└──────┴─────────────────────────────────────────────────┴─────────────────┴───────────┴─────────────┴───────────────┴───────────────────────────────────┴────────────────┴─────────┘
╭─────────────────────────────────────────────────────────────────────────────────────────────────────── Conclusion ───────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ Verdict: 6a: dev span-hit@5 93/120, held-out 20/40. Base 6-base: 88, held-out 19. QAD19: dropped                                                                                                                         │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## Step 6b (against 6-base)

Command: `.venv-app/bin/python shared/retrieval.py --print-r6 6b shared/data/runs/20261119-185340-p4-r6-6b 6-base shared/data/runs/20261119-181439-p4-r6-base 0.0167`, exit 0.

```
╭─────────────────────────────────────────────────────────────────────────────────────╮
│ P4 round 6, step 6b against 6-base                                                  │
│ one change: the stack's top 50 re-sorted by Xenova/ms-marco-MiniLM-L-6-v2 on 6-base │
│ 2 runs × 2 arms × (120 dev + 40 held-out queries); top 50 saved                     │
╰─────────────────────────────────────────────────────────────────────────────────────╯
  app HEAD 85d985a596b2; queries-r5.json sha256 c7f29ed7516489f3; queries-r6-heldout.json sha256 7a5aee2ba2132b67; chunks r4-chunks-line-windows+name.json sha256 f8868e262dbb769c; threads {'EMBED_THREADS': '8', 
'OMP_NUM_THREADS': '8'}; network_calls 0; gates passed
─────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), python: 30 queries, strict span-hit@5 ────────────────────────────────────────────────────────────────────────────────
                                             Case Report (dev set (120 frozen), python)                                             
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                             ┃ 6-base ┃ 6b   ┃ Delta       ┃ 6b span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-python-01 │ inside │ flask/src/flask/views.py:44-45                     │ PASS   │ PASS │ same        │ 3                     │
│ R4-python-02 │ inside │ requests/src/requests/models.py:196-197            │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-03 │ inside │ flask/src/flask/json/provider.py:38-39             │ PASS   │ FAIL │ REGRESSED ✗ │ 7                     │
│ R4-python-04 │ past   │ requests/docs/_themes/flask_theme_support.py:65-65 │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-05 │ inside │ flask/src/flask/wrappers.py:33-43                  │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-06 │ past   │ requests/src/requests/sessions.py:500-503          │ PASS   │ PASS │ same        │ 2                     │
│ R4-python-07 │ past   │ flask/src/flask/templating.py:108-120              │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-08 │ inside │ requests/src/requests/structures.py:27-36          │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-09 │ past   │ flask/src/flask/blueprints.py:94-95                │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-10 │ past   │ requests/src/requests/adapters.py:226-237          │ PASS   │ PASS │ same        │ 5                     │
│ R4-python-11 │ inside │ flask/src/flask/ctx.py:271-273                     │ PASS   │ PASS │ same        │ 4                     │
│ R4-python-12 │ inside │ requests/src/requests/adapters.py:661-663          │ FAIL   │ FAIL │ same        │ 9                     │
│ R4-python-13 │ inside │ flask/src/flask/sansio/app.py:622-628              │ PASS   │ PASS │ same        │ 3                     │
│ R4-python-14 │ past   │ requests/src/requests/models.py:812-816            │ FAIL   │ FAIL │ same        │ none                  │
│ R4-python-15 │ past   │ flask/src/flask/sansio/scaffold.py:110-126         │ PASS   │ PASS │ same        │ 2                     │
│ R4-python-16 │ past   │ requests/src/requests/help.py:115-123              │ PASS   │ PASS │ same        │ 2                     │
│ R4-python-17 │ past   │ flask/src/flask/json/provider.py:176-179           │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-18 │ past   │ requests/src/requests/auth.py:190-197              │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-19 │ inside │ flask/src/flask/helpers.py:440-444                 │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-20 │ inside │ requests/src/requests/sessions.py:211-214          │ PASS   │ PASS │ same        │ 1                     │
│ R5-python-01 │ past   │ flask/src/flask/cli.py:191-192                     │ FAIL   │ PASS │ FIXED ✓     │ 2                     │
│ R5-python-02 │ inside │ requests/src/requests/models.py:958-959            │ FAIL   │ PASS │ FIXED ✓     │ 3                     │
│ R5-python-03 │ inside │ flask/src/flask/testing.py:130-133                 │ PASS   │ PASS │ same        │ 1                     │
│ R5-python-04 │ past   │ requests/src/requests/cookies.py:89-93             │ FAIL   │ PASS │ FIXED ✓     │ 3                     │
│ R5-python-05 │ past   │ flask/src/flask/sansio/blueprints.py:98-102        │ PASS   │ PASS │ same        │ 2                     │
│ R5-python-06 │ past   │ requests/src/requests/adapters.py:360-363          │ PASS   │ PASS │ same        │ 1                     │
│ R5-python-07 │ past   │ flask/src/flask/sessions.py:162-169                │ PASS   │ PASS │ same        │ 2                     │
│ R5-python-08 │ inside │ requests/src/requests/models.py:293-295            │ PASS   │ PASS │ same        │ 3                     │
│ R5-python-09 │ inside │ flask/src/flask/config.py:69-73                    │ PASS   │ PASS │ same        │ 1                     │
│ R5-python-10 │ inside │ requests/tests/testserver/server.py:61-65          │ PASS   │ PASS │ same        │ 1                     │
└──────────────┴────────┴────────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6b: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 3
                                       Scores (dev set (120 frozen), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     8 / 13 / 0.665 │   3 / 12 / 0.437 │ 11 / 25 / 0.551 │    27 / 28 / 29 │     8 / 13 / 0.676 │   9 / 12 / 0.697 │ 17 / 25 / 0.686 │    28 / 30 / 30 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6b     │     8 / 13 / 0.656 │   6 / 14 / 0.636 │ 14 / 27 / 0.646 │    29 / 29 / 29 │     9 / 13 / 0.693 │   6 / 13 / 0.586 │ 15 / 26 / 0.639 │    28 / 29 / 30 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
  6b                   span-hit@5 all  XXXXXXXXXXXXXXXXXX..  27/30  (90%)
─────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), python): 6b strict span-hit@5 misses ────────────────────────────────────────────────────────────────────────
R4-python-03 (6b)  Expected: src/flask/json/provider.py:38-39 in the read lines of a top-5 piece  Got: top 1 src/flask/json/__init__.py:138-170 (jsonify) read to 170, unit-hit rank 7  Failed Reason: a hit at rank 7, 
below rank 5
R4-python-12 (6b)  Expected: src/requests/adapters.py:661-663 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:440-453 (build_connection_pool_key_attributes) read to 453, unit-hit rank none  Failed
Reason: a hit at rank 9, below rank 5
R4-python-14 (6b)  Expected: src/requests/models.py:812-816 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:239-267 (init_poolmanager) read to 267, unit-hit rank 5  Failed Reason: no top-50 
piece's read lines overlap the answer
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), javascript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                                Case Report (dev set (120 frozen), javascript)                                                 
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                    ┃ 6-base ┃ 6b   ┃ Delta       ┃ 6b span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-javascript-01 │ past   │ chartjs/src/scales/scale.time.js:273-277                  │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-02 │ inside │ excalidraw/scripts/release.js:53-59                       │ PASS   │ PASS │ same        │ 2                     │
│ R4-javascript-03 │ inside │ chartjs/src/core/core.scale.js:174-177                    │ FAIL   │ FAIL │ same        │ none                  │
│ R4-javascript-04 │ past   │ excalidraw/scripts/woff2/woff2-vite-plugins.js:77-92      │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-05 │ past   │ chartjs/src/scales/scale.timeseries.js:92-98              │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-06 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:156-159 │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:352-357          │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-08 │ inside │ excalidraw/scripts/woff2/woff2-vite-plugins.js:16-18      │ PASS   │ FAIL │ REGRESSED ✗ │ 34                    │
│ R4-javascript-09 │ past   │ chartjs/src/plugins/plugin.tooltip.js:926-932             │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-10 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:84-91   │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-11 │ inside │ chartjs/src/controllers/controller.bar.js:579-587         │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-12 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:103-111 │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-13 │ inside │ chartjs/src/core/core.controller.js:126-132               │ PASS   │ PASS │ same        │ 2                     │
│ R4-javascript-14 │ inside │ chartjs/src/elements/element.bar.js:148-154               │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-15 │ inside │ chartjs/src/plugins/plugin.decimation.js:220-234          │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-16 │ inside │ chartjs/src/core/core.scale.js:185-197                    │ FAIL   │ FAIL │ same        │ none                  │
│ R4-javascript-17 │ past   │ chartjs/src/core/core.layouts.js:392-403                  │ FAIL   │ FAIL │ same        │ 14                    │
│ R4-javascript-18 │ past   │ chartjs/src/controllers/controller.doughnut.js:100-118    │ PASS   │ PASS │ same        │ 3                     │
│ R4-javascript-19 │ inside │ chartjs/src/core/core.controller.js:136-137               │ PASS   │ PASS │ same        │ 3                     │
│ R4-javascript-20 │ past   │ chartjs/src/elements/element.line.js:333-342              │ PASS   │ PASS │ same        │ 1                     │
│ R5-javascript-01 │ inside │ chartjs/src/plugins/plugin.tooltip.js:811-814             │ PASS   │ PASS │ same        │ 1                     │
│ R5-javascript-02 │ past   │ chartjs/src/plugins/plugin.decimation.js:276-277          │ PASS   │ PASS │ same        │ 2                     │
│ R5-javascript-03 │ past   │ chartjs/src/plugins/plugin.decimation.js:137-142          │ PASS   │ PASS │ same        │ 1                     │
│ R5-javascript-04 │ inside │ chartjs/src/core/core.animation.js:67-72                  │ FAIL   │ FAIL │ same        │ 16                    │
│ R5-javascript-05 │ inside │ chartjs/src/plugins/plugin.legend.js:305-308              │ PASS   │ FAIL │ REGRESSED ✗ │ 8                     │
│ R5-javascript-06 │ past   │ chartjs/src/core/core.controller.js:376-379               │ FAIL   │ FAIL │ same        │ 7                     │
│ R5-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:79-84            │ PASS   │ FAIL │ REGRESSED ✗ │ 7                     │
│ R5-javascript-08 │ past   │ chartjs/src/plugins/plugin.tooltip.js:536-543             │ PASS   │ PASS │ same        │ 3                     │
│ R5-javascript-09 │ past   │ chartjs/src/core/core.scale.js:680-682                    │ PASS   │ PASS │ same        │ 1                     │
│ R5-javascript-10 │ inside │ chartjs/src/core/core.scale.js:710-717                    │ PASS   │ PASS │ same        │ 1                     │
└──────────────────┴────────┴───────────────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6b: regressions (before PASS → after FAIL) 3, fixes (before FAIL → after PASS) 0
                                     Scores (dev set (120 frozen), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     9 / 12 / 0.700 │   9 / 13 / 0.744 │ 18 / 25 / 0.722 │    26 / 28 / 28 │     7 / 11 / 0.590 │   3 / 12 / 0.495 │ 10 / 23 / 0.542 │    27 / 28 / 29 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6b     │      6 / 9 / 0.507 │  10 / 13 / 0.754 │ 16 / 22 / 0.630 │    25 / 27 / 28 │     5 / 10 / 0.455 │   7 / 13 / 0.633 │ 12 / 23 / 0.544 │    25 / 27 / 29 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
  6b                   span-hit@5 all  XXXXXXXXXXXXXXX.....  22/30  (73%)
───────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), javascript): 6b strict span-hit@5 misses ──────────────────────────────────────────────────────────────────────
R4-javascript-03 (6b)  Expected: src/core/core.scale.js:174-177 in the read lines of a top-5 piece  Got: top 1 src/core/core.config.js:40-53 (determineAxis) read to 53, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R4-javascript-08 (6b)  Expected: scripts/woff2/woff2-vite-plugins.js:16-18 in the read lines of a top-5 piece  Got: top 1 scripts/buildBase.js:44-50 (anonymous) read to 50, unit-hit rank none  Failed Reason: a hit at 
rank 34, below rank 5
R4-javascript-16 (6b)  Expected: src/core/core.scale.js:185-197 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:345-378 (update) read to 378, unit-hit rank none  Failed Reason: no top-50 piece's 
read lines overlap the answer
R4-javascript-17 (6b)  Expected: src/core/core.layouts.js:392-403 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:345-378 (update) read to 378, unit-hit rank 1  Failed Reason: a hit at rank 14, 
below rank 5
R5-javascript-04 (6b)  Expected: src/core/core.animation.js:67-72 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:1032-1042 (anonymous) read to 1042, unit-hit rank none  Failed Reason: a hit at
rank 16, below rank 5
R5-javascript-05 (6b)  Expected: src/plugins/plugin.legend.js:305-308 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.legend.js:324-375 (_draw) read to 375, unit-hit rank 1  Failed Reason: a hit at rank
8, below rank 5
R5-javascript-06 (6b)  Expected: src/core/core.controller.js:376-379 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:509-571 (Chart) read to 571, unit-hit rank none  Failed Reason: a hit at 
rank 7, below rank 5
R5-javascript-07 (6b)  Expected: src/scales/scale.radialLinear.js:79-84 in the read lines of a top-5 piece  Got: top 1 src/scales/scale.radialLinear.js:429-477 (RadialLinearScale) read to 477, unit-hit rank 5  Failed 
Reason: a hit at rank 7, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), typescript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                                     Case Report (dev set (120 frozen), typescript)                                                     
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                             ┃ 6-base ┃ 6b   ┃ Delta       ┃ 6b span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-typescript-01 │ past   │ chartjs/src/helpers/helpers.config.ts:98-106                       │ PASS   │ PASS │ same        │ 5                     │
│ R4-typescript-02 │ inside │ excalidraw/packages/excalidraw/components/App.duplicate.ts:292-304 │ PASS   │ FAIL │ REGRESSED ✗ │ 9                     │
│ R4-typescript-03 │ inside │ zod/packages/tsc/generate.ts:66-67                                 │ PASS   │ FAIL │ REGRESSED ✗ │ 7                     │
│ R4-typescript-04 │ inside │ chartjs/src/helpers/helpers.config.ts:138-145                      │ PASS   │ PASS │ same        │ 1                     │
│ R4-typescript-05 │ past   │ excalidraw/packages/element/src/dragElements.ts:99-104             │ PASS   │ PASS │ same        │ 1                     │
│ R4-typescript-06 │ inside │ zod/packages/zod/src/v4/core/registries.ts:37-41                   │ FAIL   │ FAIL │ same        │ 9                     │
│ R4-typescript-07 │ past   │ chartjs/src/elements/element.arc.ts:448-464                        │ PASS   │ PASS │ same        │ 1                     │
│ R4-typescript-08 │ inside │ excalidraw/packages/element/src/transform.ts:692-701               │ PASS   │ PASS │ same        │ 1                     │
│ R4-typescript-09 │ past   │ zod/packages/bench/init.ts:15-19                                   │ FAIL   │ FAIL │ same        │ none                  │
│ R4-typescript-10 │ past   │ chartjs/src/helpers/helpers.canvas.ts:237-243                      │ FAIL   │ FAIL │ same        │ 12                    │
│ R4-typescript-11 │ past   │ excalidraw/packages/excalidraw/components/App.flowchart.ts:165-165 │ PASS   │ PASS │ same        │ 2                     │
│ R4-typescript-12 │ inside │ zod/packages/zod/src/v4/locales/sv.ts:6-12                         │ PASS   │ PASS │ same        │ 2                     │
│ R4-typescript-13 │ past   │ chartjs/src/core/core.adapters.ts:57-62                            │ PASS   │ PASS │ same        │ 1                     │
│ R4-typescript-14 │ past   │ excalidraw/packages/element/src/arrows/focus.ts:499-501            │ FAIL   │ FAIL │ same        │ 18                    │
│ R4-typescript-15 │ inside │ zod/packages/zod/src/v4/core/json-schema-processors.ts:430-437     │ PASS   │ PASS │ same        │ 4                     │
│ R4-typescript-16 │ past   │ chartjs/src/elements/element.arc.ts:183-189                        │ PASS   │ PASS │ same        │ 2                     │
│ R4-typescript-17 │ inside │ excalidraw/packages/excalidraw/scene/export.ts:367-377             │ PASS   │ PASS │ same        │ 1                     │
│ R4-typescript-18 │ inside │ zod/packages/zod/src/v4/locales/km.ts:6-12                         │ FAIL   │ FAIL │ same        │ none                  │
│ R4-typescript-19 │ past   │ chartjs/src/helpers/helpers.extras.ts:129-131                      │ PASS   │ FAIL │ REGRESSED ✗ │ 9                     │
│ R4-typescript-20 │ inside │ excalidraw/packages/excalidraw/snapping.ts:932-940                 │ FAIL   │ PASS │ FIXED ✓     │ 2                     │
│ R5-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/eo.ts:70-72                        │ FAIL   │ FAIL │ same        │ none                  │
│ R5-typescript-02 │ inside │ chartjs/src/elements/element.arc.ts:17-21                          │ FAIL   │ PASS │ FIXED ✓     │ 3                     │
│ R5-typescript-03 │ inside │ excalidraw/packages/excalidraw/components/App.wheel.ts:43-50       │ PASS   │ PASS │ same        │ 1                     │
│ R5-typescript-04 │ inside │ zod/packages/zod/src/v4/locales/ja.ts:6-12                         │ PASS   │ PASS │ same        │ 2                     │
│ R5-typescript-05 │ past   │ excalidraw/packages/element/src/duplicate.ts:559-564               │ FAIL   │ FAIL │ same        │ 12                    │
│ R5-typescript-06 │ inside │ excalidraw/packages/excalidraw/components/App.selection.ts:568-573 │ PASS   │ PASS │ same        │ 2                     │
│ R5-typescript-07 │ past   │ zod/packages/zod/src/v4/locales/gu.ts:105-109                      │ FAIL   │ FAIL │ same        │ none                  │
│ R5-typescript-08 │ inside │ chartjs/src/elements/element.point.ts:62-65                        │ FAIL   │ FAIL │ same        │ 31                    │
│ R5-typescript-09 │ past   │ excalidraw/packages/excalidraw/actions/actionStyles.ts:162-170     │ PASS   │ FAIL │ REGRESSED ✗ │ 8                     │
│ R5-typescript-10 │ past   │ zod/packages/zod/src/v4/locales/fr.ts:69-69                        │ FAIL   │ FAIL │ same        │ none                  │
└──────────────────┴────────┴────────────────────────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6b: regressions (before PASS → after FAIL) 4, fixes (before FAIL → after PASS) 2
                                     Scores (dev set (120 frozen), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     5 / 10 / 0.515 │    4 / 8 / 0.391 │  9 / 18 / 0.453 │    22 / 24 / 25 │      6 / 9 / 0.528 │    4 / 8 / 0.401 │ 10 / 17 / 0.464 │    22 / 25 / 25 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6b     │     4 / 10 / 0.463 │    3 / 6 / 0.296 │  7 / 16 / 0.379 │    21 / 24 / 25 │     4 / 10 / 0.456 │    2 / 8 / 0.271 │  6 / 18 / 0.363 │    20 / 24 / 25 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXX........  18/30  (60%)
  6b                   span-hit@5 all  XXXXXXXXXXX.........  16/30  (53%)
───────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), typescript): 6b strict span-hit@5 misses ──────────────────────────────────────────────────────────────────────
R4-typescript-02 (6b)  Expected: packages/excalidraw/components/App.duplicate.ts:292-304 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/scene/Renderer.ts:42-107 (Renderer) read to 107, unit-hit rank 
none  Failed Reason: a hit at rank 9, below rank 5
R4-typescript-03 (6b)  Expected: packages/tsc/generate.ts:66-67 in the read lines of a top-5 piece  Got: top 1 packages/bench/metabench.ts:148-198 (BenchmarkJS) read to 198, unit-hit rank 7  Failed Reason: a hit at rank 
7, below rank 5
R4-typescript-06 (6b)  Expected: packages/zod/src/v4/core/registries.ts:37-41 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:695-718 (finalize) read to 718, unit-hit rank 9  
Failed Reason: a hit at rank 9, below rank 5
R4-typescript-09 (6b)  Expected: packages/bench/init.ts:15-19 in the read lines of a top-5 piece  Got: top 1 packages/bench/metabench.ts:80-128 (Tinybench) read to 128, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R4-typescript-10 (6b)  Expected: src/helpers/helpers.canvas.ts:237-243 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.canvas.ts:149-154 (DrawPointOptions) read to 154, unit-hit rank 3  Failed Reason: 
a hit at rank 12, below rank 5
R4-typescript-14 (6b)  Expected: packages/element/src/arrows/focus.ts:499-501 in the read lines of a top-5 piece  Got: top 1 packages/element/src/arrows/focus.ts:271-340 (anonymous) read to 340, unit-hit rank none  
Failed Reason: a hit at rank 18, below rank 5
R4-typescript-18 (6b)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:5-29 (anonymous) read to 29, unit-hit rank none  Failed Reason: no 
top-50 piece's read lines overlap the answer
R4-typescript-19 (6b)  Expected: src/helpers/helpers.extras.ts:129-131 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.decimation.js:82-122 (minMaxDecimation) read to 122, unit-hit rank 3  Failed 
Reason: a hit at rank 9, below rank 5
R5-typescript-01 (6b)  Expected: packages/zod/src/v4/locales/eo.ts:70-72 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ca.ts:50-84 (anonymous) read to 83, unit-hit rank none  Failed Reason: 
no top-50 piece's read lines overlap the answer
R5-typescript-05 (6b)  Expected: packages/element/src/duplicate.ts:559-564 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.duplicate.ts:56-109 (AppDuplicate) read to 109, unit-hit rank 
none  Failed Reason: a hit at rank 12, below rank 5
R5-typescript-07 (6b)  Expected: packages/zod/src/v4/locales/gu.ts:105-109 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/errors.ts:89-96 ($ZodIssueInvalidUnionNoMatch) read to 96, unit-hit rank 
none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-typescript-08 (6b)  Expected: src/elements/element.point.ts:62-65 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.segment.js:157-189 (findStartAndEnd) read to 189, unit-hit rank none  Failed Reason:
a hit at rank 31, below rank 5
R5-typescript-09 (6b)  Expected: packages/excalidraw/actions/actionStyles.ts:162-170 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/stickyNotes.test.tsx:227-262 (anonymous) read to 262, unit-hit
rank none  Failed Reason: a hit at rank 8, below rank 5
R5-typescript-10 (6b)  Expected: packages/zod/src/v4/locales/fr.ts:69-69 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:5-29 (anonymous) read to 29, unit-hit rank none  Failed Reason: no
top-50 piece's read lines overlap the answer
───────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), tsx: 30 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                           Case Report (dev set (120 frozen), tsx)                                                           
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                         ┃ 6-base ┃ 6b   ┃ Delta       ┃ 6b span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-tsx-01 │ past   │ excalidraw/packages/excalidraw/tests/pixelSnap.test.tsx:248-254                │ PASS   │ PASS │ same        │ 3                     │
│ R4-tsx-02 │ past   │ zod/packages/docs/components/platinum.tsx:41-47                                │ PASS   │ PASS │ same        │ 2                     │
│ R4-tsx-03 │ past   │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:224-237         │ PASS   │ PASS │ same        │ 4                     │
│ R4-tsx-04 │ inside │ zod/packages/docs/components/github-star-pill.tsx:4-6                          │ FAIL   │ FAIL │ same        │ 15                    │
│ R4-tsx-05 │ inside │ excalidraw/packages/excalidraw/tests/fitToContent.test.tsx:276-280             │ PASS   │ PASS │ same        │ 1                     │
│ R4-tsx-06 │ inside │ zod/packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32                         │ PASS   │ PASS │ same        │ 3                     │
│ R4-tsx-07 │ past   │ excalidraw/packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109  │ FAIL   │ FAIL │ same        │ 32                    │
│ R4-tsx-08 │ past   │ zod/packages/docs/app/og.png/route.tsx:81-89                                   │ PASS   │ PASS │ same        │ 1                     │
│ R4-tsx-09 │ inside │ excalidraw/packages/excalidraw/tests/flip.test.tsx:860-872                     │ FAIL   │ FAIL │ same        │ 27                    │
│ R4-tsx-10 │ inside │ zod/packages/docs/app/blog//page.tsx:45-50                                     │ FAIL   │ FAIL │ same        │ 37                    │
│ R4-tsx-11 │ inside │ excalidraw/packages/excalidraw/tests/onDuplicate.test.tsx:154-162              │ PASS   │ PASS │ same        │ 1                     │
│ R4-tsx-12 │ inside │ zod/packages/docs/components/silver.tsx:29-34                                  │ PASS   │ PASS │ same        │ 1                     │
│ R4-tsx-13 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 │ FAIL   │ PASS │ FIXED ✓     │ 2                     │
│ R4-tsx-14 │ past   │ zod/packages/docs/components/blog-toc.tsx:76-78                                │ FAIL   │ FAIL │ same        │ 29                    │
│ R4-tsx-15 │ past   │ excalidraw/packages/element/tests/resize.test.tsx:1349-1355                    │ FAIL   │ FAIL │ same        │ 31                    │
│ R4-tsx-16 │ inside │ zod/packages/docs/app/blog/page.tsx:8-10                                       │ PASS   │ PASS │ same        │ 1                     │
│ R4-tsx-17 │ past   │ excalidraw/packages/excalidraw/tests/search.test.tsx:89-94                     │ PASS   │ PASS │ same        │ 2                     │
│ R4-tsx-18 │ inside │ zod/packages/docs/components/blog-toc.tsx:50-53                                │ PASS   │ PASS │ same        │ 1                     │
│ R4-tsx-19 │ past   │ excalidraw/excalidraw-app/ExcalidrawPlusIframeExport.tsx:147-150               │ PASS   │ PASS │ same        │ 3                     │
│ R4-tsx-20 │ inside │ zod/packages/docs/components/bronze.tsx:3-8                                    │ PASS   │ PASS │ same        │ 1                     │
│ R5-tsx-01 │ past   │ excalidraw/packages/excalidraw/actions/actionDeleteSelected.tsx:311-316        │ FAIL   │ FAIL │ same        │ none                  │
│ R5-tsx-02 │ past   │ zod/packages/docs/components/gold.tsx:46-53                                    │ PASS   │ PASS │ same        │ 3                     │
│ R5-tsx-03 │ inside │ excalidraw/packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159      │ FAIL   │ FAIL │ same        │ none                  │
│ R5-tsx-04 │ past   │ excalidraw/packages/excalidraw/tests/excalidraw.test.tsx:476-488               │ PASS   │ PASS │ same        │ 1                     │
│ R5-tsx-05 │ past   │ excalidraw/packages/excalidraw/components/Sidebar/Sidebar.test.tsx:128-139     │ PASS   │ PASS │ same        │ 5                     │
│ R5-tsx-06 │ inside │ excalidraw/packages/excalidraw/components/FilledButton.tsx:61-65               │ PASS   │ FAIL │ REGRESSED ✗ │ 11                    │
│ R5-tsx-07 │ inside │ excalidraw/packages/excalidraw/tests/stickyNotes.test.tsx:804-809              │ PASS   │ PASS │ same        │ 1                     │
│ R5-tsx-08 │ inside │ excalidraw/excalidraw-app/share/ShareDialog.tsx:202-205                        │ PASS   │ FAIL │ REGRESSED ✗ │ 7                     │
│ R5-tsx-09 │ past   │ excalidraw/packages/excalidraw/actions/actionFlip.test.tsx:156-158             │ FAIL   │ FAIL │ same        │ none                  │
│ R5-tsx-10 │ inside │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:661-664 │ PASS   │ PASS │ same        │ 1                     │
└───────────┴────────┴────────────────────────────────────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6b: regressions (before PASS → after FAIL) 2, fixes (before FAIL → after PASS) 1
                                        Scores (dev set (120 frozen), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     8 / 11 / 0.622 │    5 / 9 / 0.431 │ 13 / 20 / 0.527 │    22 / 22 / 27 │     8 / 13 / 0.680 │   6 / 13 / 0.551 │ 14 / 26 / 0.616 │    27 / 28 / 29 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6b     │      8 / 9 / 0.565 │   2 / 10 / 0.330 │ 10 / 19 / 0.448 │    20 / 22 / 27 │     7 / 12 / 0.621 │   9 / 12 / 0.673 │ 16 / 24 / 0.647 │    27 / 28 / 29 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXX.......  20/30  (66%)
  6b                   span-hit@5 all  XXXXXXXXXXXXX.......  19/30  (63%)
───────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), tsx): 6b strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R4-tsx-04 (6b)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/github-star-pill.tsx:8-10 (GitHubMark) read to 10, unit-hit rank 1  
Failed Reason: a hit at rank 15, below rank 5
R4-tsx-07 (6b)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:153-211 (anonymous) 
read to 206, unit-hit rank 1  Failed Reason: a hit at rank 32, below rank 5
R4-tsx-09 (6b)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/flip.test.tsx:506-546 (anonymous) read to 546, unit-hit rank none  Failed
Reason: a hit at rank 27, below rank 5
R4-tsx-10 (6b)  Expected: packages/docs/app/blog//page.tsx:45-50 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/blog-toc.tsx:25-57 (BlogToc) read to 57, unit-hit rank 2  Failed Reason: a hit at 
rank 37, below rank 5
R4-tsx-14 (6b)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/memoizer.ts:295-329 (attach) read to 329, unit-hit rank 6  Failed Reason: a 
hit at rank 29, below rank 5
R4-tsx-15 (6b)  Expected: packages/element/tests/resize.test.tsx:1349-1355 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/resize.test.tsx:1282-1333 (anonymous) read to 1333, unit-hit rank 1  Failed
Reason: a hit at rank 31, below rank 5
R5-tsx-01 (6b)  Expected: packages/excalidraw/actions/actionDeleteSelected.tsx:311-316 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.selection.ts:498-504 (SelectionChangeOptions) read 
to 504, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-tsx-03 (6b)  Expected: packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159 in the read lines of a top-5 piece  Got: top 1 excalidraw-app/App.tsx:1035-1044 (anonymous) read to 1044, unit-hit rank 3  Failed 
Reason: no top-50 piece's read lines overlap the answer
R5-tsx-06 (6b)  Expected: packages/excalidraw/components/FilledButton.tsx:61-65 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/FontPicker/FontPicker.test.tsx:77-122 (anonymous) read to 120,
unit-hit rank none  Failed Reason: a hit at rank 11, below rank 5
R5-tsx-08 (6b)  Expected: excalidraw-app/share/ShareDialog.tsx:202-205 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TopPicksDnD/topPicksDnD.tsx:480-540 (anonymous) read to 538, unit-hit 
rank 7  Failed Reason: a hit at rank 7, below rank 5
R5-tsx-09 (6b)  Expected: packages/excalidraw/actions/actionFlip.test.tsx:156-158 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionFlip.test.tsx:83-128 (anonymous) read to 128, unit-hit 
rank 1  Failed Reason: no top-50 piece's read lines overlap the answer
─────────────────────────────────────────────────────────────────────────────────── held-out (40), python: 10 queries, strict span-hit@5 ───────────────────────────────────────────────────────────────────────────────────
                                           Case Report (held-out (40), python)                                            
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                       ┃ 6-base ┃ 6b   ┃ Delta   ┃ 6b span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-python-01 │ inside │ flask/src/flask/debughelpers.py:163-169      │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-02 │ past   │ requests/src/requests/models.py:544-546      │ FAIL   │ PASS │ FIXED ✓ │ 5                     │
│ R6-python-03 │ inside │ flask/src/flask/testing.py:59-63             │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-04 │ inside │ requests/src/requests/auth.py:169-170        │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-05 │ inside │ flask/src/flask/json/tag.py:278-280          │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-06 │ past   │ requests/src/requests/cookies.py:259-265     │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-07 │ inside │ flask/src/flask/sansio/blueprints.py:306-314 │ FAIL   │ PASS │ FIXED ✓ │ 2                     │
│ R6-python-08 │ past   │ requests/src/requests/adapters.py:448-453    │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-09 │ past   │ flask/src/flask/sessions.py:352-365          │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-10 │ past   │ requests/src/requests/utils.py:214-223       │ PASS   │ PASS │ same    │ 1                     │
└──────────────┴────────┴──────────────────────────────────────────────┴────────┴──────┴─────────┴───────────────────────┘
  6b: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 2
                                        Scores (held-out (40), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     2 / 4 / 0.535 │   1 / 4 / 0.500 │   3 / 8 / 0.518 │     9 / 10 / 10 │     2 / 3 / 0.529 │   2 / 4 / 0.533 │   4 / 7 / 0.531 │     9 / 10 / 10 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6b     │     4 / 5 / 0.900 │   4 / 5 / 0.840 │  8 / 10 / 0.870 │    10 / 10 / 10 │     3 / 4 / 0.692 │   3 / 5 / 0.707 │   6 / 9 / 0.699 │    10 / 10 / 10 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXX....  8/10  (80%)
  6b                   span-hit@5 all  XXXXXXXXXXXXXXXXXXXX  10/10  (100%)
───────────────────────────────────────────────────────────────────────────────── held-out (40), javascript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                Case Report (held-out (40), javascript)                                                
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                            ┃ 6-base ┃ 6b   ┃ Delta       ┃ 6b span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-javascript-01 │ past   │ chartjs/src/core/core.defaults.js:130-140         │ FAIL   │ PASS │ FIXED ✓     │ 1                     │
│ R6-javascript-02 │ inside │ chartjs/src/core/core.controller.js:490-492       │ FAIL   │ PASS │ FIXED ✓     │ 3                     │
│ R6-javascript-03 │ past   │ chartjs/src/core/core.scale.js:1196-1202          │ PASS   │ FAIL │ REGRESSED ✗ │ 6                     │
│ R6-javascript-04 │ inside │ chartjs/src/plugins/plugin.title.js:35-38         │ FAIL   │ FAIL │ same        │ none                  │
│ R6-javascript-05 │ inside │ chartjs/src/core/core.animator.js:81-84           │ PASS   │ PASS │ same        │ 1                     │
│ R6-javascript-06 │ inside │ chartjs/src/plugins/plugin.tooltip.js:173-174     │ PASS   │ PASS │ same        │ 3                     │
│ R6-javascript-07 │ past   │ chartjs/src/controllers/controller.bar.js:345-350 │ PASS   │ PASS │ same        │ 1                     │
│ R6-javascript-08 │ past   │ chartjs/src/core/core.config.js:106-110           │ PASS   │ PASS │ same        │ 1                     │
│ R6-javascript-09 │ past   │ chartjs/src/core/core.scale.js:860-869            │ FAIL   │ FAIL │ same        │ 8                     │
│ R6-javascript-10 │ inside │ chartjs/src/core/core.scale.js:609-611            │ FAIL   │ FAIL │ same        │ 7                     │
└──────────────────┴────────┴───────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6b: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 2
                                      Scores (held-out (40), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     1 / 2 / 0.325 │   3 / 3 / 0.629 │   4 / 5 / 0.477 │       8 / 9 / 9 │     0 / 2 / 0.160 │   2 / 4 / 0.600 │   2 / 6 / 0.380 │       8 / 9 / 9 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6b     │     1 / 3 / 0.362 │   3 / 3 / 0.658 │   4 / 6 / 0.510 │       9 / 9 / 9 │     1 / 2 / 0.304 │   4 / 5 / 0.850 │   5 / 7 / 0.577 │       9 / 9 / 9 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXX..........  5/10  (50%)
  6b                   span-hit@5 all  XXXXXXXXXXXX........  6/10  (60%)
───────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), javascript): 6b strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R6-javascript-03 (6b)  Expected: src/core/core.scale.js:1196-1202 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:1147-1183 (_computeLabelItems) read to 1183, unit-hit rank 1  Failed Reason: a hit 
at rank 6, below rank 5
R6-javascript-04 (6b)  Expected: src/plugins/plugin.title.js:35-38 in the read lines of a top-5 piece  Got: top 1 src/platform/platform.dom.js:213-224 (entries) read to 224, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R6-javascript-09 (6b)  Expected: src/core/core.scale.js:860-869 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:665-706 (Scale) read to 705, unit-hit rank 4  Failed Reason: a hit at rank 8, below 
rank 5
R6-javascript-10 (6b)  Expected: src/core/core.scale.js:609-611 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:634-673 (fit) read to 673, unit-hit rank 7  Failed Reason: a hit at rank 7, below rank
5
───────────────────────────────────────────────────────────────────────────────── held-out (40), typescript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                        Case Report (held-out (40), typescript)                                                        
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                            ┃ 6-base ┃ 6b   ┃ Delta       ┃ 6b span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/ms.ts:55-60                       │ FAIL   │ FAIL │ same        │ 9                     │
│ R6-typescript-02 │ past   │ excalidraw/packages/common/debug.ts:84-94                         │ FAIL   │ PASS │ FIXED ✓     │ 2                     │
│ R6-typescript-03 │ inside │ zod/packages/bench/memory/own-props.ts:21-24                      │ FAIL   │ FAIL │ same        │ 15                    │
│ R6-typescript-04 │ inside │ excalidraw/packages/excalidraw/charts/charts.helpers.ts:340-343   │ PASS   │ PASS │ same        │ 1                     │
│ R6-typescript-05 │ inside │ zod/packages/zod/src/v4/locales/th.ts:79-79                       │ FAIL   │ FAIL │ same        │ 26                    │
│ R6-typescript-06 │ past   │ excalidraw/packages/excalidraw/animatedTrail.ts:98-106            │ PASS   │ FAIL │ REGRESSED ✗ │ 13                    │
│ R6-typescript-07 │ inside │ zod/packages/zod/src/v4/locales/nl.ts:79-79                       │ FAIL   │ FAIL │ same        │ none                  │
│ R6-typescript-08 │ past   │ excalidraw/packages/excalidraw/renderer/staticSvgScene.ts:935-937 │ FAIL   │ FAIL │ same        │ none                  │
│ R6-typescript-09 │ past   │ zod/packages/zod/src/v4/locales/ta.ts:55-62                       │ FAIL   │ FAIL │ same        │ none                  │
│ R6-typescript-10 │ inside │ excalidraw/packages/element/src/embeddable.ts:218-218             │ PASS   │ PASS │ same        │ 5                     │
└──────────────────┴────────┴───────────────────────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6b: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 1
                                      Scores (held-out (40), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     2 / 2 / 0.400 │   0 / 1 / 0.095 │   2 / 3 / 0.248 │       4 / 6 / 7 │     2 / 3 / 0.467 │   0 / 2 / 0.195 │   2 / 5 / 0.331 │       6 / 7 / 8 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6b     │     1 / 2 / 0.240 │   0 / 1 / 0.122 │   1 / 3 / 0.181 │       4 / 6 / 7 │     0 / 3 / 0.180 │   0 / 1 / 0.106 │   0 / 4 / 0.143 │       6 / 6 / 8 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXX..............  3/10  (30%)
  6b                   span-hit@5 all  XXXXXX..............  3/10  (30%)
───────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), typescript): 6b strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R6-typescript-01 (6b)  Expected: packages/zod/src/v4/locales/ms.ts:55-60 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/kn.ts:57-92 (anonymous) read to 92, unit-hit rank 9  Failed Reason: a 
hit at rank 9, below rank 5
R6-typescript-03 (6b)  Expected: packages/bench/memory/own-props.ts:21-24 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/json-schema-processors.ts:650-674 (rewriteKeyNames) read to 674, unit-hit 
rank 5  Failed Reason: a hit at rank 15, below rank 5
R6-typescript-05 (6b)  Expected: packages/zod/src/v4/locales/th.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/checks.ts:440-454 (anonymous) read to 454, unit-hit rank none  Failed 
Reason: a hit at rank 26, below rank 5
R6-typescript-06 (6b)  Expected: packages/excalidraw/animatedTrail.ts:98-106 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.drawshape.ts:40-94 (AppDrawShape) read to 94, unit-hit rank 6
Failed Reason: a hit at rank 13, below rank 5
R6-typescript-07 (6b)  Expected: packages/zod/src/v4/locales/nl.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:137-165 (anonymous) read to 165, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R6-typescript-08 (6b)  Expected: packages/excalidraw/renderer/staticSvgScene.ts:935-937 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/hostAbstraction.test.tsx:439-488 (anonymous) read to 488, 
unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-typescript-09 (6b)  Expected: packages/zod/src/v4/locales/ta.ts:55-62 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ckb.ts:52-96 (anonymous) read to 95, unit-hit rank none  Failed Reason: 
no top-50 piece's read lines overlap the answer
──────────────────────────────────────────────────────────────────────────────────── held-out (40), tsx: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────────
                                                                 Case Report (held-out (40), tsx)                                                                 
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                              ┃ 6-base ┃ 6b   ┃ Delta       ┃ 6b span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-tsx-01 │ inside │ excalidraw/excalidraw-app/components/TopErrorBoundary.tsx:63-72                     │ FAIL   │ FAIL │ same        │ none                  │
│ R6-tsx-02 │ inside │ excalidraw/packages/excalidraw/tests/elementLocking.test.tsx:69-72                  │ FAIL   │ FAIL │ same        │ 12                    │
│ R6-tsx-03 │ past   │ excalidraw/packages/excalidraw/tests/dragCreate.test.tsx:519-529                    │ FAIL   │ FAIL │ same        │ none                  │
│ R6-tsx-04 │ past   │ excalidraw/packages/element/tests/frame.test.tsx:114-114                            │ FAIL   │ FAIL │ same        │ 18                    │
│ R6-tsx-05 │ past   │ excalidraw/packages/excalidraw/tests/hostAbstraction.test.tsx:263-270               │ PASS   │ PASS │ same        │ 1                     │
│ R6-tsx-06 │ past   │ excalidraw/packages/excalidraw/actions/actionProperties.test.tsx:74-84              │ FAIL   │ PASS │ FIXED ✓     │ 3                     │
│ R6-tsx-07 │ inside │ excalidraw/excalidraw-app/collab/Collab.tsx:173-176                                 │ PASS   │ FAIL │ REGRESSED ✗ │ 13                    │
│ R6-tsx-08 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:619-620      │ PASS   │ FAIL │ REGRESSED ✗ │ 8                     │
│ R6-tsx-09 │ inside │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:556-559              │ FAIL   │ FAIL │ same        │ none                  │
│ R6-tsx-10 │ inside │ excalidraw/packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 │ FAIL   │ FAIL │ same        │ none                  │
└───────────┴────────┴─────────────────────────────────────────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6b: regressions (before PASS → after FAIL) 2, fixes (before FAIL → after PASS) 1
                                          Scores (held-out (40), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                          
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     0 / 1 / 0.100 │   1 / 2 / 0.300 │   1 / 3 / 0.200 │       3 / 4 / 6 │     0 / 0 / 0.033 │   0 / 3 / 0.207 │   0 / 3 / 0.120 │       4 / 4 / 6 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6b     │     0 / 0 / 0.000 │   1 / 2 / 0.292 │   1 / 2 / 0.146 │       3 / 6 / 6 │     0 / 0 / 0.000 │   1 / 3 / 0.367 │   1 / 3 / 0.183 │       3 / 6 / 6 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXX..............  3/10  (30%)
  6b                   span-hit@5 all  XXXX................  2/10  (20%)
──────────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), tsx): 6b strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────────
R6-tsx-01 (6b)  Expected: excalidraw-app/components/TopErrorBoundary.tsx:63-72 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/LibraryMenuHeaderContent.tsx:163-219 (anonymous) read to 216, 
unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-02 (6b)  Expected: packages/excalidraw/tests/elementLocking.test.tsx:69-72 in the read lines of a top-5 piece  Got: top 1 packages/element/src/dragElements.ts:123-174 (anonymous) read to 174, unit-hit rank none  
Failed Reason: a hit at rank 12, below rank 5
R6-tsx-03 (6b)  Expected: packages/excalidraw/tests/dragCreate.test.tsx:519-529 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/Tools.tsx:299-303 (anonymous) read to 303, unit-hit rank none 
Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-04 (6b)  Expected: packages/element/tests/frame.test.tsx:114-114 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/frame.test.tsx:1303-1343 (anonymous) read to 1343, unit-hit rank 1  Failed 
Reason: a hit at rank 18, below rank 5
R6-tsx-07 (6b)  Expected: excalidraw-app/collab/Collab.tsx:173-176 in the read lines of a top-5 piece  Got: top 1 excalidraw-app/share/ShareDialog.tsx:168-174 (anonymous) read to 174, unit-hit rank none  Failed Reason: a
hit at rank 13, below rank 5
R6-tsx-08 (6b)  Expected: packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:619-620 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:540-581 (anonymous)
read to 579, unit-hit rank none  Failed Reason: a hit at rank 8, below rank 5
R6-tsx-09 (6b)  Expected: packages/excalidraw/components/Stats/stats.test.tsx:556-559 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/ConvertElementTypePopup.tsx:161-194 (anonymous) read to 
194, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-10 (6b)  Expected: packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:153-211 
(anonymous) read to 206, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
────────────────────────────────────────────────────────────────────────────────────────────────── Totals and facts (6b) ───────────────────────────────────────────────────────────────────────────────────────────────────
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃        ┃ dev span-hit@5 run 1 / run ┃                ┃                          ┃ held-out span-hit@5 run 1  ┃                     ┃ held-out span              ┃                           ┃ seconds per query (not     ┃
┃ Arm    ┃ 2                          ┃ dev unit-hit@5 ┃ dev span recall@10/20/50 ┃ / run 2                    ┃ held-out unit-hit@5 ┃ recall@10/20/50            ┃ median top-5 tokens (dev) ┃ compared)                  ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ 6-base │ 88 / 88                    │ 91             │ 97 / 102 / 109           │ 19 / 19                    │ 21                  │ 24 / 29 / 32               │ 2024.0                    │ 0.849                      │
├────────┼────────────────────────────┼────────────────┼──────────────────────────┼────────────────────────────┼─────────────────────┼────────────────────────────┼───────────────────────────┼────────────────────────────┤
│ 6b     │ 84 / 84                    │ 91             │ 95 / 102 / 109           │ 21 / 21                    │ 23                  │ 26 / 31 / 32               │ 2096.5                    │ 1.286                      │
└────────┴────────────────────────────┴────────────────┴──────────────────────────┴────────────────────────────┴─────────────────────┴────────────────────────────┴───────────────────────────┴────────────────────────────┘
  facts run 1: {'inputs': 8000, 'with_marker': 0, 'no_header': 5287, 'cut': 3472, 'over_after_cut': 2, 'limit': 512, 'model': 'Xenova/ms-marco-MiniLM-L-6-v2', 'revision': 'a09144355adeed5f58c8ed011d209bf8ee5a1fec', 
'onnx_sha256': 'c623d0bcb99f4622beb413eaef00cfbe5db20df9f1dd982da4b4f26022881870'}
  Repeat runs: stable (run 1 = run 2, seconds and base run path excluded)
                                                                     Keep rule (QAD19, sign-test bar p < 0.0167)                                                                     
┏━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━┓
┃ Step ┃ dev flips run 1 (step hit, base miss / reverse) ┃ dev flips run 2 ┃ net flips ┃ sign test p ┃ languages won ┃ held-out hits step / base (run 1) ┃ held-out flips ┃ verdict ┃
┡━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━┩
│ 6b   │ 6 / 10                                          │ 6 / 10          │ -4        │ 0.454498    │ 1             │ 21 / 19                           │ 6 / 4          │ dropped │
└──────┴─────────────────────────────────────────────────┴─────────────────┴───────────┴─────────────┴───────────────┴───────────────────────────────────┴────────────────┴─────────┘
╭─────────────────────────────────────────────────────────────────────────────────────────────────────── Conclusion ───────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ Verdict: 6b: dev span-hit@5 84/120, held-out 21/40. Base 6-base: 88, held-out 19. QAD19: dropped                                                                                                                         │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## Step 6c (against 6-base)

Command: `.venv-app/bin/python shared/retrieval.py --print-r6 6c shared/data/runs/20261119-190131-p4-r6-6c 6-base shared/data/runs/20261119-181439-p4-r6-base 0.0167`, exit 0.

```
╭────────────────────────────────────────────────────────────────────────────────────────╮
│ P4 round 6, step 6c against 6-base                                                     │
│ one change: the stack's top 50 re-sorted by jinaai/jina-reranker-v1-turbo-en on 6-base │
│ 2 runs × 2 arms × (120 dev + 40 held-out queries); top 50 saved                        │
╰────────────────────────────────────────────────────────────────────────────────────────╯
  app HEAD 85d985a596b2; queries-r5.json sha256 c7f29ed7516489f3; queries-r6-heldout.json sha256 7a5aee2ba2132b67; chunks r4-chunks-line-windows+name.json sha256 f8868e262dbb769c; threads {'EMBED_THREADS': '8', 
'OMP_NUM_THREADS': '8'}; network_calls 0; gates passed
─────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), python: 30 queries, strict span-hit@5 ────────────────────────────────────────────────────────────────────────────────
                                             Case Report (dev set (120 frozen), python)                                             
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                             ┃ 6-base ┃ 6c   ┃ Delta       ┃ 6c span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-python-01 │ inside │ flask/src/flask/views.py:44-45                     │ PASS   │ PASS │ same        │ 3                     │
│ R4-python-02 │ inside │ requests/src/requests/models.py:196-197            │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-03 │ inside │ flask/src/flask/json/provider.py:38-39             │ PASS   │ PASS │ same        │ 2                     │
│ R4-python-04 │ past   │ requests/docs/_themes/flask_theme_support.py:65-65 │ PASS   │ PASS │ same        │ 2                     │
│ R4-python-05 │ inside │ flask/src/flask/wrappers.py:33-43                  │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-06 │ past   │ requests/src/requests/sessions.py:500-503          │ PASS   │ PASS │ same        │ 2                     │
│ R4-python-07 │ past   │ flask/src/flask/templating.py:108-120              │ PASS   │ PASS │ same        │ 3                     │
│ R4-python-08 │ inside │ requests/src/requests/structures.py:27-36          │ PASS   │ FAIL │ REGRESSED ✗ │ 18                    │
│ R4-python-09 │ past   │ flask/src/flask/blueprints.py:94-95                │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-10 │ past   │ requests/src/requests/adapters.py:226-237          │ PASS   │ PASS │ same        │ 4                     │
│ R4-python-11 │ inside │ flask/src/flask/ctx.py:271-273                     │ PASS   │ PASS │ same        │ 2                     │
│ R4-python-12 │ inside │ requests/src/requests/adapters.py:661-663          │ FAIL   │ PASS │ FIXED ✓     │ 4                     │
│ R4-python-13 │ inside │ flask/src/flask/sansio/app.py:622-628              │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-14 │ past   │ requests/src/requests/models.py:812-816            │ FAIL   │ FAIL │ same        │ none                  │
│ R4-python-15 │ past   │ flask/src/flask/sansio/scaffold.py:110-126         │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-16 │ past   │ requests/src/requests/help.py:115-123              │ PASS   │ PASS │ same        │ 3                     │
│ R4-python-17 │ past   │ flask/src/flask/json/provider.py:176-179           │ PASS   │ PASS │ same        │ 2                     │
│ R4-python-18 │ past   │ requests/src/requests/auth.py:190-197              │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-19 │ inside │ flask/src/flask/helpers.py:440-444                 │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-20 │ inside │ requests/src/requests/sessions.py:211-214          │ PASS   │ PASS │ same        │ 1                     │
│ R5-python-01 │ past   │ flask/src/flask/cli.py:191-192                     │ FAIL   │ PASS │ FIXED ✓     │ 1                     │
│ R5-python-02 │ inside │ requests/src/requests/models.py:958-959            │ FAIL   │ FAIL │ same        │ 6                     │
│ R5-python-03 │ inside │ flask/src/flask/testing.py:130-133                 │ PASS   │ PASS │ same        │ 1                     │
│ R5-python-04 │ past   │ requests/src/requests/cookies.py:89-93             │ FAIL   │ PASS │ FIXED ✓     │ 1                     │
│ R5-python-05 │ past   │ flask/src/flask/sansio/blueprints.py:98-102        │ PASS   │ PASS │ same        │ 3                     │
│ R5-python-06 │ past   │ requests/src/requests/adapters.py:360-363          │ PASS   │ PASS │ same        │ 1                     │
│ R5-python-07 │ past   │ flask/src/flask/sessions.py:162-169                │ PASS   │ PASS │ same        │ 1                     │
│ R5-python-08 │ inside │ requests/src/requests/models.py:293-295            │ PASS   │ PASS │ same        │ 2                     │
│ R5-python-09 │ inside │ flask/src/flask/config.py:69-73                    │ PASS   │ PASS │ same        │ 1                     │
│ R5-python-10 │ inside │ requests/tests/testserver/server.py:61-65          │ PASS   │ PASS │ same        │ 1                     │
└──────────────┴────────┴────────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6c: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 3
                                       Scores (dev set (120 frozen), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     8 / 13 / 0.665 │   3 / 12 / 0.437 │ 11 / 25 / 0.551 │    27 / 28 / 29 │     8 / 13 / 0.676 │   9 / 12 / 0.697 │ 17 / 25 / 0.686 │    28 / 30 / 30 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6c     │     8 / 13 / 0.683 │   7 / 14 / 0.650 │ 15 / 27 / 0.667 │    28 / 29 / 29 │     8 / 12 / 0.667 │   9 / 13 / 0.728 │ 17 / 25 / 0.697 │    26 / 30 / 30 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
  6c                   span-hit@5 all  XXXXXXXXXXXXXXXXXX..  27/30  (90%)
─────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), python): 6c strict span-hit@5 misses ────────────────────────────────────────────────────────────────────────
R4-python-08 (6c)  Expected: src/requests/structures.py:27-36 in the read lines of a top-5 piece  Got: top 1 src/requests/cookies.py:131-132 (getheaders) read to 132, unit-hit rank none  Failed Reason: a hit at rank 18, 
below rank 5
R4-python-14 (6c)  Expected: src/requests/models.py:812-816 in the read lines of a top-5 piece  Got: top 1 src/requests/sessions.py:132-132 (send) read to 132, unit-hit rank none  Failed Reason: no top-50 piece's read 
lines overlap the answer
R5-python-02 (6c)  Expected: src/requests/models.py:958-959 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:138-139 (StreamConsumedError) read to 139, unit-hit rank none  Failed Reason: a hit at
rank 6, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), javascript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                                Case Report (dev set (120 frozen), javascript)                                                 
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                    ┃ 6-base ┃ 6c   ┃ Delta       ┃ 6c span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-javascript-01 │ past   │ chartjs/src/scales/scale.time.js:273-277                  │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-02 │ inside │ excalidraw/scripts/release.js:53-59                       │ PASS   │ FAIL │ REGRESSED ✗ │ 13                    │
│ R4-javascript-03 │ inside │ chartjs/src/core/core.scale.js:174-177                    │ FAIL   │ FAIL │ same        │ none                  │
│ R4-javascript-04 │ past   │ excalidraw/scripts/woff2/woff2-vite-plugins.js:77-92      │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-05 │ past   │ chartjs/src/scales/scale.timeseries.js:92-98              │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-06 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:156-159 │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:352-357          │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-08 │ inside │ excalidraw/scripts/woff2/woff2-vite-plugins.js:16-18      │ PASS   │ PASS │ same        │ 2                     │
│ R4-javascript-09 │ past   │ chartjs/src/plugins/plugin.tooltip.js:926-932             │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-10 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:84-91   │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-11 │ inside │ chartjs/src/controllers/controller.bar.js:579-587         │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-12 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:103-111 │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-13 │ inside │ chartjs/src/core/core.controller.js:126-132               │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-14 │ inside │ chartjs/src/elements/element.bar.js:148-154               │ PASS   │ PASS │ same        │ 5                     │
│ R4-javascript-15 │ inside │ chartjs/src/plugins/plugin.decimation.js:220-234          │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-16 │ inside │ chartjs/src/core/core.scale.js:185-197                    │ FAIL   │ FAIL │ same        │ none                  │
│ R4-javascript-17 │ past   │ chartjs/src/core/core.layouts.js:392-403                  │ FAIL   │ PASS │ FIXED ✓     │ 2                     │
│ R4-javascript-18 │ past   │ chartjs/src/controllers/controller.doughnut.js:100-118    │ PASS   │ PASS │ same        │ 3                     │
│ R4-javascript-19 │ inside │ chartjs/src/core/core.controller.js:136-137               │ PASS   │ PASS │ same        │ 2                     │
│ R4-javascript-20 │ past   │ chartjs/src/elements/element.line.js:333-342              │ PASS   │ PASS │ same        │ 4                     │
│ R5-javascript-01 │ inside │ chartjs/src/plugins/plugin.tooltip.js:811-814             │ PASS   │ PASS │ same        │ 1                     │
│ R5-javascript-02 │ past   │ chartjs/src/plugins/plugin.decimation.js:276-277          │ PASS   │ FAIL │ REGRESSED ✗ │ 10                    │
│ R5-javascript-03 │ past   │ chartjs/src/plugins/plugin.decimation.js:137-142          │ PASS   │ PASS │ same        │ 4                     │
│ R5-javascript-04 │ inside │ chartjs/src/core/core.animation.js:67-72                  │ FAIL   │ FAIL │ same        │ 14                    │
│ R5-javascript-05 │ inside │ chartjs/src/plugins/plugin.legend.js:305-308              │ PASS   │ PASS │ same        │ 2                     │
│ R5-javascript-06 │ past   │ chartjs/src/core/core.controller.js:376-379               │ FAIL   │ FAIL │ same        │ 9                     │
│ R5-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:79-84            │ PASS   │ PASS │ same        │ 1                     │
│ R5-javascript-08 │ past   │ chartjs/src/plugins/plugin.tooltip.js:536-543             │ PASS   │ PASS │ same        │ 4                     │
│ R5-javascript-09 │ past   │ chartjs/src/core/core.scale.js:680-682                    │ PASS   │ PASS │ same        │ 2                     │
│ R5-javascript-10 │ inside │ chartjs/src/core/core.scale.js:710-717                    │ PASS   │ PASS │ same        │ 1                     │
└──────────────────┴────────┴───────────────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6c: regressions (before PASS → after FAIL) 2, fixes (before FAIL → after PASS) 1
                                     Scores (dev set (120 frozen), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     9 / 12 / 0.700 │   9 / 13 / 0.744 │ 18 / 25 / 0.722 │    26 / 28 / 28 │     7 / 11 / 0.590 │   3 / 12 / 0.495 │ 10 / 23 / 0.542 │    27 / 28 / 29 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6c     │     7 / 11 / 0.580 │   7 / 13 / 0.620 │ 14 / 24 / 0.600 │    26 / 28 / 28 │     5 / 12 / 0.519 │   3 / 13 / 0.496 │  8 / 25 / 0.507 │    26 / 27 / 29 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
  6c                   span-hit@5 all  XXXXXXXXXXXXXXXX....  24/30  (80%)
───────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), javascript): 6c strict span-hit@5 misses ──────────────────────────────────────────────────────────────────────
R4-javascript-02 (6c)  Expected: scripts/release.js:53-59 in the read lines of a top-5 piece  Got: top 1 scripts/release.js:190-212 (anonymous) read to 212, unit-hit rank 3  Failed Reason: a hit at rank 13, below rank 5
R4-javascript-03 (6c)  Expected: src/core/core.scale.js:174-177 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:1680-1693 (getMatchingVisibleMetas) read to 1693, unit-hit rank none  Failed Reason: 
no top-50 piece's read lines overlap the answer
R4-javascript-16 (6c)  Expected: src/core/core.scale.js:185-197 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:345-378 (update) read to 378, unit-hit rank none  Failed Reason: no top-50 piece's 
read lines overlap the answer
R5-javascript-02 (6c)  Expected: src/plugins/plugin.decimation.js:276-277 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.defaults.js:93-93 (anonymous) read to 93, unit-hit rank 10  Failed Reason: a 
hit at rank 10, below rank 5
R5-javascript-04 (6c)  Expected: src/core/core.animation.js:67-72 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:1032-1042 (anonymous) read to 1042, unit-hit rank none  Failed Reason: a hit at
rank 14, below rank 5
R5-javascript-06 (6c)  Expected: src/core/core.controller.js:376-379 in the read lines of a top-5 piece  Got: top 1 src/types/layout.d.ts:5-65 (LayoutItem) read to 65, unit-hit rank none  Failed Reason: a hit at rank 9, 
below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), typescript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                                     Case Report (dev set (120 frozen), typescript)                                                     
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                             ┃ 6-base ┃ 6c   ┃ Delta       ┃ 6c span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-typescript-01 │ past   │ chartjs/src/helpers/helpers.config.ts:98-106                       │ PASS   │ PASS │ same        │ 2                     │
│ R4-typescript-02 │ inside │ excalidraw/packages/excalidraw/components/App.duplicate.ts:292-304 │ PASS   │ PASS │ same        │ 1                     │
│ R4-typescript-03 │ inside │ zod/packages/tsc/generate.ts:66-67                                 │ PASS   │ FAIL │ REGRESSED ✗ │ 11                    │
│ R4-typescript-04 │ inside │ chartjs/src/helpers/helpers.config.ts:138-145                      │ PASS   │ PASS │ same        │ 1                     │
│ R4-typescript-05 │ past   │ excalidraw/packages/element/src/dragElements.ts:99-104             │ PASS   │ PASS │ same        │ 2                     │
│ R4-typescript-06 │ inside │ zod/packages/zod/src/v4/core/registries.ts:37-41                   │ FAIL   │ FAIL │ same        │ 6                     │
│ R4-typescript-07 │ past   │ chartjs/src/elements/element.arc.ts:448-464                        │ PASS   │ PASS │ same        │ 1                     │
│ R4-typescript-08 │ inside │ excalidraw/packages/element/src/transform.ts:692-701               │ PASS   │ PASS │ same        │ 1                     │
│ R4-typescript-09 │ past   │ zod/packages/bench/init.ts:15-19                                   │ FAIL   │ FAIL │ same        │ none                  │
│ R4-typescript-10 │ past   │ chartjs/src/helpers/helpers.canvas.ts:237-243                      │ FAIL   │ FAIL │ same        │ 10                    │
│ R4-typescript-11 │ past   │ excalidraw/packages/excalidraw/components/App.flowchart.ts:165-165 │ PASS   │ PASS │ same        │ 1                     │
│ R4-typescript-12 │ inside │ zod/packages/zod/src/v4/locales/sv.ts:6-12                         │ PASS   │ PASS │ same        │ 5                     │
│ R4-typescript-13 │ past   │ chartjs/src/core/core.adapters.ts:57-62                            │ PASS   │ PASS │ same        │ 1                     │
│ R4-typescript-14 │ past   │ excalidraw/packages/element/src/arrows/focus.ts:499-501            │ FAIL   │ PASS │ FIXED ✓     │ 2                     │
│ R4-typescript-15 │ inside │ zod/packages/zod/src/v4/core/json-schema-processors.ts:430-437     │ PASS   │ PASS │ same        │ 2                     │
│ R4-typescript-16 │ past   │ chartjs/src/elements/element.arc.ts:183-189                        │ PASS   │ PASS │ same        │ 2                     │
│ R4-typescript-17 │ inside │ excalidraw/packages/excalidraw/scene/export.ts:367-377             │ PASS   │ PASS │ same        │ 1                     │
│ R4-typescript-18 │ inside │ zod/packages/zod/src/v4/locales/km.ts:6-12                         │ FAIL   │ FAIL │ same        │ none                  │
│ R4-typescript-19 │ past   │ chartjs/src/helpers/helpers.extras.ts:129-131                      │ PASS   │ PASS │ same        │ 1                     │
│ R4-typescript-20 │ inside │ excalidraw/packages/excalidraw/snapping.ts:932-940                 │ FAIL   │ PASS │ FIXED ✓     │ 3                     │
│ R5-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/eo.ts:70-72                        │ FAIL   │ FAIL │ same        │ none                  │
│ R5-typescript-02 │ inside │ chartjs/src/elements/element.arc.ts:17-21                          │ FAIL   │ PASS │ FIXED ✓     │ 3                     │
│ R5-typescript-03 │ inside │ excalidraw/packages/excalidraw/components/App.wheel.ts:43-50       │ PASS   │ PASS │ same        │ 2                     │
│ R5-typescript-04 │ inside │ zod/packages/zod/src/v4/locales/ja.ts:6-12                         │ PASS   │ PASS │ same        │ 2                     │
│ R5-typescript-05 │ past   │ excalidraw/packages/element/src/duplicate.ts:559-564               │ FAIL   │ PASS │ FIXED ✓     │ 1                     │
│ R5-typescript-06 │ inside │ excalidraw/packages/excalidraw/components/App.selection.ts:568-573 │ PASS   │ PASS │ same        │ 2                     │
│ R5-typescript-07 │ past   │ zod/packages/zod/src/v4/locales/gu.ts:105-109                      │ FAIL   │ FAIL │ same        │ none                  │
│ R5-typescript-08 │ inside │ chartjs/src/elements/element.point.ts:62-65                        │ FAIL   │ FAIL │ same        │ 9                     │
│ R5-typescript-09 │ past   │ excalidraw/packages/excalidraw/actions/actionStyles.ts:162-170     │ PASS   │ PASS │ same        │ 1                     │
│ R5-typescript-10 │ past   │ zod/packages/zod/src/v4/locales/fr.ts:69-69                        │ FAIL   │ FAIL │ same        │ none                  │
└──────────────────┴────────┴────────────────────────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6c: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 4
                                     Scores (dev set (120 frozen), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     5 / 10 / 0.515 │    4 / 8 / 0.391 │  9 / 18 / 0.453 │    22 / 24 / 25 │      6 / 9 / 0.528 │    4 / 8 / 0.401 │ 10 / 17 / 0.464 │    22 / 25 / 25 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6c     │     4 / 11 / 0.476 │   6 / 10 / 0.540 │ 10 / 21 / 0.508 │    24 / 25 / 25 │     3 / 11 / 0.423 │    4 / 9 / 0.441 │  7 / 20 / 0.432 │    23 / 25 / 25 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXX........  18/30  (60%)
  6c                   span-hit@5 all  XXXXXXXXXXXXXX......  21/30  (70%)
───────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), typescript): 6c strict span-hit@5 misses ──────────────────────────────────────────────────────────────────────
R4-typescript-03 (6c)  Expected: packages/tsc/generate.ts:66-67 in the read lines of a top-5 piece  Got: top 1 packages/bench/metabench.ts:163-211 (anonymous) read to 211, unit-hit rank none  Failed Reason: a hit at rank
11, below rank 5
R4-typescript-06 (6c)  Expected: packages/zod/src/v4/core/registries.ts:37-41 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:695-718 (finalize) read to 718, unit-hit rank 7  
Failed Reason: a hit at rank 6, below rank 5
R4-typescript-09 (6c)  Expected: packages/bench/init.ts:15-19 in the read lines of a top-5 piece  Got: top 1 packages/bench/compile-wrapper-cost.ts:128-132 (nestedTagged) read to 132, unit-hit rank none  Failed Reason: 
no top-50 piece's read lines overlap the answer
R4-typescript-10 (6c)  Expected: src/helpers/helpers.canvas.ts:237-243 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.legend.js:324-375 (_draw) read to 375, unit-hit rank 9  Failed Reason: a hit at 
rank 10, below rank 5
R4-typescript-18 (6c)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ckb.ts:97-123 (anonymous) read to 123, unit-hit rank none  Failed Reason:
no top-50 piece's read lines overlap the answer
R5-typescript-01 (6c)  Expected: packages/zod/src/v4/locales/eo.ts:70-72 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/util.ts:97-99 (ToZodKeyMismatch) read to 99, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R5-typescript-07 (6c)  Expected: packages/zod/src/v4/locales/gu.ts:105-109 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/mini/deep-partial.ts:68-71 (anonymous) read to 71, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R5-typescript-08 (6c)  Expected: src/elements/element.point.ts:62-65 in the read lines of a top-5 piece  Got: top 1 src/controllers/controller.doughnut.js:82-82 (anonymous) read to 82, unit-hit rank none  Failed Reason: 
a hit at rank 9, below rank 5
R5-typescript-10 (6c)  Expected: packages/zod/src/v4/locales/fr.ts:69-69 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v3/standard-schema.ts:66-75 (Issue) read to 75, unit-hit rank none  Failed Reason: 
no top-50 piece's read lines overlap the answer
───────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), tsx: 30 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                           Case Report (dev set (120 frozen), tsx)                                                           
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                         ┃ 6-base ┃ 6c   ┃ Delta       ┃ 6c span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-tsx-01 │ past   │ excalidraw/packages/excalidraw/tests/pixelSnap.test.tsx:248-254                │ PASS   │ PASS │ same        │ 2                     │
│ R4-tsx-02 │ past   │ zod/packages/docs/components/platinum.tsx:41-47                                │ PASS   │ PASS │ same        │ 4                     │
│ R4-tsx-03 │ past   │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:224-237         │ PASS   │ PASS │ same        │ 1                     │
│ R4-tsx-04 │ inside │ zod/packages/docs/components/github-star-pill.tsx:4-6                          │ FAIL   │ FAIL │ same        │ 22                    │
│ R4-tsx-05 │ inside │ excalidraw/packages/excalidraw/tests/fitToContent.test.tsx:276-280             │ PASS   │ PASS │ same        │ 3                     │
│ R4-tsx-06 │ inside │ zod/packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32                         │ PASS   │ PASS │ same        │ 3                     │
│ R4-tsx-07 │ past   │ excalidraw/packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109  │ FAIL   │ FAIL │ same        │ 8                     │
│ R4-tsx-08 │ past   │ zod/packages/docs/app/og.png/route.tsx:81-89                                   │ PASS   │ PASS │ same        │ 2                     │
│ R4-tsx-09 │ inside │ excalidraw/packages/excalidraw/tests/flip.test.tsx:860-872                     │ FAIL   │ FAIL │ same        │ 11                    │
│ R4-tsx-10 │ inside │ zod/packages/docs/app/blog//page.tsx:45-50                                     │ FAIL   │ FAIL │ same        │ 9                     │
│ R4-tsx-11 │ inside │ excalidraw/packages/excalidraw/tests/onDuplicate.test.tsx:154-162              │ PASS   │ FAIL │ REGRESSED ✗ │ 9                     │
│ R4-tsx-12 │ inside │ zod/packages/docs/components/silver.tsx:29-34                                  │ PASS   │ PASS │ same        │ 1                     │
│ R4-tsx-13 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 │ FAIL   │ PASS │ FIXED ✓     │ 1                     │
│ R4-tsx-14 │ past   │ zod/packages/docs/components/blog-toc.tsx:76-78                                │ FAIL   │ FAIL │ same        │ 37                    │
│ R4-tsx-15 │ past   │ excalidraw/packages/element/tests/resize.test.tsx:1349-1355                    │ FAIL   │ FAIL │ same        │ 28                    │
│ R4-tsx-16 │ inside │ zod/packages/docs/app/blog/page.tsx:8-10                                       │ PASS   │ PASS │ same        │ 1                     │
│ R4-tsx-17 │ past   │ excalidraw/packages/excalidraw/tests/search.test.tsx:89-94                     │ PASS   │ PASS │ same        │ 4                     │
│ R4-tsx-18 │ inside │ zod/packages/docs/components/blog-toc.tsx:50-53                                │ PASS   │ PASS │ same        │ 1                     │
│ R4-tsx-19 │ past   │ excalidraw/excalidraw-app/ExcalidrawPlusIframeExport.tsx:147-150               │ PASS   │ PASS │ same        │ 2                     │
│ R4-tsx-20 │ inside │ zod/packages/docs/components/bronze.tsx:3-8                                    │ PASS   │ PASS │ same        │ 1                     │
│ R5-tsx-01 │ past   │ excalidraw/packages/excalidraw/actions/actionDeleteSelected.tsx:311-316        │ FAIL   │ FAIL │ same        │ none                  │
│ R5-tsx-02 │ past   │ zod/packages/docs/components/gold.tsx:46-53                                    │ PASS   │ FAIL │ REGRESSED ✗ │ 9                     │
│ R5-tsx-03 │ inside │ excalidraw/packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159      │ FAIL   │ FAIL │ same        │ none                  │
│ R5-tsx-04 │ past   │ excalidraw/packages/excalidraw/tests/excalidraw.test.tsx:476-488               │ PASS   │ PASS │ same        │ 1                     │
│ R5-tsx-05 │ past   │ excalidraw/packages/excalidraw/components/Sidebar/Sidebar.test.tsx:128-139     │ PASS   │ PASS │ same        │ 2                     │
│ R5-tsx-06 │ inside │ excalidraw/packages/excalidraw/components/FilledButton.tsx:61-65               │ PASS   │ PASS │ same        │ 1                     │
│ R5-tsx-07 │ inside │ excalidraw/packages/excalidraw/tests/stickyNotes.test.tsx:804-809              │ PASS   │ PASS │ same        │ 1                     │
│ R5-tsx-08 │ inside │ excalidraw/excalidraw-app/share/ShareDialog.tsx:202-205                        │ PASS   │ PASS │ same        │ 3                     │
│ R5-tsx-09 │ past   │ excalidraw/packages/excalidraw/actions/actionFlip.test.tsx:156-158             │ FAIL   │ FAIL │ same        │ none                  │
│ R5-tsx-10 │ inside │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:661-664 │ PASS   │ PASS │ same        │ 1                     │
└───────────┴────────┴────────────────────────────────────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6c: regressions (before PASS → after FAIL) 2, fixes (before FAIL → after PASS) 1
                                        Scores (dev set (120 frozen), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     8 / 11 / 0.622 │    5 / 9 / 0.431 │ 13 / 20 / 0.527 │    22 / 22 / 27 │     8 / 13 / 0.680 │   6 / 13 / 0.551 │ 14 / 26 / 0.616 │    27 / 28 / 29 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6c     │     7 / 10 / 0.548 │    3 / 9 / 0.382 │ 10 / 19 / 0.465 │    23 / 24 / 27 │     8 / 12 / 0.628 │   4 / 13 / 0.513 │ 12 / 25 / 0.570 │    26 / 29 / 29 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXX.......  20/30  (66%)
  6c                   span-hit@5 all  XXXXXXXXXXXXX.......  19/30  (63%)
───────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), tsx): 6c strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R4-tsx-04 (6c)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/github-star-pill.tsx:8-10 (GitHubMark) read to 10, unit-hit rank 1  
Failed Reason: a hit at rank 22, below rank 5
R4-tsx-07 (6c)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:153-211 (anonymous) 
read to 206, unit-hit rank 1  Failed Reason: a hit at rank 8, below rank 5
R4-tsx-09 (6c)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/resize.test.tsx:1466-1525 (anonymous) read to 1525, unit-hit rank none  
Failed Reason: a hit at rank 11, below rank 5
R4-tsx-10 (6c)  Expected: packages/docs/app/blog//page.tsx:45-50 in the read lines of a top-5 piece  Got: top 1 scripts/triage-signal.ts:650-650 (anonymous) read to 650, unit-hit rank none  Failed Reason: a hit at rank 
9, below rank 5
R4-tsx-11 (6c)  Expected: packages/excalidraw/tests/onDuplicate.test.tsx:154-162 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/duplicate.test.tsx:1020-1071 (anonymous) read to 1071, unit-hit rank 
2  Failed Reason: a hit at rank 9, below rank 5
R4-tsx-14 (6c)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/scroller.tsx:7-31 (Scroller) read to 31, unit-hit rank 3  Failed Reason: a hit
at rank 37, below rank 5
R4-tsx-15 (6c)  Expected: packages/element/tests/resize.test.tsx:1349-1355 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/resize.test.tsx:1282-1333 (anonymous) read to 1333, unit-hit rank 1  Failed
Reason: a hit at rank 28, below rank 5
R5-tsx-01 (6c)  Expected: packages/excalidraw/actions/actionDeleteSelected.tsx:311-316 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/helpers/api.ts:142-145 (anonymous) read to 145, unit-hit 
rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-tsx-02 (6c)  Expected: packages/docs/components/gold.tsx:46-53 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/silver.tsx:1-7 (Company) read to 7, unit-hit rank 9  Failed Reason: a hit at rank 
9, below rank 5
R5-tsx-03 (6c)  Expected: packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/ElementLinkDialog.tsx:145-152 (anonymous) read to 
152, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-tsx-09 (6c)  Expected: packages/excalidraw/actions/actionFlip.test.tsx:156-158 in the read lines of a top-5 piece  Got: top 1 packages/element/src/types.ts:397-421 (ExcalidrawElbowArrowElement) read to 421, unit-hit 
rank 3  Failed Reason: no top-50 piece's read lines overlap the answer
─────────────────────────────────────────────────────────────────────────────────── held-out (40), python: 10 queries, strict span-hit@5 ───────────────────────────────────────────────────────────────────────────────────
                                           Case Report (held-out (40), python)                                            
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                       ┃ 6-base ┃ 6c   ┃ Delta   ┃ 6c span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-python-01 │ inside │ flask/src/flask/debughelpers.py:163-169      │ PASS   │ PASS │ same    │ 2                     │
│ R6-python-02 │ past   │ requests/src/requests/models.py:544-546      │ FAIL   │ PASS │ FIXED ✓ │ 4                     │
│ R6-python-03 │ inside │ flask/src/flask/testing.py:59-63             │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-04 │ inside │ requests/src/requests/auth.py:169-170        │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-05 │ inside │ flask/src/flask/json/tag.py:278-280          │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-06 │ past   │ requests/src/requests/cookies.py:259-265     │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-07 │ inside │ flask/src/flask/sansio/blueprints.py:306-314 │ FAIL   │ PASS │ FIXED ✓ │ 3                     │
│ R6-python-08 │ past   │ requests/src/requests/adapters.py:448-453    │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-09 │ past   │ flask/src/flask/sessions.py:352-365          │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-10 │ past   │ requests/src/requests/utils.py:214-223       │ PASS   │ PASS │ same    │ 2                     │
└──────────────┴────────┴──────────────────────────────────────────────┴────────┴──────┴─────────┴───────────────────────┘
  6c: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 2
                                        Scores (held-out (40), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     2 / 4 / 0.535 │   1 / 4 / 0.500 │   3 / 8 / 0.518 │     9 / 10 / 10 │     2 / 3 / 0.529 │   2 / 4 / 0.533 │   4 / 7 / 0.531 │     9 / 10 / 10 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6c     │     3 / 5 / 0.767 │   3 / 5 / 0.750 │  6 / 10 / 0.758 │    10 / 10 / 10 │     2 / 4 / 0.595 │   2 / 5 / 0.590 │   4 / 9 / 0.593 │    10 / 10 / 10 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXX....  8/10  (80%)
  6c                   span-hit@5 all  XXXXXXXXXXXXXXXXXXXX  10/10  (100%)
───────────────────────────────────────────────────────────────────────────────── held-out (40), javascript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                Case Report (held-out (40), javascript)                                                
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                            ┃ 6-base ┃ 6c   ┃ Delta       ┃ 6c span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-javascript-01 │ past   │ chartjs/src/core/core.defaults.js:130-140         │ FAIL   │ FAIL │ same        │ 9                     │
│ R6-javascript-02 │ inside │ chartjs/src/core/core.controller.js:490-492       │ FAIL   │ PASS │ FIXED ✓     │ 4                     │
│ R6-javascript-03 │ past   │ chartjs/src/core/core.scale.js:1196-1202          │ PASS   │ PASS │ same        │ 2                     │
│ R6-javascript-04 │ inside │ chartjs/src/plugins/plugin.title.js:35-38         │ FAIL   │ FAIL │ same        │ none                  │
│ R6-javascript-05 │ inside │ chartjs/src/core/core.animator.js:81-84           │ PASS   │ PASS │ same        │ 4                     │
│ R6-javascript-06 │ inside │ chartjs/src/plugins/plugin.tooltip.js:173-174     │ PASS   │ FAIL │ REGRESSED ✗ │ 12                    │
│ R6-javascript-07 │ past   │ chartjs/src/controllers/controller.bar.js:345-350 │ PASS   │ PASS │ same        │ 1                     │
│ R6-javascript-08 │ past   │ chartjs/src/core/core.config.js:106-110           │ PASS   │ PASS │ same        │ 4                     │
│ R6-javascript-09 │ past   │ chartjs/src/core/core.scale.js:860-869            │ FAIL   │ FAIL │ same        │ 8                     │
│ R6-javascript-10 │ inside │ chartjs/src/core/core.scale.js:609-611            │ FAIL   │ FAIL │ same        │ 6                     │
└──────────────────┴────────┴───────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6c: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 1
                                      Scores (held-out (40), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     1 / 2 / 0.325 │   3 / 3 / 0.629 │   4 / 5 / 0.477 │       8 / 9 / 9 │     0 / 2 / 0.160 │   2 / 4 / 0.600 │   2 / 6 / 0.380 │       8 / 9 / 9 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6c     │     0 / 2 / 0.133 │   1 / 3 / 0.397 │   1 / 5 / 0.265 │       8 / 9 / 9 │     0 / 1 / 0.098 │   3 / 4 / 0.722 │   3 / 5 / 0.410 │       8 / 8 / 9 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXX..........  5/10  (50%)
  6c                   span-hit@5 all  XXXXXXXXXX..........  5/10  (50%)
───────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), javascript): 6c strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R6-javascript-01 (6c)  Expected: src/core/core.defaults.js:130-140 in the read lines of a top-5 piece  Got: top 1 test/specs/plugin.colors.tests.js:5-7 (anonymous) read to 7, unit-hit rank 9  Failed Reason: a hit at rank
9, below rank 5
R6-javascript-04 (6c)  Expected: src/plugins/plugin.title.js:35-38 in the read lines of a top-5 piece  Got: top 1 src/platform/platform.dom.js:213-224 (entries) read to 224, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R6-javascript-06 (6c)  Expected: src/plugins/plugin.tooltip.js:173-174 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.tooltip.js:911-963 (Tooltip) read to 962, unit-hit rank 5  Failed Reason: a hit at 
rank 12, below rank 5
R6-javascript-09 (6c)  Expected: src/core/core.scale.js:860-869 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:819-856 (_computeLabelSizes) read to 856, unit-hit rank 1  Failed Reason: a hit at 
rank 8, below rank 5
R6-javascript-10 (6c)  Expected: src/core/core.scale.js:609-611 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:634-673 (fit) read to 673, unit-hit rank 6  Failed Reason: a hit at rank 6, below rank
5
───────────────────────────────────────────────────────────────────────────────── held-out (40), typescript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                        Case Report (held-out (40), typescript)                                                        
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                            ┃ 6-base ┃ 6c   ┃ Delta       ┃ 6c span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/ms.ts:55-60                       │ FAIL   │ FAIL │ same        │ 14                    │
│ R6-typescript-02 │ past   │ excalidraw/packages/common/debug.ts:84-94                         │ FAIL   │ FAIL │ same        │ 10                    │
│ R6-typescript-03 │ inside │ zod/packages/bench/memory/own-props.ts:21-24                      │ FAIL   │ PASS │ FIXED ✓     │ 2                     │
│ R6-typescript-04 │ inside │ excalidraw/packages/excalidraw/charts/charts.helpers.ts:340-343   │ PASS   │ PASS │ same        │ 1                     │
│ R6-typescript-05 │ inside │ zod/packages/zod/src/v4/locales/th.ts:79-79                       │ FAIL   │ FAIL │ same        │ 14                    │
│ R6-typescript-06 │ past   │ excalidraw/packages/excalidraw/animatedTrail.ts:98-106            │ PASS   │ PASS │ same        │ 4                     │
│ R6-typescript-07 │ inside │ zod/packages/zod/src/v4/locales/nl.ts:79-79                       │ FAIL   │ FAIL │ same        │ none                  │
│ R6-typescript-08 │ past   │ excalidraw/packages/excalidraw/renderer/staticSvgScene.ts:935-937 │ FAIL   │ FAIL │ same        │ none                  │
│ R6-typescript-09 │ past   │ zod/packages/zod/src/v4/locales/ta.ts:55-62                       │ FAIL   │ FAIL │ same        │ none                  │
│ R6-typescript-10 │ inside │ excalidraw/packages/element/src/embeddable.ts:218-218             │ PASS   │ FAIL │ REGRESSED ✗ │ 19                    │
└──────────────────┴────────┴───────────────────────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6c: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 1
                                      Scores (held-out (40), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     2 / 2 / 0.400 │   0 / 1 / 0.095 │   2 / 3 / 0.248 │       4 / 6 / 7 │     2 / 3 / 0.467 │   0 / 2 / 0.195 │   2 / 5 / 0.331 │       6 / 7 / 8 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6c     │     1 / 2 / 0.300 │   0 / 1 / 0.070 │   1 / 3 / 0.185 │       4 / 7 / 7 │     1 / 2 / 0.329 │   1 / 1 / 0.200 │   2 / 3 / 0.264 │       4 / 8 / 8 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXX..............  3/10  (30%)
  6c                   span-hit@5 all  XXXXXX..............  3/10  (30%)
───────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), typescript): 6c strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R6-typescript-01 (6c)  Expected: packages/zod/src/v4/locales/ms.ts:55-60 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/heading.tsx:7-7 (Types) read to 7, unit-hit rank none  Failed Reason: a hit
at rank 14, below rank 5
R6-typescript-02 (6c)  Expected: packages/common/debug.ts:84-94 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/fitToContent.test.tsx:276-280 (anonymous) read to 280, unit-hit rank none  Failed 
Reason: a hit at rank 10, below rank 5
R6-typescript-05 (6c)  Expected: packages/zod/src/v4/locales/th.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/json-schema-processors.ts:85-85 (anonymous) read to 85, unit-hit rank none 
Failed Reason: a hit at rank 14, below rank 5
R6-typescript-07 (6c)  Expected: packages/zod/src/v4/locales/nl.ts:79-79 in the read lines of a top-5 piece  Got: top 1 scripts/compile-fuzz.ts:34-34 (anonymous) read to 34, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R6-typescript-08 (6c)  Expected: packages/excalidraw/renderer/staticSvgScene.ts:935-937 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/hostAbstraction.test.tsx:439-488 (anonymous) read to 488, 
unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-typescript-09 (6c)  Expected: packages/zod/src/v4/locales/ta.ts:55-62 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ckb.ts:52-96 (anonymous) read to 95, unit-hit rank none  Failed Reason: 
no top-50 piece's read lines overlap the answer
R6-typescript-10 (6c)  Expected: packages/element/src/embeddable.ts:218-218 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/embeddable.test.tsx:18-70 (anonymous) read to 70, unit-hit rank 7  
Failed Reason: a hit at rank 19, below rank 5
──────────────────────────────────────────────────────────────────────────────────── held-out (40), tsx: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────────
                                                                 Case Report (held-out (40), tsx)                                                                 
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                              ┃ 6-base ┃ 6c   ┃ Delta       ┃ 6c span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-tsx-01 │ inside │ excalidraw/excalidraw-app/components/TopErrorBoundary.tsx:63-72                     │ FAIL   │ FAIL │ same        │ none                  │
│ R6-tsx-02 │ inside │ excalidraw/packages/excalidraw/tests/elementLocking.test.tsx:69-72                  │ FAIL   │ FAIL │ same        │ 35                    │
│ R6-tsx-03 │ past   │ excalidraw/packages/excalidraw/tests/dragCreate.test.tsx:519-529                    │ FAIL   │ FAIL │ same        │ none                  │
│ R6-tsx-04 │ past   │ excalidraw/packages/element/tests/frame.test.tsx:114-114                            │ FAIL   │ FAIL │ same        │ 12                    │
│ R6-tsx-05 │ past   │ excalidraw/packages/excalidraw/tests/hostAbstraction.test.tsx:263-270               │ PASS   │ PASS │ same        │ 1                     │
│ R6-tsx-06 │ past   │ excalidraw/packages/excalidraw/actions/actionProperties.test.tsx:74-84              │ FAIL   │ PASS │ FIXED ✓     │ 2                     │
│ R6-tsx-07 │ inside │ excalidraw/excalidraw-app/collab/Collab.tsx:173-176                                 │ PASS   │ FAIL │ REGRESSED ✗ │ 10                    │
│ R6-tsx-08 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:619-620      │ PASS   │ PASS │ same        │ 1                     │
│ R6-tsx-09 │ inside │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:556-559              │ FAIL   │ FAIL │ same        │ none                  │
│ R6-tsx-10 │ inside │ excalidraw/packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 │ FAIL   │ FAIL │ same        │ none                  │
└───────────┴────────┴─────────────────────────────────────────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6c: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 1
                                          Scores (held-out (40), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                          
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     0 / 1 / 0.100 │   1 / 2 / 0.300 │   1 / 3 / 0.200 │       3 / 4 / 6 │     0 / 0 / 0.033 │   0 / 3 / 0.207 │   0 / 3 / 0.120 │       4 / 4 / 6 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6c     │     0 / 0 / 0.020 │   2 / 3 / 0.500 │   2 / 3 / 0.260 │       4 / 5 / 6 │     0 / 0 / 0.000 │   3 / 4 / 0.667 │   3 / 4 / 0.333 │       4 / 5 / 6 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXX..............  3/10  (30%)
  6c                   span-hit@5 all  XXXXXX..............  3/10  (30%)
──────────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), tsx): 6c strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────────
R6-tsx-01 (6c)  Expected: excalidraw-app/components/TopErrorBoundary.tsx:63-72 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/FileDropOverlay.tsx:14-19 (FileDropState) read to 19, unit-hit 
rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-02 (6c)  Expected: packages/excalidraw/tests/elementLocking.test.tsx:69-72 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.toolDrag.ts:25-25 (DraggedElement) read to 25, unit-hit 
rank none  Failed Reason: a hit at rank 35, below rank 5
R6-tsx-03 (6c)  Expected: packages/excalidraw/tests/dragCreate.test.tsx:519-529 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.text.ts:776-781 (anonymous) read to 781, unit-hit rank 
none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-04 (6c)  Expected: packages/element/tests/frame.test.tsx:114-114 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/frame.test.tsx:164-219 (anonymous) read to 219, unit-hit rank 1  Failed 
Reason: a hit at rank 12, below rank 5
R6-tsx-07 (6c)  Expected: excalidraw-app/collab/Collab.tsx:173-176 in the read lines of a top-5 piece  Got: top 1 excalidraw-app/share/ShareDialog.tsx:117-179 (anonymous) read to 179, unit-hit rank none  Failed Reason: a
hit at rank 10, below rank 5
R6-tsx-09 (6c)  Expected: packages/excalidraw/components/Stats/stats.test.tsx:556-559 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/clipboard.test.tsx:234-264 (anonymous) read to 264, unit-hit 
rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-10 (6c)  Expected: packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/drawShape.test.tsx:123-128 (anonymous) read to 
128, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
────────────────────────────────────────────────────────────────────────────────────────────────── Totals and facts (6c) ───────────────────────────────────────────────────────────────────────────────────────────────────
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃        ┃ dev span-hit@5 run 1 / run ┃                ┃                          ┃ held-out span-hit@5 run 1  ┃                     ┃ held-out span              ┃                           ┃ seconds per query (not     ┃
┃ Arm    ┃ 2                          ┃ dev unit-hit@5 ┃ dev span recall@10/20/50 ┃ / run 2                    ┃ held-out unit-hit@5 ┃ recall@10/20/50            ┃ median top-5 tokens (dev) ┃ compared)                  ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ 6-base │ 88 / 88                    │ 91             │ 97 / 102 / 109           │ 19 / 19                    │ 21                  │ 24 / 29 / 32               │ 2024.0                    │ 0.849                      │
├────────┼────────────────────────────┼────────────────┼──────────────────────────┼────────────────────────────┼─────────────────────┼────────────────────────────┼───────────────────────────┼────────────────────────────┤
│ 6c     │ 91 / 91                    │ 95             │ 101 / 106 / 109          │ 21 / 21                    │ 21                  │ 26 / 31 / 32               │ 1717.5                    │ 1.473                      │
└────────┴────────────────────────────┴────────────────┴──────────────────────────┴────────────────────────────┴─────────────────────┴────────────────────────────┴───────────────────────────┴────────────────────────────┘
  facts run 1: {'inputs': 8000, 'with_marker': 0, 'no_header': 5287, 'cut': 79, 'over_after_cut': 0, 'limit': 512, 'model': 'jinaai/jina-reranker-v1-turbo-en', 'revision': 'b8c14f4e723d9e0aab4732a7b7b93741eeeb77c2', 
'onnx_sha256': 'c1296c66c119de645fa9cdee536d8637740efe85224cfa270281e50f213aa565'}
  Repeat runs: stable (run 1 = run 2, seconds and base run path excluded)
                                                                     Keep rule (QAD19, sign-test bar p < 0.0167)                                                                     
┏━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━┓
┃ Step ┃ dev flips run 1 (step hit, base miss / reverse) ┃ dev flips run 2 ┃ net flips ┃ sign test p ┃ languages won ┃ held-out hits step / base (run 1) ┃ held-out flips ┃ verdict ┃
┡━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━┩
│ 6c   │ 9 / 6                                           │ 9 / 6           │ 3         │ 0.607239    │ 2             │ 21 / 19                           │ 5 / 3          │ dropped │
└──────┴─────────────────────────────────────────────────┴─────────────────┴───────────┴─────────────┴───────────────┴───────────────────────────────────┴────────────────┴─────────┘
╭─────────────────────────────────────────────────────────────────────────────────────────────────────── Conclusion ───────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ Verdict: 6c: dev span-hit@5 91/120, held-out 21/40. Base 6-base: 88, held-out 19. QAD19: dropped                                                                                                                         │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## Step 6a-all (against 6-base)

Command: `.venv-app/bin/python shared/retrieval.py --print-r6 6a-all shared/data/runs/20261120-102335-p4-r6-6a-all 6-base shared/data/runs/20261119-181439-p4-r6-base 0.05`, exit 0.

```
╭─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ P4 round 6, step 6a-all against 6-base                                                                                  │
│ one change on 6a: every chunk of a renamed unit carries the name header (window 1 and units of 512 tokens or fewer too) │
│ 2 runs × 2 arms × (120 dev + 40 held-out queries); top 50 saved                                                         │
╰─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
  app HEAD 85d985a596b2; queries-r5.json sha256 c7f29ed7516489f3; queries-r6-heldout.json sha256 7a5aee2ba2132b67; chunks r6-chunks-6a-all.json sha256 dc3d7924e254153f; threads {'EMBED_THREADS': '8', 'OMP_NUM_THREADS': 
'8'}; network_calls 0; gates passed
─────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), python: 30 queries, strict span-hit@5 ────────────────────────────────────────────────────────────────────────────────
                                             Case Report (dev set (120 frozen), python)                                             
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                             ┃ 6-base ┃ 6a-all ┃ Delta ┃ 6a-all span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-python-01 │ inside │ flask/src/flask/views.py:44-45                     │ PASS   │ PASS   │ same  │ 3                         │
│ R4-python-02 │ inside │ requests/src/requests/models.py:196-197            │ PASS   │ PASS   │ same  │ 2                         │
│ R4-python-03 │ inside │ flask/src/flask/json/provider.py:38-39             │ PASS   │ PASS   │ same  │ 1                         │
│ R4-python-04 │ past   │ requests/docs/_themes/flask_theme_support.py:65-65 │ PASS   │ PASS   │ same  │ 3                         │
│ R4-python-05 │ inside │ flask/src/flask/wrappers.py:33-43                  │ PASS   │ PASS   │ same  │ 1                         │
│ R4-python-06 │ past   │ requests/src/requests/sessions.py:500-503          │ PASS   │ PASS   │ same  │ 2                         │
│ R4-python-07 │ past   │ flask/src/flask/templating.py:108-120              │ PASS   │ PASS   │ same  │ 5                         │
│ R4-python-08 │ inside │ requests/src/requests/structures.py:27-36          │ PASS   │ PASS   │ same  │ 1                         │
│ R4-python-09 │ past   │ flask/src/flask/blueprints.py:94-95                │ PASS   │ PASS   │ same  │ 1                         │
│ R4-python-10 │ past   │ requests/src/requests/adapters.py:226-237          │ PASS   │ PASS   │ same  │ 3                         │
│ R4-python-11 │ inside │ flask/src/flask/ctx.py:271-273                     │ PASS   │ PASS   │ same  │ 3                         │
│ R4-python-12 │ inside │ requests/src/requests/adapters.py:661-663          │ FAIL   │ FAIL   │ same  │ 19                        │
│ R4-python-13 │ inside │ flask/src/flask/sansio/app.py:622-628              │ PASS   │ PASS   │ same  │ 2                         │
│ R4-python-14 │ past   │ requests/src/requests/models.py:812-816            │ FAIL   │ FAIL   │ same  │ none                      │
│ R4-python-15 │ past   │ flask/src/flask/sansio/scaffold.py:110-126         │ PASS   │ PASS   │ same  │ 4                         │
│ R4-python-16 │ past   │ requests/src/requests/help.py:115-123              │ PASS   │ PASS   │ same  │ 2                         │
│ R4-python-17 │ past   │ flask/src/flask/json/provider.py:176-179           │ PASS   │ PASS   │ same  │ 2                         │
│ R4-python-18 │ past   │ requests/src/requests/auth.py:190-197              │ PASS   │ PASS   │ same  │ 3                         │
│ R4-python-19 │ inside │ flask/src/flask/helpers.py:440-444                 │ PASS   │ PASS   │ same  │ 1                         │
│ R4-python-20 │ inside │ requests/src/requests/sessions.py:211-214          │ PASS   │ PASS   │ same  │ 1                         │
│ R5-python-01 │ past   │ flask/src/flask/cli.py:191-192                     │ FAIL   │ FAIL   │ same  │ 9                         │
│ R5-python-02 │ inside │ requests/src/requests/models.py:958-959            │ FAIL   │ FAIL   │ same  │ 9                         │
│ R5-python-03 │ inside │ flask/src/flask/testing.py:130-133                 │ PASS   │ PASS   │ same  │ 1                         │
│ R5-python-04 │ past   │ requests/src/requests/cookies.py:89-93             │ FAIL   │ FAIL   │ same  │ 24                        │
│ R5-python-05 │ past   │ flask/src/flask/sansio/blueprints.py:98-102        │ PASS   │ PASS   │ same  │ 1                         │
│ R5-python-06 │ past   │ requests/src/requests/adapters.py:360-363          │ PASS   │ PASS   │ same  │ 1                         │
│ R5-python-07 │ past   │ flask/src/flask/sessions.py:162-169                │ PASS   │ PASS   │ same  │ 2                         │
│ R5-python-08 │ inside │ requests/src/requests/models.py:293-295            │ PASS   │ PASS   │ same  │ 5                         │
│ R5-python-09 │ inside │ flask/src/flask/config.py:69-73                    │ PASS   │ PASS   │ same  │ 1                         │
│ R5-python-10 │ inside │ requests/tests/testserver/server.py:61-65          │ PASS   │ PASS   │ same  │ 1                         │
└──────────────┴────────┴────────────────────────────────────────────────────┴────────┴────────┴───────┴───────────────────────────┘
  6a-all: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                       Scores (dev set (120 frozen), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     8 / 13 / 0.665 │   3 / 12 / 0.437 │ 11 / 25 / 0.551 │    27 / 28 / 29 │     8 / 13 / 0.676 │   9 / 12 / 0.697 │ 17 / 25 / 0.686 │    28 / 30 / 30 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6a-all │     8 / 13 / 0.665 │   3 / 12 / 0.437 │ 11 / 25 / 0.551 │    27 / 28 / 29 │     8 / 13 / 0.676 │   9 / 12 / 0.697 │ 17 / 25 / 0.686 │    28 / 30 / 30 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
  6a-all               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
───────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), python): 6a-all strict span-hit@5 misses ──────────────────────────────────────────────────────────────────────
R4-python-12 (6a-all)  Expected: src/requests/adapters.py:661-663 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:455-510 (get_connection_with_tls_context) read to 510, unit-hit rank none  Failed 
Reason: a hit at rank 19, below rank 5
R4-python-14 (6a-all)  Expected: src/requests/models.py:812-816 in the read lines of a top-5 piece  Got: top 1 src/requests/sessions.py:370-392 (rebuild_method) read to 392, unit-hit rank 7  Failed Reason: no top-50 
piece's read lines overlap the answer
R5-python-01 (6a-all)  Expected: src/flask/cli.py:191-192 in the read lines of a top-5 piece  Got: top 1 src/flask/cli.py:120-175 (find_app_by_string) read to 175, unit-hit rank 1  Failed Reason: a hit at rank 9, below 
rank 5
R5-python-02 (6a-all)  Expected: src/requests/models.py:958-959 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:138-139 (StreamConsumedError) read to 139, unit-hit rank 10  Failed Reason: a hit 
at rank 9, below rank 5
R5-python-04 (6a-all)  Expected: src/requests/cookies.py:89-93 in the read lines of a top-5 piece  Got: top 1 src/requests/sessions.py:237-278 (resolve_redirects) read to 278, unit-hit rank 7  Failed Reason: a hit at 
rank 24, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), javascript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                                Case Report (dev set (120 frozen), javascript)                                                 
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                    ┃ 6-base ┃ 6a-all ┃ Delta ┃ 6a-all span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-javascript-01 │ past   │ chartjs/src/scales/scale.time.js:273-277                  │ PASS   │ PASS   │ same  │ 1                         │
│ R4-javascript-02 │ inside │ excalidraw/scripts/release.js:53-59                       │ PASS   │ PASS   │ same  │ 2                         │
│ R4-javascript-03 │ inside │ chartjs/src/core/core.scale.js:174-177                    │ FAIL   │ FAIL   │ same  │ none                      │
│ R4-javascript-04 │ past   │ excalidraw/scripts/woff2/woff2-vite-plugins.js:77-92      │ PASS   │ PASS   │ same  │ 1                         │
│ R4-javascript-05 │ past   │ chartjs/src/scales/scale.timeseries.js:92-98              │ PASS   │ PASS   │ same  │ 1                         │
│ R4-javascript-06 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:156-159 │ PASS   │ PASS   │ same  │ 1                         │
│ R4-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:352-357          │ PASS   │ PASS   │ same  │ 1                         │
│ R4-javascript-08 │ inside │ excalidraw/scripts/woff2/woff2-vite-plugins.js:16-18      │ PASS   │ PASS   │ same  │ 1                         │
│ R4-javascript-09 │ past   │ chartjs/src/plugins/plugin.tooltip.js:926-932             │ PASS   │ PASS   │ same  │ 1                         │
│ R4-javascript-10 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:84-91   │ PASS   │ PASS   │ same  │ 1                         │
│ R4-javascript-11 │ inside │ chartjs/src/controllers/controller.bar.js:579-587         │ PASS   │ PASS   │ same  │ 1                         │
│ R4-javascript-12 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:103-111 │ PASS   │ PASS   │ same  │ 2                         │
│ R4-javascript-13 │ inside │ chartjs/src/core/core.controller.js:126-132               │ PASS   │ PASS   │ same  │ 1                         │
│ R4-javascript-14 │ inside │ chartjs/src/elements/element.bar.js:148-154               │ PASS   │ PASS   │ same  │ 3                         │
│ R4-javascript-15 │ inside │ chartjs/src/plugins/plugin.decimation.js:220-234          │ PASS   │ PASS   │ same  │ 1                         │
│ R4-javascript-16 │ inside │ chartjs/src/core/core.scale.js:185-197                    │ FAIL   │ FAIL   │ same  │ none                      │
│ R4-javascript-17 │ past   │ chartjs/src/core/core.layouts.js:392-403                  │ FAIL   │ FAIL   │ same  │ 6                         │
│ R4-javascript-18 │ past   │ chartjs/src/controllers/controller.doughnut.js:100-118    │ PASS   │ PASS   │ same  │ 2                         │
│ R4-javascript-19 │ inside │ chartjs/src/core/core.controller.js:136-137               │ PASS   │ PASS   │ same  │ 1                         │
│ R4-javascript-20 │ past   │ chartjs/src/elements/element.line.js:333-342              │ PASS   │ PASS   │ same  │ 1                         │
│ R5-javascript-01 │ inside │ chartjs/src/plugins/plugin.tooltip.js:811-814             │ PASS   │ PASS   │ same  │ 1                         │
│ R5-javascript-02 │ past   │ chartjs/src/plugins/plugin.decimation.js:276-277          │ PASS   │ PASS   │ same  │ 3                         │
│ R5-javascript-03 │ past   │ chartjs/src/plugins/plugin.decimation.js:137-142          │ PASS   │ PASS   │ same  │ 2                         │
│ R5-javascript-04 │ inside │ chartjs/src/core/core.animation.js:67-72                  │ FAIL   │ FAIL   │ same  │ 18                        │
│ R5-javascript-05 │ inside │ chartjs/src/plugins/plugin.legend.js:305-308              │ PASS   │ PASS   │ same  │ 1                         │
│ R5-javascript-06 │ past   │ chartjs/src/core/core.controller.js:376-379               │ FAIL   │ FAIL   │ same  │ 16                        │
│ R5-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:79-84            │ PASS   │ PASS   │ same  │ 1                         │
│ R5-javascript-08 │ past   │ chartjs/src/plugins/plugin.tooltip.js:536-543             │ PASS   │ PASS   │ same  │ 2                         │
│ R5-javascript-09 │ past   │ chartjs/src/core/core.scale.js:680-682                    │ PASS   │ PASS   │ same  │ 1                         │
│ R5-javascript-10 │ inside │ chartjs/src/core/core.scale.js:710-717                    │ PASS   │ PASS   │ same  │ 2                         │
└──────────────────┴────────┴───────────────────────────────────────────────────────────┴────────┴────────┴───────┴───────────────────────────┘
  6a-all: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                     Scores (dev set (120 frozen), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     9 / 12 / 0.700 │   9 / 13 / 0.744 │ 18 / 25 / 0.722 │    26 / 28 / 28 │     7 / 11 / 0.590 │   3 / 12 / 0.495 │ 10 / 23 / 0.542 │    27 / 28 / 29 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6a-all │     9 / 12 / 0.689 │   8 / 13 / 0.700 │ 17 / 25 / 0.694 │    26 / 28 / 28 │     7 / 11 / 0.580 │   4 / 12 / 0.530 │ 11 / 23 / 0.555 │    27 / 28 / 29 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
  6a-all               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
─────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), javascript): 6a-all strict span-hit@5 misses ────────────────────────────────────────────────────────────────────
R4-javascript-03 (6a-all)  Expected: src/core/core.scale.js:174-177 in the read lines of a top-5 piece  Got: top 1 src/core/core.config.js:40-53 (determineAxis) read to 53, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R4-javascript-16 (6a-all)  Expected: src/core/core.scale.js:185-197 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:345-378 (update) read to 378, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R4-javascript-17 (6a-all)  Expected: src/core/core.layouts.js:392-403 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:85-103 (buildLayoutBoxes) read to 103, unit-hit rank 2  Failed Reason: a hit 
at rank 6, below rank 5
R5-javascript-04 (6a-all)  Expected: src/core/core.animation.js:67-72 in the read lines of a top-5 piece  Got: top 1 src/core/core.animations.js:73-132 (Animations) read to 132, unit-hit rank none  Failed Reason: a hit 
at rank 18, below rank 5
R5-javascript-06 (6a-all)  Expected: src/core/core.controller.js:376-379 in the read lines of a top-5 piece  Got: top 1 src/types/layout.d.ts:5-65 (LayoutItem) read to 65, unit-hit rank 6  Failed Reason: a hit at rank 
16, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), typescript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                                      Case Report (dev set (120 frozen), typescript)                                                      
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                             ┃ 6-base ┃ 6a-all ┃ Delta   ┃ 6a-all span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-typescript-01 │ past   │ chartjs/src/helpers/helpers.config.ts:98-106                       │ PASS   │ PASS   │ same    │ 2                         │
│ R4-typescript-02 │ inside │ excalidraw/packages/excalidraw/components/App.duplicate.ts:292-304 │ PASS   │ PASS   │ same    │ 2                         │
│ R4-typescript-03 │ inside │ zod/packages/tsc/generate.ts:66-67                                 │ PASS   │ PASS   │ same    │ 2                         │
│ R4-typescript-04 │ inside │ chartjs/src/helpers/helpers.config.ts:138-145                      │ PASS   │ PASS   │ same    │ 2                         │
│ R4-typescript-05 │ past   │ excalidraw/packages/element/src/dragElements.ts:99-104             │ PASS   │ PASS   │ same    │ 1                         │
│ R4-typescript-06 │ inside │ zod/packages/zod/src/v4/core/registries.ts:37-41                   │ FAIL   │ FAIL   │ same    │ 9                         │
│ R4-typescript-07 │ past   │ chartjs/src/elements/element.arc.ts:448-464                        │ PASS   │ PASS   │ same    │ 5                         │
│ R4-typescript-08 │ inside │ excalidraw/packages/element/src/transform.ts:692-701               │ PASS   │ PASS   │ same    │ 1                         │
│ R4-typescript-09 │ past   │ zod/packages/bench/init.ts:15-19                                   │ FAIL   │ FAIL   │ same    │ none                      │
│ R4-typescript-10 │ past   │ chartjs/src/helpers/helpers.canvas.ts:237-243                      │ FAIL   │ FAIL   │ same    │ 43                        │
│ R4-typescript-11 │ past   │ excalidraw/packages/excalidraw/components/App.flowchart.ts:165-165 │ PASS   │ PASS   │ same    │ 1                         │
│ R4-typescript-12 │ inside │ zod/packages/zod/src/v4/locales/sv.ts:6-12                         │ PASS   │ PASS   │ same    │ 2                         │
│ R4-typescript-13 │ past   │ chartjs/src/core/core.adapters.ts:57-62                            │ PASS   │ PASS   │ same    │ 2                         │
│ R4-typescript-14 │ past   │ excalidraw/packages/element/src/arrows/focus.ts:499-501            │ FAIL   │ PASS   │ FIXED ✓ │ 1                         │
│ R4-typescript-15 │ inside │ zod/packages/zod/src/v4/core/json-schema-processors.ts:430-437     │ PASS   │ PASS   │ same    │ 1                         │
│ R4-typescript-16 │ past   │ chartjs/src/elements/element.arc.ts:183-189                        │ PASS   │ PASS   │ same    │ 1                         │
│ R4-typescript-17 │ inside │ excalidraw/packages/excalidraw/scene/export.ts:367-377             │ PASS   │ PASS   │ same    │ 1                         │
│ R4-typescript-18 │ inside │ zod/packages/zod/src/v4/locales/km.ts:6-12                         │ FAIL   │ FAIL   │ same    │ 30                        │
│ R4-typescript-19 │ past   │ chartjs/src/helpers/helpers.extras.ts:129-131                      │ PASS   │ PASS   │ same    │ 2                         │
│ R4-typescript-20 │ inside │ excalidraw/packages/excalidraw/snapping.ts:932-940                 │ FAIL   │ PASS   │ FIXED ✓ │ 4                         │
│ R5-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/eo.ts:70-72                        │ FAIL   │ PASS   │ FIXED ✓ │ 2                         │
│ R5-typescript-02 │ inside │ chartjs/src/elements/element.arc.ts:17-21                          │ FAIL   │ FAIL   │ same    │ 7                         │
│ R5-typescript-03 │ inside │ excalidraw/packages/excalidraw/components/App.wheel.ts:43-50       │ PASS   │ PASS   │ same    │ 1                         │
│ R5-typescript-04 │ inside │ zod/packages/zod/src/v4/locales/ja.ts:6-12                         │ PASS   │ PASS   │ same    │ 3                         │
│ R5-typescript-05 │ past   │ excalidraw/packages/element/src/duplicate.ts:559-564               │ FAIL   │ FAIL   │ same    │ 7                         │
│ R5-typescript-06 │ inside │ excalidraw/packages/excalidraw/components/App.selection.ts:568-573 │ PASS   │ PASS   │ same    │ 2                         │
│ R5-typescript-07 │ past   │ zod/packages/zod/src/v4/locales/gu.ts:105-109                      │ FAIL   │ FAIL   │ same    │ 41                        │
│ R5-typescript-08 │ inside │ chartjs/src/elements/element.point.ts:62-65                        │ FAIL   │ FAIL   │ same    │ 13                        │
│ R5-typescript-09 │ past   │ excalidraw/packages/excalidraw/actions/actionStyles.ts:162-170     │ PASS   │ PASS   │ same    │ 4                         │
│ R5-typescript-10 │ past   │ zod/packages/zod/src/v4/locales/fr.ts:69-69                        │ FAIL   │ FAIL   │ same    │ none                      │
└──────────────────┴────────┴────────────────────────────────────────────────────────────────────┴────────┴────────┴─────────┴───────────────────────────┘
  6a-all: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 3
                                     Scores (dev set (120 frozen), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     5 / 10 / 0.515 │    4 / 8 / 0.391 │  9 / 18 / 0.453 │    22 / 24 / 25 │      6 / 9 / 0.528 │    4 / 8 / 0.401 │ 10 / 17 / 0.464 │    22 / 25 / 25 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6a-all │     4 / 11 / 0.489 │   4 / 10 / 0.440 │  8 / 21 / 0.464 │    24 / 25 / 28 │     5 / 10 / 0.489 │    5 / 9 / 0.475 │ 10 / 19 / 0.482 │    23 / 25 / 27 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXX........  18/30  (60%)
  6a-all               span-hit@5 all  XXXXXXXXXXXXXX......  21/30  (70%)
─────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), typescript): 6a-all strict span-hit@5 misses ────────────────────────────────────────────────────────────────────
R4-typescript-06 (6a-all)  Expected: packages/zod/src/v4/core/registries.ts:37-41 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:695-718 (finalize) read to 718, unit-hit rank 9 
Failed Reason: a hit at rank 9, below rank 5
R4-typescript-09 (6a-all)  Expected: packages/bench/init.ts:15-19 in the read lines of a top-5 piece  Got: top 1 packages/bench/compile-output.ts:182-190 (nestedClonePath) read to 190, unit-hit rank none  Failed Reason: 
no top-50 piece's read lines overlap the answer
R4-typescript-10 (6a-all)  Expected: src/helpers/helpers.canvas.ts:237-243 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.curve.ts:186-223 (_updateBezierControlPoints) read to 223, unit-hit rank none 
Failed Reason: a hit at rank 43, below rank 5
R4-typescript-18 (6a-all)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/checks.ts:568-585 (anonymous) read to 585, unit-hit rank none  Failed 
Reason: a hit at rank 30, below rank 5
R5-typescript-02 (6a-all)  Expected: src/elements/element.arc.ts:17-21 in the read lines of a top-5 piece  Got: top 1 src/elements/element.arc.ts:41-57 (clipArc) read to 57, unit-hit rank 7  Failed Reason: a hit at rank 
7, below rank 5
R5-typescript-05 (6a-all)  Expected: packages/element/src/duplicate.ts:559-564 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/onDuplicate.test.tsx:741-796 (should clear references to vetoed 
duplicates) read to 793, unit-hit rank 7  Failed Reason: a hit at rank 7, below rank 5
R5-typescript-07 (6a-all)  Expected: packages/zod/src/v4/locales/gu.ts:105-109 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v3/ZodError.ts:63-66 (ZodInvalidUnionDiscriminatorIssue) read to 66, unit-hit
rank none  Failed Reason: a hit at rank 41, below rank 5
R5-typescript-08 (6a-all)  Expected: src/elements/element.point.ts:62-65 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:1196-1239 (_handleEvent) read to 1239, unit-hit rank none  Failed 
Reason: a hit at rank 13, below rank 5
R5-typescript-10 (6a-all)  Expected: packages/zod/src/v4/locales/fr.ts:69-69 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:5-29 (error) read to 29, unit-hit rank none  Failed Reason: no
top-50 piece's read lines overlap the answer
───────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), tsx: 30 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                            Case Report (dev set (120 frozen), tsx)                                                            
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                         ┃ 6-base ┃ 6a-all ┃ Delta   ┃ 6a-all span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-tsx-01 │ past   │ excalidraw/packages/excalidraw/tests/pixelSnap.test.tsx:248-254                │ PASS   │ PASS   │ same    │ 2                         │
│ R4-tsx-02 │ past   │ zod/packages/docs/components/platinum.tsx:41-47                                │ PASS   │ PASS   │ same    │ 1                         │
│ R4-tsx-03 │ past   │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:224-237         │ PASS   │ PASS   │ same    │ 1                         │
│ R4-tsx-04 │ inside │ zod/packages/docs/components/github-star-pill.tsx:4-6                          │ FAIL   │ FAIL   │ same    │ 25                        │
│ R4-tsx-05 │ inside │ excalidraw/packages/excalidraw/tests/fitToContent.test.tsx:276-280             │ PASS   │ PASS   │ same    │ 1                         │
│ R4-tsx-06 │ inside │ zod/packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32                         │ PASS   │ PASS   │ same    │ 3                         │
│ R4-tsx-07 │ past   │ excalidraw/packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109  │ FAIL   │ FAIL   │ same    │ 18                        │
│ R4-tsx-08 │ past   │ zod/packages/docs/app/og.png/route.tsx:81-89                                   │ PASS   │ PASS   │ same    │ 3                         │
│ R4-tsx-09 │ inside │ excalidraw/packages/excalidraw/tests/flip.test.tsx:860-872                     │ FAIL   │ FAIL   │ same    │ 20                        │
│ R4-tsx-10 │ inside │ zod/packages/docs/app/blog//page.tsx:45-50                                     │ FAIL   │ FAIL   │ same    │ 26                        │
│ R4-tsx-11 │ inside │ excalidraw/packages/excalidraw/tests/onDuplicate.test.tsx:154-162              │ PASS   │ PASS   │ same    │ 2                         │
│ R4-tsx-12 │ inside │ zod/packages/docs/components/silver.tsx:29-34                                  │ PASS   │ PASS   │ same    │ 1                         │
│ R4-tsx-13 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 │ FAIL   │ PASS   │ FIXED ✓ │ 1                         │
│ R4-tsx-14 │ past   │ zod/packages/docs/components/blog-toc.tsx:76-78                                │ FAIL   │ FAIL   │ same    │ 39                        │
│ R4-tsx-15 │ past   │ excalidraw/packages/element/tests/resize.test.tsx:1349-1355                    │ FAIL   │ PASS   │ FIXED ✓ │ 1                         │
│ R4-tsx-16 │ inside │ zod/packages/docs/app/blog/page.tsx:8-10                                       │ PASS   │ PASS   │ same    │ 2                         │
│ R4-tsx-17 │ past   │ excalidraw/packages/excalidraw/tests/search.test.tsx:89-94                     │ PASS   │ PASS   │ same    │ 5                         │
│ R4-tsx-18 │ inside │ zod/packages/docs/components/blog-toc.tsx:50-53                                │ PASS   │ PASS   │ same    │ 1                         │
│ R4-tsx-19 │ past   │ excalidraw/excalidraw-app/ExcalidrawPlusIframeExport.tsx:147-150               │ PASS   │ PASS   │ same    │ 2                         │
│ R4-tsx-20 │ inside │ zod/packages/docs/components/bronze.tsx:3-8                                    │ PASS   │ PASS   │ same    │ 1                         │
│ R5-tsx-01 │ past   │ excalidraw/packages/excalidraw/actions/actionDeleteSelected.tsx:311-316        │ FAIL   │ FAIL   │ same    │ none                      │
│ R5-tsx-02 │ past   │ zod/packages/docs/components/gold.tsx:46-53                                    │ PASS   │ PASS   │ same    │ 1                         │
│ R5-tsx-03 │ inside │ excalidraw/packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159      │ FAIL   │ FAIL   │ same    │ 30                        │
│ R5-tsx-04 │ past   │ excalidraw/packages/excalidraw/tests/excalidraw.test.tsx:476-488               │ PASS   │ PASS   │ same    │ 1                         │
│ R5-tsx-05 │ past   │ excalidraw/packages/excalidraw/components/Sidebar/Sidebar.test.tsx:128-139     │ PASS   │ PASS   │ same    │ 3                         │
│ R5-tsx-06 │ inside │ excalidraw/packages/excalidraw/components/FilledButton.tsx:61-65               │ PASS   │ PASS   │ same    │ 1                         │
│ R5-tsx-07 │ inside │ excalidraw/packages/excalidraw/tests/stickyNotes.test.tsx:804-809              │ PASS   │ PASS   │ same    │ 1                         │
│ R5-tsx-08 │ inside │ excalidraw/excalidraw-app/share/ShareDialog.tsx:202-205                        │ PASS   │ PASS   │ same    │ 2                         │
│ R5-tsx-09 │ past   │ excalidraw/packages/excalidraw/actions/actionFlip.test.tsx:156-158             │ FAIL   │ FAIL   │ same    │ 33                        │
│ R5-tsx-10 │ inside │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:661-664 │ PASS   │ PASS   │ same    │ 1                         │
└───────────┴────────┴────────────────────────────────────────────────────────────────────────────────┴────────┴────────┴─────────┴───────────────────────────┘
  6a-all: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 2
                                        Scores (dev set (120 frozen), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     8 / 11 / 0.622 │    5 / 9 / 0.431 │ 13 / 20 / 0.527 │    22 / 22 / 27 │     8 / 13 / 0.680 │   6 / 13 / 0.551 │ 14 / 26 / 0.616 │    27 / 28 / 29 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6a-all │     7 / 11 / 0.589 │   6 / 11 / 0.524 │ 13 / 22 / 0.557 │    22 / 24 / 29 │     7 / 12 / 0.613 │   4 / 12 / 0.496 │ 11 / 24 / 0.555 │    27 / 28 / 29 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXX.......  20/30  (66%)
  6a-all               span-hit@5 all  XXXXXXXXXXXXXXX.....  22/30  (73%)
─────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), tsx): 6a-all strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────
R4-tsx-04 (6a-all)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/github-star-pill.tsx:8-10 (GitHubMark) read to 10, unit-hit rank 1  
Failed Reason: a hit at rank 25, below rank 5
R4-tsx-07 (6a-all)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/types.ts:27-45 (ChatMessage) read 
to 45, unit-hit rank 2  Failed Reason: a hit at rank 18, below rank 5
R4-tsx-09 (6a-all)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionFlip.test.tsx:83-128 (flipping arrowheads) read to 127, 
unit-hit rank none  Failed Reason: a hit at rank 20, below rank 5
R4-tsx-10 (6a-all)  Expected: packages/docs/app/blog//page.tsx:45-50 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/blog-toc.tsx:25-57 (BlogToc) read to 57, unit-hit rank 7  Failed Reason: a hit 
at rank 26, below rank 5
R4-tsx-14 (6a-all)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/scroller.tsx:7-31 (Scroller) read to 31, unit-hit rank 3  Failed Reason: a
hit at rank 39, below rank 5
R5-tsx-01 (6a-all)  Expected: packages/excalidraw/actions/actionDeleteSelected.tsx:311-316 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.selection.ts:498-504 (SelectionChangeOptions) 
read to 504, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-tsx-03 (6a-all)  Expected: packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159 in the read lines of a top-5 piece  Got: top 1 examples/with-script-in-browser/components/ExampleApp.tsx:365-383 (onLinkOpen) 
read to 383, unit-hit rank 7  Failed Reason: a hit at rank 30, below rank 5
R5-tsx-09 (6a-all)  Expected: packages/excalidraw/actions/actionFlip.test.tsx:156-158 in the read lines of a top-5 piece  Got: top 1 packages/element/src/transform.ts:1024-1084 (convertToExcalidrawElements) read to 1078,
unit-hit rank none  Failed Reason: a hit at rank 33, below rank 5
─────────────────────────────────────────────────────────────────────────────────── held-out (40), python: 10 queries, strict span-hit@5 ───────────────────────────────────────────────────────────────────────────────────
                                             Case Report (held-out (40), python)                                              
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                       ┃ 6-base ┃ 6a-all ┃ Delta ┃ 6a-all span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-python-01 │ inside │ flask/src/flask/debughelpers.py:163-169      │ PASS   │ PASS   │ same  │ 3                         │
│ R6-python-02 │ past   │ requests/src/requests/models.py:544-546      │ FAIL   │ FAIL   │ same  │ 11                        │
│ R6-python-03 │ inside │ flask/src/flask/testing.py:59-63             │ PASS   │ PASS   │ same  │ 1                         │
│ R6-python-04 │ inside │ requests/src/requests/auth.py:169-170        │ PASS   │ PASS   │ same  │ 5                         │
│ R6-python-05 │ inside │ flask/src/flask/json/tag.py:278-280          │ PASS   │ PASS   │ same  │ 1                         │
│ R6-python-06 │ past   │ requests/src/requests/cookies.py:259-265     │ PASS   │ PASS   │ same  │ 2                         │
│ R6-python-07 │ inside │ flask/src/flask/sansio/blueprints.py:306-314 │ FAIL   │ FAIL   │ same  │ 7                         │
│ R6-python-08 │ past   │ requests/src/requests/adapters.py:448-453    │ PASS   │ PASS   │ same  │ 2                         │
│ R6-python-09 │ past   │ flask/src/flask/sessions.py:352-365          │ PASS   │ PASS   │ same  │ 2                         │
│ R6-python-10 │ past   │ requests/src/requests/utils.py:214-223       │ PASS   │ PASS   │ same  │ 1                         │
└──────────────┴────────┴──────────────────────────────────────────────┴────────┴────────┴───────┴───────────────────────────┘
  6a-all: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                        Scores (held-out (40), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     2 / 4 / 0.535 │   1 / 4 / 0.500 │   3 / 8 / 0.518 │     9 / 10 / 10 │     2 / 3 / 0.529 │   2 / 4 / 0.533 │   4 / 7 / 0.531 │     9 / 10 / 10 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6a-all │     2 / 4 / 0.535 │   1 / 4 / 0.500 │   3 / 8 / 0.518 │     9 / 10 / 10 │     2 / 3 / 0.529 │   2 / 4 / 0.533 │   4 / 7 / 0.531 │     9 / 10 / 10 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXX....  8/10  (80%)
  6a-all               span-hit@5 all  XXXXXXXXXXXXXXXX....  8/10  (80%)
───────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), python): 6a-all strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R6-python-02 (6a-all)  Expected: src/requests/models.py:544-546 in the read lines of a top-5 piece  Got: top 1 src/requests/utils.py:810-860 (should_bypass_proxies) read to 860, unit-hit rank none  Failed Reason: a hit 
at rank 11, below rank 5
R6-python-07 (6a-all)  Expected: src/flask/sansio/blueprints.py:306-314 in the read lines of a top-5 piece  Got: top 1 src/flask/sansio/blueprints.py:214-261 (Blueprint) read to 258, unit-hit rank 7  Failed Reason: a hit
at rank 7, below rank 5
───────────────────────────────────────────────────────────────────────────────── held-out (40), javascript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                Case Report (held-out (40), javascript)                                                
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                            ┃ 6-base ┃ 6a-all ┃ Delta ┃ 6a-all span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-javascript-01 │ past   │ chartjs/src/core/core.defaults.js:130-140         │ FAIL   │ FAIL   │ same  │ 17                        │
│ R6-javascript-02 │ inside │ chartjs/src/core/core.controller.js:490-492       │ FAIL   │ FAIL   │ same  │ 16                        │
│ R6-javascript-03 │ past   │ chartjs/src/core/core.scale.js:1196-1202          │ PASS   │ PASS   │ same  │ 1                         │
│ R6-javascript-04 │ inside │ chartjs/src/plugins/plugin.title.js:35-38         │ FAIL   │ FAIL   │ same  │ none                      │
│ R6-javascript-05 │ inside │ chartjs/src/core/core.animator.js:81-84           │ PASS   │ PASS   │ same  │ 1                         │
│ R6-javascript-06 │ inside │ chartjs/src/plugins/plugin.tooltip.js:173-174     │ PASS   │ PASS   │ same  │ 3                         │
│ R6-javascript-07 │ past   │ chartjs/src/controllers/controller.bar.js:345-350 │ PASS   │ PASS   │ same  │ 1                         │
│ R6-javascript-08 │ past   │ chartjs/src/core/core.config.js:106-110           │ PASS   │ PASS   │ same  │ 1                         │
│ R6-javascript-09 │ past   │ chartjs/src/core/core.scale.js:860-869            │ FAIL   │ FAIL   │ same  │ 7                         │
│ R6-javascript-10 │ inside │ chartjs/src/core/core.scale.js:609-611            │ FAIL   │ FAIL   │ same  │ 6                         │
└──────────────────┴────────┴───────────────────────────────────────────────────┴────────┴────────┴───────┴───────────────────────────┘
  6a-all: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                      Scores (held-out (40), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     1 / 2 / 0.325 │   3 / 3 / 0.629 │   4 / 5 / 0.477 │       8 / 9 / 9 │     0 / 2 / 0.160 │   2 / 4 / 0.600 │   2 / 6 / 0.380 │       8 / 9 / 9 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6a-all │     1 / 2 / 0.300 │   3 / 3 / 0.629 │   4 / 5 / 0.464 │       7 / 9 / 9 │     0 / 2 / 0.150 │   2 / 4 / 0.600 │   2 / 6 / 0.375 │       7 / 9 / 9 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXX..........  5/10  (50%)
  6a-all               span-hit@5 all  XXXXXXXXXX..........  5/10  (50%)
─────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), javascript): 6a-all strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────
R6-javascript-01 (6a-all)  Expected: src/core/core.defaults.js:130-140 in the read lines of a top-5 piece  Got: top 1 src/scales/scale.time.js:199-262 (TimeScale) read to 262, unit-hit rank none  Failed Reason: a hit at 
rank 17, below rank 5
R6-javascript-02 (6a-all)  Expected: src/core/core.controller.js:490-492 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:624-674 (Chart) read to 673, unit-hit rank none  Failed Reason: a hit at
rank 16, below rank 5
R6-javascript-04 (6a-all)  Expected: src/plugins/plugin.title.js:35-38 in the read lines of a top-5 piece  Got: top 1 src/platform/platform.dom.js:213-224 (entries) read to 224, unit-hit rank none  Failed Reason: no 
top-50 piece's read lines overlap the answer
R6-javascript-09 (6a-all)  Expected: src/core/core.scale.js:860-869 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:762-822 (Scale) read to 822, unit-hit rank 2  Failed Reason: a hit at rank 7, 
below rank 5
R6-javascript-10 (6a-all)  Expected: src/core/core.scale.js:609-611 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:634-673 (fit) read to 673, unit-hit rank 6  Failed Reason: a hit at rank 6, below 
rank 5
───────────────────────────────────────────────────────────────────────────────── held-out (40), typescript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                         Case Report (held-out (40), typescript)                                                         
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                            ┃ 6-base ┃ 6a-all ┃ Delta   ┃ 6a-all span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/ms.ts:55-60                       │ FAIL   │ FAIL   │ same    │ 14                        │
│ R6-typescript-02 │ past   │ excalidraw/packages/common/debug.ts:84-94                         │ FAIL   │ PASS   │ FIXED ✓ │ 2                         │
│ R6-typescript-03 │ inside │ zod/packages/bench/memory/own-props.ts:21-24                      │ FAIL   │ FAIL   │ same    │ 15                        │
│ R6-typescript-04 │ inside │ excalidraw/packages/excalidraw/charts/charts.helpers.ts:340-343   │ PASS   │ PASS   │ same    │ 1                         │
│ R6-typescript-05 │ inside │ zod/packages/zod/src/v4/locales/th.ts:79-79                       │ FAIL   │ FAIL   │ same    │ none                      │
│ R6-typescript-06 │ past   │ excalidraw/packages/excalidraw/animatedTrail.ts:98-106            │ PASS   │ PASS   │ same    │ 2                         │
│ R6-typescript-07 │ inside │ zod/packages/zod/src/v4/locales/nl.ts:79-79                       │ FAIL   │ FAIL   │ same    │ none                      │
│ R6-typescript-08 │ past   │ excalidraw/packages/excalidraw/renderer/staticSvgScene.ts:935-937 │ FAIL   │ FAIL   │ same    │ none                      │
│ R6-typescript-09 │ past   │ zod/packages/zod/src/v4/locales/ta.ts:55-62                       │ FAIL   │ FAIL   │ same    │ none                      │
│ R6-typescript-10 │ inside │ excalidraw/packages/element/src/embeddable.ts:218-218             │ PASS   │ PASS   │ same    │ 2                         │
└──────────────────┴────────┴───────────────────────────────────────────────────────────────────┴────────┴────────┴─────────┴───────────────────────────┘
  6a-all: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 1
                                      Scores (held-out (40), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     2 / 2 / 0.400 │   0 / 1 / 0.095 │   2 / 3 / 0.248 │       4 / 6 / 7 │     2 / 3 / 0.467 │   0 / 2 / 0.195 │   2 / 5 / 0.331 │       6 / 7 / 8 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6a-all │     1 / 2 / 0.300 │   0 / 2 / 0.200 │   1 / 4 / 0.250 │       4 / 6 / 6 │     2 / 3 / 0.500 │   0 / 2 / 0.200 │   2 / 5 / 0.350 │       6 / 7 / 7 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXX..............  3/10  (30%)
  6a-all               span-hit@5 all  XXXXXXXX............  4/10  (40%)
─────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), typescript): 6a-all strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────
R6-typescript-01 (6a-all)  Expected: packages/zod/src/v4/locales/ms.ts:55-60 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/eo.ts:48-86 (error) read to 84, unit-hit rank none  Failed Reason: a
hit at rank 14, below rank 5
R6-typescript-03 (6a-all)  Expected: packages/bench/memory/own-props.ts:21-24 in the read lines of a top-5 piece  Got: top 1 packages/bench/memory/own-props.ts:38-46 (describe) read to 46, unit-hit rank 1  Failed Reason:
a hit at rank 15, below rank 5
R6-typescript-05 (6a-all)  Expected: packages/zod/src/v4/locales/th.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/checks.ts:435-455 (checks.$constructor callback) read to 455, unit-hit 
rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-typescript-07 (6a-all)  Expected: packages/zod/src/v4/locales/nl.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:118-144 (error) read to 144, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R6-typescript-08 (6a-all)  Expected: packages/excalidraw/renderer/staticSvgScene.ts:935-937 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/scene/export.ts:1145-1188 (exportToSvg) read to 1188, 
unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-typescript-09 (6a-all)  Expected: packages/zod/src/v4/locales/ta.ts:55-62 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ckb.ts:52-96 (error) read to 95, unit-hit rank 6  Failed Reason: no 
top-50 piece's read lines overlap the answer
──────────────────────────────────────────────────────────────────────────────────── held-out (40), tsx: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────────
                                                                  Case Report (held-out (40), tsx)                                                                  
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                              ┃ 6-base ┃ 6a-all ┃ Delta   ┃ 6a-all span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-tsx-01 │ inside │ excalidraw/excalidraw-app/components/TopErrorBoundary.tsx:63-72                     │ FAIL   │ FAIL   │ same    │ 42                        │
│ R6-tsx-02 │ inside │ excalidraw/packages/excalidraw/tests/elementLocking.test.tsx:69-72                  │ FAIL   │ FAIL   │ same    │ none                      │
│ R6-tsx-03 │ past   │ excalidraw/packages/excalidraw/tests/dragCreate.test.tsx:519-529                    │ FAIL   │ FAIL   │ same    │ 13                        │
│ R6-tsx-04 │ past   │ excalidraw/packages/element/tests/frame.test.tsx:114-114                            │ FAIL   │ FAIL   │ same    │ 21                        │
│ R6-tsx-05 │ past   │ excalidraw/packages/excalidraw/tests/hostAbstraction.test.tsx:263-270               │ PASS   │ PASS   │ same    │ 1                         │
│ R6-tsx-06 │ past   │ excalidraw/packages/excalidraw/actions/actionProperties.test.tsx:74-84              │ FAIL   │ PASS   │ FIXED ✓ │ 4                         │
│ R6-tsx-07 │ inside │ excalidraw/excalidraw-app/collab/Collab.tsx:173-176                                 │ PASS   │ PASS   │ same    │ 1                         │
│ R6-tsx-08 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:619-620      │ PASS   │ PASS   │ same    │ 4                         │
│ R6-tsx-09 │ inside │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:556-559              │ FAIL   │ FAIL   │ same    │ none                      │
│ R6-tsx-10 │ inside │ excalidraw/packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 │ FAIL   │ FAIL   │ same    │ none                      │
└───────────┴────────┴─────────────────────────────────────────────────────────────────────────────────────┴────────┴────────┴─────────┴───────────────────────────┘
  6a-all: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 1
                                          Scores (held-out (40), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                          
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     0 / 1 / 0.100 │   1 / 2 / 0.300 │   1 / 3 / 0.200 │       3 / 4 / 6 │     0 / 0 / 0.033 │   0 / 3 / 0.207 │   0 / 3 / 0.120 │       4 / 4 / 6 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6a-all │     1 / 1 / 0.200 │   1 / 3 / 0.300 │   2 / 4 / 0.250 │       4 / 5 / 7 │     0 / 1 / 0.050 │   0 / 2 / 0.167 │   0 / 3 / 0.108 │       3 / 4 / 6 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXX..............  3/10  (30%)
  6a-all               span-hit@5 all  XXXXXXXX............  4/10  (40%)
────────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), tsx): 6a-all strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────────
R6-tsx-01 (6a-all)  Expected: excalidraw-app/components/TopErrorBoundary.tsx:63-72 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.viewport.ts:451-502 (AppViewport) read to 502, unit-hit
rank none  Failed Reason: a hit at rank 42, below rank 5
R6-tsx-02 (6a-all)  Expected: packages/excalidraw/tests/elementLocking.test.tsx:69-72 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/renderEnvironmentLabels.test.tsx:105-110 (when dragging a 
bound shape) read to 110, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-03 (6a-all)  Expected: packages/excalidraw/tests/dragCreate.test.tsx:519-529 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.textTool.ts:315-379 (AppTextTool) read to 379, 
unit-hit rank none  Failed Reason: a hit at rank 13, below rank 5
R6-tsx-04 (6a-all)  Expected: packages/element/tests/frame.test.tsx:114-114 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/wrap.test.tsx:690-726 (frames) read to 726, unit-hit rank none  Failed 
Reason: a hit at rank 21, below rank 5
R6-tsx-09 (6a-all)  Expected: packages/excalidraw/components/Stats/stats.test.tsx:556-559 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/bucketFill.test.tsx:455-468 (shows fill color, fill style
and opacity in the panel when the tool is active) read to 468, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-10 (6a-all)  Expected: packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:152-163 
(handleAiRepairClick) read to 163, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
──────────────────────────────────────────────────────────────────────────────────────────────── Totals and facts (6a-all) ─────────────────────────────────────────────────────────────────────────────────────────────────
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃        ┃ dev span-hit@5 run 1 / run ┃                ┃                          ┃ held-out span-hit@5 run 1  ┃                     ┃ held-out span              ┃                           ┃ seconds per query (not     ┃
┃ Arm    ┃ 2                          ┃ dev unit-hit@5 ┃ dev span recall@10/20/50 ┃ / run 2                    ┃ held-out unit-hit@5 ┃ recall@10/20/50            ┃ median top-5 tokens (dev) ┃ compared)                  ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ 6-base │ 88 / 88                    │ 91             │ 97 / 102 / 109           │ 19 / 19                    │ 21                  │ 24 / 29 / 32               │ 2024.0                    │ 0.849                      │
├────────┼────────────────────────────┼────────────────┼──────────────────────────┼────────────────────────────┼─────────────────────┼────────────────────────────┼───────────────────────────┼────────────────────────────┤
│ 6a-all │ 93 / 93                    │ 91             │ 99 / 105 / 114           │ 21 / 21                    │ 21                  │ 24 / 30 / 32               │ 2012.5                    │ 0.853                      │
└────────┴────────────────────────────┴────────────────┴──────────────────────────┴────────────────────────────┴─────────────────────┴────────────────────────────┴───────────────────────────┴────────────────────────────┘
  facts run 1: {'chunks': 14396, 'with_header': 9338, 'stored': 14396, 'merged': 0}
  Repeat runs: stable (run 1 = run 2, seconds and base run path excluded)
                                                                       Keep rule (QAD19, sign-test bar p < 0.05)                                                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━┓
┃ Step   ┃ dev flips run 1 (step hit, base miss / reverse) ┃ dev flips run 2 ┃ net flips ┃ sign test p ┃ languages won ┃ held-out hits step / base (run 1) ┃ held-out flips ┃ verdict ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━┩
│ 6a-all │ 5 / 0                                           │ 5 / 0           │ 5         │ 0.062500    │ 2             │ 21 / 19                           │ 2 / 0          │ dropped │
└────────┴─────────────────────────────────────────────────┴─────────────────┴───────────┴─────────────┴───────────────┴───────────────────────────────────┴────────────────┴─────────┘
╭─────────────────────────────────────────────────────────────────────────────────────────────────────── Conclusion ───────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ Verdict: 6a-all: dev span-hit@5 93/120, held-out 21/40. Base 6-base: 88, held-out 19. QAD19: dropped                                                                                                                     │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## Step 6a-all (against 6a)

Command: `.venv-app/bin/python shared/retrieval.py --print-r6 6a-all shared/data/runs/20261120-102335-p4-r6-6a-all 6a shared/data/runs/20261119-183218-p4-r6-6a 0.05`, exit 0.

```
╭─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ P4 round 6, step 6a-all against 6a                                                                                      │
│ one change on 6a: every chunk of a renamed unit carries the name header (window 1 and units of 512 tokens or fewer too) │
│ 2 runs × 2 arms × (120 dev + 40 held-out queries); top 50 saved                                                         │
╰─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
  app HEAD 85d985a596b2; queries-r5.json sha256 c7f29ed7516489f3; queries-r6-heldout.json sha256 7a5aee2ba2132b67; chunks r6-chunks-6a-all.json sha256 dc3d7924e254153f; threads {'EMBED_THREADS': '8', 'OMP_NUM_THREADS': 
'8'}; network_calls 0; gates passed
─────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), python: 30 queries, strict span-hit@5 ────────────────────────────────────────────────────────────────────────────────
                                            Case Report (dev set (120 frozen), python)                                            
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                             ┃ 6a   ┃ 6a-all ┃ Delta ┃ 6a-all span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-python-01 │ inside │ flask/src/flask/views.py:44-45                     │ PASS │ PASS   │ same  │ 3                         │
│ R4-python-02 │ inside │ requests/src/requests/models.py:196-197            │ PASS │ PASS   │ same  │ 2                         │
│ R4-python-03 │ inside │ flask/src/flask/json/provider.py:38-39             │ PASS │ PASS   │ same  │ 1                         │
│ R4-python-04 │ past   │ requests/docs/_themes/flask_theme_support.py:65-65 │ PASS │ PASS   │ same  │ 3                         │
│ R4-python-05 │ inside │ flask/src/flask/wrappers.py:33-43                  │ PASS │ PASS   │ same  │ 1                         │
│ R4-python-06 │ past   │ requests/src/requests/sessions.py:500-503          │ PASS │ PASS   │ same  │ 2                         │
│ R4-python-07 │ past   │ flask/src/flask/templating.py:108-120              │ PASS │ PASS   │ same  │ 5                         │
│ R4-python-08 │ inside │ requests/src/requests/structures.py:27-36          │ PASS │ PASS   │ same  │ 1                         │
│ R4-python-09 │ past   │ flask/src/flask/blueprints.py:94-95                │ PASS │ PASS   │ same  │ 1                         │
│ R4-python-10 │ past   │ requests/src/requests/adapters.py:226-237          │ PASS │ PASS   │ same  │ 3                         │
│ R4-python-11 │ inside │ flask/src/flask/ctx.py:271-273                     │ PASS │ PASS   │ same  │ 3                         │
│ R4-python-12 │ inside │ requests/src/requests/adapters.py:661-663          │ FAIL │ FAIL   │ same  │ 19                        │
│ R4-python-13 │ inside │ flask/src/flask/sansio/app.py:622-628              │ PASS │ PASS   │ same  │ 2                         │
│ R4-python-14 │ past   │ requests/src/requests/models.py:812-816            │ FAIL │ FAIL   │ same  │ none                      │
│ R4-python-15 │ past   │ flask/src/flask/sansio/scaffold.py:110-126         │ PASS │ PASS   │ same  │ 4                         │
│ R4-python-16 │ past   │ requests/src/requests/help.py:115-123              │ PASS │ PASS   │ same  │ 2                         │
│ R4-python-17 │ past   │ flask/src/flask/json/provider.py:176-179           │ PASS │ PASS   │ same  │ 2                         │
│ R4-python-18 │ past   │ requests/src/requests/auth.py:190-197              │ PASS │ PASS   │ same  │ 3                         │
│ R4-python-19 │ inside │ flask/src/flask/helpers.py:440-444                 │ PASS │ PASS   │ same  │ 1                         │
│ R4-python-20 │ inside │ requests/src/requests/sessions.py:211-214          │ PASS │ PASS   │ same  │ 1                         │
│ R5-python-01 │ past   │ flask/src/flask/cli.py:191-192                     │ FAIL │ FAIL   │ same  │ 9                         │
│ R5-python-02 │ inside │ requests/src/requests/models.py:958-959            │ FAIL │ FAIL   │ same  │ 9                         │
│ R5-python-03 │ inside │ flask/src/flask/testing.py:130-133                 │ PASS │ PASS   │ same  │ 1                         │
│ R5-python-04 │ past   │ requests/src/requests/cookies.py:89-93             │ FAIL │ FAIL   │ same  │ 24                        │
│ R5-python-05 │ past   │ flask/src/flask/sansio/blueprints.py:98-102        │ PASS │ PASS   │ same  │ 1                         │
│ R5-python-06 │ past   │ requests/src/requests/adapters.py:360-363          │ PASS │ PASS   │ same  │ 1                         │
│ R5-python-07 │ past   │ flask/src/flask/sessions.py:162-169                │ PASS │ PASS   │ same  │ 2                         │
│ R5-python-08 │ inside │ requests/src/requests/models.py:293-295            │ PASS │ PASS   │ same  │ 5                         │
│ R5-python-09 │ inside │ flask/src/flask/config.py:69-73                    │ PASS │ PASS   │ same  │ 1                         │
│ R5-python-10 │ inside │ requests/tests/testserver/server.py:61-65          │ PASS │ PASS   │ same  │ 1                         │
└──────────────┴────────┴────────────────────────────────────────────────────┴──────┴────────┴───────┴───────────────────────────┘
  6a-all: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                       Scores (dev set (120 frozen), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6a     │     8 / 13 / 0.665 │   3 / 12 / 0.437 │ 11 / 25 / 0.551 │    27 / 28 / 29 │     8 / 13 / 0.676 │   9 / 12 / 0.697 │ 17 / 25 / 0.686 │    28 / 30 / 30 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6a-all │     8 / 13 / 0.665 │   3 / 12 / 0.437 │ 11 / 25 / 0.551 │    27 / 28 / 29 │     8 / 13 / 0.676 │   9 / 12 / 0.697 │ 17 / 25 / 0.686 │    28 / 30 / 30 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6a                   span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
  6a-all               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
───────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), python): 6a-all strict span-hit@5 misses ──────────────────────────────────────────────────────────────────────
R4-python-12 (6a-all)  Expected: src/requests/adapters.py:661-663 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:455-510 (get_connection_with_tls_context) read to 510, unit-hit rank none  Failed 
Reason: a hit at rank 19, below rank 5
R4-python-14 (6a-all)  Expected: src/requests/models.py:812-816 in the read lines of a top-5 piece  Got: top 1 src/requests/sessions.py:370-392 (rebuild_method) read to 392, unit-hit rank 7  Failed Reason: no top-50 
piece's read lines overlap the answer
R5-python-01 (6a-all)  Expected: src/flask/cli.py:191-192 in the read lines of a top-5 piece  Got: top 1 src/flask/cli.py:120-175 (find_app_by_string) read to 175, unit-hit rank 1  Failed Reason: a hit at rank 9, below 
rank 5
R5-python-02 (6a-all)  Expected: src/requests/models.py:958-959 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:138-139 (StreamConsumedError) read to 139, unit-hit rank 10  Failed Reason: a hit 
at rank 9, below rank 5
R5-python-04 (6a-all)  Expected: src/requests/cookies.py:89-93 in the read lines of a top-5 piece  Got: top 1 src/requests/sessions.py:237-278 (resolve_redirects) read to 278, unit-hit rank 7  Failed Reason: a hit at 
rank 24, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), javascript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                               Case Report (dev set (120 frozen), javascript)                                                
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                    ┃ 6a   ┃ 6a-all ┃ Delta ┃ 6a-all span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-javascript-01 │ past   │ chartjs/src/scales/scale.time.js:273-277                  │ PASS │ PASS   │ same  │ 1                         │
│ R4-javascript-02 │ inside │ excalidraw/scripts/release.js:53-59                       │ PASS │ PASS   │ same  │ 2                         │
│ R4-javascript-03 │ inside │ chartjs/src/core/core.scale.js:174-177                    │ FAIL │ FAIL   │ same  │ none                      │
│ R4-javascript-04 │ past   │ excalidraw/scripts/woff2/woff2-vite-plugins.js:77-92      │ PASS │ PASS   │ same  │ 1                         │
│ R4-javascript-05 │ past   │ chartjs/src/scales/scale.timeseries.js:92-98              │ PASS │ PASS   │ same  │ 1                         │
│ R4-javascript-06 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:156-159 │ PASS │ PASS   │ same  │ 1                         │
│ R4-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:352-357          │ PASS │ PASS   │ same  │ 1                         │
│ R4-javascript-08 │ inside │ excalidraw/scripts/woff2/woff2-vite-plugins.js:16-18      │ PASS │ PASS   │ same  │ 1                         │
│ R4-javascript-09 │ past   │ chartjs/src/plugins/plugin.tooltip.js:926-932             │ PASS │ PASS   │ same  │ 1                         │
│ R4-javascript-10 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:84-91   │ PASS │ PASS   │ same  │ 1                         │
│ R4-javascript-11 │ inside │ chartjs/src/controllers/controller.bar.js:579-587         │ PASS │ PASS   │ same  │ 1                         │
│ R4-javascript-12 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:103-111 │ PASS │ PASS   │ same  │ 2                         │
│ R4-javascript-13 │ inside │ chartjs/src/core/core.controller.js:126-132               │ PASS │ PASS   │ same  │ 1                         │
│ R4-javascript-14 │ inside │ chartjs/src/elements/element.bar.js:148-154               │ PASS │ PASS   │ same  │ 3                         │
│ R4-javascript-15 │ inside │ chartjs/src/plugins/plugin.decimation.js:220-234          │ PASS │ PASS   │ same  │ 1                         │
│ R4-javascript-16 │ inside │ chartjs/src/core/core.scale.js:185-197                    │ FAIL │ FAIL   │ same  │ none                      │
│ R4-javascript-17 │ past   │ chartjs/src/core/core.layouts.js:392-403                  │ FAIL │ FAIL   │ same  │ 6                         │
│ R4-javascript-18 │ past   │ chartjs/src/controllers/controller.doughnut.js:100-118    │ PASS │ PASS   │ same  │ 2                         │
│ R4-javascript-19 │ inside │ chartjs/src/core/core.controller.js:136-137               │ PASS │ PASS   │ same  │ 1                         │
│ R4-javascript-20 │ past   │ chartjs/src/elements/element.line.js:333-342              │ PASS │ PASS   │ same  │ 1                         │
│ R5-javascript-01 │ inside │ chartjs/src/plugins/plugin.tooltip.js:811-814             │ PASS │ PASS   │ same  │ 1                         │
│ R5-javascript-02 │ past   │ chartjs/src/plugins/plugin.decimation.js:276-277          │ PASS │ PASS   │ same  │ 3                         │
│ R5-javascript-03 │ past   │ chartjs/src/plugins/plugin.decimation.js:137-142          │ PASS │ PASS   │ same  │ 2                         │
│ R5-javascript-04 │ inside │ chartjs/src/core/core.animation.js:67-72                  │ FAIL │ FAIL   │ same  │ 18                        │
│ R5-javascript-05 │ inside │ chartjs/src/plugins/plugin.legend.js:305-308              │ PASS │ PASS   │ same  │ 1                         │
│ R5-javascript-06 │ past   │ chartjs/src/core/core.controller.js:376-379               │ FAIL │ FAIL   │ same  │ 16                        │
│ R5-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:79-84            │ PASS │ PASS   │ same  │ 1                         │
│ R5-javascript-08 │ past   │ chartjs/src/plugins/plugin.tooltip.js:536-543             │ PASS │ PASS   │ same  │ 2                         │
│ R5-javascript-09 │ past   │ chartjs/src/core/core.scale.js:680-682                    │ PASS │ PASS   │ same  │ 1                         │
│ R5-javascript-10 │ inside │ chartjs/src/core/core.scale.js:710-717                    │ PASS │ PASS   │ same  │ 2                         │
└──────────────────┴────────┴───────────────────────────────────────────────────────────┴──────┴────────┴───────┴───────────────────────────┘
  6a-all: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                     Scores (dev set (120 frozen), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6a     │     8 / 12 / 0.667 │   8 / 13 / 0.700 │ 16 / 25 / 0.683 │    26 / 28 / 28 │     7 / 11 / 0.590 │   4 / 12 / 0.528 │ 11 / 23 / 0.559 │    27 / 28 / 29 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6a-all │     9 / 12 / 0.689 │   8 / 13 / 0.700 │ 17 / 25 / 0.694 │    26 / 28 / 28 │     7 / 11 / 0.580 │   4 / 12 / 0.530 │ 11 / 23 / 0.555 │    27 / 28 / 29 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6a                   span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
  6a-all               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
─────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), javascript): 6a-all strict span-hit@5 misses ────────────────────────────────────────────────────────────────────
R4-javascript-03 (6a-all)  Expected: src/core/core.scale.js:174-177 in the read lines of a top-5 piece  Got: top 1 src/core/core.config.js:40-53 (determineAxis) read to 53, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R4-javascript-16 (6a-all)  Expected: src/core/core.scale.js:185-197 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:345-378 (update) read to 378, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R4-javascript-17 (6a-all)  Expected: src/core/core.layouts.js:392-403 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:85-103 (buildLayoutBoxes) read to 103, unit-hit rank 2  Failed Reason: a hit 
at rank 6, below rank 5
R5-javascript-04 (6a-all)  Expected: src/core/core.animation.js:67-72 in the read lines of a top-5 piece  Got: top 1 src/core/core.animations.js:73-132 (Animations) read to 132, unit-hit rank none  Failed Reason: a hit 
at rank 18, below rank 5
R5-javascript-06 (6a-all)  Expected: src/core/core.controller.js:376-379 in the read lines of a top-5 piece  Got: top 1 src/types/layout.d.ts:5-65 (LayoutItem) read to 65, unit-hit rank 6  Failed Reason: a hit at rank 
16, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), typescript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                                       Case Report (dev set (120 frozen), typescript)                                                       
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                             ┃ 6a   ┃ 6a-all ┃ Delta       ┃ 6a-all span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-typescript-01 │ past   │ chartjs/src/helpers/helpers.config.ts:98-106                       │ PASS │ PASS   │ same        │ 2                         │
│ R4-typescript-02 │ inside │ excalidraw/packages/excalidraw/components/App.duplicate.ts:292-304 │ PASS │ PASS   │ same        │ 2                         │
│ R4-typescript-03 │ inside │ zod/packages/tsc/generate.ts:66-67                                 │ PASS │ PASS   │ same        │ 2                         │
│ R4-typescript-04 │ inside │ chartjs/src/helpers/helpers.config.ts:138-145                      │ PASS │ PASS   │ same        │ 2                         │
│ R4-typescript-05 │ past   │ excalidraw/packages/element/src/dragElements.ts:99-104             │ PASS │ PASS   │ same        │ 1                         │
│ R4-typescript-06 │ inside │ zod/packages/zod/src/v4/core/registries.ts:37-41                   │ FAIL │ FAIL   │ same        │ 9                         │
│ R4-typescript-07 │ past   │ chartjs/src/elements/element.arc.ts:448-464                        │ PASS │ PASS   │ same        │ 5                         │
│ R4-typescript-08 │ inside │ excalidraw/packages/element/src/transform.ts:692-701               │ PASS │ PASS   │ same        │ 1                         │
│ R4-typescript-09 │ past   │ zod/packages/bench/init.ts:15-19                                   │ FAIL │ FAIL   │ same        │ none                      │
│ R4-typescript-10 │ past   │ chartjs/src/helpers/helpers.canvas.ts:237-243                      │ FAIL │ FAIL   │ same        │ 43                        │
│ R4-typescript-11 │ past   │ excalidraw/packages/excalidraw/components/App.flowchart.ts:165-165 │ PASS │ PASS   │ same        │ 1                         │
│ R4-typescript-12 │ inside │ zod/packages/zod/src/v4/locales/sv.ts:6-12                         │ PASS │ PASS   │ same        │ 2                         │
│ R4-typescript-13 │ past   │ chartjs/src/core/core.adapters.ts:57-62                            │ PASS │ PASS   │ same        │ 2                         │
│ R4-typescript-14 │ past   │ excalidraw/packages/element/src/arrows/focus.ts:499-501            │ PASS │ PASS   │ same        │ 1                         │
│ R4-typescript-15 │ inside │ zod/packages/zod/src/v4/core/json-schema-processors.ts:430-437     │ PASS │ PASS   │ same        │ 1                         │
│ R4-typescript-16 │ past   │ chartjs/src/elements/element.arc.ts:183-189                        │ PASS │ PASS   │ same        │ 1                         │
│ R4-typescript-17 │ inside │ excalidraw/packages/excalidraw/scene/export.ts:367-377             │ PASS │ PASS   │ same        │ 1                         │
│ R4-typescript-18 │ inside │ zod/packages/zod/src/v4/locales/km.ts:6-12                         │ FAIL │ FAIL   │ same        │ 30                        │
│ R4-typescript-19 │ past   │ chartjs/src/helpers/helpers.extras.ts:129-131                      │ PASS │ PASS   │ same        │ 2                         │
│ R4-typescript-20 │ inside │ excalidraw/packages/excalidraw/snapping.ts:932-940                 │ FAIL │ PASS   │ FIXED ✓     │ 4                         │
│ R5-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/eo.ts:70-72                        │ PASS │ PASS   │ same        │ 2                         │
│ R5-typescript-02 │ inside │ chartjs/src/elements/element.arc.ts:17-21                          │ FAIL │ FAIL   │ same        │ 7                         │
│ R5-typescript-03 │ inside │ excalidraw/packages/excalidraw/components/App.wheel.ts:43-50       │ PASS │ PASS   │ same        │ 1                         │
│ R5-typescript-04 │ inside │ zod/packages/zod/src/v4/locales/ja.ts:6-12                         │ PASS │ PASS   │ same        │ 3                         │
│ R5-typescript-05 │ past   │ excalidraw/packages/element/src/duplicate.ts:559-564               │ PASS │ FAIL   │ REGRESSED ✗ │ 7                         │
│ R5-typescript-06 │ inside │ excalidraw/packages/excalidraw/components/App.selection.ts:568-573 │ PASS │ PASS   │ same        │ 2                         │
│ R5-typescript-07 │ past   │ zod/packages/zod/src/v4/locales/gu.ts:105-109                      │ FAIL │ FAIL   │ same        │ 41                        │
│ R5-typescript-08 │ inside │ chartjs/src/elements/element.point.ts:62-65                        │ FAIL │ FAIL   │ same        │ 13                        │
│ R5-typescript-09 │ past   │ excalidraw/packages/excalidraw/actions/actionStyles.ts:162-170     │ PASS │ PASS   │ same        │ 4                         │
│ R5-typescript-10 │ past   │ zod/packages/zod/src/v4/locales/fr.ts:69-69                        │ FAIL │ FAIL   │ same        │ none                      │
└──────────────────┴────────┴────────────────────────────────────────────────────────────────────┴──────┴────────┴─────────────┴───────────────────────────┘
  6a-all: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 1
                                     Scores (dev set (120 frozen), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6a     │     5 / 10 / 0.528 │   3 / 11 / 0.399 │  8 / 21 / 0.463 │    24 / 25 / 28 │      6 / 9 / 0.528 │   4 / 10 / 0.445 │ 10 / 19 / 0.487 │    23 / 26 / 26 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6a-all │     4 / 11 / 0.489 │   4 / 10 / 0.440 │  8 / 21 / 0.464 │    24 / 25 / 28 │     5 / 10 / 0.489 │    5 / 9 / 0.475 │ 10 / 19 / 0.482 │    23 / 25 / 27 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6a                   span-hit@5 all  XXXXXXXXXXXXXX......  21/30  (70%)
  6a-all               span-hit@5 all  XXXXXXXXXXXXXX......  21/30  (70%)
─────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), typescript): 6a-all strict span-hit@5 misses ────────────────────────────────────────────────────────────────────
R4-typescript-06 (6a-all)  Expected: packages/zod/src/v4/core/registries.ts:37-41 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:695-718 (finalize) read to 718, unit-hit rank 9 
Failed Reason: a hit at rank 9, below rank 5
R4-typescript-09 (6a-all)  Expected: packages/bench/init.ts:15-19 in the read lines of a top-5 piece  Got: top 1 packages/bench/compile-output.ts:182-190 (nestedClonePath) read to 190, unit-hit rank none  Failed Reason: 
no top-50 piece's read lines overlap the answer
R4-typescript-10 (6a-all)  Expected: src/helpers/helpers.canvas.ts:237-243 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.curve.ts:186-223 (_updateBezierControlPoints) read to 223, unit-hit rank none 
Failed Reason: a hit at rank 43, below rank 5
R4-typescript-18 (6a-all)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/checks.ts:568-585 (anonymous) read to 585, unit-hit rank none  Failed 
Reason: a hit at rank 30, below rank 5
R5-typescript-02 (6a-all)  Expected: src/elements/element.arc.ts:17-21 in the read lines of a top-5 piece  Got: top 1 src/elements/element.arc.ts:41-57 (clipArc) read to 57, unit-hit rank 7  Failed Reason: a hit at rank 
7, below rank 5
R5-typescript-05 (6a-all)  Expected: packages/element/src/duplicate.ts:559-564 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/onDuplicate.test.tsx:741-796 (should clear references to vetoed 
duplicates) read to 793, unit-hit rank 7  Failed Reason: a hit at rank 7, below rank 5
R5-typescript-07 (6a-all)  Expected: packages/zod/src/v4/locales/gu.ts:105-109 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v3/ZodError.ts:63-66 (ZodInvalidUnionDiscriminatorIssue) read to 66, unit-hit
rank none  Failed Reason: a hit at rank 41, below rank 5
R5-typescript-08 (6a-all)  Expected: src/elements/element.point.ts:62-65 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:1196-1239 (_handleEvent) read to 1239, unit-hit rank none  Failed 
Reason: a hit at rank 13, below rank 5
R5-typescript-10 (6a-all)  Expected: packages/zod/src/v4/locales/fr.ts:69-69 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:5-29 (error) read to 29, unit-hit rank none  Failed Reason: no
top-50 piece's read lines overlap the answer
───────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), tsx: 30 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                          Case Report (dev set (120 frozen), tsx)                                                          
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                         ┃ 6a   ┃ 6a-all ┃ Delta ┃ 6a-all span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-tsx-01 │ past   │ excalidraw/packages/excalidraw/tests/pixelSnap.test.tsx:248-254                │ PASS │ PASS   │ same  │ 2                         │
│ R4-tsx-02 │ past   │ zod/packages/docs/components/platinum.tsx:41-47                                │ PASS │ PASS   │ same  │ 1                         │
│ R4-tsx-03 │ past   │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:224-237         │ PASS │ PASS   │ same  │ 1                         │
│ R4-tsx-04 │ inside │ zod/packages/docs/components/github-star-pill.tsx:4-6                          │ FAIL │ FAIL   │ same  │ 25                        │
│ R4-tsx-05 │ inside │ excalidraw/packages/excalidraw/tests/fitToContent.test.tsx:276-280             │ PASS │ PASS   │ same  │ 1                         │
│ R4-tsx-06 │ inside │ zod/packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32                         │ PASS │ PASS   │ same  │ 3                         │
│ R4-tsx-07 │ past   │ excalidraw/packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109  │ FAIL │ FAIL   │ same  │ 18                        │
│ R4-tsx-08 │ past   │ zod/packages/docs/app/og.png/route.tsx:81-89                                   │ PASS │ PASS   │ same  │ 3                         │
│ R4-tsx-09 │ inside │ excalidraw/packages/excalidraw/tests/flip.test.tsx:860-872                     │ FAIL │ FAIL   │ same  │ 20                        │
│ R4-tsx-10 │ inside │ zod/packages/docs/app/blog//page.tsx:45-50                                     │ FAIL │ FAIL   │ same  │ 26                        │
│ R4-tsx-11 │ inside │ excalidraw/packages/excalidraw/tests/onDuplicate.test.tsx:154-162              │ PASS │ PASS   │ same  │ 2                         │
│ R4-tsx-12 │ inside │ zod/packages/docs/components/silver.tsx:29-34                                  │ PASS │ PASS   │ same  │ 1                         │
│ R4-tsx-13 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 │ PASS │ PASS   │ same  │ 1                         │
│ R4-tsx-14 │ past   │ zod/packages/docs/components/blog-toc.tsx:76-78                                │ FAIL │ FAIL   │ same  │ 39                        │
│ R4-tsx-15 │ past   │ excalidraw/packages/element/tests/resize.test.tsx:1349-1355                    │ PASS │ PASS   │ same  │ 1                         │
│ R4-tsx-16 │ inside │ zod/packages/docs/app/blog/page.tsx:8-10                                       │ PASS │ PASS   │ same  │ 2                         │
│ R4-tsx-17 │ past   │ excalidraw/packages/excalidraw/tests/search.test.tsx:89-94                     │ PASS │ PASS   │ same  │ 5                         │
│ R4-tsx-18 │ inside │ zod/packages/docs/components/blog-toc.tsx:50-53                                │ PASS │ PASS   │ same  │ 1                         │
│ R4-tsx-19 │ past   │ excalidraw/excalidraw-app/ExcalidrawPlusIframeExport.tsx:147-150               │ PASS │ PASS   │ same  │ 2                         │
│ R4-tsx-20 │ inside │ zod/packages/docs/components/bronze.tsx:3-8                                    │ PASS │ PASS   │ same  │ 1                         │
│ R5-tsx-01 │ past   │ excalidraw/packages/excalidraw/actions/actionDeleteSelected.tsx:311-316        │ FAIL │ FAIL   │ same  │ none                      │
│ R5-tsx-02 │ past   │ zod/packages/docs/components/gold.tsx:46-53                                    │ PASS │ PASS   │ same  │ 1                         │
│ R5-tsx-03 │ inside │ excalidraw/packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159      │ FAIL │ FAIL   │ same  │ 30                        │
│ R5-tsx-04 │ past   │ excalidraw/packages/excalidraw/tests/excalidraw.test.tsx:476-488               │ PASS │ PASS   │ same  │ 1                         │
│ R5-tsx-05 │ past   │ excalidraw/packages/excalidraw/components/Sidebar/Sidebar.test.tsx:128-139     │ PASS │ PASS   │ same  │ 3                         │
│ R5-tsx-06 │ inside │ excalidraw/packages/excalidraw/components/FilledButton.tsx:61-65               │ PASS │ PASS   │ same  │ 1                         │
│ R5-tsx-07 │ inside │ excalidraw/packages/excalidraw/tests/stickyNotes.test.tsx:804-809              │ PASS │ PASS   │ same  │ 1                         │
│ R5-tsx-08 │ inside │ excalidraw/excalidraw-app/share/ShareDialog.tsx:202-205                        │ PASS │ PASS   │ same  │ 2                         │
│ R5-tsx-09 │ past   │ excalidraw/packages/excalidraw/actions/actionFlip.test.tsx:156-158             │ FAIL │ FAIL   │ same  │ 33                        │
│ R5-tsx-10 │ inside │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:661-664 │ PASS │ PASS   │ same  │ 1                         │
└───────────┴────────┴────────────────────────────────────────────────────────────────────────────────┴──────┴────────┴───────┴───────────────────────────┘
  6a-all: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                        Scores (dev set (120 frozen), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6a     │     8 / 11 / 0.622 │   6 / 11 / 0.511 │ 14 / 22 / 0.567 │    22 / 22 / 28 │     8 / 12 / 0.667 │   7 / 12 / 0.619 │ 15 / 24 / 0.643 │    26 / 28 / 29 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6a-all │     7 / 11 / 0.589 │   6 / 11 / 0.524 │ 13 / 22 / 0.557 │    22 / 24 / 29 │     7 / 12 / 0.613 │   4 / 12 / 0.496 │ 11 / 24 / 0.555 │    27 / 28 / 29 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6a                   span-hit@5 all  XXXXXXXXXXXXXXX.....  22/30  (73%)
  6a-all               span-hit@5 all  XXXXXXXXXXXXXXX.....  22/30  (73%)
─────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), tsx): 6a-all strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────
R4-tsx-04 (6a-all)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/github-star-pill.tsx:8-10 (GitHubMark) read to 10, unit-hit rank 1  
Failed Reason: a hit at rank 25, below rank 5
R4-tsx-07 (6a-all)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/types.ts:27-45 (ChatMessage) read 
to 45, unit-hit rank 2  Failed Reason: a hit at rank 18, below rank 5
R4-tsx-09 (6a-all)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionFlip.test.tsx:83-128 (flipping arrowheads) read to 127, 
unit-hit rank none  Failed Reason: a hit at rank 20, below rank 5
R4-tsx-10 (6a-all)  Expected: packages/docs/app/blog//page.tsx:45-50 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/blog-toc.tsx:25-57 (BlogToc) read to 57, unit-hit rank 7  Failed Reason: a hit 
at rank 26, below rank 5
R4-tsx-14 (6a-all)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/scroller.tsx:7-31 (Scroller) read to 31, unit-hit rank 3  Failed Reason: a
hit at rank 39, below rank 5
R5-tsx-01 (6a-all)  Expected: packages/excalidraw/actions/actionDeleteSelected.tsx:311-316 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.selection.ts:498-504 (SelectionChangeOptions) 
read to 504, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-tsx-03 (6a-all)  Expected: packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159 in the read lines of a top-5 piece  Got: top 1 examples/with-script-in-browser/components/ExampleApp.tsx:365-383 (onLinkOpen) 
read to 383, unit-hit rank 7  Failed Reason: a hit at rank 30, below rank 5
R5-tsx-09 (6a-all)  Expected: packages/excalidraw/actions/actionFlip.test.tsx:156-158 in the read lines of a top-5 piece  Got: top 1 packages/element/src/transform.ts:1024-1084 (convertToExcalidrawElements) read to 1078,
unit-hit rank none  Failed Reason: a hit at rank 33, below rank 5
─────────────────────────────────────────────────────────────────────────────────── held-out (40), python: 10 queries, strict span-hit@5 ───────────────────────────────────────────────────────────────────────────────────
                                            Case Report (held-out (40), python)                                             
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                       ┃ 6a   ┃ 6a-all ┃ Delta ┃ 6a-all span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-python-01 │ inside │ flask/src/flask/debughelpers.py:163-169      │ PASS │ PASS   │ same  │ 3                         │
│ R6-python-02 │ past   │ requests/src/requests/models.py:544-546      │ FAIL │ FAIL   │ same  │ 11                        │
│ R6-python-03 │ inside │ flask/src/flask/testing.py:59-63             │ PASS │ PASS   │ same  │ 1                         │
│ R6-python-04 │ inside │ requests/src/requests/auth.py:169-170        │ PASS │ PASS   │ same  │ 5                         │
│ R6-python-05 │ inside │ flask/src/flask/json/tag.py:278-280          │ PASS │ PASS   │ same  │ 1                         │
│ R6-python-06 │ past   │ requests/src/requests/cookies.py:259-265     │ PASS │ PASS   │ same  │ 2                         │
│ R6-python-07 │ inside │ flask/src/flask/sansio/blueprints.py:306-314 │ FAIL │ FAIL   │ same  │ 7                         │
│ R6-python-08 │ past   │ requests/src/requests/adapters.py:448-453    │ PASS │ PASS   │ same  │ 2                         │
│ R6-python-09 │ past   │ flask/src/flask/sessions.py:352-365          │ PASS │ PASS   │ same  │ 2                         │
│ R6-python-10 │ past   │ requests/src/requests/utils.py:214-223       │ PASS │ PASS   │ same  │ 1                         │
└──────────────┴────────┴──────────────────────────────────────────────┴──────┴────────┴───────┴───────────────────────────┘
  6a-all: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                        Scores (held-out (40), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6a     │     2 / 4 / 0.535 │   1 / 4 / 0.500 │   3 / 8 / 0.518 │     9 / 10 / 10 │     2 / 3 / 0.529 │   2 / 4 / 0.533 │   4 / 7 / 0.531 │     9 / 10 / 10 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6a-all │     2 / 4 / 0.535 │   1 / 4 / 0.500 │   3 / 8 / 0.518 │     9 / 10 / 10 │     2 / 3 / 0.529 │   2 / 4 / 0.533 │   4 / 7 / 0.531 │     9 / 10 / 10 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6a                   span-hit@5 all  XXXXXXXXXXXXXXXX....  8/10  (80%)
  6a-all               span-hit@5 all  XXXXXXXXXXXXXXXX....  8/10  (80%)
───────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), python): 6a-all strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R6-python-02 (6a-all)  Expected: src/requests/models.py:544-546 in the read lines of a top-5 piece  Got: top 1 src/requests/utils.py:810-860 (should_bypass_proxies) read to 860, unit-hit rank none  Failed Reason: a hit 
at rank 11, below rank 5
R6-python-07 (6a-all)  Expected: src/flask/sansio/blueprints.py:306-314 in the read lines of a top-5 piece  Got: top 1 src/flask/sansio/blueprints.py:214-261 (Blueprint) read to 258, unit-hit rank 7  Failed Reason: a hit
at rank 7, below rank 5
───────────────────────────────────────────────────────────────────────────────── held-out (40), javascript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                               Case Report (held-out (40), javascript)                                               
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                            ┃ 6a   ┃ 6a-all ┃ Delta ┃ 6a-all span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-javascript-01 │ past   │ chartjs/src/core/core.defaults.js:130-140         │ FAIL │ FAIL   │ same  │ 17                        │
│ R6-javascript-02 │ inside │ chartjs/src/core/core.controller.js:490-492       │ FAIL │ FAIL   │ same  │ 16                        │
│ R6-javascript-03 │ past   │ chartjs/src/core/core.scale.js:1196-1202          │ PASS │ PASS   │ same  │ 1                         │
│ R6-javascript-04 │ inside │ chartjs/src/plugins/plugin.title.js:35-38         │ FAIL │ FAIL   │ same  │ none                      │
│ R6-javascript-05 │ inside │ chartjs/src/core/core.animator.js:81-84           │ PASS │ PASS   │ same  │ 1                         │
│ R6-javascript-06 │ inside │ chartjs/src/plugins/plugin.tooltip.js:173-174     │ PASS │ PASS   │ same  │ 3                         │
│ R6-javascript-07 │ past   │ chartjs/src/controllers/controller.bar.js:345-350 │ PASS │ PASS   │ same  │ 1                         │
│ R6-javascript-08 │ past   │ chartjs/src/core/core.config.js:106-110           │ PASS │ PASS   │ same  │ 1                         │
│ R6-javascript-09 │ past   │ chartjs/src/core/core.scale.js:860-869            │ FAIL │ FAIL   │ same  │ 7                         │
│ R6-javascript-10 │ inside │ chartjs/src/core/core.scale.js:609-611            │ FAIL │ FAIL   │ same  │ 6                         │
└──────────────────┴────────┴───────────────────────────────────────────────────┴──────┴────────┴───────┴───────────────────────────┘
  6a-all: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                      Scores (held-out (40), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6a     │     1 / 2 / 0.325 │   3 / 3 / 0.629 │   4 / 5 / 0.477 │       8 / 9 / 9 │     0 / 2 / 0.160 │   2 / 4 / 0.600 │   2 / 6 / 0.380 │       8 / 9 / 9 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6a-all │     1 / 2 / 0.300 │   3 / 3 / 0.629 │   4 / 5 / 0.464 │       7 / 9 / 9 │     0 / 2 / 0.150 │   2 / 4 / 0.600 │   2 / 6 / 0.375 │       7 / 9 / 9 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6a                   span-hit@5 all  XXXXXXXXXX..........  5/10  (50%)
  6a-all               span-hit@5 all  XXXXXXXXXX..........  5/10  (50%)
─────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), javascript): 6a-all strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────
R6-javascript-01 (6a-all)  Expected: src/core/core.defaults.js:130-140 in the read lines of a top-5 piece  Got: top 1 src/scales/scale.time.js:199-262 (TimeScale) read to 262, unit-hit rank none  Failed Reason: a hit at 
rank 17, below rank 5
R6-javascript-02 (6a-all)  Expected: src/core/core.controller.js:490-492 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:624-674 (Chart) read to 673, unit-hit rank none  Failed Reason: a hit at
rank 16, below rank 5
R6-javascript-04 (6a-all)  Expected: src/plugins/plugin.title.js:35-38 in the read lines of a top-5 piece  Got: top 1 src/platform/platform.dom.js:213-224 (entries) read to 224, unit-hit rank none  Failed Reason: no 
top-50 piece's read lines overlap the answer
R6-javascript-09 (6a-all)  Expected: src/core/core.scale.js:860-869 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:762-822 (Scale) read to 822, unit-hit rank 2  Failed Reason: a hit at rank 7, 
below rank 5
R6-javascript-10 (6a-all)  Expected: src/core/core.scale.js:609-611 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:634-673 (fit) read to 673, unit-hit rank 6  Failed Reason: a hit at rank 6, below 
rank 5
───────────────────────────────────────────────────────────────────────────────── held-out (40), typescript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                       Case Report (held-out (40), typescript)                                                       
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                            ┃ 6a   ┃ 6a-all ┃ Delta ┃ 6a-all span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/ms.ts:55-60                       │ FAIL │ FAIL   │ same  │ 14                        │
│ R6-typescript-02 │ past   │ excalidraw/packages/common/debug.ts:84-94                         │ PASS │ PASS   │ same  │ 2                         │
│ R6-typescript-03 │ inside │ zod/packages/bench/memory/own-props.ts:21-24                      │ FAIL │ FAIL   │ same  │ 15                        │
│ R6-typescript-04 │ inside │ excalidraw/packages/excalidraw/charts/charts.helpers.ts:340-343   │ PASS │ PASS   │ same  │ 1                         │
│ R6-typescript-05 │ inside │ zod/packages/zod/src/v4/locales/th.ts:79-79                       │ FAIL │ FAIL   │ same  │ none                      │
│ R6-typescript-06 │ past   │ excalidraw/packages/excalidraw/animatedTrail.ts:98-106            │ PASS │ PASS   │ same  │ 2                         │
│ R6-typescript-07 │ inside │ zod/packages/zod/src/v4/locales/nl.ts:79-79                       │ FAIL │ FAIL   │ same  │ none                      │
│ R6-typescript-08 │ past   │ excalidraw/packages/excalidraw/renderer/staticSvgScene.ts:935-937 │ FAIL │ FAIL   │ same  │ none                      │
│ R6-typescript-09 │ past   │ zod/packages/zod/src/v4/locales/ta.ts:55-62                       │ FAIL │ FAIL   │ same  │ none                      │
│ R6-typescript-10 │ inside │ excalidraw/packages/element/src/embeddable.ts:218-218             │ PASS │ PASS   │ same  │ 2                         │
└──────────────────┴────────┴───────────────────────────────────────────────────────────────────┴──────┴────────┴───────┴───────────────────────────┘
  6a-all: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                      Scores (held-out (40), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6a     │     1 / 2 / 0.300 │   0 / 2 / 0.107 │   1 / 4 / 0.203 │       4 / 6 / 6 │     2 / 3 / 0.467 │   0 / 2 / 0.189 │   2 / 5 / 0.328 │       6 / 7 / 7 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6a-all │     1 / 2 / 0.300 │   0 / 2 / 0.200 │   1 / 4 / 0.250 │       4 / 6 / 6 │     2 / 3 / 0.500 │   0 / 2 / 0.200 │   2 / 5 / 0.350 │       6 / 7 / 7 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6a                   span-hit@5 all  XXXXXXXX............  4/10  (40%)
  6a-all               span-hit@5 all  XXXXXXXX............  4/10  (40%)
─────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), typescript): 6a-all strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────
R6-typescript-01 (6a-all)  Expected: packages/zod/src/v4/locales/ms.ts:55-60 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/eo.ts:48-86 (error) read to 84, unit-hit rank none  Failed Reason: a
hit at rank 14, below rank 5
R6-typescript-03 (6a-all)  Expected: packages/bench/memory/own-props.ts:21-24 in the read lines of a top-5 piece  Got: top 1 packages/bench/memory/own-props.ts:38-46 (describe) read to 46, unit-hit rank 1  Failed Reason:
a hit at rank 15, below rank 5
R6-typescript-05 (6a-all)  Expected: packages/zod/src/v4/locales/th.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/checks.ts:435-455 (checks.$constructor callback) read to 455, unit-hit 
rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-typescript-07 (6a-all)  Expected: packages/zod/src/v4/locales/nl.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:118-144 (error) read to 144, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R6-typescript-08 (6a-all)  Expected: packages/excalidraw/renderer/staticSvgScene.ts:935-937 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/scene/export.ts:1145-1188 (exportToSvg) read to 1188, 
unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-typescript-09 (6a-all)  Expected: packages/zod/src/v4/locales/ta.ts:55-62 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ckb.ts:52-96 (error) read to 95, unit-hit rank 6  Failed Reason: no 
top-50 piece's read lines overlap the answer
──────────────────────────────────────────────────────────────────────────────────── held-out (40), tsx: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────────
                                                                 Case Report (held-out (40), tsx)                                                                 
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                              ┃ 6a   ┃ 6a-all ┃ Delta   ┃ 6a-all span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-tsx-01 │ inside │ excalidraw/excalidraw-app/components/TopErrorBoundary.tsx:63-72                     │ FAIL │ FAIL   │ same    │ 42                        │
│ R6-tsx-02 │ inside │ excalidraw/packages/excalidraw/tests/elementLocking.test.tsx:69-72                  │ FAIL │ FAIL   │ same    │ none                      │
│ R6-tsx-03 │ past   │ excalidraw/packages/excalidraw/tests/dragCreate.test.tsx:519-529                    │ FAIL │ FAIL   │ same    │ 13                        │
│ R6-tsx-04 │ past   │ excalidraw/packages/element/tests/frame.test.tsx:114-114                            │ FAIL │ FAIL   │ same    │ 21                        │
│ R6-tsx-05 │ past   │ excalidraw/packages/excalidraw/tests/hostAbstraction.test.tsx:263-270               │ PASS │ PASS   │ same    │ 1                         │
│ R6-tsx-06 │ past   │ excalidraw/packages/excalidraw/actions/actionProperties.test.tsx:74-84              │ FAIL │ PASS   │ FIXED ✓ │ 4                         │
│ R6-tsx-07 │ inside │ excalidraw/excalidraw-app/collab/Collab.tsx:173-176                                 │ PASS │ PASS   │ same    │ 1                         │
│ R6-tsx-08 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:619-620      │ PASS │ PASS   │ same    │ 4                         │
│ R6-tsx-09 │ inside │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:556-559              │ FAIL │ FAIL   │ same    │ none                      │
│ R6-tsx-10 │ inside │ excalidraw/packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 │ FAIL │ FAIL   │ same    │ none                      │
└───────────┴────────┴─────────────────────────────────────────────────────────────────────────────────────┴──────┴────────┴─────────┴───────────────────────────┘
  6a-all: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 1
                                          Scores (held-out (40), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                          
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6a     │     0 / 1 / 0.100 │   1 / 2 / 0.300 │   1 / 3 / 0.200 │       3 / 4 / 7 │     0 / 1 / 0.040 │   0 / 2 / 0.179 │   0 / 3 / 0.109 │       4 / 4 / 7 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6a-all │     1 / 1 / 0.200 │   1 / 3 / 0.300 │   2 / 4 / 0.250 │       4 / 5 / 7 │     0 / 1 / 0.050 │   0 / 2 / 0.167 │   0 / 3 / 0.108 │       3 / 4 / 6 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6a                   span-hit@5 all  XXXXXX..............  3/10  (30%)
  6a-all               span-hit@5 all  XXXXXXXX............  4/10  (40%)
────────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), tsx): 6a-all strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────────
R6-tsx-01 (6a-all)  Expected: excalidraw-app/components/TopErrorBoundary.tsx:63-72 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.viewport.ts:451-502 (AppViewport) read to 502, unit-hit
rank none  Failed Reason: a hit at rank 42, below rank 5
R6-tsx-02 (6a-all)  Expected: packages/excalidraw/tests/elementLocking.test.tsx:69-72 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/renderEnvironmentLabels.test.tsx:105-110 (when dragging a 
bound shape) read to 110, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-03 (6a-all)  Expected: packages/excalidraw/tests/dragCreate.test.tsx:519-529 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.textTool.ts:315-379 (AppTextTool) read to 379, 
unit-hit rank none  Failed Reason: a hit at rank 13, below rank 5
R6-tsx-04 (6a-all)  Expected: packages/element/tests/frame.test.tsx:114-114 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/wrap.test.tsx:690-726 (frames) read to 726, unit-hit rank none  Failed 
Reason: a hit at rank 21, below rank 5
R6-tsx-09 (6a-all)  Expected: packages/excalidraw/components/Stats/stats.test.tsx:556-559 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/bucketFill.test.tsx:455-468 (shows fill color, fill style
and opacity in the panel when the tool is active) read to 468, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-10 (6a-all)  Expected: packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:152-163 
(handleAiRepairClick) read to 163, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
──────────────────────────────────────────────────────────────────────────────────────────────── Totals and facts (6a-all) ─────────────────────────────────────────────────────────────────────────────────────────────────
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃        ┃ dev span-hit@5 run 1 / run ┃                ┃                          ┃ held-out span-hit@5 run 1  ┃                     ┃ held-out span              ┃                           ┃ seconds per query (not     ┃
┃ Arm    ┃ 2                          ┃ dev unit-hit@5 ┃ dev span recall@10/20/50 ┃ / run 2                    ┃ held-out unit-hit@5 ┃ recall@10/20/50            ┃ median top-5 tokens (dev) ┃ compared)                  ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ 6a     │ 93 / 93                    │ 91             │ 99 / 103 / 113           │ 20 / 20                    │ 21                  │ 24 / 29 / 32               │ 2029.5                    │ 2.198                      │
├────────┼────────────────────────────┼────────────────┼──────────────────────────┼────────────────────────────┼─────────────────────┼────────────────────────────┼───────────────────────────┼────────────────────────────┤
│ 6a-all │ 93 / 93                    │ 91             │ 99 / 105 / 114           │ 21 / 21                    │ 21                  │ 24 / 30 / 32               │ 2012.5                    │ 0.853                      │
└────────┴────────────────────────────┴────────────────┴──────────────────────────┴────────────────────────────┴─────────────────────┴────────────────────────────┴───────────────────────────┴────────────────────────────┘
  facts run 1: {'chunks': 14396, 'with_header': 9338, 'stored': 14396, 'merged': 0}
  Repeat runs: stable (run 1 = run 2, seconds and base run path excluded)
                                                                       Keep rule (QAD19, sign-test bar p < 0.05)                                                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━┓
┃ Step   ┃ dev flips run 1 (step hit, base miss / reverse) ┃ dev flips run 2 ┃ net flips ┃ sign test p ┃ languages won ┃ held-out hits step / base (run 1) ┃ held-out flips ┃ verdict ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━┩
│ 6a-all │ 1 / 1                                           │ 1 / 1           │ 0         │ 1.000000    │ 0             │ 21 / 20                           │ 1 / 0          │ dropped │
└────────┴─────────────────────────────────────────────────┴─────────────────┴───────────┴─────────────┴───────────────┴───────────────────────────────────┴────────────────┴─────────┘
╭─────────────────────────────────────────────────────────────────────────────────────────────────────── Conclusion ───────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ Verdict: 6a-all: dev span-hit@5 93/120, held-out 21/40. Base 6a: 93, held-out 20. QAD19: dropped                                                                                                                         │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## Step 6c-2k (against 6-base)

Command: `.venv-app/bin/python shared/retrieval.py --print-r6 6c-2k shared/data/runs/20261120-103016-p4-r6-6c-2k 6-base shared/data/runs/20261119-181439-p4-r6-base 0.0167`, exit 0.

```
╭──────────────────────────────────────────────────────────────────────────────────────╮
│ P4 round 6, step 6c-2k against 6-base                                                │
│ one change on 6c: the reranker's input limit 2048 tokens, not the 512 fastembed sets │
│ 2 runs × 2 arms × (120 dev + 40 held-out queries); top 50 saved                      │
╰──────────────────────────────────────────────────────────────────────────────────────╯
  app HEAD 85d985a596b2; queries-r5.json sha256 c7f29ed7516489f3; queries-r6-heldout.json sha256 7a5aee2ba2132b67; chunks r4-chunks-line-windows+name.json sha256 f8868e262dbb769c; threads {'EMBED_THREADS': '8', 
'OMP_NUM_THREADS': '8'}; network_calls 0; gates passed
─────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), python: 30 queries, strict span-hit@5 ────────────────────────────────────────────────────────────────────────────────
                                               Case Report (dev set (120 frozen), python)                                               
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                             ┃ 6-base ┃ 6c-2k ┃ Delta       ┃ 6c-2k span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-python-01 │ inside │ flask/src/flask/views.py:44-45                     │ PASS   │ PASS  │ same        │ 3                        │
│ R4-python-02 │ inside │ requests/src/requests/models.py:196-197            │ PASS   │ PASS  │ same        │ 1                        │
│ R4-python-03 │ inside │ flask/src/flask/json/provider.py:38-39             │ PASS   │ PASS  │ same        │ 2                        │
│ R4-python-04 │ past   │ requests/docs/_themes/flask_theme_support.py:65-65 │ PASS   │ PASS  │ same        │ 2                        │
│ R4-python-05 │ inside │ flask/src/flask/wrappers.py:33-43                  │ PASS   │ PASS  │ same        │ 1                        │
│ R4-python-06 │ past   │ requests/src/requests/sessions.py:500-503          │ PASS   │ PASS  │ same        │ 2                        │
│ R4-python-07 │ past   │ flask/src/flask/templating.py:108-120              │ PASS   │ PASS  │ same        │ 3                        │
│ R4-python-08 │ inside │ requests/src/requests/structures.py:27-36          │ PASS   │ FAIL  │ REGRESSED ✗ │ 18                       │
│ R4-python-09 │ past   │ flask/src/flask/blueprints.py:94-95                │ PASS   │ PASS  │ same        │ 1                        │
│ R4-python-10 │ past   │ requests/src/requests/adapters.py:226-237          │ PASS   │ PASS  │ same        │ 4                        │
│ R4-python-11 │ inside │ flask/src/flask/ctx.py:271-273                     │ PASS   │ PASS  │ same        │ 2                        │
│ R4-python-12 │ inside │ requests/src/requests/adapters.py:661-663          │ FAIL   │ PASS  │ FIXED ✓     │ 4                        │
│ R4-python-13 │ inside │ flask/src/flask/sansio/app.py:622-628              │ PASS   │ PASS  │ same        │ 1                        │
│ R4-python-14 │ past   │ requests/src/requests/models.py:812-816            │ FAIL   │ FAIL  │ same        │ none                     │
│ R4-python-15 │ past   │ flask/src/flask/sansio/scaffold.py:110-126         │ PASS   │ PASS  │ same        │ 1                        │
│ R4-python-16 │ past   │ requests/src/requests/help.py:115-123              │ PASS   │ PASS  │ same        │ 3                        │
│ R4-python-17 │ past   │ flask/src/flask/json/provider.py:176-179           │ PASS   │ PASS  │ same        │ 2                        │
│ R4-python-18 │ past   │ requests/src/requests/auth.py:190-197              │ PASS   │ PASS  │ same        │ 1                        │
│ R4-python-19 │ inside │ flask/src/flask/helpers.py:440-444                 │ PASS   │ PASS  │ same        │ 1                        │
│ R4-python-20 │ inside │ requests/src/requests/sessions.py:211-214          │ PASS   │ PASS  │ same        │ 1                        │
│ R5-python-01 │ past   │ flask/src/flask/cli.py:191-192                     │ FAIL   │ PASS  │ FIXED ✓     │ 1                        │
│ R5-python-02 │ inside │ requests/src/requests/models.py:958-959            │ FAIL   │ FAIL  │ same        │ 6                        │
│ R5-python-03 │ inside │ flask/src/flask/testing.py:130-133                 │ PASS   │ PASS  │ same        │ 1                        │
│ R5-python-04 │ past   │ requests/src/requests/cookies.py:89-93             │ FAIL   │ PASS  │ FIXED ✓     │ 1                        │
│ R5-python-05 │ past   │ flask/src/flask/sansio/blueprints.py:98-102        │ PASS   │ PASS  │ same        │ 3                        │
│ R5-python-06 │ past   │ requests/src/requests/adapters.py:360-363          │ PASS   │ PASS  │ same        │ 1                        │
│ R5-python-07 │ past   │ flask/src/flask/sessions.py:162-169                │ PASS   │ PASS  │ same        │ 1                        │
│ R5-python-08 │ inside │ requests/src/requests/models.py:293-295            │ PASS   │ PASS  │ same        │ 2                        │
│ R5-python-09 │ inside │ flask/src/flask/config.py:69-73                    │ PASS   │ PASS  │ same        │ 1                        │
│ R5-python-10 │ inside │ requests/tests/testserver/server.py:61-65          │ PASS   │ PASS  │ same        │ 1                        │
└──────────────┴────────┴────────────────────────────────────────────────────┴────────┴───────┴─────────────┴──────────────────────────┘
  6c-2k: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 3
                                       Scores (dev set (120 frozen), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     8 / 13 / 0.665 │   3 / 12 / 0.437 │ 11 / 25 / 0.551 │    27 / 28 / 29 │     8 / 13 / 0.676 │   9 / 12 / 0.697 │ 17 / 25 / 0.686 │    28 / 30 / 30 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6c-2k  │     8 / 13 / 0.683 │   7 / 14 / 0.650 │ 15 / 27 / 0.667 │    28 / 29 / 29 │     8 / 12 / 0.667 │   9 / 13 / 0.728 │ 17 / 25 / 0.697 │    26 / 30 / 30 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
  6c-2k                span-hit@5 all  XXXXXXXXXXXXXXXXXX..  27/30  (90%)
────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), python): 6c-2k strict span-hit@5 misses ──────────────────────────────────────────────────────────────────────
R4-python-08 (6c-2k)  Expected: src/requests/structures.py:27-36 in the read lines of a top-5 piece  Got: top 1 src/requests/cookies.py:131-132 (getheaders) read to 132, unit-hit rank none  Failed Reason: a hit at rank 
18, below rank 5
R4-python-14 (6c-2k)  Expected: src/requests/models.py:812-816 in the read lines of a top-5 piece  Got: top 1 src/requests/sessions.py:132-132 (send) read to 132, unit-hit rank none  Failed Reason: no top-50 piece's read
lines overlap the answer
R5-python-02 (6c-2k)  Expected: src/requests/models.py:958-959 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:138-139 (StreamConsumedError) read to 139, unit-hit rank none  Failed Reason: a hit
at rank 6, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), javascript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                                  Case Report (dev set (120 frozen), javascript)                                                   
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                    ┃ 6-base ┃ 6c-2k ┃ Delta       ┃ 6c-2k span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-javascript-01 │ past   │ chartjs/src/scales/scale.time.js:273-277                  │ PASS   │ PASS  │ same        │ 1                        │
│ R4-javascript-02 │ inside │ excalidraw/scripts/release.js:53-59                       │ PASS   │ FAIL  │ REGRESSED ✗ │ 13                       │
│ R4-javascript-03 │ inside │ chartjs/src/core/core.scale.js:174-177                    │ FAIL   │ FAIL  │ same        │ none                     │
│ R4-javascript-04 │ past   │ excalidraw/scripts/woff2/woff2-vite-plugins.js:77-92      │ PASS   │ PASS  │ same        │ 1                        │
│ R4-javascript-05 │ past   │ chartjs/src/scales/scale.timeseries.js:92-98              │ PASS   │ PASS  │ same        │ 1                        │
│ R4-javascript-06 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:156-159 │ PASS   │ PASS  │ same        │ 1                        │
│ R4-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:352-357          │ PASS   │ PASS  │ same        │ 1                        │
│ R4-javascript-08 │ inside │ excalidraw/scripts/woff2/woff2-vite-plugins.js:16-18      │ PASS   │ PASS  │ same        │ 2                        │
│ R4-javascript-09 │ past   │ chartjs/src/plugins/plugin.tooltip.js:926-932             │ PASS   │ PASS  │ same        │ 1                        │
│ R4-javascript-10 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:84-91   │ PASS   │ PASS  │ same        │ 1                        │
│ R4-javascript-11 │ inside │ chartjs/src/controllers/controller.bar.js:579-587         │ PASS   │ PASS  │ same        │ 1                        │
│ R4-javascript-12 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:103-111 │ PASS   │ PASS  │ same        │ 1                        │
│ R4-javascript-13 │ inside │ chartjs/src/core/core.controller.js:126-132               │ PASS   │ PASS  │ same        │ 1                        │
│ R4-javascript-14 │ inside │ chartjs/src/elements/element.bar.js:148-154               │ PASS   │ PASS  │ same        │ 5                        │
│ R4-javascript-15 │ inside │ chartjs/src/plugins/plugin.decimation.js:220-234          │ PASS   │ PASS  │ same        │ 1                        │
│ R4-javascript-16 │ inside │ chartjs/src/core/core.scale.js:185-197                    │ FAIL   │ FAIL  │ same        │ none                     │
│ R4-javascript-17 │ past   │ chartjs/src/core/core.layouts.js:392-403                  │ FAIL   │ PASS  │ FIXED ✓     │ 2                        │
│ R4-javascript-18 │ past   │ chartjs/src/controllers/controller.doughnut.js:100-118    │ PASS   │ PASS  │ same        │ 3                        │
│ R4-javascript-19 │ inside │ chartjs/src/core/core.controller.js:136-137               │ PASS   │ PASS  │ same        │ 2                        │
│ R4-javascript-20 │ past   │ chartjs/src/elements/element.line.js:333-342              │ PASS   │ PASS  │ same        │ 4                        │
│ R5-javascript-01 │ inside │ chartjs/src/plugins/plugin.tooltip.js:811-814             │ PASS   │ PASS  │ same        │ 1                        │
│ R5-javascript-02 │ past   │ chartjs/src/plugins/plugin.decimation.js:276-277          │ PASS   │ FAIL  │ REGRESSED ✗ │ 10                       │
│ R5-javascript-03 │ past   │ chartjs/src/plugins/plugin.decimation.js:137-142          │ PASS   │ PASS  │ same        │ 4                        │
│ R5-javascript-04 │ inside │ chartjs/src/core/core.animation.js:67-72                  │ FAIL   │ FAIL  │ same        │ 14                       │
│ R5-javascript-05 │ inside │ chartjs/src/plugins/plugin.legend.js:305-308              │ PASS   │ PASS  │ same        │ 2                        │
│ R5-javascript-06 │ past   │ chartjs/src/core/core.controller.js:376-379               │ FAIL   │ FAIL  │ same        │ 9                        │
│ R5-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:79-84            │ PASS   │ PASS  │ same        │ 1                        │
│ R5-javascript-08 │ past   │ chartjs/src/plugins/plugin.tooltip.js:536-543             │ PASS   │ PASS  │ same        │ 4                        │
│ R5-javascript-09 │ past   │ chartjs/src/core/core.scale.js:680-682                    │ PASS   │ PASS  │ same        │ 2                        │
│ R5-javascript-10 │ inside │ chartjs/src/core/core.scale.js:710-717                    │ PASS   │ PASS  │ same        │ 1                        │
└──────────────────┴────────┴───────────────────────────────────────────────────────────┴────────┴───────┴─────────────┴──────────────────────────┘
  6c-2k: regressions (before PASS → after FAIL) 2, fixes (before FAIL → after PASS) 1
                                     Scores (dev set (120 frozen), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     9 / 12 / 0.700 │   9 / 13 / 0.744 │ 18 / 25 / 0.722 │    26 / 28 / 28 │     7 / 11 / 0.590 │   3 / 12 / 0.495 │ 10 / 23 / 0.542 │    27 / 28 / 29 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6c-2k  │     7 / 11 / 0.580 │   7 / 13 / 0.620 │ 14 / 24 / 0.600 │    26 / 28 / 28 │     5 / 12 / 0.519 │   3 / 13 / 0.496 │  8 / 25 / 0.507 │    26 / 27 / 29 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
  6c-2k                span-hit@5 all  XXXXXXXXXXXXXXXX....  24/30  (80%)
──────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), javascript): 6c-2k strict span-hit@5 misses ────────────────────────────────────────────────────────────────────
R4-javascript-02 (6c-2k)  Expected: scripts/release.js:53-59 in the read lines of a top-5 piece  Got: top 1 scripts/release.js:190-212 (anonymous) read to 212, unit-hit rank 3  Failed Reason: a hit at rank 13, below rank
5
R4-javascript-03 (6c-2k)  Expected: src/core/core.scale.js:174-177 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:1680-1693 (getMatchingVisibleMetas) read to 1693, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R4-javascript-16 (6c-2k)  Expected: src/core/core.scale.js:185-197 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:345-378 (update) read to 378, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R5-javascript-02 (6c-2k)  Expected: src/plugins/plugin.decimation.js:276-277 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.defaults.js:93-93 (anonymous) read to 93, unit-hit rank 10  Failed Reason: a
hit at rank 10, below rank 5
R5-javascript-04 (6c-2k)  Expected: src/core/core.animation.js:67-72 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:1032-1042 (anonymous) read to 1042, unit-hit rank none  Failed Reason: a hit
at rank 14, below rank 5
R5-javascript-06 (6c-2k)  Expected: src/core/core.controller.js:376-379 in the read lines of a top-5 piece  Got: top 1 src/types/layout.d.ts:5-65 (LayoutItem) read to 65, unit-hit rank none  Failed Reason: a hit at rank 
9, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), typescript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                                       Case Report (dev set (120 frozen), typescript)                                                       
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                             ┃ 6-base ┃ 6c-2k ┃ Delta       ┃ 6c-2k span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-typescript-01 │ past   │ chartjs/src/helpers/helpers.config.ts:98-106                       │ PASS   │ PASS  │ same        │ 2                        │
│ R4-typescript-02 │ inside │ excalidraw/packages/excalidraw/components/App.duplicate.ts:292-304 │ PASS   │ PASS  │ same        │ 1                        │
│ R4-typescript-03 │ inside │ zod/packages/tsc/generate.ts:66-67                                 │ PASS   │ FAIL  │ REGRESSED ✗ │ 11                       │
│ R4-typescript-04 │ inside │ chartjs/src/helpers/helpers.config.ts:138-145                      │ PASS   │ PASS  │ same        │ 1                        │
│ R4-typescript-05 │ past   │ excalidraw/packages/element/src/dragElements.ts:99-104             │ PASS   │ PASS  │ same        │ 2                        │
│ R4-typescript-06 │ inside │ zod/packages/zod/src/v4/core/registries.ts:37-41                   │ FAIL   │ FAIL  │ same        │ 6                        │
│ R4-typescript-07 │ past   │ chartjs/src/elements/element.arc.ts:448-464                        │ PASS   │ PASS  │ same        │ 1                        │
│ R4-typescript-08 │ inside │ excalidraw/packages/element/src/transform.ts:692-701               │ PASS   │ PASS  │ same        │ 1                        │
│ R4-typescript-09 │ past   │ zod/packages/bench/init.ts:15-19                                   │ FAIL   │ FAIL  │ same        │ none                     │
│ R4-typescript-10 │ past   │ chartjs/src/helpers/helpers.canvas.ts:237-243                      │ FAIL   │ FAIL  │ same        │ 10                       │
│ R4-typescript-11 │ past   │ excalidraw/packages/excalidraw/components/App.flowchart.ts:165-165 │ PASS   │ PASS  │ same        │ 1                        │
│ R4-typescript-12 │ inside │ zod/packages/zod/src/v4/locales/sv.ts:6-12                         │ PASS   │ PASS  │ same        │ 5                        │
│ R4-typescript-13 │ past   │ chartjs/src/core/core.adapters.ts:57-62                            │ PASS   │ PASS  │ same        │ 1                        │
│ R4-typescript-14 │ past   │ excalidraw/packages/element/src/arrows/focus.ts:499-501            │ FAIL   │ PASS  │ FIXED ✓     │ 2                        │
│ R4-typescript-15 │ inside │ zod/packages/zod/src/v4/core/json-schema-processors.ts:430-437     │ PASS   │ PASS  │ same        │ 2                        │
│ R4-typescript-16 │ past   │ chartjs/src/elements/element.arc.ts:183-189                        │ PASS   │ PASS  │ same        │ 2                        │
│ R4-typescript-17 │ inside │ excalidraw/packages/excalidraw/scene/export.ts:367-377             │ PASS   │ PASS  │ same        │ 1                        │
│ R4-typescript-18 │ inside │ zod/packages/zod/src/v4/locales/km.ts:6-12                         │ FAIL   │ FAIL  │ same        │ none                     │
│ R4-typescript-19 │ past   │ chartjs/src/helpers/helpers.extras.ts:129-131                      │ PASS   │ PASS  │ same        │ 1                        │
│ R4-typescript-20 │ inside │ excalidraw/packages/excalidraw/snapping.ts:932-940                 │ FAIL   │ PASS  │ FIXED ✓     │ 3                        │
│ R5-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/eo.ts:70-72                        │ FAIL   │ FAIL  │ same        │ none                     │
│ R5-typescript-02 │ inside │ chartjs/src/elements/element.arc.ts:17-21                          │ FAIL   │ PASS  │ FIXED ✓     │ 3                        │
│ R5-typescript-03 │ inside │ excalidraw/packages/excalidraw/components/App.wheel.ts:43-50       │ PASS   │ PASS  │ same        │ 2                        │
│ R5-typescript-04 │ inside │ zod/packages/zod/src/v4/locales/ja.ts:6-12                         │ PASS   │ PASS  │ same        │ 2                        │
│ R5-typescript-05 │ past   │ excalidraw/packages/element/src/duplicate.ts:559-564               │ FAIL   │ PASS  │ FIXED ✓     │ 1                        │
│ R5-typescript-06 │ inside │ excalidraw/packages/excalidraw/components/App.selection.ts:568-573 │ PASS   │ PASS  │ same        │ 2                        │
│ R5-typescript-07 │ past   │ zod/packages/zod/src/v4/locales/gu.ts:105-109                      │ FAIL   │ FAIL  │ same        │ none                     │
│ R5-typescript-08 │ inside │ chartjs/src/elements/element.point.ts:62-65                        │ FAIL   │ FAIL  │ same        │ 9                        │
│ R5-typescript-09 │ past   │ excalidraw/packages/excalidraw/actions/actionStyles.ts:162-170     │ PASS   │ PASS  │ same        │ 1                        │
│ R5-typescript-10 │ past   │ zod/packages/zod/src/v4/locales/fr.ts:69-69                        │ FAIL   │ FAIL  │ same        │ none                     │
└──────────────────┴────────┴────────────────────────────────────────────────────────────────────┴────────┴───────┴─────────────┴──────────────────────────┘
  6c-2k: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 4
                                     Scores (dev set (120 frozen), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     5 / 10 / 0.515 │    4 / 8 / 0.391 │  9 / 18 / 0.453 │    22 / 24 / 25 │      6 / 9 / 0.528 │    4 / 8 / 0.401 │ 10 / 17 / 0.464 │    22 / 25 / 25 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6c-2k  │     4 / 11 / 0.476 │   6 / 10 / 0.540 │ 10 / 21 / 0.508 │    24 / 25 / 25 │     3 / 11 / 0.423 │    4 / 9 / 0.441 │  7 / 20 / 0.432 │    23 / 25 / 25 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXX........  18/30  (60%)
  6c-2k                span-hit@5 all  XXXXXXXXXXXXXX......  21/30  (70%)
──────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), typescript): 6c-2k strict span-hit@5 misses ────────────────────────────────────────────────────────────────────
R4-typescript-03 (6c-2k)  Expected: packages/tsc/generate.ts:66-67 in the read lines of a top-5 piece  Got: top 1 packages/bench/metabench.ts:163-211 (anonymous) read to 211, unit-hit rank none  Failed Reason: a hit at 
rank 11, below rank 5
R4-typescript-06 (6c-2k)  Expected: packages/zod/src/v4/core/registries.ts:37-41 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:695-718 (finalize) read to 718, unit-hit rank 7  
Failed Reason: a hit at rank 6, below rank 5
R4-typescript-09 (6c-2k)  Expected: packages/bench/init.ts:15-19 in the read lines of a top-5 piece  Got: top 1 packages/bench/compile-wrapper-cost.ts:128-132 (nestedTagged) read to 132, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R4-typescript-10 (6c-2k)  Expected: src/helpers/helpers.canvas.ts:237-243 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.legend.js:324-375 (_draw) read to 375, unit-hit rank 9  Failed Reason: a hit at 
rank 10, below rank 5
R4-typescript-18 (6c-2k)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ckb.ts:97-123 (anonymous) read to 123, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R5-typescript-01 (6c-2k)  Expected: packages/zod/src/v4/locales/eo.ts:70-72 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/util.ts:97-99 (ToZodKeyMismatch) read to 99, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R5-typescript-07 (6c-2k)  Expected: packages/zod/src/v4/locales/gu.ts:105-109 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/mini/deep-partial.ts:68-71 (anonymous) read to 71, unit-hit rank none  
Failed Reason: no top-50 piece's read lines overlap the answer
R5-typescript-08 (6c-2k)  Expected: src/elements/element.point.ts:62-65 in the read lines of a top-5 piece  Got: top 1 src/controllers/controller.doughnut.js:82-82 (anonymous) read to 82, unit-hit rank none  Failed 
Reason: a hit at rank 9, below rank 5
R5-typescript-10 (6c-2k)  Expected: packages/zod/src/v4/locales/fr.ts:69-69 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v3/standard-schema.ts:66-75 (Issue) read to 75, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
───────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), tsx: 30 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                             Case Report (dev set (120 frozen), tsx)                                                             
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                         ┃ 6-base ┃ 6c-2k ┃ Delta       ┃ 6c-2k span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-tsx-01 │ past   │ excalidraw/packages/excalidraw/tests/pixelSnap.test.tsx:248-254                │ PASS   │ PASS  │ same        │ 2                        │
│ R4-tsx-02 │ past   │ zod/packages/docs/components/platinum.tsx:41-47                                │ PASS   │ PASS  │ same        │ 4                        │
│ R4-tsx-03 │ past   │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:224-237         │ PASS   │ PASS  │ same        │ 1                        │
│ R4-tsx-04 │ inside │ zod/packages/docs/components/github-star-pill.tsx:4-6                          │ FAIL   │ FAIL  │ same        │ 22                       │
│ R4-tsx-05 │ inside │ excalidraw/packages/excalidraw/tests/fitToContent.test.tsx:276-280             │ PASS   │ PASS  │ same        │ 3                        │
│ R4-tsx-06 │ inside │ zod/packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32                         │ PASS   │ PASS  │ same        │ 3                        │
│ R4-tsx-07 │ past   │ excalidraw/packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109  │ FAIL   │ FAIL  │ same        │ 8                        │
│ R4-tsx-08 │ past   │ zod/packages/docs/app/og.png/route.tsx:81-89                                   │ PASS   │ PASS  │ same        │ 2                        │
│ R4-tsx-09 │ inside │ excalidraw/packages/excalidraw/tests/flip.test.tsx:860-872                     │ FAIL   │ FAIL  │ same        │ 11                       │
│ R4-tsx-10 │ inside │ zod/packages/docs/app/blog//page.tsx:45-50                                     │ FAIL   │ FAIL  │ same        │ 9                        │
│ R4-tsx-11 │ inside │ excalidraw/packages/excalidraw/tests/onDuplicate.test.tsx:154-162              │ PASS   │ FAIL  │ REGRESSED ✗ │ 9                        │
│ R4-tsx-12 │ inside │ zod/packages/docs/components/silver.tsx:29-34                                  │ PASS   │ PASS  │ same        │ 1                        │
│ R4-tsx-13 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 │ FAIL   │ PASS  │ FIXED ✓     │ 1                        │
│ R4-tsx-14 │ past   │ zod/packages/docs/components/blog-toc.tsx:76-78                                │ FAIL   │ FAIL  │ same        │ 37                       │
│ R4-tsx-15 │ past   │ excalidraw/packages/element/tests/resize.test.tsx:1349-1355                    │ FAIL   │ FAIL  │ same        │ 28                       │
│ R4-tsx-16 │ inside │ zod/packages/docs/app/blog/page.tsx:8-10                                       │ PASS   │ PASS  │ same        │ 1                        │
│ R4-tsx-17 │ past   │ excalidraw/packages/excalidraw/tests/search.test.tsx:89-94                     │ PASS   │ PASS  │ same        │ 4                        │
│ R4-tsx-18 │ inside │ zod/packages/docs/components/blog-toc.tsx:50-53                                │ PASS   │ PASS  │ same        │ 1                        │
│ R4-tsx-19 │ past   │ excalidraw/excalidraw-app/ExcalidrawPlusIframeExport.tsx:147-150               │ PASS   │ PASS  │ same        │ 2                        │
│ R4-tsx-20 │ inside │ zod/packages/docs/components/bronze.tsx:3-8                                    │ PASS   │ PASS  │ same        │ 1                        │
│ R5-tsx-01 │ past   │ excalidraw/packages/excalidraw/actions/actionDeleteSelected.tsx:311-316        │ FAIL   │ FAIL  │ same        │ none                     │
│ R5-tsx-02 │ past   │ zod/packages/docs/components/gold.tsx:46-53                                    │ PASS   │ FAIL  │ REGRESSED ✗ │ 9                        │
│ R5-tsx-03 │ inside │ excalidraw/packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159      │ FAIL   │ FAIL  │ same        │ none                     │
│ R5-tsx-04 │ past   │ excalidraw/packages/excalidraw/tests/excalidraw.test.tsx:476-488               │ PASS   │ PASS  │ same        │ 1                        │
│ R5-tsx-05 │ past   │ excalidraw/packages/excalidraw/components/Sidebar/Sidebar.test.tsx:128-139     │ PASS   │ PASS  │ same        │ 2                        │
│ R5-tsx-06 │ inside │ excalidraw/packages/excalidraw/components/FilledButton.tsx:61-65               │ PASS   │ PASS  │ same        │ 1                        │
│ R5-tsx-07 │ inside │ excalidraw/packages/excalidraw/tests/stickyNotes.test.tsx:804-809              │ PASS   │ PASS  │ same        │ 1                        │
│ R5-tsx-08 │ inside │ excalidraw/excalidraw-app/share/ShareDialog.tsx:202-205                        │ PASS   │ PASS  │ same        │ 3                        │
│ R5-tsx-09 │ past   │ excalidraw/packages/excalidraw/actions/actionFlip.test.tsx:156-158             │ FAIL   │ FAIL  │ same        │ none                     │
│ R5-tsx-10 │ inside │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:661-664 │ PASS   │ PASS  │ same        │ 1                        │
└───────────┴────────┴────────────────────────────────────────────────────────────────────────────────┴────────┴───────┴─────────────┴──────────────────────────┘
  6c-2k: regressions (before PASS → after FAIL) 2, fixes (before FAIL → after PASS) 1
                                        Scores (dev set (120 frozen), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     8 / 11 / 0.622 │    5 / 9 / 0.431 │ 13 / 20 / 0.527 │    22 / 22 / 27 │     8 / 13 / 0.680 │   6 / 13 / 0.551 │ 14 / 26 / 0.616 │    27 / 28 / 29 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6c-2k  │     7 / 10 / 0.548 │    3 / 9 / 0.382 │ 10 / 19 / 0.465 │    23 / 24 / 27 │     8 / 12 / 0.628 │   4 / 13 / 0.513 │ 12 / 25 / 0.570 │    26 / 29 / 29 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXX.......  20/30  (66%)
  6c-2k                span-hit@5 all  XXXXXXXXXXXXX.......  19/30  (63%)
─────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), tsx): 6c-2k strict span-hit@5 misses ────────────────────────────────────────────────────────────────────────
R4-tsx-04 (6c-2k)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/github-star-pill.tsx:8-10 (GitHubMark) read to 10, unit-hit rank 1  
Failed Reason: a hit at rank 22, below rank 5
R4-tsx-07 (6c-2k)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:153-211 
(anonymous) read to 206, unit-hit rank 1  Failed Reason: a hit at rank 8, below rank 5
R4-tsx-09 (6c-2k)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/resize.test.tsx:1466-1525 (anonymous) read to 1525, unit-hit rank none  
Failed Reason: a hit at rank 11, below rank 5
R4-tsx-10 (6c-2k)  Expected: packages/docs/app/blog//page.tsx:45-50 in the read lines of a top-5 piece  Got: top 1 scripts/triage-signal.ts:650-650 (anonymous) read to 650, unit-hit rank none  Failed Reason: a hit at 
rank 9, below rank 5
R4-tsx-11 (6c-2k)  Expected: packages/excalidraw/tests/onDuplicate.test.tsx:154-162 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/duplicate.test.tsx:1020-1071 (anonymous) read to 1071, unit-hit 
rank 2  Failed Reason: a hit at rank 9, below rank 5
R4-tsx-14 (6c-2k)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/scroller.tsx:7-31 (Scroller) read to 31, unit-hit rank 3  Failed Reason: a 
hit at rank 37, below rank 5
R4-tsx-15 (6c-2k)  Expected: packages/element/tests/resize.test.tsx:1349-1355 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/resize.test.tsx:1282-1333 (anonymous) read to 1333, unit-hit rank 1  
Failed Reason: a hit at rank 28, below rank 5
R5-tsx-01 (6c-2k)  Expected: packages/excalidraw/actions/actionDeleteSelected.tsx:311-316 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/helpers/api.ts:142-145 (anonymous) read to 145, unit-hit 
rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-tsx-02 (6c-2k)  Expected: packages/docs/components/gold.tsx:46-53 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/silver.tsx:1-7 (Company) read to 7, unit-hit rank 9  Failed Reason: a hit at 
rank 9, below rank 5
R5-tsx-03 (6c-2k)  Expected: packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/ElementLinkDialog.tsx:145-152 (anonymous) read to 
152, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-tsx-09 (6c-2k)  Expected: packages/excalidraw/actions/actionFlip.test.tsx:156-158 in the read lines of a top-5 piece  Got: top 1 packages/element/src/types.ts:397-421 (ExcalidrawElbowArrowElement) read to 421, 
unit-hit rank 3  Failed Reason: no top-50 piece's read lines overlap the answer
─────────────────────────────────────────────────────────────────────────────────── held-out (40), python: 10 queries, strict span-hit@5 ───────────────────────────────────────────────────────────────────────────────────
                                             Case Report (held-out (40), python)                                              
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                       ┃ 6-base ┃ 6c-2k ┃ Delta   ┃ 6c-2k span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-python-01 │ inside │ flask/src/flask/debughelpers.py:163-169      │ PASS   │ PASS  │ same    │ 2                        │
│ R6-python-02 │ past   │ requests/src/requests/models.py:544-546      │ FAIL   │ PASS  │ FIXED ✓ │ 4                        │
│ R6-python-03 │ inside │ flask/src/flask/testing.py:59-63             │ PASS   │ PASS  │ same    │ 1                        │
│ R6-python-04 │ inside │ requests/src/requests/auth.py:169-170        │ PASS   │ PASS  │ same    │ 1                        │
│ R6-python-05 │ inside │ flask/src/flask/json/tag.py:278-280          │ PASS   │ PASS  │ same    │ 1                        │
│ R6-python-06 │ past   │ requests/src/requests/cookies.py:259-265     │ PASS   │ PASS  │ same    │ 1                        │
│ R6-python-07 │ inside │ flask/src/flask/sansio/blueprints.py:306-314 │ FAIL   │ PASS  │ FIXED ✓ │ 3                        │
│ R6-python-08 │ past   │ requests/src/requests/adapters.py:448-453    │ PASS   │ PASS  │ same    │ 1                        │
│ R6-python-09 │ past   │ flask/src/flask/sessions.py:352-365          │ PASS   │ PASS  │ same    │ 1                        │
│ R6-python-10 │ past   │ requests/src/requests/utils.py:214-223       │ PASS   │ PASS  │ same    │ 2                        │
└──────────────┴────────┴──────────────────────────────────────────────┴────────┴───────┴─────────┴──────────────────────────┘
  6c-2k: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 2
                                        Scores (held-out (40), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     2 / 4 / 0.535 │   1 / 4 / 0.500 │   3 / 8 / 0.518 │     9 / 10 / 10 │     2 / 3 / 0.529 │   2 / 4 / 0.533 │   4 / 7 / 0.531 │     9 / 10 / 10 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6c-2k  │     3 / 5 / 0.767 │   3 / 5 / 0.750 │  6 / 10 / 0.758 │    10 / 10 / 10 │     2 / 4 / 0.595 │   2 / 5 / 0.590 │   4 / 9 / 0.593 │    10 / 10 / 10 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXX....  8/10  (80%)
  6c-2k                span-hit@5 all  XXXXXXXXXXXXXXXXXXXX  10/10  (100%)
───────────────────────────────────────────────────────────────────────────────── held-out (40), javascript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                  Case Report (held-out (40), javascript)                                                  
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                            ┃ 6-base ┃ 6c-2k ┃ Delta       ┃ 6c-2k span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-javascript-01 │ past   │ chartjs/src/core/core.defaults.js:130-140         │ FAIL   │ FAIL  │ same        │ 9                        │
│ R6-javascript-02 │ inside │ chartjs/src/core/core.controller.js:490-492       │ FAIL   │ PASS  │ FIXED ✓     │ 4                        │
│ R6-javascript-03 │ past   │ chartjs/src/core/core.scale.js:1196-1202          │ PASS   │ PASS  │ same        │ 2                        │
│ R6-javascript-04 │ inside │ chartjs/src/plugins/plugin.title.js:35-38         │ FAIL   │ FAIL  │ same        │ none                     │
│ R6-javascript-05 │ inside │ chartjs/src/core/core.animator.js:81-84           │ PASS   │ PASS  │ same        │ 4                        │
│ R6-javascript-06 │ inside │ chartjs/src/plugins/plugin.tooltip.js:173-174     │ PASS   │ FAIL  │ REGRESSED ✗ │ 12                       │
│ R6-javascript-07 │ past   │ chartjs/src/controllers/controller.bar.js:345-350 │ PASS   │ PASS  │ same        │ 1                        │
│ R6-javascript-08 │ past   │ chartjs/src/core/core.config.js:106-110           │ PASS   │ PASS  │ same        │ 4                        │
│ R6-javascript-09 │ past   │ chartjs/src/core/core.scale.js:860-869            │ FAIL   │ FAIL  │ same        │ 8                        │
│ R6-javascript-10 │ inside │ chartjs/src/core/core.scale.js:609-611            │ FAIL   │ FAIL  │ same        │ 6                        │
└──────────────────┴────────┴───────────────────────────────────────────────────┴────────┴───────┴─────────────┴──────────────────────────┘
  6c-2k: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 1
                                      Scores (held-out (40), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     1 / 2 / 0.325 │   3 / 3 / 0.629 │   4 / 5 / 0.477 │       8 / 9 / 9 │     0 / 2 / 0.160 │   2 / 4 / 0.600 │   2 / 6 / 0.380 │       8 / 9 / 9 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6c-2k  │     0 / 2 / 0.133 │   1 / 3 / 0.397 │   1 / 5 / 0.265 │       8 / 9 / 9 │     0 / 1 / 0.098 │   3 / 4 / 0.722 │   3 / 5 / 0.410 │       8 / 8 / 9 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXX..........  5/10  (50%)
  6c-2k                span-hit@5 all  XXXXXXXXXX..........  5/10  (50%)
─────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), javascript): 6c-2k strict span-hit@5 misses ────────────────────────────────────────────────────────────────────────
R6-javascript-01 (6c-2k)  Expected: src/core/core.defaults.js:130-140 in the read lines of a top-5 piece  Got: top 1 test/specs/plugin.colors.tests.js:5-7 (anonymous) read to 7, unit-hit rank 9  Failed Reason: a hit at 
rank 9, below rank 5
R6-javascript-04 (6c-2k)  Expected: src/plugins/plugin.title.js:35-38 in the read lines of a top-5 piece  Got: top 1 src/platform/platform.dom.js:213-224 (entries) read to 224, unit-hit rank none  Failed Reason: no 
top-50 piece's read lines overlap the answer
R6-javascript-06 (6c-2k)  Expected: src/plugins/plugin.tooltip.js:173-174 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.tooltip.js:911-963 (Tooltip) read to 962, unit-hit rank 5  Failed Reason: a hit 
at rank 12, below rank 5
R6-javascript-09 (6c-2k)  Expected: src/core/core.scale.js:860-869 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:819-856 (_computeLabelSizes) read to 856, unit-hit rank 1  Failed Reason: a hit at 
rank 8, below rank 5
R6-javascript-10 (6c-2k)  Expected: src/core/core.scale.js:609-611 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:634-673 (fit) read to 673, unit-hit rank 6  Failed Reason: a hit at rank 6, below 
rank 5
───────────────────────────────────────────────────────────────────────────────── held-out (40), typescript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                          Case Report (held-out (40), typescript)                                                          
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                            ┃ 6-base ┃ 6c-2k ┃ Delta       ┃ 6c-2k span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/ms.ts:55-60                       │ FAIL   │ FAIL  │ same        │ 15                       │
│ R6-typescript-02 │ past   │ excalidraw/packages/common/debug.ts:84-94                         │ FAIL   │ FAIL  │ same        │ 10                       │
│ R6-typescript-03 │ inside │ zod/packages/bench/memory/own-props.ts:21-24                      │ FAIL   │ PASS  │ FIXED ✓     │ 2                        │
│ R6-typescript-04 │ inside │ excalidraw/packages/excalidraw/charts/charts.helpers.ts:340-343   │ PASS   │ PASS  │ same        │ 1                        │
│ R6-typescript-05 │ inside │ zod/packages/zod/src/v4/locales/th.ts:79-79                       │ FAIL   │ FAIL  │ same        │ 16                       │
│ R6-typescript-06 │ past   │ excalidraw/packages/excalidraw/animatedTrail.ts:98-106            │ PASS   │ PASS  │ same        │ 4                        │
│ R6-typescript-07 │ inside │ zod/packages/zod/src/v4/locales/nl.ts:79-79                       │ FAIL   │ FAIL  │ same        │ none                     │
│ R6-typescript-08 │ past   │ excalidraw/packages/excalidraw/renderer/staticSvgScene.ts:935-937 │ FAIL   │ FAIL  │ same        │ none                     │
│ R6-typescript-09 │ past   │ zod/packages/zod/src/v4/locales/ta.ts:55-62                       │ FAIL   │ FAIL  │ same        │ none                     │
│ R6-typescript-10 │ inside │ excalidraw/packages/element/src/embeddable.ts:218-218             │ PASS   │ FAIL  │ REGRESSED ✗ │ 19                       │
└──────────────────┴────────┴───────────────────────────────────────────────────────────────────┴────────┴───────┴─────────────┴──────────────────────────┘
  6c-2k: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 1
                                      Scores (held-out (40), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     2 / 2 / 0.400 │   0 / 1 / 0.095 │   2 / 3 / 0.248 │       4 / 6 / 7 │     2 / 3 / 0.467 │   0 / 2 / 0.195 │   2 / 5 / 0.331 │       6 / 7 / 8 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6c-2k  │     1 / 2 / 0.300 │   0 / 1 / 0.070 │   1 / 3 / 0.185 │       4 / 7 / 7 │     1 / 2 / 0.329 │   1 / 1 / 0.200 │   2 / 3 / 0.264 │       4 / 8 / 8 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXX..............  3/10  (30%)
  6c-2k                span-hit@5 all  XXXXXX..............  3/10  (30%)
─────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), typescript): 6c-2k strict span-hit@5 misses ────────────────────────────────────────────────────────────────────────
R6-typescript-01 (6c-2k)  Expected: packages/zod/src/v4/locales/ms.ts:55-60 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/heading.tsx:7-7 (Types) read to 7, unit-hit rank none  Failed Reason: a 
hit at rank 15, below rank 5
R6-typescript-02 (6c-2k)  Expected: packages/common/debug.ts:84-94 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/fitToContent.test.tsx:276-280 (anonymous) read to 280, unit-hit rank none  
Failed Reason: a hit at rank 10, below rank 5
R6-typescript-05 (6c-2k)  Expected: packages/zod/src/v4/locales/th.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/json-schema-processors.ts:85-85 (anonymous) read to 85, unit-hit rank 
none  Failed Reason: a hit at rank 16, below rank 5
R6-typescript-07 (6c-2k)  Expected: packages/zod/src/v4/locales/nl.ts:79-79 in the read lines of a top-5 piece  Got: top 1 scripts/compile-fuzz.ts:34-34 (anonymous) read to 34, unit-hit rank none  Failed Reason: no 
top-50 piece's read lines overlap the answer
R6-typescript-08 (6c-2k)  Expected: packages/excalidraw/renderer/staticSvgScene.ts:935-937 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/hostAbstraction.test.tsx:439-488 (anonymous) read to 
488, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-typescript-09 (6c-2k)  Expected: packages/zod/src/v4/locales/ta.ts:55-62 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ckb.ts:52-96 (anonymous) read to 95, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R6-typescript-10 (6c-2k)  Expected: packages/element/src/embeddable.ts:218-218 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/embeddable.test.tsx:18-70 (anonymous) read to 70, unit-hit rank 7  
Failed Reason: a hit at rank 19, below rank 5
──────────────────────────────────────────────────────────────────────────────────── held-out (40), tsx: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────────
                                                                   Case Report (held-out (40), tsx)                                                                   
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                              ┃ 6-base ┃ 6c-2k ┃ Delta       ┃ 6c-2k span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-tsx-01 │ inside │ excalidraw/excalidraw-app/components/TopErrorBoundary.tsx:63-72                     │ FAIL   │ FAIL  │ same        │ none                     │
│ R6-tsx-02 │ inside │ excalidraw/packages/excalidraw/tests/elementLocking.test.tsx:69-72                  │ FAIL   │ FAIL  │ same        │ 35                       │
│ R6-tsx-03 │ past   │ excalidraw/packages/excalidraw/tests/dragCreate.test.tsx:519-529                    │ FAIL   │ FAIL  │ same        │ none                     │
│ R6-tsx-04 │ past   │ excalidraw/packages/element/tests/frame.test.tsx:114-114                            │ FAIL   │ FAIL  │ same        │ 12                       │
│ R6-tsx-05 │ past   │ excalidraw/packages/excalidraw/tests/hostAbstraction.test.tsx:263-270               │ PASS   │ PASS  │ same        │ 1                        │
│ R6-tsx-06 │ past   │ excalidraw/packages/excalidraw/actions/actionProperties.test.tsx:74-84              │ FAIL   │ PASS  │ FIXED ✓     │ 2                        │
│ R6-tsx-07 │ inside │ excalidraw/excalidraw-app/collab/Collab.tsx:173-176                                 │ PASS   │ FAIL  │ REGRESSED ✗ │ 10                       │
│ R6-tsx-08 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:619-620      │ PASS   │ PASS  │ same        │ 1                        │
│ R6-tsx-09 │ inside │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:556-559              │ FAIL   │ FAIL  │ same        │ none                     │
│ R6-tsx-10 │ inside │ excalidraw/packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 │ FAIL   │ FAIL  │ same        │ none                     │
└───────────┴────────┴─────────────────────────────────────────────────────────────────────────────────────┴────────┴───────┴─────────────┴──────────────────────────┘
  6c-2k: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 1
                                          Scores (held-out (40), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                          
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     0 / 1 / 0.100 │   1 / 2 / 0.300 │   1 / 3 / 0.200 │       3 / 4 / 6 │     0 / 0 / 0.033 │   0 / 3 / 0.207 │   0 / 3 / 0.120 │       4 / 4 / 6 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6c-2k  │     0 / 0 / 0.020 │   2 / 3 / 0.500 │   2 / 3 / 0.260 │       4 / 5 / 6 │     0 / 0 / 0.000 │   3 / 4 / 0.667 │   3 / 4 / 0.333 │       4 / 5 / 6 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXX..............  3/10  (30%)
  6c-2k                span-hit@5 all  XXXXXX..............  3/10  (30%)
─────────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), tsx): 6c-2k strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────────
R6-tsx-01 (6c-2k)  Expected: excalidraw-app/components/TopErrorBoundary.tsx:63-72 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/FileDropOverlay.tsx:14-19 (FileDropState) read to 19, 
unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-02 (6c-2k)  Expected: packages/excalidraw/tests/elementLocking.test.tsx:69-72 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.toolDrag.ts:25-25 (DraggedElement) read to 25, 
unit-hit rank none  Failed Reason: a hit at rank 35, below rank 5
R6-tsx-03 (6c-2k)  Expected: packages/excalidraw/tests/dragCreate.test.tsx:519-529 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.text.ts:776-781 (anonymous) read to 781, unit-hit rank 
none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-04 (6c-2k)  Expected: packages/element/tests/frame.test.tsx:114-114 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/frame.test.tsx:164-219 (anonymous) read to 219, unit-hit rank 1  Failed 
Reason: a hit at rank 12, below rank 5
R6-tsx-07 (6c-2k)  Expected: excalidraw-app/collab/Collab.tsx:173-176 in the read lines of a top-5 piece  Got: top 1 excalidraw-app/share/ShareDialog.tsx:117-179 (anonymous) read to 179, unit-hit rank none  Failed 
Reason: a hit at rank 10, below rank 5
R6-tsx-09 (6c-2k)  Expected: packages/excalidraw/components/Stats/stats.test.tsx:556-559 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/clipboard.test.tsx:234-264 (anonymous) read to 264, 
unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-10 (6c-2k)  Expected: packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/drawShape.test.tsx:123-128 (anonymous) read 
to 128, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
───────────────────────────────────────────────────────────────────────────────────────────────── Totals and facts (6c-2k) ─────────────────────────────────────────────────────────────────────────────────────────────────
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃        ┃ dev span-hit@5 run 1 / run ┃                ┃                          ┃ held-out span-hit@5 run 1  ┃                     ┃ held-out span              ┃                           ┃ seconds per query (not     ┃
┃ Arm    ┃ 2                          ┃ dev unit-hit@5 ┃ dev span recall@10/20/50 ┃ / run 2                    ┃ held-out unit-hit@5 ┃ recall@10/20/50            ┃ median top-5 tokens (dev) ┃ compared)                  ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ 6-base │ 88 / 88                    │ 91             │ 97 / 102 / 109           │ 19 / 19                    │ 21                  │ 24 / 29 / 32               │ 2024.0                    │ 0.849                      │
├────────┼────────────────────────────┼────────────────┼──────────────────────────┼────────────────────────────┼─────────────────────┼────────────────────────────┼───────────────────────────┼────────────────────────────┤
│ 6c-2k  │ 91 / 91                    │ 95             │ 101 / 106 / 109          │ 21 / 21                    │ 21                  │ 26 / 31 / 32               │ 1717.5                    │ 1.495                      │
└────────┴────────────────────────────┴────────────────┴──────────────────────────┴────────────────────────────┴─────────────────────┴────────────────────────────┴───────────────────────────┴────────────────────────────┘
  facts run 1: {'inputs': 8000, 'with_marker': 0, 'no_header': 5287, 'cut': 0, 'over_after_cut': 0, 'limit': 2048, 'model': 'jinaai/jina-reranker-v1-turbo-en', 'revision': 'b8c14f4e723d9e0aab4732a7b7b93741eeeb77c2', 
'onnx_sha256': 'c1296c66c119de645fa9cdee536d8637740efe85224cfa270281e50f213aa565'}
  Repeat runs: stable (run 1 = run 2, seconds and base run path excluded)
                                                                     Keep rule (QAD19, sign-test bar p < 0.0167)                                                                      
┏━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━┓
┃ Step  ┃ dev flips run 1 (step hit, base miss / reverse) ┃ dev flips run 2 ┃ net flips ┃ sign test p ┃ languages won ┃ held-out hits step / base (run 1) ┃ held-out flips ┃ verdict ┃
┡━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━┩
│ 6c-2k │ 9 / 6                                           │ 9 / 6           │ 3         │ 0.607239    │ 2             │ 21 / 19                           │ 5 / 3          │ dropped │
└───────┴─────────────────────────────────────────────────┴─────────────────┴───────────┴─────────────┴───────────────┴───────────────────────────────────┴────────────────┴─────────┘
╭─────────────────────────────────────────────────────────────────────────────────────────────────────── Conclusion ───────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ Verdict: 6c-2k: dev span-hit@5 91/120, held-out 21/40. Base 6-base: 88, held-out 19. QAD19: dropped                                                                                                                      │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## Step 6c-2k (against 6c)

Command: `.venv-app/bin/python shared/retrieval.py --print-r6 6c-2k shared/data/runs/20261120-103016-p4-r6-6c-2k 6c shared/data/runs/20261119-190131-p4-r6-6c 0.0167`, exit 0.

```
╭──────────────────────────────────────────────────────────────────────────────────────╮
│ P4 round 6, step 6c-2k against 6c                                                    │
│ one change on 6c: the reranker's input limit 2048 tokens, not the 512 fastembed sets │
│ 2 runs × 2 arms × (120 dev + 40 held-out queries); top 50 saved                      │
╰──────────────────────────────────────────────────────────────────────────────────────╯
  app HEAD 85d985a596b2; queries-r5.json sha256 c7f29ed7516489f3; queries-r6-heldout.json sha256 7a5aee2ba2132b67; chunks r4-chunks-line-windows+name.json sha256 f8868e262dbb769c; threads {'EMBED_THREADS': '8', 
'OMP_NUM_THREADS': '8'}; network_calls 0; gates passed
─────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), python: 30 queries, strict span-hit@5 ────────────────────────────────────────────────────────────────────────────────
                                           Case Report (dev set (120 frozen), python)                                           
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                             ┃ 6c   ┃ 6c-2k ┃ Delta ┃ 6c-2k span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-python-01 │ inside │ flask/src/flask/views.py:44-45                     │ PASS │ PASS  │ same  │ 3                        │
│ R4-python-02 │ inside │ requests/src/requests/models.py:196-197            │ PASS │ PASS  │ same  │ 1                        │
│ R4-python-03 │ inside │ flask/src/flask/json/provider.py:38-39             │ PASS │ PASS  │ same  │ 2                        │
│ R4-python-04 │ past   │ requests/docs/_themes/flask_theme_support.py:65-65 │ PASS │ PASS  │ same  │ 2                        │
│ R4-python-05 │ inside │ flask/src/flask/wrappers.py:33-43                  │ PASS │ PASS  │ same  │ 1                        │
│ R4-python-06 │ past   │ requests/src/requests/sessions.py:500-503          │ PASS │ PASS  │ same  │ 2                        │
│ R4-python-07 │ past   │ flask/src/flask/templating.py:108-120              │ PASS │ PASS  │ same  │ 3                        │
│ R4-python-08 │ inside │ requests/src/requests/structures.py:27-36          │ FAIL │ FAIL  │ same  │ 18                       │
│ R4-python-09 │ past   │ flask/src/flask/blueprints.py:94-95                │ PASS │ PASS  │ same  │ 1                        │
│ R4-python-10 │ past   │ requests/src/requests/adapters.py:226-237          │ PASS │ PASS  │ same  │ 4                        │
│ R4-python-11 │ inside │ flask/src/flask/ctx.py:271-273                     │ PASS │ PASS  │ same  │ 2                        │
│ R4-python-12 │ inside │ requests/src/requests/adapters.py:661-663          │ PASS │ PASS  │ same  │ 4                        │
│ R4-python-13 │ inside │ flask/src/flask/sansio/app.py:622-628              │ PASS │ PASS  │ same  │ 1                        │
│ R4-python-14 │ past   │ requests/src/requests/models.py:812-816            │ FAIL │ FAIL  │ same  │ none                     │
│ R4-python-15 │ past   │ flask/src/flask/sansio/scaffold.py:110-126         │ PASS │ PASS  │ same  │ 1                        │
│ R4-python-16 │ past   │ requests/src/requests/help.py:115-123              │ PASS │ PASS  │ same  │ 3                        │
│ R4-python-17 │ past   │ flask/src/flask/json/provider.py:176-179           │ PASS │ PASS  │ same  │ 2                        │
│ R4-python-18 │ past   │ requests/src/requests/auth.py:190-197              │ PASS │ PASS  │ same  │ 1                        │
│ R4-python-19 │ inside │ flask/src/flask/helpers.py:440-444                 │ PASS │ PASS  │ same  │ 1                        │
│ R4-python-20 │ inside │ requests/src/requests/sessions.py:211-214          │ PASS │ PASS  │ same  │ 1                        │
│ R5-python-01 │ past   │ flask/src/flask/cli.py:191-192                     │ PASS │ PASS  │ same  │ 1                        │
│ R5-python-02 │ inside │ requests/src/requests/models.py:958-959            │ FAIL │ FAIL  │ same  │ 6                        │
│ R5-python-03 │ inside │ flask/src/flask/testing.py:130-133                 │ PASS │ PASS  │ same  │ 1                        │
│ R5-python-04 │ past   │ requests/src/requests/cookies.py:89-93             │ PASS │ PASS  │ same  │ 1                        │
│ R5-python-05 │ past   │ flask/src/flask/sansio/blueprints.py:98-102        │ PASS │ PASS  │ same  │ 3                        │
│ R5-python-06 │ past   │ requests/src/requests/adapters.py:360-363          │ PASS │ PASS  │ same  │ 1                        │
│ R5-python-07 │ past   │ flask/src/flask/sessions.py:162-169                │ PASS │ PASS  │ same  │ 1                        │
│ R5-python-08 │ inside │ requests/src/requests/models.py:293-295            │ PASS │ PASS  │ same  │ 2                        │
│ R5-python-09 │ inside │ flask/src/flask/config.py:69-73                    │ PASS │ PASS  │ same  │ 1                        │
│ R5-python-10 │ inside │ requests/tests/testserver/server.py:61-65          │ PASS │ PASS  │ same  │ 1                        │
└──────────────┴────────┴────────────────────────────────────────────────────┴──────┴───────┴───────┴──────────────────────────┘
  6c-2k: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                      Scores (dev set (120 frozen), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm   ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6c    │     8 / 13 / 0.683 │   7 / 14 / 0.650 │ 15 / 27 / 0.667 │    28 / 29 / 29 │     8 / 12 / 0.667 │   9 / 13 / 0.728 │ 17 / 25 / 0.697 │    26 / 30 / 30 │
├───────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6c-2k │     8 / 13 / 0.683 │   7 / 14 / 0.650 │ 15 / 27 / 0.667 │    28 / 29 / 29 │     8 / 12 / 0.667 │   9 / 13 / 0.728 │ 17 / 25 / 0.697 │    26 / 30 / 30 │
└───────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6c                   span-hit@5 all  XXXXXXXXXXXXXXXXXX..  27/30  (90%)
  6c-2k                span-hit@5 all  XXXXXXXXXXXXXXXXXX..  27/30  (90%)
────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), python): 6c-2k strict span-hit@5 misses ──────────────────────────────────────────────────────────────────────
R4-python-08 (6c-2k)  Expected: src/requests/structures.py:27-36 in the read lines of a top-5 piece  Got: top 1 src/requests/cookies.py:131-132 (getheaders) read to 132, unit-hit rank none  Failed Reason: a hit at rank 
18, below rank 5
R4-python-14 (6c-2k)  Expected: src/requests/models.py:812-816 in the read lines of a top-5 piece  Got: top 1 src/requests/sessions.py:132-132 (send) read to 132, unit-hit rank none  Failed Reason: no top-50 piece's read
lines overlap the answer
R5-python-02 (6c-2k)  Expected: src/requests/models.py:958-959 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:138-139 (StreamConsumedError) read to 139, unit-hit rank none  Failed Reason: a hit
at rank 6, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), javascript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                              Case Report (dev set (120 frozen), javascript)                                               
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                    ┃ 6c   ┃ 6c-2k ┃ Delta ┃ 6c-2k span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-javascript-01 │ past   │ chartjs/src/scales/scale.time.js:273-277                  │ PASS │ PASS  │ same  │ 1                        │
│ R4-javascript-02 │ inside │ excalidraw/scripts/release.js:53-59                       │ FAIL │ FAIL  │ same  │ 13                       │
│ R4-javascript-03 │ inside │ chartjs/src/core/core.scale.js:174-177                    │ FAIL │ FAIL  │ same  │ none                     │
│ R4-javascript-04 │ past   │ excalidraw/scripts/woff2/woff2-vite-plugins.js:77-92      │ PASS │ PASS  │ same  │ 1                        │
│ R4-javascript-05 │ past   │ chartjs/src/scales/scale.timeseries.js:92-98              │ PASS │ PASS  │ same  │ 1                        │
│ R4-javascript-06 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:156-159 │ PASS │ PASS  │ same  │ 1                        │
│ R4-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:352-357          │ PASS │ PASS  │ same  │ 1                        │
│ R4-javascript-08 │ inside │ excalidraw/scripts/woff2/woff2-vite-plugins.js:16-18      │ PASS │ PASS  │ same  │ 2                        │
│ R4-javascript-09 │ past   │ chartjs/src/plugins/plugin.tooltip.js:926-932             │ PASS │ PASS  │ same  │ 1                        │
│ R4-javascript-10 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:84-91   │ PASS │ PASS  │ same  │ 1                        │
│ R4-javascript-11 │ inside │ chartjs/src/controllers/controller.bar.js:579-587         │ PASS │ PASS  │ same  │ 1                        │
│ R4-javascript-12 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:103-111 │ PASS │ PASS  │ same  │ 1                        │
│ R4-javascript-13 │ inside │ chartjs/src/core/core.controller.js:126-132               │ PASS │ PASS  │ same  │ 1                        │
│ R4-javascript-14 │ inside │ chartjs/src/elements/element.bar.js:148-154               │ PASS │ PASS  │ same  │ 5                        │
│ R4-javascript-15 │ inside │ chartjs/src/plugins/plugin.decimation.js:220-234          │ PASS │ PASS  │ same  │ 1                        │
│ R4-javascript-16 │ inside │ chartjs/src/core/core.scale.js:185-197                    │ FAIL │ FAIL  │ same  │ none                     │
│ R4-javascript-17 │ past   │ chartjs/src/core/core.layouts.js:392-403                  │ PASS │ PASS  │ same  │ 2                        │
│ R4-javascript-18 │ past   │ chartjs/src/controllers/controller.doughnut.js:100-118    │ PASS │ PASS  │ same  │ 3                        │
│ R4-javascript-19 │ inside │ chartjs/src/core/core.controller.js:136-137               │ PASS │ PASS  │ same  │ 2                        │
│ R4-javascript-20 │ past   │ chartjs/src/elements/element.line.js:333-342              │ PASS │ PASS  │ same  │ 4                        │
│ R5-javascript-01 │ inside │ chartjs/src/plugins/plugin.tooltip.js:811-814             │ PASS │ PASS  │ same  │ 1                        │
│ R5-javascript-02 │ past   │ chartjs/src/plugins/plugin.decimation.js:276-277          │ FAIL │ FAIL  │ same  │ 10                       │
│ R5-javascript-03 │ past   │ chartjs/src/plugins/plugin.decimation.js:137-142          │ PASS │ PASS  │ same  │ 4                        │
│ R5-javascript-04 │ inside │ chartjs/src/core/core.animation.js:67-72                  │ FAIL │ FAIL  │ same  │ 14                       │
│ R5-javascript-05 │ inside │ chartjs/src/plugins/plugin.legend.js:305-308              │ PASS │ PASS  │ same  │ 2                        │
│ R5-javascript-06 │ past   │ chartjs/src/core/core.controller.js:376-379               │ FAIL │ FAIL  │ same  │ 9                        │
│ R5-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:79-84            │ PASS │ PASS  │ same  │ 1                        │
│ R5-javascript-08 │ past   │ chartjs/src/plugins/plugin.tooltip.js:536-543             │ PASS │ PASS  │ same  │ 4                        │
│ R5-javascript-09 │ past   │ chartjs/src/core/core.scale.js:680-682                    │ PASS │ PASS  │ same  │ 2                        │
│ R5-javascript-10 │ inside │ chartjs/src/core/core.scale.js:710-717                    │ PASS │ PASS  │ same  │ 1                        │
└──────────────────┴────────┴───────────────────────────────────────────────────────────┴──────┴───────┴───────┴──────────────────────────┘
  6c-2k: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                    Scores (dev set (120 frozen), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm   ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6c    │     7 / 11 / 0.580 │   7 / 13 / 0.620 │ 14 / 24 / 0.600 │    26 / 28 / 28 │     5 / 12 / 0.519 │   3 / 13 / 0.496 │  8 / 25 / 0.507 │    26 / 27 / 29 │
├───────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6c-2k │     7 / 11 / 0.580 │   7 / 13 / 0.620 │ 14 / 24 / 0.600 │    26 / 28 / 28 │     5 / 12 / 0.519 │   3 / 13 / 0.496 │  8 / 25 / 0.507 │    26 / 27 / 29 │
└───────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6c                   span-hit@5 all  XXXXXXXXXXXXXXXX....  24/30  (80%)
  6c-2k                span-hit@5 all  XXXXXXXXXXXXXXXX....  24/30  (80%)
──────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), javascript): 6c-2k strict span-hit@5 misses ────────────────────────────────────────────────────────────────────
R4-javascript-02 (6c-2k)  Expected: scripts/release.js:53-59 in the read lines of a top-5 piece  Got: top 1 scripts/release.js:190-212 (anonymous) read to 212, unit-hit rank 3  Failed Reason: a hit at rank 13, below rank
5
R4-javascript-03 (6c-2k)  Expected: src/core/core.scale.js:174-177 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:1680-1693 (getMatchingVisibleMetas) read to 1693, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R4-javascript-16 (6c-2k)  Expected: src/core/core.scale.js:185-197 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:345-378 (update) read to 378, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R5-javascript-02 (6c-2k)  Expected: src/plugins/plugin.decimation.js:276-277 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.defaults.js:93-93 (anonymous) read to 93, unit-hit rank 10  Failed Reason: a
hit at rank 10, below rank 5
R5-javascript-04 (6c-2k)  Expected: src/core/core.animation.js:67-72 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:1032-1042 (anonymous) read to 1042, unit-hit rank none  Failed Reason: a hit
at rank 14, below rank 5
R5-javascript-06 (6c-2k)  Expected: src/core/core.controller.js:376-379 in the read lines of a top-5 piece  Got: top 1 src/types/layout.d.ts:5-65 (LayoutItem) read to 65, unit-hit rank none  Failed Reason: a hit at rank 
9, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), typescript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                                   Case Report (dev set (120 frozen), typescript)                                                   
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                             ┃ 6c   ┃ 6c-2k ┃ Delta ┃ 6c-2k span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-typescript-01 │ past   │ chartjs/src/helpers/helpers.config.ts:98-106                       │ PASS │ PASS  │ same  │ 2                        │
│ R4-typescript-02 │ inside │ excalidraw/packages/excalidraw/components/App.duplicate.ts:292-304 │ PASS │ PASS  │ same  │ 1                        │
│ R4-typescript-03 │ inside │ zod/packages/tsc/generate.ts:66-67                                 │ FAIL │ FAIL  │ same  │ 11                       │
│ R4-typescript-04 │ inside │ chartjs/src/helpers/helpers.config.ts:138-145                      │ PASS │ PASS  │ same  │ 1                        │
│ R4-typescript-05 │ past   │ excalidraw/packages/element/src/dragElements.ts:99-104             │ PASS │ PASS  │ same  │ 2                        │
│ R4-typescript-06 │ inside │ zod/packages/zod/src/v4/core/registries.ts:37-41                   │ FAIL │ FAIL  │ same  │ 6                        │
│ R4-typescript-07 │ past   │ chartjs/src/elements/element.arc.ts:448-464                        │ PASS │ PASS  │ same  │ 1                        │
│ R4-typescript-08 │ inside │ excalidraw/packages/element/src/transform.ts:692-701               │ PASS │ PASS  │ same  │ 1                        │
│ R4-typescript-09 │ past   │ zod/packages/bench/init.ts:15-19                                   │ FAIL │ FAIL  │ same  │ none                     │
│ R4-typescript-10 │ past   │ chartjs/src/helpers/helpers.canvas.ts:237-243                      │ FAIL │ FAIL  │ same  │ 10                       │
│ R4-typescript-11 │ past   │ excalidraw/packages/excalidraw/components/App.flowchart.ts:165-165 │ PASS │ PASS  │ same  │ 1                        │
│ R4-typescript-12 │ inside │ zod/packages/zod/src/v4/locales/sv.ts:6-12                         │ PASS │ PASS  │ same  │ 5                        │
│ R4-typescript-13 │ past   │ chartjs/src/core/core.adapters.ts:57-62                            │ PASS │ PASS  │ same  │ 1                        │
│ R4-typescript-14 │ past   │ excalidraw/packages/element/src/arrows/focus.ts:499-501            │ PASS │ PASS  │ same  │ 2                        │
│ R4-typescript-15 │ inside │ zod/packages/zod/src/v4/core/json-schema-processors.ts:430-437     │ PASS │ PASS  │ same  │ 2                        │
│ R4-typescript-16 │ past   │ chartjs/src/elements/element.arc.ts:183-189                        │ PASS │ PASS  │ same  │ 2                        │
│ R4-typescript-17 │ inside │ excalidraw/packages/excalidraw/scene/export.ts:367-377             │ PASS │ PASS  │ same  │ 1                        │
│ R4-typescript-18 │ inside │ zod/packages/zod/src/v4/locales/km.ts:6-12                         │ FAIL │ FAIL  │ same  │ none                     │
│ R4-typescript-19 │ past   │ chartjs/src/helpers/helpers.extras.ts:129-131                      │ PASS │ PASS  │ same  │ 1                        │
│ R4-typescript-20 │ inside │ excalidraw/packages/excalidraw/snapping.ts:932-940                 │ PASS │ PASS  │ same  │ 3                        │
│ R5-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/eo.ts:70-72                        │ FAIL │ FAIL  │ same  │ none                     │
│ R5-typescript-02 │ inside │ chartjs/src/elements/element.arc.ts:17-21                          │ PASS │ PASS  │ same  │ 3                        │
│ R5-typescript-03 │ inside │ excalidraw/packages/excalidraw/components/App.wheel.ts:43-50       │ PASS │ PASS  │ same  │ 2                        │
│ R5-typescript-04 │ inside │ zod/packages/zod/src/v4/locales/ja.ts:6-12                         │ PASS │ PASS  │ same  │ 2                        │
│ R5-typescript-05 │ past   │ excalidraw/packages/element/src/duplicate.ts:559-564               │ PASS │ PASS  │ same  │ 1                        │
│ R5-typescript-06 │ inside │ excalidraw/packages/excalidraw/components/App.selection.ts:568-573 │ PASS │ PASS  │ same  │ 2                        │
│ R5-typescript-07 │ past   │ zod/packages/zod/src/v4/locales/gu.ts:105-109                      │ FAIL │ FAIL  │ same  │ none                     │
│ R5-typescript-08 │ inside │ chartjs/src/elements/element.point.ts:62-65                        │ FAIL │ FAIL  │ same  │ 9                        │
│ R5-typescript-09 │ past   │ excalidraw/packages/excalidraw/actions/actionStyles.ts:162-170     │ PASS │ PASS  │ same  │ 1                        │
│ R5-typescript-10 │ past   │ zod/packages/zod/src/v4/locales/fr.ts:69-69                        │ FAIL │ FAIL  │ same  │ none                     │
└──────────────────┴────────┴────────────────────────────────────────────────────────────────────┴──────┴───────┴───────┴──────────────────────────┘
  6c-2k: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                    Scores (dev set (120 frozen), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm   ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6c    │     4 / 11 / 0.476 │   6 / 10 / 0.540 │ 10 / 21 / 0.508 │    24 / 25 / 25 │     3 / 11 / 0.423 │    4 / 9 / 0.441 │  7 / 20 / 0.432 │    23 / 25 / 25 │
├───────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6c-2k │     4 / 11 / 0.476 │   6 / 10 / 0.540 │ 10 / 21 / 0.508 │    24 / 25 / 25 │     3 / 11 / 0.423 │    4 / 9 / 0.441 │  7 / 20 / 0.432 │    23 / 25 / 25 │
└───────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6c                   span-hit@5 all  XXXXXXXXXXXXXX......  21/30  (70%)
  6c-2k                span-hit@5 all  XXXXXXXXXXXXXX......  21/30  (70%)
──────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), typescript): 6c-2k strict span-hit@5 misses ────────────────────────────────────────────────────────────────────
R4-typescript-03 (6c-2k)  Expected: packages/tsc/generate.ts:66-67 in the read lines of a top-5 piece  Got: top 1 packages/bench/metabench.ts:163-211 (anonymous) read to 211, unit-hit rank none  Failed Reason: a hit at 
rank 11, below rank 5
R4-typescript-06 (6c-2k)  Expected: packages/zod/src/v4/core/registries.ts:37-41 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:695-718 (finalize) read to 718, unit-hit rank 7  
Failed Reason: a hit at rank 6, below rank 5
R4-typescript-09 (6c-2k)  Expected: packages/bench/init.ts:15-19 in the read lines of a top-5 piece  Got: top 1 packages/bench/compile-wrapper-cost.ts:128-132 (nestedTagged) read to 132, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R4-typescript-10 (6c-2k)  Expected: src/helpers/helpers.canvas.ts:237-243 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.legend.js:324-375 (_draw) read to 375, unit-hit rank 9  Failed Reason: a hit at 
rank 10, below rank 5
R4-typescript-18 (6c-2k)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ckb.ts:97-123 (anonymous) read to 123, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R5-typescript-01 (6c-2k)  Expected: packages/zod/src/v4/locales/eo.ts:70-72 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/util.ts:97-99 (ToZodKeyMismatch) read to 99, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R5-typescript-07 (6c-2k)  Expected: packages/zod/src/v4/locales/gu.ts:105-109 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/mini/deep-partial.ts:68-71 (anonymous) read to 71, unit-hit rank none  
Failed Reason: no top-50 piece's read lines overlap the answer
R5-typescript-08 (6c-2k)  Expected: src/elements/element.point.ts:62-65 in the read lines of a top-5 piece  Got: top 1 src/controllers/controller.doughnut.js:82-82 (anonymous) read to 82, unit-hit rank none  Failed 
Reason: a hit at rank 9, below rank 5
R5-typescript-10 (6c-2k)  Expected: packages/zod/src/v4/locales/fr.ts:69-69 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v3/standard-schema.ts:66-75 (Issue) read to 75, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
───────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), tsx: 30 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                         Case Report (dev set (120 frozen), tsx)                                                         
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                         ┃ 6c   ┃ 6c-2k ┃ Delta ┃ 6c-2k span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-tsx-01 │ past   │ excalidraw/packages/excalidraw/tests/pixelSnap.test.tsx:248-254                │ PASS │ PASS  │ same  │ 2                        │
│ R4-tsx-02 │ past   │ zod/packages/docs/components/platinum.tsx:41-47                                │ PASS │ PASS  │ same  │ 4                        │
│ R4-tsx-03 │ past   │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:224-237         │ PASS │ PASS  │ same  │ 1                        │
│ R4-tsx-04 │ inside │ zod/packages/docs/components/github-star-pill.tsx:4-6                          │ FAIL │ FAIL  │ same  │ 22                       │
│ R4-tsx-05 │ inside │ excalidraw/packages/excalidraw/tests/fitToContent.test.tsx:276-280             │ PASS │ PASS  │ same  │ 3                        │
│ R4-tsx-06 │ inside │ zod/packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32                         │ PASS │ PASS  │ same  │ 3                        │
│ R4-tsx-07 │ past   │ excalidraw/packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109  │ FAIL │ FAIL  │ same  │ 8                        │
│ R4-tsx-08 │ past   │ zod/packages/docs/app/og.png/route.tsx:81-89                                   │ PASS │ PASS  │ same  │ 2                        │
│ R4-tsx-09 │ inside │ excalidraw/packages/excalidraw/tests/flip.test.tsx:860-872                     │ FAIL │ FAIL  │ same  │ 11                       │
│ R4-tsx-10 │ inside │ zod/packages/docs/app/blog//page.tsx:45-50                                     │ FAIL │ FAIL  │ same  │ 9                        │
│ R4-tsx-11 │ inside │ excalidraw/packages/excalidraw/tests/onDuplicate.test.tsx:154-162              │ FAIL │ FAIL  │ same  │ 9                        │
│ R4-tsx-12 │ inside │ zod/packages/docs/components/silver.tsx:29-34                                  │ PASS │ PASS  │ same  │ 1                        │
│ R4-tsx-13 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 │ PASS │ PASS  │ same  │ 1                        │
│ R4-tsx-14 │ past   │ zod/packages/docs/components/blog-toc.tsx:76-78                                │ FAIL │ FAIL  │ same  │ 37                       │
│ R4-tsx-15 │ past   │ excalidraw/packages/element/tests/resize.test.tsx:1349-1355                    │ FAIL │ FAIL  │ same  │ 28                       │
│ R4-tsx-16 │ inside │ zod/packages/docs/app/blog/page.tsx:8-10                                       │ PASS │ PASS  │ same  │ 1                        │
│ R4-tsx-17 │ past   │ excalidraw/packages/excalidraw/tests/search.test.tsx:89-94                     │ PASS │ PASS  │ same  │ 4                        │
│ R4-tsx-18 │ inside │ zod/packages/docs/components/blog-toc.tsx:50-53                                │ PASS │ PASS  │ same  │ 1                        │
│ R4-tsx-19 │ past   │ excalidraw/excalidraw-app/ExcalidrawPlusIframeExport.tsx:147-150               │ PASS │ PASS  │ same  │ 2                        │
│ R4-tsx-20 │ inside │ zod/packages/docs/components/bronze.tsx:3-8                                    │ PASS │ PASS  │ same  │ 1                        │
│ R5-tsx-01 │ past   │ excalidraw/packages/excalidraw/actions/actionDeleteSelected.tsx:311-316        │ FAIL │ FAIL  │ same  │ none                     │
│ R5-tsx-02 │ past   │ zod/packages/docs/components/gold.tsx:46-53                                    │ FAIL │ FAIL  │ same  │ 9                        │
│ R5-tsx-03 │ inside │ excalidraw/packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159      │ FAIL │ FAIL  │ same  │ none                     │
│ R5-tsx-04 │ past   │ excalidraw/packages/excalidraw/tests/excalidraw.test.tsx:476-488               │ PASS │ PASS  │ same  │ 1                        │
│ R5-tsx-05 │ past   │ excalidraw/packages/excalidraw/components/Sidebar/Sidebar.test.tsx:128-139     │ PASS │ PASS  │ same  │ 2                        │
│ R5-tsx-06 │ inside │ excalidraw/packages/excalidraw/components/FilledButton.tsx:61-65               │ PASS │ PASS  │ same  │ 1                        │
│ R5-tsx-07 │ inside │ excalidraw/packages/excalidraw/tests/stickyNotes.test.tsx:804-809              │ PASS │ PASS  │ same  │ 1                        │
│ R5-tsx-08 │ inside │ excalidraw/excalidraw-app/share/ShareDialog.tsx:202-205                        │ PASS │ PASS  │ same  │ 3                        │
│ R5-tsx-09 │ past   │ excalidraw/packages/excalidraw/actions/actionFlip.test.tsx:156-158             │ FAIL │ FAIL  │ same  │ none                     │
│ R5-tsx-10 │ inside │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:661-664 │ PASS │ PASS  │ same  │ 1                        │
└───────────┴────────┴────────────────────────────────────────────────────────────────────────────────┴──────┴───────┴───────┴──────────────────────────┘
  6c-2k: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                        Scores (dev set (120 frozen), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                        
┏━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm   ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6c    │     7 / 10 / 0.548 │    3 / 9 / 0.382 │ 10 / 19 / 0.465 │    23 / 24 / 27 │     8 / 12 / 0.628 │   4 / 13 / 0.513 │ 12 / 25 / 0.570 │    26 / 29 / 29 │
├───────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6c-2k │     7 / 10 / 0.548 │    3 / 9 / 0.382 │ 10 / 19 / 0.465 │    23 / 24 / 27 │     8 / 12 / 0.628 │   4 / 13 / 0.513 │ 12 / 25 / 0.570 │    26 / 29 / 29 │
└───────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6c                   span-hit@5 all  XXXXXXXXXXXXX.......  19/30  (63%)
  6c-2k                span-hit@5 all  XXXXXXXXXXXXX.......  19/30  (63%)
─────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), tsx): 6c-2k strict span-hit@5 misses ────────────────────────────────────────────────────────────────────────
R4-tsx-04 (6c-2k)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/github-star-pill.tsx:8-10 (GitHubMark) read to 10, unit-hit rank 1  
Failed Reason: a hit at rank 22, below rank 5
R4-tsx-07 (6c-2k)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:153-211 
(anonymous) read to 206, unit-hit rank 1  Failed Reason: a hit at rank 8, below rank 5
R4-tsx-09 (6c-2k)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/resize.test.tsx:1466-1525 (anonymous) read to 1525, unit-hit rank none  
Failed Reason: a hit at rank 11, below rank 5
R4-tsx-10 (6c-2k)  Expected: packages/docs/app/blog//page.tsx:45-50 in the read lines of a top-5 piece  Got: top 1 scripts/triage-signal.ts:650-650 (anonymous) read to 650, unit-hit rank none  Failed Reason: a hit at 
rank 9, below rank 5
R4-tsx-11 (6c-2k)  Expected: packages/excalidraw/tests/onDuplicate.test.tsx:154-162 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/duplicate.test.tsx:1020-1071 (anonymous) read to 1071, unit-hit 
rank 2  Failed Reason: a hit at rank 9, below rank 5
R4-tsx-14 (6c-2k)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/scroller.tsx:7-31 (Scroller) read to 31, unit-hit rank 3  Failed Reason: a 
hit at rank 37, below rank 5
R4-tsx-15 (6c-2k)  Expected: packages/element/tests/resize.test.tsx:1349-1355 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/resize.test.tsx:1282-1333 (anonymous) read to 1333, unit-hit rank 1  
Failed Reason: a hit at rank 28, below rank 5
R5-tsx-01 (6c-2k)  Expected: packages/excalidraw/actions/actionDeleteSelected.tsx:311-316 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/helpers/api.ts:142-145 (anonymous) read to 145, unit-hit 
rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-tsx-02 (6c-2k)  Expected: packages/docs/components/gold.tsx:46-53 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/silver.tsx:1-7 (Company) read to 7, unit-hit rank 9  Failed Reason: a hit at 
rank 9, below rank 5
R5-tsx-03 (6c-2k)  Expected: packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/ElementLinkDialog.tsx:145-152 (anonymous) read to 
152, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-tsx-09 (6c-2k)  Expected: packages/excalidraw/actions/actionFlip.test.tsx:156-158 in the read lines of a top-5 piece  Got: top 1 packages/element/src/types.ts:397-421 (ExcalidrawElbowArrowElement) read to 421, 
unit-hit rank 3  Failed Reason: no top-50 piece's read lines overlap the answer
─────────────────────────────────────────────────────────────────────────────────── held-out (40), python: 10 queries, strict span-hit@5 ───────────────────────────────────────────────────────────────────────────────────
                                           Case Report (held-out (40), python)                                            
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                       ┃ 6c   ┃ 6c-2k ┃ Delta ┃ 6c-2k span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-python-01 │ inside │ flask/src/flask/debughelpers.py:163-169      │ PASS │ PASS  │ same  │ 2                        │
│ R6-python-02 │ past   │ requests/src/requests/models.py:544-546      │ PASS │ PASS  │ same  │ 4                        │
│ R6-python-03 │ inside │ flask/src/flask/testing.py:59-63             │ PASS │ PASS  │ same  │ 1                        │
│ R6-python-04 │ inside │ requests/src/requests/auth.py:169-170        │ PASS │ PASS  │ same  │ 1                        │
│ R6-python-05 │ inside │ flask/src/flask/json/tag.py:278-280          │ PASS │ PASS  │ same  │ 1                        │
│ R6-python-06 │ past   │ requests/src/requests/cookies.py:259-265     │ PASS │ PASS  │ same  │ 1                        │
│ R6-python-07 │ inside │ flask/src/flask/sansio/blueprints.py:306-314 │ PASS │ PASS  │ same  │ 3                        │
│ R6-python-08 │ past   │ requests/src/requests/adapters.py:448-453    │ PASS │ PASS  │ same  │ 1                        │
│ R6-python-09 │ past   │ flask/src/flask/sessions.py:352-365          │ PASS │ PASS  │ same  │ 1                        │
│ R6-python-10 │ past   │ requests/src/requests/utils.py:214-223       │ PASS │ PASS  │ same  │ 2                        │
└──────────────┴────────┴──────────────────────────────────────────────┴──────┴───────┴───────┴──────────────────────────┘
  6c-2k: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                        Scores (held-out (40), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                        
┏━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm   ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6c    │     3 / 5 / 0.767 │   3 / 5 / 0.750 │  6 / 10 / 0.758 │    10 / 10 / 10 │     2 / 4 / 0.595 │   2 / 5 / 0.590 │   4 / 9 / 0.593 │    10 / 10 / 10 │
├───────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6c-2k │     3 / 5 / 0.767 │   3 / 5 / 0.750 │  6 / 10 / 0.758 │    10 / 10 / 10 │     2 / 4 / 0.595 │   2 / 5 / 0.590 │   4 / 9 / 0.593 │    10 / 10 / 10 │
└───────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6c                   span-hit@5 all  XXXXXXXXXXXXXXXXXXXX  10/10  (100%)
  6c-2k                span-hit@5 all  XXXXXXXXXXXXXXXXXXXX  10/10  (100%)
───────────────────────────────────────────────────────────────────────────────── held-out (40), javascript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                              Case Report (held-out (40), javascript)                                              
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                            ┃ 6c   ┃ 6c-2k ┃ Delta ┃ 6c-2k span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-javascript-01 │ past   │ chartjs/src/core/core.defaults.js:130-140         │ FAIL │ FAIL  │ same  │ 9                        │
│ R6-javascript-02 │ inside │ chartjs/src/core/core.controller.js:490-492       │ PASS │ PASS  │ same  │ 4                        │
│ R6-javascript-03 │ past   │ chartjs/src/core/core.scale.js:1196-1202          │ PASS │ PASS  │ same  │ 2                        │
│ R6-javascript-04 │ inside │ chartjs/src/plugins/plugin.title.js:35-38         │ FAIL │ FAIL  │ same  │ none                     │
│ R6-javascript-05 │ inside │ chartjs/src/core/core.animator.js:81-84           │ PASS │ PASS  │ same  │ 4                        │
│ R6-javascript-06 │ inside │ chartjs/src/plugins/plugin.tooltip.js:173-174     │ FAIL │ FAIL  │ same  │ 12                       │
│ R6-javascript-07 │ past   │ chartjs/src/controllers/controller.bar.js:345-350 │ PASS │ PASS  │ same  │ 1                        │
│ R6-javascript-08 │ past   │ chartjs/src/core/core.config.js:106-110           │ PASS │ PASS  │ same  │ 4                        │
│ R6-javascript-09 │ past   │ chartjs/src/core/core.scale.js:860-869            │ FAIL │ FAIL  │ same  │ 8                        │
│ R6-javascript-10 │ inside │ chartjs/src/core/core.scale.js:609-611            │ FAIL │ FAIL  │ same  │ 6                        │
└──────────────────┴────────┴───────────────────────────────────────────────────┴──────┴───────┴───────┴──────────────────────────┘
  6c-2k: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                      Scores (held-out (40), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                      
┏━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm   ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6c    │     0 / 2 / 0.133 │   1 / 3 / 0.397 │   1 / 5 / 0.265 │       8 / 9 / 9 │     0 / 1 / 0.098 │   3 / 4 / 0.722 │   3 / 5 / 0.410 │       8 / 8 / 9 │
├───────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6c-2k │     0 / 2 / 0.133 │   1 / 3 / 0.397 │   1 / 5 / 0.265 │       8 / 9 / 9 │     0 / 1 / 0.098 │   3 / 4 / 0.722 │   3 / 5 / 0.410 │       8 / 8 / 9 │
└───────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6c                   span-hit@5 all  XXXXXXXXXX..........  5/10  (50%)
  6c-2k                span-hit@5 all  XXXXXXXXXX..........  5/10  (50%)
─────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), javascript): 6c-2k strict span-hit@5 misses ────────────────────────────────────────────────────────────────────────
R6-javascript-01 (6c-2k)  Expected: src/core/core.defaults.js:130-140 in the read lines of a top-5 piece  Got: top 1 test/specs/plugin.colors.tests.js:5-7 (anonymous) read to 7, unit-hit rank 9  Failed Reason: a hit at 
rank 9, below rank 5
R6-javascript-04 (6c-2k)  Expected: src/plugins/plugin.title.js:35-38 in the read lines of a top-5 piece  Got: top 1 src/platform/platform.dom.js:213-224 (entries) read to 224, unit-hit rank none  Failed Reason: no 
top-50 piece's read lines overlap the answer
R6-javascript-06 (6c-2k)  Expected: src/plugins/plugin.tooltip.js:173-174 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.tooltip.js:911-963 (Tooltip) read to 962, unit-hit rank 5  Failed Reason: a hit 
at rank 12, below rank 5
R6-javascript-09 (6c-2k)  Expected: src/core/core.scale.js:860-869 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:819-856 (_computeLabelSizes) read to 856, unit-hit rank 1  Failed Reason: a hit at 
rank 8, below rank 5
R6-javascript-10 (6c-2k)  Expected: src/core/core.scale.js:609-611 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:634-673 (fit) read to 673, unit-hit rank 6  Failed Reason: a hit at rank 6, below 
rank 5
───────────────────────────────────────────────────────────────────────────────── held-out (40), typescript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                      Case Report (held-out (40), typescript)                                                      
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                            ┃ 6c   ┃ 6c-2k ┃ Delta ┃ 6c-2k span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/ms.ts:55-60                       │ FAIL │ FAIL  │ same  │ 15                       │
│ R6-typescript-02 │ past   │ excalidraw/packages/common/debug.ts:84-94                         │ FAIL │ FAIL  │ same  │ 10                       │
│ R6-typescript-03 │ inside │ zod/packages/bench/memory/own-props.ts:21-24                      │ PASS │ PASS  │ same  │ 2                        │
│ R6-typescript-04 │ inside │ excalidraw/packages/excalidraw/charts/charts.helpers.ts:340-343   │ PASS │ PASS  │ same  │ 1                        │
│ R6-typescript-05 │ inside │ zod/packages/zod/src/v4/locales/th.ts:79-79                       │ FAIL │ FAIL  │ same  │ 16                       │
│ R6-typescript-06 │ past   │ excalidraw/packages/excalidraw/animatedTrail.ts:98-106            │ PASS │ PASS  │ same  │ 4                        │
│ R6-typescript-07 │ inside │ zod/packages/zod/src/v4/locales/nl.ts:79-79                       │ FAIL │ FAIL  │ same  │ none                     │
│ R6-typescript-08 │ past   │ excalidraw/packages/excalidraw/renderer/staticSvgScene.ts:935-937 │ FAIL │ FAIL  │ same  │ none                     │
│ R6-typescript-09 │ past   │ zod/packages/zod/src/v4/locales/ta.ts:55-62                       │ FAIL │ FAIL  │ same  │ none                     │
│ R6-typescript-10 │ inside │ excalidraw/packages/element/src/embeddable.ts:218-218             │ FAIL │ FAIL  │ same  │ 19                       │
└──────────────────┴────────┴───────────────────────────────────────────────────────────────────┴──────┴───────┴───────┴──────────────────────────┘
  6c-2k: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                      Scores (held-out (40), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                      
┏━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm   ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6c    │     1 / 2 / 0.300 │   0 / 1 / 0.070 │   1 / 3 / 0.185 │       4 / 7 / 7 │     1 / 2 / 0.329 │   1 / 1 / 0.200 │   2 / 3 / 0.264 │       4 / 8 / 8 │
├───────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6c-2k │     1 / 2 / 0.300 │   0 / 1 / 0.070 │   1 / 3 / 0.185 │       4 / 7 / 7 │     1 / 2 / 0.329 │   1 / 1 / 0.200 │   2 / 3 / 0.264 │       4 / 8 / 8 │
└───────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6c                   span-hit@5 all  XXXXXX..............  3/10  (30%)
  6c-2k                span-hit@5 all  XXXXXX..............  3/10  (30%)
─────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), typescript): 6c-2k strict span-hit@5 misses ────────────────────────────────────────────────────────────────────────
R6-typescript-01 (6c-2k)  Expected: packages/zod/src/v4/locales/ms.ts:55-60 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/heading.tsx:7-7 (Types) read to 7, unit-hit rank none  Failed Reason: a 
hit at rank 15, below rank 5
R6-typescript-02 (6c-2k)  Expected: packages/common/debug.ts:84-94 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/fitToContent.test.tsx:276-280 (anonymous) read to 280, unit-hit rank none  
Failed Reason: a hit at rank 10, below rank 5
R6-typescript-05 (6c-2k)  Expected: packages/zod/src/v4/locales/th.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/json-schema-processors.ts:85-85 (anonymous) read to 85, unit-hit rank 
none  Failed Reason: a hit at rank 16, below rank 5
R6-typescript-07 (6c-2k)  Expected: packages/zod/src/v4/locales/nl.ts:79-79 in the read lines of a top-5 piece  Got: top 1 scripts/compile-fuzz.ts:34-34 (anonymous) read to 34, unit-hit rank none  Failed Reason: no 
top-50 piece's read lines overlap the answer
R6-typescript-08 (6c-2k)  Expected: packages/excalidraw/renderer/staticSvgScene.ts:935-937 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/hostAbstraction.test.tsx:439-488 (anonymous) read to 
488, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-typescript-09 (6c-2k)  Expected: packages/zod/src/v4/locales/ta.ts:55-62 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ckb.ts:52-96 (anonymous) read to 95, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R6-typescript-10 (6c-2k)  Expected: packages/element/src/embeddable.ts:218-218 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/embeddable.test.tsx:18-70 (anonymous) read to 70, unit-hit rank 7  
Failed Reason: a hit at rank 19, below rank 5
──────────────────────────────────────────────────────────────────────────────────── held-out (40), tsx: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────────
                                                               Case Report (held-out (40), tsx)                                                               
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                              ┃ 6c   ┃ 6c-2k ┃ Delta ┃ 6c-2k span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-tsx-01 │ inside │ excalidraw/excalidraw-app/components/TopErrorBoundary.tsx:63-72                     │ FAIL │ FAIL  │ same  │ none                     │
│ R6-tsx-02 │ inside │ excalidraw/packages/excalidraw/tests/elementLocking.test.tsx:69-72                  │ FAIL │ FAIL  │ same  │ 35                       │
│ R6-tsx-03 │ past   │ excalidraw/packages/excalidraw/tests/dragCreate.test.tsx:519-529                    │ FAIL │ FAIL  │ same  │ none                     │
│ R6-tsx-04 │ past   │ excalidraw/packages/element/tests/frame.test.tsx:114-114                            │ FAIL │ FAIL  │ same  │ 12                       │
│ R6-tsx-05 │ past   │ excalidraw/packages/excalidraw/tests/hostAbstraction.test.tsx:263-270               │ PASS │ PASS  │ same  │ 1                        │
│ R6-tsx-06 │ past   │ excalidraw/packages/excalidraw/actions/actionProperties.test.tsx:74-84              │ PASS │ PASS  │ same  │ 2                        │
│ R6-tsx-07 │ inside │ excalidraw/excalidraw-app/collab/Collab.tsx:173-176                                 │ FAIL │ FAIL  │ same  │ 10                       │
│ R6-tsx-08 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:619-620      │ PASS │ PASS  │ same  │ 1                        │
│ R6-tsx-09 │ inside │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:556-559              │ FAIL │ FAIL  │ same  │ none                     │
│ R6-tsx-10 │ inside │ excalidraw/packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 │ FAIL │ FAIL  │ same  │ none                     │
└───────────┴────────┴─────────────────────────────────────────────────────────────────────────────────────┴──────┴───────┴───────┴──────────────────────────┘
  6c-2k: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                         Scores (held-out (40), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                          
┏━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm   ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6c    │     0 / 0 / 0.020 │   2 / 3 / 0.500 │   2 / 3 / 0.260 │       4 / 5 / 6 │     0 / 0 / 0.000 │   3 / 4 / 0.667 │   3 / 4 / 0.333 │       4 / 5 / 6 │
├───────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6c-2k │     0 / 0 / 0.020 │   2 / 3 / 0.500 │   2 / 3 / 0.260 │       4 / 5 / 6 │     0 / 0 / 0.000 │   3 / 4 / 0.667 │   3 / 4 / 0.333 │       4 / 5 / 6 │
└───────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6c                   span-hit@5 all  XXXXXX..............  3/10  (30%)
  6c-2k                span-hit@5 all  XXXXXX..............  3/10  (30%)
─────────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), tsx): 6c-2k strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────────
R6-tsx-01 (6c-2k)  Expected: excalidraw-app/components/TopErrorBoundary.tsx:63-72 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/FileDropOverlay.tsx:14-19 (FileDropState) read to 19, 
unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-02 (6c-2k)  Expected: packages/excalidraw/tests/elementLocking.test.tsx:69-72 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.toolDrag.ts:25-25 (DraggedElement) read to 25, 
unit-hit rank none  Failed Reason: a hit at rank 35, below rank 5
R6-tsx-03 (6c-2k)  Expected: packages/excalidraw/tests/dragCreate.test.tsx:519-529 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.text.ts:776-781 (anonymous) read to 781, unit-hit rank 
none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-04 (6c-2k)  Expected: packages/element/tests/frame.test.tsx:114-114 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/frame.test.tsx:164-219 (anonymous) read to 219, unit-hit rank 1  Failed 
Reason: a hit at rank 12, below rank 5
R6-tsx-07 (6c-2k)  Expected: excalidraw-app/collab/Collab.tsx:173-176 in the read lines of a top-5 piece  Got: top 1 excalidraw-app/share/ShareDialog.tsx:117-179 (anonymous) read to 179, unit-hit rank none  Failed 
Reason: a hit at rank 10, below rank 5
R6-tsx-09 (6c-2k)  Expected: packages/excalidraw/components/Stats/stats.test.tsx:556-559 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/clipboard.test.tsx:234-264 (anonymous) read to 264, 
unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-10 (6c-2k)  Expected: packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/drawShape.test.tsx:123-128 (anonymous) read 
to 128, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
───────────────────────────────────────────────────────────────────────────────────────────────── Totals and facts (6c-2k) ─────────────────────────────────────────────────────────────────────────────────────────────────
┏━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃       ┃ dev span-hit@5 run 1 / run ┃                ┃                          ┃ held-out span-hit@5 run 1  ┃                     ┃ held-out span              ┃                           ┃ seconds per query (not      ┃
┃ Arm   ┃ 2                          ┃ dev unit-hit@5 ┃ dev span recall@10/20/50 ┃ / run 2                    ┃ held-out unit-hit@5 ┃ recall@10/20/50            ┃ median top-5 tokens (dev) ┃ compared)                   ┃
┡━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ 6c    │ 91 / 91                    │ 95             │ 101 / 106 / 109          │ 21 / 21                    │ 21                  │ 26 / 31 / 32               │ 1717.5                    │ 1.473                       │
├───────┼────────────────────────────┼────────────────┼──────────────────────────┼────────────────────────────┼─────────────────────┼────────────────────────────┼───────────────────────────┼─────────────────────────────┤
│ 6c-2k │ 91 / 91                    │ 95             │ 101 / 106 / 109          │ 21 / 21                    │ 21                  │ 26 / 31 / 32               │ 1717.5                    │ 1.495                       │
└───────┴────────────────────────────┴────────────────┴──────────────────────────┴────────────────────────────┴─────────────────────┴────────────────────────────┴───────────────────────────┴─────────────────────────────┘
  facts run 1: {'inputs': 8000, 'with_marker': 0, 'no_header': 5287, 'cut': 0, 'over_after_cut': 0, 'limit': 2048, 'model': 'jinaai/jina-reranker-v1-turbo-en', 'revision': 'b8c14f4e723d9e0aab4732a7b7b93741eeeb77c2', 
'onnx_sha256': 'c1296c66c119de645fa9cdee536d8637740efe85224cfa270281e50f213aa565'}
  Repeat runs: stable (run 1 = run 2, seconds and base run path excluded)
                                                                     Keep rule (QAD19, sign-test bar p < 0.0167)                                                                      
┏━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━┓
┃ Step  ┃ dev flips run 1 (step hit, base miss / reverse) ┃ dev flips run 2 ┃ net flips ┃ sign test p ┃ languages won ┃ held-out hits step / base (run 1) ┃ held-out flips ┃ verdict ┃
┡━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━┩
│ 6c-2k │ 0 / 0                                           │ 0 / 0           │ 0         │ 1.000000    │ 0             │ 21 / 21                           │ 0 / 0          │ dropped │
└───────┴─────────────────────────────────────────────────┴─────────────────┴───────────┴─────────────┴───────────────┴───────────────────────────────────┴────────────────┴─────────┘
╭─────────────────────────────────────────────────────────────────────────────────────────────────────── Conclusion ───────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ Verdict: 6c-2k: dev span-hit@5 91/120, held-out 21/40. Base 6c: 91, held-out 21. QAD19: dropped                                                                                                                          │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## Step 6d (against 6-base)

Command: `.venv-app/bin/python shared/retrieval.py --print-r6 6d shared/data/runs/20261120-103916-p4-r6-6d-3 6-base shared/data/runs/20261119-181439-p4-r6-base 0.0167`, exit 0.

```
╭─────────────────────────────────────────────────────────────────────────────────────────────────╮
│ P4 round 6, step 6d against 6-base                                                              │
│ one change: the stack's top 50 re-sorted by jinaai/jina-reranker-v2-base-multilingual on 6-base │
│ 2 runs × 2 arms × (120 dev + 40 held-out queries); top 50 saved                                 │
╰─────────────────────────────────────────────────────────────────────────────────────────────────╯
  app HEAD 85d985a596b2; queries-r5.json sha256 c7f29ed7516489f3; queries-r6-heldout.json sha256 7a5aee2ba2132b67; chunks r4-chunks-line-windows+name.json sha256 f8868e262dbb769c; threads {'EMBED_THREADS': '8', 
'OMP_NUM_THREADS': '8'}; network_calls 0; gates passed
─────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), python: 30 queries, strict span-hit@5 ────────────────────────────────────────────────────────────────────────────────
                                             Case Report (dev set (120 frozen), python)                                             
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                             ┃ 6-base ┃ 6d   ┃ Delta       ┃ 6d span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-python-01 │ inside │ flask/src/flask/views.py:44-45                     │ PASS   │ PASS │ same        │ 3                     │
│ R4-python-02 │ inside │ requests/src/requests/models.py:196-197            │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-03 │ inside │ flask/src/flask/json/provider.py:38-39             │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-04 │ past   │ requests/docs/_themes/flask_theme_support.py:65-65 │ PASS   │ PASS │ same        │ 2                     │
│ R4-python-05 │ inside │ flask/src/flask/wrappers.py:33-43                  │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-06 │ past   │ requests/src/requests/sessions.py:500-503          │ PASS   │ PASS │ same        │ 2                     │
│ R4-python-07 │ past   │ flask/src/flask/templating.py:108-120              │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-08 │ inside │ requests/src/requests/structures.py:27-36          │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-09 │ past   │ flask/src/flask/blueprints.py:94-95                │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-10 │ past   │ requests/src/requests/adapters.py:226-237          │ PASS   │ PASS │ same        │ 5                     │
│ R4-python-11 │ inside │ flask/src/flask/ctx.py:271-273                     │ PASS   │ PASS │ same        │ 4                     │
│ R4-python-12 │ inside │ requests/src/requests/adapters.py:661-663          │ FAIL   │ PASS │ FIXED ✓     │ 3                     │
│ R4-python-13 │ inside │ flask/src/flask/sansio/app.py:622-628              │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-14 │ past   │ requests/src/requests/models.py:812-816            │ FAIL   │ FAIL │ same        │ none                  │
│ R4-python-15 │ past   │ flask/src/flask/sansio/scaffold.py:110-126         │ PASS   │ FAIL │ REGRESSED ✗ │ 7                     │
│ R4-python-16 │ past   │ requests/src/requests/help.py:115-123              │ PASS   │ PASS │ same        │ 2                     │
│ R4-python-17 │ past   │ flask/src/flask/json/provider.py:176-179           │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-18 │ past   │ requests/src/requests/auth.py:190-197              │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-19 │ inside │ flask/src/flask/helpers.py:440-444                 │ PASS   │ PASS │ same        │ 1                     │
│ R4-python-20 │ inside │ requests/src/requests/sessions.py:211-214          │ PASS   │ PASS │ same        │ 1                     │
│ R5-python-01 │ past   │ flask/src/flask/cli.py:191-192                     │ FAIL   │ PASS │ FIXED ✓     │ 2                     │
│ R5-python-02 │ inside │ requests/src/requests/models.py:958-959            │ FAIL   │ FAIL │ same        │ 6                     │
│ R5-python-03 │ inside │ flask/src/flask/testing.py:130-133                 │ PASS   │ PASS │ same        │ 1                     │
│ R5-python-04 │ past   │ requests/src/requests/cookies.py:89-93             │ FAIL   │ PASS │ FIXED ✓     │ 1                     │
│ R5-python-05 │ past   │ flask/src/flask/sansio/blueprints.py:98-102        │ PASS   │ PASS │ same        │ 1                     │
│ R5-python-06 │ past   │ requests/src/requests/adapters.py:360-363          │ PASS   │ PASS │ same        │ 1                     │
│ R5-python-07 │ past   │ flask/src/flask/sessions.py:162-169                │ PASS   │ PASS │ same        │ 1                     │
│ R5-python-08 │ inside │ requests/src/requests/models.py:293-295            │ PASS   │ PASS │ same        │ 2                     │
│ R5-python-09 │ inside │ flask/src/flask/config.py:69-73                    │ PASS   │ PASS │ same        │ 2                     │
│ R5-python-10 │ inside │ requests/tests/testserver/server.py:61-65          │ PASS   │ PASS │ same        │ 1                     │
└──────────────┴────────┴────────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6d: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 3
                                       Scores (dev set (120 frozen), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     8 / 13 / 0.665 │   3 / 12 / 0.437 │ 11 / 25 / 0.551 │    27 / 28 / 29 │     8 / 13 / 0.676 │   9 / 12 / 0.697 │ 17 / 25 / 0.686 │    28 / 30 / 30 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6d     │     9 / 14 / 0.739 │   8 / 13 / 0.690 │ 17 / 27 / 0.714 │    29 / 29 / 29 │    10 / 13 / 0.761 │   5 / 14 / 0.591 │ 15 / 27 / 0.676 │    28 / 30 / 30 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
  6d                   span-hit@5 all  XXXXXXXXXXXXXXXXXX..  27/30  (90%)
─────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), python): 6d strict span-hit@5 misses ────────────────────────────────────────────────────────────────────────
R4-python-14 (6d)  Expected: src/requests/models.py:812-816 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:239-267 (init_poolmanager) read to 267, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R4-python-15 (6d)  Expected: src/flask/sansio/scaffold.py:110-126 in the read lines of a top-5 piece  Got: top 1 src/flask/sansio/app.py:869-892 (_find_error_handler) read to 892, unit-hit rank 5  Failed Reason: a hit at
rank 7, below rank 5
R5-python-02 (6d)  Expected: src/requests/models.py:958-959 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:138-139 (StreamConsumedError) read to 139, unit-hit rank 6  Failed Reason: a hit at 
rank 6, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), javascript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                                Case Report (dev set (120 frozen), javascript)                                                 
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                    ┃ 6-base ┃ 6d   ┃ Delta       ┃ 6d span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-javascript-01 │ past   │ chartjs/src/scales/scale.time.js:273-277                  │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-02 │ inside │ excalidraw/scripts/release.js:53-59                       │ PASS   │ PASS │ same        │ 2                     │
│ R4-javascript-03 │ inside │ chartjs/src/core/core.scale.js:174-177                    │ FAIL   │ FAIL │ same        │ none                  │
│ R4-javascript-04 │ past   │ excalidraw/scripts/woff2/woff2-vite-plugins.js:77-92      │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-05 │ past   │ chartjs/src/scales/scale.timeseries.js:92-98              │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-06 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:156-159 │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:352-357          │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-08 │ inside │ excalidraw/scripts/woff2/woff2-vite-plugins.js:16-18      │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-09 │ past   │ chartjs/src/plugins/plugin.tooltip.js:926-932             │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-10 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:84-91   │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-11 │ inside │ chartjs/src/controllers/controller.bar.js:579-587         │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-12 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:103-111 │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-13 │ inside │ chartjs/src/core/core.controller.js:126-132               │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-14 │ inside │ chartjs/src/elements/element.bar.js:148-154               │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-15 │ inside │ chartjs/src/plugins/plugin.decimation.js:220-234          │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-16 │ inside │ chartjs/src/core/core.scale.js:185-197                    │ FAIL   │ FAIL │ same        │ none                  │
│ R4-javascript-17 │ past   │ chartjs/src/core/core.layouts.js:392-403                  │ FAIL   │ PASS │ FIXED ✓     │ 4                     │
│ R4-javascript-18 │ past   │ chartjs/src/controllers/controller.doughnut.js:100-118    │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-19 │ inside │ chartjs/src/core/core.controller.js:136-137               │ PASS   │ PASS │ same        │ 1                     │
│ R4-javascript-20 │ past   │ chartjs/src/elements/element.line.js:333-342              │ PASS   │ PASS │ same        │ 1                     │
│ R5-javascript-01 │ inside │ chartjs/src/plugins/plugin.tooltip.js:811-814             │ PASS   │ PASS │ same        │ 1                     │
│ R5-javascript-02 │ past   │ chartjs/src/plugins/plugin.decimation.js:276-277          │ PASS   │ PASS │ same        │ 1                     │
│ R5-javascript-03 │ past   │ chartjs/src/plugins/plugin.decimation.js:137-142          │ PASS   │ PASS │ same        │ 1                     │
│ R5-javascript-04 │ inside │ chartjs/src/core/core.animation.js:67-72                  │ FAIL   │ FAIL │ same        │ 25                    │
│ R5-javascript-05 │ inside │ chartjs/src/plugins/plugin.legend.js:305-308              │ PASS   │ PASS │ same        │ 2                     │
│ R5-javascript-06 │ past   │ chartjs/src/core/core.controller.js:376-379               │ FAIL   │ PASS │ FIXED ✓     │ 2                     │
│ R5-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:79-84            │ PASS   │ PASS │ same        │ 2                     │
│ R5-javascript-08 │ past   │ chartjs/src/plugins/plugin.tooltip.js:536-543             │ PASS   │ FAIL │ REGRESSED ✗ │ 6                     │
│ R5-javascript-09 │ past   │ chartjs/src/core/core.scale.js:680-682                    │ PASS   │ PASS │ same        │ 1                     │
│ R5-javascript-10 │ inside │ chartjs/src/core/core.scale.js:710-717                    │ PASS   │ PASS │ same        │ 2                     │
└──────────────────┴────────┴───────────────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6d: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 2
                                     Scores (dev set (120 frozen), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     9 / 12 / 0.700 │   9 / 13 / 0.744 │ 18 / 25 / 0.722 │    26 / 28 / 28 │     7 / 11 / 0.590 │   3 / 12 / 0.495 │ 10 / 23 / 0.542 │    27 / 28 / 29 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6d     │     8 / 12 / 0.667 │  12 / 14 / 0.861 │ 20 / 26 / 0.764 │    27 / 27 / 28 │     7 / 11 / 0.591 │  10 / 14 / 0.798 │ 17 / 25 / 0.695 │    27 / 28 / 29 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
  6d                   span-hit@5 all  XXXXXXXXXXXXXXXXX...  26/30  (86%)
───────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), javascript): 6d strict span-hit@5 misses ──────────────────────────────────────────────────────────────────────
R4-javascript-03 (6d)  Expected: src/core/core.scale.js:174-177 in the read lines of a top-5 piece  Got: top 1 src/core/core.config.js:93-104 (dataset) read to 104, unit-hit rank none  Failed Reason: no top-50 piece's 
read lines overlap the answer
R4-javascript-16 (6d)  Expected: src/core/core.scale.js:185-197 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:345-378 (update) read to 378, unit-hit rank none  Failed Reason: no top-50 piece's 
read lines overlap the answer
R5-javascript-04 (6d)  Expected: src/core/core.animation.js:67-72 in the read lines of a top-5 piece  Got: top 1 src/core/core.animations.js:73-132 (Animations) read to 132, unit-hit rank none  Failed Reason: a hit at 
rank 25, below rank 5
R5-javascript-08 (6d)  Expected: src/plugins/plugin.tooltip.js:536-543 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.tooltip.js:576-624 (Tooltip) read to 623, unit-hit rank 1  Failed Reason: a hit at 
rank 6, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), typescript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                                   Case Report (dev set (120 frozen), typescript)                                                   
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                             ┃ 6-base ┃ 6d   ┃ Delta   ┃ 6d span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-typescript-01 │ past   │ chartjs/src/helpers/helpers.config.ts:98-106                       │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-02 │ inside │ excalidraw/packages/excalidraw/components/App.duplicate.ts:292-304 │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-03 │ inside │ zod/packages/tsc/generate.ts:66-67                                 │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-04 │ inside │ chartjs/src/helpers/helpers.config.ts:138-145                      │ PASS   │ PASS │ same    │ 2                     │
│ R4-typescript-05 │ past   │ excalidraw/packages/element/src/dragElements.ts:99-104             │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-06 │ inside │ zod/packages/zod/src/v4/core/registries.ts:37-41                   │ FAIL   │ PASS │ FIXED ✓ │ 5                     │
│ R4-typescript-07 │ past   │ chartjs/src/elements/element.arc.ts:448-464                        │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-08 │ inside │ excalidraw/packages/element/src/transform.ts:692-701               │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-09 │ past   │ zod/packages/bench/init.ts:15-19                                   │ FAIL   │ FAIL │ same    │ none                  │
│ R4-typescript-10 │ past   │ chartjs/src/helpers/helpers.canvas.ts:237-243                      │ FAIL   │ FAIL │ same    │ 13                    │
│ R4-typescript-11 │ past   │ excalidraw/packages/excalidraw/components/App.flowchart.ts:165-165 │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-12 │ inside │ zod/packages/zod/src/v4/locales/sv.ts:6-12                         │ PASS   │ PASS │ same    │ 3                     │
│ R4-typescript-13 │ past   │ chartjs/src/core/core.adapters.ts:57-62                            │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-14 │ past   │ excalidraw/packages/element/src/arrows/focus.ts:499-501            │ FAIL   │ PASS │ FIXED ✓ │ 1                     │
│ R4-typescript-15 │ inside │ zod/packages/zod/src/v4/core/json-schema-processors.ts:430-437     │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-16 │ past   │ chartjs/src/elements/element.arc.ts:183-189                        │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-17 │ inside │ excalidraw/packages/excalidraw/scene/export.ts:367-377             │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-18 │ inside │ zod/packages/zod/src/v4/locales/km.ts:6-12                         │ FAIL   │ FAIL │ same    │ none                  │
│ R4-typescript-19 │ past   │ chartjs/src/helpers/helpers.extras.ts:129-131                      │ PASS   │ PASS │ same    │ 1                     │
│ R4-typescript-20 │ inside │ excalidraw/packages/excalidraw/snapping.ts:932-940                 │ FAIL   │ PASS │ FIXED ✓ │ 2                     │
│ R5-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/eo.ts:70-72                        │ FAIL   │ FAIL │ same    │ none                  │
│ R5-typescript-02 │ inside │ chartjs/src/elements/element.arc.ts:17-21                          │ FAIL   │ PASS │ FIXED ✓ │ 2                     │
│ R5-typescript-03 │ inside │ excalidraw/packages/excalidraw/components/App.wheel.ts:43-50       │ PASS   │ PASS │ same    │ 1                     │
│ R5-typescript-04 │ inside │ zod/packages/zod/src/v4/locales/ja.ts:6-12                         │ PASS   │ PASS │ same    │ 5                     │
│ R5-typescript-05 │ past   │ excalidraw/packages/element/src/duplicate.ts:559-564               │ FAIL   │ PASS │ FIXED ✓ │ 4                     │
│ R5-typescript-06 │ inside │ excalidraw/packages/excalidraw/components/App.selection.ts:568-573 │ PASS   │ PASS │ same    │ 1                     │
│ R5-typescript-07 │ past   │ zod/packages/zod/src/v4/locales/gu.ts:105-109                      │ FAIL   │ FAIL │ same    │ none                  │
│ R5-typescript-08 │ inside │ chartjs/src/elements/element.point.ts:62-65                        │ FAIL   │ PASS │ FIXED ✓ │ 4                     │
│ R5-typescript-09 │ past   │ excalidraw/packages/excalidraw/actions/actionStyles.ts:162-170     │ PASS   │ PASS │ same    │ 1                     │
│ R5-typescript-10 │ past   │ zod/packages/zod/src/v4/locales/fr.ts:69-69                        │ FAIL   │ FAIL │ same    │ none                  │
└──────────────────┴────────┴────────────────────────────────────────────────────────────────────┴────────┴──────┴─────────┴───────────────────────┘
  6d: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 6
                                     Scores (dev set (120 frozen), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     5 / 10 / 0.515 │    4 / 8 / 0.391 │  9 / 18 / 0.453 │    22 / 24 / 25 │      6 / 9 / 0.528 │    4 / 8 / 0.401 │ 10 / 17 / 0.464 │    22 / 25 / 25 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6d     │     7 / 14 / 0.632 │   9 / 10 / 0.617 │ 16 / 24 / 0.624 │    24 / 25 / 25 │     7 / 13 / 0.599 │   8 / 12 / 0.622 │ 15 / 25 / 0.611 │    25 / 25 / 25 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXX........  18/30  (60%)
  6d                   span-hit@5 all  XXXXXXXXXXXXXXXX....  24/30  (80%)
───────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), typescript): 6d strict span-hit@5 misses ──────────────────────────────────────────────────────────────────────
R4-typescript-09 (6d)  Expected: packages/bench/init.ts:15-19 in the read lines of a top-5 piece  Got: top 1 packages/bench/compile-output.ts:182-190 (nestedClonePath) read to 190, unit-hit rank none  Failed Reason: no 
top-50 piece's read lines overlap the answer
R4-typescript-10 (6d)  Expected: src/helpers/helpers.canvas.ts:237-243 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.canvas.ts:167-217 (drawPointLegend) read to 217, unit-hit rank 1  Failed Reason: a
hit at rank 13, below rank 5
R4-typescript-18 (6d)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:5-29 (anonymous) read to 29, unit-hit rank none  Failed Reason: no 
top-50 piece's read lines overlap the answer
R5-typescript-01 (6d)  Expected: packages/zod/src/v4/locales/eo.ts:70-72 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/sl.ts:50-86 (anonymous) read to 85, unit-hit rank none  Failed Reason: 
no top-50 piece's read lines overlap the answer
R5-typescript-07 (6d)  Expected: packages/zod/src/v4/locales/gu.ts:105-109 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/errors.ts:98-106 ($ZodIssueInvalidUnionMultipleMatch) read to 106, 
unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-typescript-10 (6d)  Expected: packages/zod/src/v4/locales/fr.ts:69-69 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/fr-CA.ts:5-50 (anonymous) read to 50, unit-hit rank 3  Failed Reason: no
top-50 piece's read lines overlap the answer
───────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), tsx: 30 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                         Case Report (dev set (120 frozen), tsx)                                                         
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                         ┃ 6-base ┃ 6d   ┃ Delta   ┃ 6d span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-tsx-01 │ past   │ excalidraw/packages/excalidraw/tests/pixelSnap.test.tsx:248-254                │ PASS   │ PASS │ same    │ 1                     │
│ R4-tsx-02 │ past   │ zod/packages/docs/components/platinum.tsx:41-47                                │ PASS   │ PASS │ same    │ 1                     │
│ R4-tsx-03 │ past   │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:224-237         │ PASS   │ PASS │ same    │ 1                     │
│ R4-tsx-04 │ inside │ zod/packages/docs/components/github-star-pill.tsx:4-6                          │ FAIL   │ FAIL │ same    │ 6                     │
│ R4-tsx-05 │ inside │ excalidraw/packages/excalidraw/tests/fitToContent.test.tsx:276-280             │ PASS   │ PASS │ same    │ 1                     │
│ R4-tsx-06 │ inside │ zod/packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32                         │ PASS   │ PASS │ same    │ 3                     │
│ R4-tsx-07 │ past   │ excalidraw/packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109  │ FAIL   │ FAIL │ same    │ 9                     │
│ R4-tsx-08 │ past   │ zod/packages/docs/app/og.png/route.tsx:81-89                                   │ PASS   │ PASS │ same    │ 1                     │
│ R4-tsx-09 │ inside │ excalidraw/packages/excalidraw/tests/flip.test.tsx:860-872                     │ FAIL   │ FAIL │ same    │ 6                     │
│ R4-tsx-10 │ inside │ zod/packages/docs/app/blog//page.tsx:45-50                                     │ FAIL   │ FAIL │ same    │ 30                    │
│ R4-tsx-11 │ inside │ excalidraw/packages/excalidraw/tests/onDuplicate.test.tsx:154-162              │ PASS   │ PASS │ same    │ 1                     │
│ R4-tsx-12 │ inside │ zod/packages/docs/components/silver.tsx:29-34                                  │ PASS   │ PASS │ same    │ 1                     │
│ R4-tsx-13 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 │ FAIL   │ PASS │ FIXED ✓ │ 1                     │
│ R4-tsx-14 │ past   │ zod/packages/docs/components/blog-toc.tsx:76-78                                │ FAIL   │ FAIL │ same    │ 32                    │
│ R4-tsx-15 │ past   │ excalidraw/packages/element/tests/resize.test.tsx:1349-1355                    │ FAIL   │ PASS │ FIXED ✓ │ 3                     │
│ R4-tsx-16 │ inside │ zod/packages/docs/app/blog/page.tsx:8-10                                       │ PASS   │ PASS │ same    │ 1                     │
│ R4-tsx-17 │ past   │ excalidraw/packages/excalidraw/tests/search.test.tsx:89-94                     │ PASS   │ PASS │ same    │ 4                     │
│ R4-tsx-18 │ inside │ zod/packages/docs/components/blog-toc.tsx:50-53                                │ PASS   │ PASS │ same    │ 1                     │
│ R4-tsx-19 │ past   │ excalidraw/excalidraw-app/ExcalidrawPlusIframeExport.tsx:147-150               │ PASS   │ PASS │ same    │ 2                     │
│ R4-tsx-20 │ inside │ zod/packages/docs/components/bronze.tsx:3-8                                    │ PASS   │ PASS │ same    │ 1                     │
│ R5-tsx-01 │ past   │ excalidraw/packages/excalidraw/actions/actionDeleteSelected.tsx:311-316        │ FAIL   │ FAIL │ same    │ none                  │
│ R5-tsx-02 │ past   │ zod/packages/docs/components/gold.tsx:46-53                                    │ PASS   │ PASS │ same    │ 1                     │
│ R5-tsx-03 │ inside │ excalidraw/packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159      │ FAIL   │ FAIL │ same    │ none                  │
│ R5-tsx-04 │ past   │ excalidraw/packages/excalidraw/tests/excalidraw.test.tsx:476-488               │ PASS   │ PASS │ same    │ 1                     │
│ R5-tsx-05 │ past   │ excalidraw/packages/excalidraw/components/Sidebar/Sidebar.test.tsx:128-139     │ PASS   │ PASS │ same    │ 1                     │
│ R5-tsx-06 │ inside │ excalidraw/packages/excalidraw/components/FilledButton.tsx:61-65               │ PASS   │ PASS │ same    │ 1                     │
│ R5-tsx-07 │ inside │ excalidraw/packages/excalidraw/tests/stickyNotes.test.tsx:804-809              │ PASS   │ PASS │ same    │ 1                     │
│ R5-tsx-08 │ inside │ excalidraw/excalidraw-app/share/ShareDialog.tsx:202-205                        │ PASS   │ PASS │ same    │ 1                     │
│ R5-tsx-09 │ past   │ excalidraw/packages/excalidraw/actions/actionFlip.test.tsx:156-158             │ FAIL   │ FAIL │ same    │ none                  │
│ R5-tsx-10 │ inside │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:661-664 │ PASS   │ PASS │ same    │ 1                     │
└───────────┴────────┴────────────────────────────────────────────────────────────────────────────────┴────────┴──────┴─────────┴───────────────────────┘
  6d: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 2
                                        Scores (dev set (120 frozen), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     8 / 11 / 0.622 │    5 / 9 / 0.431 │ 13 / 20 / 0.527 │    22 / 22 / 27 │     8 / 13 / 0.680 │   6 / 13 / 0.551 │ 14 / 26 / 0.616 │    27 / 28 / 29 │
├────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6d     │    10 / 11 / 0.711 │   8 / 11 / 0.613 │ 18 / 22 / 0.662 │    25 / 25 / 27 │    10 / 13 / 0.775 │  10 / 14 / 0.767 │ 20 / 27 / 0.771 │    29 / 29 / 29 │
└────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXX.......  20/30  (66%)
  6d                   span-hit@5 all  XXXXXXXXXXXXXXX.....  22/30  (73%)
───────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), tsx): 6d strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R4-tsx-04 (6d)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/github-star-pill.tsx:8-10 (GitHubMark) read to 10, unit-hit rank 1  
Failed Reason: a hit at rank 6, below rank 5
R4-tsx-07 (6d)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:153-211 (anonymous) 
read to 206, unit-hit rank 1  Failed Reason: a hit at rank 9, below rank 5
R4-tsx-09 (6d)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionFlip.test.tsx:83-128 (anonymous) read to 128, unit-hit rank 6  
Failed Reason: a hit at rank 6, below rank 5
R4-tsx-10 (6d)  Expected: packages/docs/app/blog//page.tsx:45-50 in the read lines of a top-5 piece  Got: top 1 packages/docs/app/blog//page.tsx:65-101 (Page) read to 100, unit-hit rank 1  Failed Reason: a hit at rank 
30, below rank 5
R4-tsx-14 (6d)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/scroller.tsx:7-31 (Scroller) read to 31, unit-hit rank 4  Failed Reason: a hit
at rank 32, below rank 5
R5-tsx-01 (6d)  Expected: packages/excalidraw/actions/actionDeleteSelected.tsx:311-316 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.selection.ts:498-504 (SelectionChangeOptions) read 
to 504, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-tsx-03 (6d)  Expected: packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/hyperlink/Hyperlink.tsx:345-362 (anonymous) read to 
362, unit-hit rank 8  Failed Reason: no top-50 piece's read lines overlap the answer
R5-tsx-09 (6d)  Expected: packages/excalidraw/actions/actionFlip.test.tsx:156-158 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionFlip.test.tsx:83-128 (anonymous) read to 128, unit-hit 
rank 1  Failed Reason: no top-50 piece's read lines overlap the answer
─────────────────────────────────────────────────────────────────────────────────── held-out (40), python: 10 queries, strict span-hit@5 ───────────────────────────────────────────────────────────────────────────────────
                                           Case Report (held-out (40), python)                                            
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                       ┃ 6-base ┃ 6d   ┃ Delta   ┃ 6d span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-python-01 │ inside │ flask/src/flask/debughelpers.py:163-169      │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-02 │ past   │ requests/src/requests/models.py:544-546      │ FAIL   │ FAIL │ same    │ 13                    │
│ R6-python-03 │ inside │ flask/src/flask/testing.py:59-63             │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-04 │ inside │ requests/src/requests/auth.py:169-170        │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-05 │ inside │ flask/src/flask/json/tag.py:278-280          │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-06 │ past   │ requests/src/requests/cookies.py:259-265     │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-07 │ inside │ flask/src/flask/sansio/blueprints.py:306-314 │ FAIL   │ PASS │ FIXED ✓ │ 3                     │
│ R6-python-08 │ past   │ requests/src/requests/adapters.py:448-453    │ PASS   │ PASS │ same    │ 1                     │
│ R6-python-09 │ past   │ flask/src/flask/sessions.py:352-365          │ PASS   │ PASS │ same    │ 2                     │
│ R6-python-10 │ past   │ requests/src/requests/utils.py:214-223       │ PASS   │ PASS │ same    │ 1                     │
└──────────────┴────────┴──────────────────────────────────────────────┴────────┴──────┴─────────┴───────────────────────┘
  6d: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 1
                                        Scores (held-out (40), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     2 / 4 / 0.535 │   1 / 4 / 0.500 │   3 / 8 / 0.518 │     9 / 10 / 10 │     2 / 3 / 0.529 │   2 / 4 / 0.533 │   4 / 7 / 0.531 │     9 / 10 / 10 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6d     │     4 / 5 / 0.867 │   3 / 4 / 0.700 │   7 / 9 / 0.783 │     9 / 10 / 10 │     2 / 5 / 0.580 │   2 / 4 / 0.567 │   4 / 9 / 0.573 │     9 / 10 / 10 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXXXXXXXX....  8/10  (80%)
  6d                   span-hit@5 all  XXXXXXXXXXXXXXXXXX..  9/10  (90%)
─────────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), python): 6d strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────────
R6-python-02 (6d)  Expected: src/requests/models.py:544-546 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:507-558 (HTTPAdapter) read to 556, unit-hit rank none  Failed Reason: a hit at rank 13, 
below rank 5
───────────────────────────────────────────────────────────────────────────────── held-out (40), javascript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                Case Report (held-out (40), javascript)                                                
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                            ┃ 6-base ┃ 6d   ┃ Delta       ┃ 6d span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-javascript-01 │ past   │ chartjs/src/core/core.defaults.js:130-140         │ FAIL   │ PASS │ FIXED ✓     │ 5                     │
│ R6-javascript-02 │ inside │ chartjs/src/core/core.controller.js:490-492       │ FAIL   │ PASS │ FIXED ✓     │ 2                     │
│ R6-javascript-03 │ past   │ chartjs/src/core/core.scale.js:1196-1202          │ PASS   │ PASS │ same        │ 2                     │
│ R6-javascript-04 │ inside │ chartjs/src/plugins/plugin.title.js:35-38         │ FAIL   │ FAIL │ same        │ none                  │
│ R6-javascript-05 │ inside │ chartjs/src/core/core.animator.js:81-84           │ PASS   │ PASS │ same        │ 1                     │
│ R6-javascript-06 │ inside │ chartjs/src/plugins/plugin.tooltip.js:173-174     │ PASS   │ FAIL │ REGRESSED ✗ │ 7                     │
│ R6-javascript-07 │ past   │ chartjs/src/controllers/controller.bar.js:345-350 │ PASS   │ PASS │ same        │ 1                     │
│ R6-javascript-08 │ past   │ chartjs/src/core/core.config.js:106-110           │ PASS   │ PASS │ same        │ 1                     │
│ R6-javascript-09 │ past   │ chartjs/src/core/core.scale.js:860-869            │ FAIL   │ FAIL │ same        │ 9                     │
│ R6-javascript-10 │ inside │ chartjs/src/core/core.scale.js:609-611            │ FAIL   │ PASS │ FIXED ✓     │ 3                     │
└──────────────────┴────────┴───────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6d: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 3
                                      Scores (held-out (40), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     1 / 2 / 0.325 │   3 / 3 / 0.629 │   4 / 5 / 0.477 │       8 / 9 / 9 │     0 / 2 / 0.160 │   2 / 4 / 0.600 │   2 / 6 / 0.380 │       8 / 9 / 9 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6d     │     1 / 3 / 0.395 │   2 / 4 / 0.562 │   3 / 7 / 0.479 │       9 / 9 / 9 │     0 / 3 / 0.207 │   2 / 4 / 0.573 │   2 / 7 / 0.390 │       9 / 9 / 9 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXXXXXX..........  5/10  (50%)
  6d                   span-hit@5 all  XXXXXXXXXXXXXX......  7/10  (70%)
───────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), javascript): 6d strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R6-javascript-04 (6d)  Expected: src/plugins/plugin.title.js:35-38 in the read lines of a top-5 piece  Got: top 1 src/platform/platform.dom.js:213-224 (entries) read to 224, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R6-javascript-06 (6d)  Expected: src/plugins/plugin.tooltip.js:173-174 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.tooltip.js:911-963 (Tooltip) read to 962, unit-hit rank 3  Failed Reason: a hit at 
rank 7, below rank 5
R6-javascript-09 (6d)  Expected: src/core/core.scale.js:860-869 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:665-706 (Scale) read to 705, unit-hit rank 6  Failed Reason: a hit at rank 9, below 
rank 5
───────────────────────────────────────────────────────────────────────────────── held-out (40), typescript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                        Case Report (held-out (40), typescript)                                                        
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                            ┃ 6-base ┃ 6d   ┃ Delta       ┃ 6d span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/ms.ts:55-60                       │ FAIL   │ PASS │ FIXED ✓     │ 4                     │
│ R6-typescript-02 │ past   │ excalidraw/packages/common/debug.ts:84-94                         │ FAIL   │ PASS │ FIXED ✓     │ 1                     │
│ R6-typescript-03 │ inside │ zod/packages/bench/memory/own-props.ts:21-24                      │ FAIL   │ FAIL │ same        │ 17                    │
│ R6-typescript-04 │ inside │ excalidraw/packages/excalidraw/charts/charts.helpers.ts:340-343   │ PASS   │ PASS │ same        │ 1                     │
│ R6-typescript-05 │ inside │ zod/packages/zod/src/v4/locales/th.ts:79-79                       │ FAIL   │ FAIL │ same        │ 18                    │
│ R6-typescript-06 │ past   │ excalidraw/packages/excalidraw/animatedTrail.ts:98-106            │ PASS   │ FAIL │ REGRESSED ✗ │ 6                     │
│ R6-typescript-07 │ inside │ zod/packages/zod/src/v4/locales/nl.ts:79-79                       │ FAIL   │ FAIL │ same        │ none                  │
│ R6-typescript-08 │ past   │ excalidraw/packages/excalidraw/renderer/staticSvgScene.ts:935-937 │ FAIL   │ FAIL │ same        │ none                  │
│ R6-typescript-09 │ past   │ zod/packages/zod/src/v4/locales/ta.ts:55-62                       │ FAIL   │ FAIL │ same        │ none                  │
│ R6-typescript-10 │ inside │ excalidraw/packages/element/src/embeddable.ts:218-218             │ PASS   │ PASS │ same        │ 1                     │
└──────────────────┴────────┴───────────────────────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6d: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 2
                                      Scores (held-out (40), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     2 / 2 / 0.400 │   0 / 1 / 0.095 │   2 / 3 / 0.248 │       4 / 6 / 7 │     2 / 3 / 0.467 │   0 / 2 / 0.195 │   2 / 5 / 0.331 │       6 / 7 / 8 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6d     │     2 / 2 / 0.400 │   1 / 2 / 0.283 │   3 / 4 / 0.342 │       5 / 7 / 7 │     1 / 2 / 0.300 │   1 / 2 / 0.283 │   2 / 4 / 0.292 │       5 / 8 / 8 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXX..............  3/10  (30%)
  6d                   span-hit@5 all  XXXXXXXX............  4/10  (40%)
───────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), typescript): 6d strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R6-typescript-03 (6d)  Expected: packages/bench/memory/own-props.ts:21-24 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/json-schema-processors.ts:425-474 (anonymous) read to 474, unit-hit rank 
none  Failed Reason: a hit at rank 17, below rank 5
R6-typescript-05 (6d)  Expected: packages/zod/src/v4/locales/th.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/be.ts:135-155 (anonymous) read to 155, unit-hit rank none  Failed 
Reason: a hit at rank 18, below rank 5
R6-typescript-06 (6d)  Expected: packages/excalidraw/animatedTrail.ts:98-106 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/laserTrails.ts:82-135 (LaserTrails) read to 135, unit-hit rank 6  Failed 
Reason: a hit at rank 6, below rank 5
R6-typescript-07 (6d)  Expected: packages/zod/src/v4/locales/nl.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:137-165 (anonymous) read to 165, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R6-typescript-08 (6d)  Expected: packages/excalidraw/renderer/staticSvgScene.ts:935-937 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/hostAbstraction.test.tsx:439-488 (anonymous) read to 488, 
unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-typescript-09 (6d)  Expected: packages/zod/src/v4/locales/ta.ts:55-62 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ckb.ts:52-96 (anonymous) read to 95, unit-hit rank none  Failed Reason: 
no top-50 piece's read lines overlap the answer
──────────────────────────────────────────────────────────────────────────────────── held-out (40), tsx: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────────
                                                                 Case Report (held-out (40), tsx)                                                                 
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                              ┃ 6-base ┃ 6d   ┃ Delta       ┃ 6d span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-tsx-01 │ inside │ excalidraw/excalidraw-app/components/TopErrorBoundary.tsx:63-72                     │ FAIL   │ FAIL │ same        │ none                  │
│ R6-tsx-02 │ inside │ excalidraw/packages/excalidraw/tests/elementLocking.test.tsx:69-72                  │ FAIL   │ FAIL │ same        │ 26                    │
│ R6-tsx-03 │ past   │ excalidraw/packages/excalidraw/tests/dragCreate.test.tsx:519-529                    │ FAIL   │ FAIL │ same        │ none                  │
│ R6-tsx-04 │ past   │ excalidraw/packages/element/tests/frame.test.tsx:114-114                            │ FAIL   │ FAIL │ same        │ 21                    │
│ R6-tsx-05 │ past   │ excalidraw/packages/excalidraw/tests/hostAbstraction.test.tsx:263-270               │ PASS   │ PASS │ same        │ 1                     │
│ R6-tsx-06 │ past   │ excalidraw/packages/excalidraw/actions/actionProperties.test.tsx:74-84              │ FAIL   │ PASS │ FIXED ✓     │ 1                     │
│ R6-tsx-07 │ inside │ excalidraw/excalidraw-app/collab/Collab.tsx:173-176                                 │ PASS   │ PASS │ same        │ 3                     │
│ R6-tsx-08 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:619-620      │ PASS   │ FAIL │ REGRESSED ✗ │ 7                     │
│ R6-tsx-09 │ inside │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:556-559              │ FAIL   │ FAIL │ same        │ none                  │
│ R6-tsx-10 │ inside │ excalidraw/packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 │ FAIL   │ FAIL │ same        │ none                  │
└───────────┴────────┴─────────────────────────────────────────────────────────────────────────────────────┴────────┴──────┴─────────────┴───────────────────────┘
  6d: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 1
                                          Scores (held-out (40), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                          
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm    ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6-base │     0 / 1 / 0.100 │   1 / 2 / 0.300 │   1 / 3 / 0.200 │       3 / 4 / 6 │     0 / 0 / 0.033 │   0 / 3 / 0.207 │   0 / 3 / 0.120 │       4 / 4 / 6 │
├────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6d     │     0 / 1 / 0.067 │   2 / 2 / 0.429 │   2 / 3 / 0.248 │       4 / 4 / 6 │     0 / 0 / 0.025 │   2 / 3 / 0.500 │   2 / 3 / 0.263 │       5 / 5 / 6 │
└────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6-base               span-hit@5 all  XXXXXX..............  3/10  (30%)
  6d                   span-hit@5 all  XXXXXX..............  3/10  (30%)
──────────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), tsx): 6d strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────────
R6-tsx-01 (6d)  Expected: excalidraw-app/components/TopErrorBoundary.tsx:63-72 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionClipboard.tsx:59-107 (anonymous) read to 107, unit-hit rank 
none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-02 (6d)  Expected: packages/excalidraw/tests/elementLocking.test.tsx:69-72 in the read lines of a top-5 piece  Got: top 1 packages/element/src/dragElements.ts:155-184 (anonymous) read to 184, unit-hit rank none  
Failed Reason: a hit at rank 26, below rank 5
R6-tsx-03 (6d)  Expected: packages/excalidraw/tests/dragCreate.test.tsx:519-529 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/regressionTests.test.tsx:852-879 (anonymous) read to 879, unit-hit 
rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-04 (6d)  Expected: packages/element/tests/frame.test.tsx:114-114 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/renderOverrides.test.tsx:387-436 (anonymous) read to 436, unit-hit rank 3  
Failed Reason: a hit at rank 21, below rank 5
R6-tsx-08 (6d)  Expected: packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:619-620 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:499-511 (anonymous)
read to 511, unit-hit rank 6  Failed Reason: a hit at rank 7, below rank 5
R6-tsx-09 (6d)  Expected: packages/excalidraw/components/Stats/stats.test.tsx:556-559 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/ConvertElementTypePopup.tsx:161-194 (anonymous) read to 
194, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-10 (6d)  Expected: packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:152-163 
(anonymous) read to 163, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
────────────────────────────────────────────────────────────────────────────────────────────────── Totals and facts (6d) ───────────────────────────────────────────────────────────────────────────────────────────────────
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃        ┃ dev span-hit@5 run 1 / run ┃                ┃                          ┃ held-out span-hit@5 run 1  ┃                     ┃ held-out span              ┃                           ┃ seconds per query (not     ┃
┃ Arm    ┃ 2                          ┃ dev unit-hit@5 ┃ dev span recall@10/20/50 ┃ / run 2                    ┃ held-out unit-hit@5 ┃ recall@10/20/50            ┃ median top-5 tokens (dev) ┃ compared)                  ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ 6-base │ 88 / 88                    │ 91             │ 97 / 102 / 109           │ 19 / 19                    │ 21                  │ 24 / 29 / 32               │ 2024.0                    │ 0.849                      │
├────────┼────────────────────────────┼────────────────┼──────────────────────────┼────────────────────────────┼─────────────────────┼────────────────────────────┼───────────────────────────┼────────────────────────────┤
│ 6d     │ 99 / 99                    │ 104            │ 105 / 106 / 109          │ 23 / 23                    │ 23                  │ 27 / 30 / 32               │ 1989.0                    │ 6.698                      │
└────────┴────────────────────────────┴────────────────┴──────────────────────────┴────────────────────────────┴─────────────────────┴────────────────────────────┴───────────────────────────┴────────────────────────────┘
  facts run 1: {'inputs': 8000, 'with_marker': 0, 'no_header': 5287, 'cut': 0, 'over_after_cut': 0, 'limit': 1024, 'model': 'jinaai/jina-reranker-v2-base-multilingual', 'revision': 
'9cfeff2df7d40d1b78e75e5e9cebec92a99813c9', 'onnx_sha256': '0ef3f7978f7bc52360864d74edc1a0e03d159af770a7767c4d5943496e616012'}
  Repeat runs: stable (run 1 = run 2, seconds and base run path excluded)
                                                                     Keep rule (QAD19, sign-test bar p < 0.0167)                                                                     
┏━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━┓
┃ Step ┃ dev flips run 1 (step hit, base miss / reverse) ┃ dev flips run 2 ┃ net flips ┃ sign test p ┃ languages won ┃ held-out hits step / base (run 1) ┃ held-out flips ┃ verdict ┃
┡━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━┩
│ 6d   │ 13 / 2                                          │ 13 / 2          │ 11        │ 0.007385    │ 4             │ 23 / 19                           │ 7 / 3          │ kept    │
└──────┴─────────────────────────────────────────────────┴─────────────────┴───────────┴─────────────┴───────────────┴───────────────────────────────────┴────────────────┴─────────┘
╭─────────────────────────────────────────────────────────────────────────────────────────────────────── Conclusion ───────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ Verdict: 6d: dev span-hit@5 99/120, held-out 23/40. Base 6-base: 88, held-out 19. QAD19: kept                                                                                                                            │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## Step 6r1 (miss repair 1, against 6d)

Command: `.venv-app/bin/python shared/retrieval.py --print-r6 6r1 shared/data/runs/20261120-111844-p4-r6-6r1 6d shared/data/runs/20261120-103916-p4-r6-6d-3 0.05`, exit 0.

```
╭─────────────────────────────────────────────────────────────────────────────────╮
│ P4 round 6, step 6r1 against 6d                                                 │
│ miss repair 1, on 6d: every reranker input starts with its file and name header │
│ 2 runs × 2 arms × (120 dev + 40 held-out queries); top 50 saved                 │
╰─────────────────────────────────────────────────────────────────────────────────╯
  app HEAD 85d985a596b2; queries-r5.json sha256 c7f29ed7516489f3; queries-r6-heldout.json sha256 7a5aee2ba2132b67; chunks r4-chunks-line-windows+name.json sha256 f8868e262dbb769c; threads {'EMBED_THREADS': '8', 
'OMP_NUM_THREADS': '8'}; network_calls 0; gates passed
─────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), python: 30 queries, strict span-hit@5 ────────────────────────────────────────────────────────────────────────────────
                                            Case Report (dev set (120 frozen), python)                                             
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                             ┃ 6d   ┃ 6r1  ┃ Delta       ┃ 6r1 span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-python-01 │ inside │ flask/src/flask/views.py:44-45                     │ PASS │ PASS │ same        │ 3                      │
│ R4-python-02 │ inside │ requests/src/requests/models.py:196-197            │ PASS │ PASS │ same        │ 1                      │
│ R4-python-03 │ inside │ flask/src/flask/json/provider.py:38-39             │ PASS │ PASS │ same        │ 1                      │
│ R4-python-04 │ past   │ requests/docs/_themes/flask_theme_support.py:65-65 │ PASS │ PASS │ same        │ 3                      │
│ R4-python-05 │ inside │ flask/src/flask/wrappers.py:33-43                  │ PASS │ PASS │ same        │ 1                      │
│ R4-python-06 │ past   │ requests/src/requests/sessions.py:500-503          │ PASS │ PASS │ same        │ 2                      │
│ R4-python-07 │ past   │ flask/src/flask/templating.py:108-120              │ PASS │ PASS │ same        │ 1                      │
│ R4-python-08 │ inside │ requests/src/requests/structures.py:27-36          │ PASS │ PASS │ same        │ 1                      │
│ R4-python-09 │ past   │ flask/src/flask/blueprints.py:94-95                │ PASS │ PASS │ same        │ 1                      │
│ R4-python-10 │ past   │ requests/src/requests/adapters.py:226-237          │ PASS │ FAIL │ REGRESSED ✗ │ 8                      │
│ R4-python-11 │ inside │ flask/src/flask/ctx.py:271-273                     │ PASS │ PASS │ same        │ 3                      │
│ R4-python-12 │ inside │ requests/src/requests/adapters.py:661-663          │ PASS │ PASS │ same        │ 3                      │
│ R4-python-13 │ inside │ flask/src/flask/sansio/app.py:622-628              │ PASS │ PASS │ same        │ 1                      │
│ R4-python-14 │ past   │ requests/src/requests/models.py:812-816            │ FAIL │ FAIL │ same        │ none                   │
│ R4-python-15 │ past   │ flask/src/flask/sansio/scaffold.py:110-126         │ FAIL │ FAIL │ same        │ 7                      │
│ R4-python-16 │ past   │ requests/src/requests/help.py:115-123              │ PASS │ PASS │ same        │ 2                      │
│ R4-python-17 │ past   │ flask/src/flask/json/provider.py:176-179           │ PASS │ PASS │ same        │ 1                      │
│ R4-python-18 │ past   │ requests/src/requests/auth.py:190-197              │ PASS │ PASS │ same        │ 1                      │
│ R4-python-19 │ inside │ flask/src/flask/helpers.py:440-444                 │ PASS │ PASS │ same        │ 1                      │
│ R4-python-20 │ inside │ requests/src/requests/sessions.py:211-214          │ PASS │ PASS │ same        │ 1                      │
│ R5-python-01 │ past   │ flask/src/flask/cli.py:191-192                     │ PASS │ PASS │ same        │ 2                      │
│ R5-python-02 │ inside │ requests/src/requests/models.py:958-959            │ FAIL │ PASS │ FIXED ✓     │ 5                      │
│ R5-python-03 │ inside │ flask/src/flask/testing.py:130-133                 │ PASS │ PASS │ same        │ 1                      │
│ R5-python-04 │ past   │ requests/src/requests/cookies.py:89-93             │ PASS │ PASS │ same        │ 1                      │
│ R5-python-05 │ past   │ flask/src/flask/sansio/blueprints.py:98-102        │ PASS │ PASS │ same        │ 1                      │
│ R5-python-06 │ past   │ requests/src/requests/adapters.py:360-363          │ PASS │ PASS │ same        │ 1                      │
│ R5-python-07 │ past   │ flask/src/flask/sessions.py:162-169                │ PASS │ PASS │ same        │ 1                      │
│ R5-python-08 │ inside │ requests/src/requests/models.py:293-295            │ PASS │ PASS │ same        │ 3                      │
│ R5-python-09 │ inside │ flask/src/flask/config.py:69-73                    │ PASS │ PASS │ same        │ 2                      │
│ R5-python-10 │ inside │ requests/tests/testserver/server.py:61-65          │ PASS │ PASS │ same        │ 1                      │
└──────────────┴────────┴────────────────────────────────────────────────────┴──────┴──────┴─────────────┴────────────────────────┘
  6r1: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 1
                                     Scores (dev set (120 frozen), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                      
┏━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6d  │     9 / 14 / 0.739 │   8 / 13 / 0.690 │ 17 / 27 / 0.714 │    29 / 29 / 29 │    10 / 13 / 0.761 │   5 / 14 / 0.591 │ 15 / 27 / 0.676 │    28 / 30 / 30 │
├─────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6r1 │     9 / 15 / 0.736 │   8 / 12 / 0.673 │ 17 / 27 / 0.704 │    29 / 29 / 29 │     9 / 14 / 0.733 │   5 / 14 / 0.601 │ 14 / 28 / 0.667 │    30 / 30 / 30 │
└─────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6d                   span-hit@5 all  XXXXXXXXXXXXXXXXXX..  27/30  (90%)
  6r1                  span-hit@5 all  XXXXXXXXXXXXXXXXXX..  27/30  (90%)
─────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), python): 6r1 strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────
R4-python-10 (6r1)  Expected: src/requests/adapters.py:226-237 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:158-210 (HTTPAdapter) read to 210, unit-hit rank 1  Failed Reason: a hit at rank 8, 
below rank 5
R4-python-14 (6r1)  Expected: src/requests/models.py:812-816 in the read lines of a top-5 piece  Got: top 1 src/requests/api.py:44-71 (request) read to 71, unit-hit rank 10  Failed Reason: no top-50 piece's read lines 
overlap the answer
R4-python-15 (6r1)  Expected: src/flask/sansio/scaffold.py:110-126 in the read lines of a top-5 piece  Got: top 1 src/flask/sansio/app.py:869-892 (_find_error_handler) read to 892, unit-hit rank 4  Failed Reason: a hit 
at rank 7, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), javascript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                             Case Report (dev set (120 frozen), javascript)                                             
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                    ┃ 6d   ┃ 6r1  ┃ Delta ┃ 6r1 span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-javascript-01 │ past   │ chartjs/src/scales/scale.time.js:273-277                  │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-02 │ inside │ excalidraw/scripts/release.js:53-59                       │ PASS │ PASS │ same  │ 4                      │
│ R4-javascript-03 │ inside │ chartjs/src/core/core.scale.js:174-177                    │ FAIL │ FAIL │ same  │ none                   │
│ R4-javascript-04 │ past   │ excalidraw/scripts/woff2/woff2-vite-plugins.js:77-92      │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-05 │ past   │ chartjs/src/scales/scale.timeseries.js:92-98              │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-06 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:156-159 │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:352-357          │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-08 │ inside │ excalidraw/scripts/woff2/woff2-vite-plugins.js:16-18      │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-09 │ past   │ chartjs/src/plugins/plugin.tooltip.js:926-932             │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-10 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:84-91   │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-11 │ inside │ chartjs/src/controllers/controller.bar.js:579-587         │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-12 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:103-111 │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-13 │ inside │ chartjs/src/core/core.controller.js:126-132               │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-14 │ inside │ chartjs/src/elements/element.bar.js:148-154               │ PASS │ PASS │ same  │ 3                      │
│ R4-javascript-15 │ inside │ chartjs/src/plugins/plugin.decimation.js:220-234          │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-16 │ inside │ chartjs/src/core/core.scale.js:185-197                    │ FAIL │ FAIL │ same  │ none                   │
│ R4-javascript-17 │ past   │ chartjs/src/core/core.layouts.js:392-403                  │ PASS │ PASS │ same  │ 4                      │
│ R4-javascript-18 │ past   │ chartjs/src/controllers/controller.doughnut.js:100-118    │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-19 │ inside │ chartjs/src/core/core.controller.js:136-137               │ PASS │ PASS │ same  │ 3                      │
│ R4-javascript-20 │ past   │ chartjs/src/elements/element.line.js:333-342              │ PASS │ PASS │ same  │ 1                      │
│ R5-javascript-01 │ inside │ chartjs/src/plugins/plugin.tooltip.js:811-814             │ PASS │ PASS │ same  │ 1                      │
│ R5-javascript-02 │ past   │ chartjs/src/plugins/plugin.decimation.js:276-277          │ PASS │ PASS │ same  │ 1                      │
│ R5-javascript-03 │ past   │ chartjs/src/plugins/plugin.decimation.js:137-142          │ PASS │ PASS │ same  │ 1                      │
│ R5-javascript-04 │ inside │ chartjs/src/core/core.animation.js:67-72                  │ FAIL │ FAIL │ same  │ 15                     │
│ R5-javascript-05 │ inside │ chartjs/src/plugins/plugin.legend.js:305-308              │ PASS │ PASS │ same  │ 2                      │
│ R5-javascript-06 │ past   │ chartjs/src/core/core.controller.js:376-379               │ PASS │ PASS │ same  │ 3                      │
│ R5-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:79-84            │ PASS │ PASS │ same  │ 2                      │
│ R5-javascript-08 │ past   │ chartjs/src/plugins/plugin.tooltip.js:536-543             │ FAIL │ FAIL │ same  │ 7                      │
│ R5-javascript-09 │ past   │ chartjs/src/core/core.scale.js:680-682                    │ PASS │ PASS │ same  │ 1                      │
│ R5-javascript-10 │ inside │ chartjs/src/core/core.scale.js:710-717                    │ PASS │ PASS │ same  │ 2                      │
└──────────────────┴────────┴───────────────────────────────────────────────────────────┴──────┴──────┴───────┴────────────────────────┘
  6r1: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                   Scores (dev set (120 frozen), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                    
┏━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6d  │     8 / 12 / 0.667 │  12 / 14 / 0.861 │ 20 / 26 / 0.764 │    27 / 27 / 28 │     7 / 11 / 0.591 │  10 / 14 / 0.798 │ 17 / 25 / 0.695 │    27 / 28 / 29 │
├─────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6r1 │     6 / 12 / 0.561 │  12 / 14 / 0.848 │ 18 / 26 / 0.705 │    27 / 28 / 28 │     6 / 12 / 0.567 │   9 / 14 / 0.747 │ 15 / 26 / 0.657 │    27 / 28 / 29 │
└─────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6d                   span-hit@5 all  XXXXXXXXXXXXXXXXX...  26/30  (86%)
  6r1                  span-hit@5 all  XXXXXXXXXXXXXXXXX...  26/30  (86%)
───────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), javascript): 6r1 strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────
R4-javascript-03 (6r1)  Expected: src/core/core.scale.js:174-177 in the read lines of a top-5 piece  Got: top 1 src/core/core.config.js:40-53 (determineAxis) read to 53, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R4-javascript-16 (6r1)  Expected: src/core/core.scale.js:185-197 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:345-378 (update) read to 378, unit-hit rank none  Failed Reason: no top-50 piece's 
read lines overlap the answer
R5-javascript-04 (6r1)  Expected: src/core/core.animation.js:67-72 in the read lines of a top-5 piece  Got: top 1 src/core/core.animations.js:73-132 (Animations) read to 132, unit-hit rank none  Failed Reason: a hit at 
rank 15, below rank 5
R5-javascript-08 (6r1)  Expected: src/plugins/plugin.tooltip.js:536-543 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.tooltip.js:576-624 (Tooltip) read to 623, unit-hit rank 1  Failed Reason: a hit at
rank 7, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), typescript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                                    Case Report (dev set (120 frozen), typescript)                                                     
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                             ┃ 6d   ┃ 6r1  ┃ Delta       ┃ 6r1 span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-typescript-01 │ past   │ chartjs/src/helpers/helpers.config.ts:98-106                       │ PASS │ FAIL │ REGRESSED ✗ │ 8                      │
│ R4-typescript-02 │ inside │ excalidraw/packages/excalidraw/components/App.duplicate.ts:292-304 │ PASS │ PASS │ same        │ 1                      │
│ R4-typescript-03 │ inside │ zod/packages/tsc/generate.ts:66-67                                 │ PASS │ PASS │ same        │ 4                      │
│ R4-typescript-04 │ inside │ chartjs/src/helpers/helpers.config.ts:138-145                      │ PASS │ PASS │ same        │ 2                      │
│ R4-typescript-05 │ past   │ excalidraw/packages/element/src/dragElements.ts:99-104             │ PASS │ PASS │ same        │ 1                      │
│ R4-typescript-06 │ inside │ zod/packages/zod/src/v4/core/registries.ts:37-41                   │ PASS │ PASS │ same        │ 5                      │
│ R4-typescript-07 │ past   │ chartjs/src/elements/element.arc.ts:448-464                        │ PASS │ PASS │ same        │ 1                      │
│ R4-typescript-08 │ inside │ excalidraw/packages/element/src/transform.ts:692-701               │ PASS │ PASS │ same        │ 1                      │
│ R4-typescript-09 │ past   │ zod/packages/bench/init.ts:15-19                                   │ FAIL │ FAIL │ same        │ none                   │
│ R4-typescript-10 │ past   │ chartjs/src/helpers/helpers.canvas.ts:237-243                      │ FAIL │ FAIL │ same        │ 11                     │
│ R4-typescript-11 │ past   │ excalidraw/packages/excalidraw/components/App.flowchart.ts:165-165 │ PASS │ PASS │ same        │ 1                      │
│ R4-typescript-12 │ inside │ zod/packages/zod/src/v4/locales/sv.ts:6-12                         │ PASS │ PASS │ same        │ 1                      │
│ R4-typescript-13 │ past   │ chartjs/src/core/core.adapters.ts:57-62                            │ PASS │ PASS │ same        │ 1                      │
│ R4-typescript-14 │ past   │ excalidraw/packages/element/src/arrows/focus.ts:499-501            │ PASS │ PASS │ same        │ 1                      │
│ R4-typescript-15 │ inside │ zod/packages/zod/src/v4/core/json-schema-processors.ts:430-437     │ PASS │ PASS │ same        │ 1                      │
│ R4-typescript-16 │ past   │ chartjs/src/elements/element.arc.ts:183-189                        │ PASS │ PASS │ same        │ 1                      │
│ R4-typescript-17 │ inside │ excalidraw/packages/excalidraw/scene/export.ts:367-377             │ PASS │ PASS │ same        │ 2                      │
│ R4-typescript-18 │ inside │ zod/packages/zod/src/v4/locales/km.ts:6-12                         │ FAIL │ FAIL │ same        │ none                   │
│ R4-typescript-19 │ past   │ chartjs/src/helpers/helpers.extras.ts:129-131                      │ PASS │ PASS │ same        │ 1                      │
│ R4-typescript-20 │ inside │ excalidraw/packages/excalidraw/snapping.ts:932-940                 │ PASS │ PASS │ same        │ 2                      │
│ R5-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/eo.ts:70-72                        │ FAIL │ FAIL │ same        │ none                   │
│ R5-typescript-02 │ inside │ chartjs/src/elements/element.arc.ts:17-21                          │ PASS │ PASS │ same        │ 2                      │
│ R5-typescript-03 │ inside │ excalidraw/packages/excalidraw/components/App.wheel.ts:43-50       │ PASS │ PASS │ same        │ 1                      │
│ R5-typescript-04 │ inside │ zod/packages/zod/src/v4/locales/ja.ts:6-12                         │ PASS │ PASS │ same        │ 1                      │
│ R5-typescript-05 │ past   │ excalidraw/packages/element/src/duplicate.ts:559-564               │ PASS │ PASS │ same        │ 4                      │
│ R5-typescript-06 │ inside │ excalidraw/packages/excalidraw/components/App.selection.ts:568-573 │ PASS │ PASS │ same        │ 2                      │
│ R5-typescript-07 │ past   │ zod/packages/zod/src/v4/locales/gu.ts:105-109                      │ FAIL │ FAIL │ same        │ none                   │
│ R5-typescript-08 │ inside │ chartjs/src/elements/element.point.ts:62-65                        │ PASS │ PASS │ same        │ 1                      │
│ R5-typescript-09 │ past   │ excalidraw/packages/excalidraw/actions/actionStyles.ts:162-170     │ PASS │ PASS │ same        │ 2                      │
│ R5-typescript-10 │ past   │ zod/packages/zod/src/v4/locales/fr.ts:69-69                        │ FAIL │ FAIL │ same        │ none                   │
└──────────────────┴────────┴────────────────────────────────────────────────────────────────────┴──────┴──────┴─────────────┴────────────────────────┘
  6r1: regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 0
                                   Scores (dev set (120 frozen), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                    
┏━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6d  │     7 / 14 / 0.632 │   9 / 10 / 0.617 │ 16 / 24 / 0.624 │    24 / 25 / 25 │     7 / 13 / 0.599 │   8 / 12 / 0.622 │ 15 / 25 / 0.611 │    25 / 25 / 25 │
├─────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6r1 │     7 / 14 / 0.663 │    7 / 9 / 0.525 │ 14 / 23 / 0.594 │    24 / 25 / 25 │     6 / 13 / 0.577 │   7 / 11 / 0.569 │ 13 / 24 / 0.573 │    25 / 25 / 25 │
└─────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6d                   span-hit@5 all  XXXXXXXXXXXXXXXX....  24/30  (80%)
  6r1                  span-hit@5 all  XXXXXXXXXXXXXXX.....  23/30  (76%)
───────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), typescript): 6r1 strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────
R4-typescript-01 (6r1)  Expected: src/helpers/helpers.config.ts:98-106 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.config.ts:233-253 (_resolveWithContext) read to 253, unit-hit rank 8  Failed 
Reason: a hit at rank 8, below rank 5
R4-typescript-09 (6r1)  Expected: packages/bench/init.ts:15-19 in the read lines of a top-5 piece  Got: top 1 packages/bench/compile-output.ts:182-190 (nestedClonePath) read to 190, unit-hit rank none  Failed Reason: no 
top-50 piece's read lines overlap the answer
R4-typescript-10 (6r1)  Expected: src/helpers/helpers.canvas.ts:237-243 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.canvas.ts:167-217 (drawPointLegend) read to 217, unit-hit rank 1  Failed Reason: 
a hit at rank 11, below rank 5
R4-typescript-18 (6r1)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:5-29 (anonymous) read to 29, unit-hit rank none  Failed Reason: no
top-50 piece's read lines overlap the answer
R5-typescript-01 (6r1)  Expected: packages/zod/src/v4/locales/eo.ts:70-72 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/sl.ts:50-86 (anonymous) read to 85, unit-hit rank none  Failed Reason: 
no top-50 piece's read lines overlap the answer
R5-typescript-07 (6r1)  Expected: packages/zod/src/v4/locales/gu.ts:105-109 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/errors.ts:98-106 ($ZodIssueInvalidUnionMultipleMatch) read to 106, 
unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-typescript-10 (6r1)  Expected: packages/zod/src/v4/locales/fr.ts:69-69 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/fr-CA.ts:5-50 (anonymous) read to 50, unit-hit rank 2  Failed Reason: 
no top-50 piece's read lines overlap the answer
───────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), tsx: 30 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                        Case Report (dev set (120 frozen), tsx)                                                         
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                         ┃ 6d   ┃ 6r1  ┃ Delta   ┃ 6r1 span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-tsx-01 │ past   │ excalidraw/packages/excalidraw/tests/pixelSnap.test.tsx:248-254                │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-02 │ past   │ zod/packages/docs/components/platinum.tsx:41-47                                │ PASS │ PASS │ same    │ 2                      │
│ R4-tsx-03 │ past   │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:224-237         │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-04 │ inside │ zod/packages/docs/components/github-star-pill.tsx:4-6                          │ FAIL │ PASS │ FIXED ✓ │ 3                      │
│ R4-tsx-05 │ inside │ excalidraw/packages/excalidraw/tests/fitToContent.test.tsx:276-280             │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-06 │ inside │ zod/packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32                         │ PASS │ PASS │ same    │ 3                      │
│ R4-tsx-07 │ past   │ excalidraw/packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109  │ FAIL │ FAIL │ same    │ 9                      │
│ R4-tsx-08 │ past   │ zod/packages/docs/app/og.png/route.tsx:81-89                                   │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-09 │ inside │ excalidraw/packages/excalidraw/tests/flip.test.tsx:860-872                     │ FAIL │ PASS │ FIXED ✓ │ 4                      │
│ R4-tsx-10 │ inside │ zod/packages/docs/app/blog//page.tsx:45-50                                     │ FAIL │ FAIL │ same    │ 21                     │
│ R4-tsx-11 │ inside │ excalidraw/packages/excalidraw/tests/onDuplicate.test.tsx:154-162              │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-12 │ inside │ zod/packages/docs/components/silver.tsx:29-34                                  │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-13 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-14 │ past   │ zod/packages/docs/components/blog-toc.tsx:76-78                                │ FAIL │ FAIL │ same    │ 33                     │
│ R4-tsx-15 │ past   │ excalidraw/packages/element/tests/resize.test.tsx:1349-1355                    │ PASS │ PASS │ same    │ 3                      │
│ R4-tsx-16 │ inside │ zod/packages/docs/app/blog/page.tsx:8-10                                       │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-17 │ past   │ excalidraw/packages/excalidraw/tests/search.test.tsx:89-94                     │ PASS │ PASS │ same    │ 4                      │
│ R4-tsx-18 │ inside │ zod/packages/docs/components/blog-toc.tsx:50-53                                │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-19 │ past   │ excalidraw/excalidraw-app/ExcalidrawPlusIframeExport.tsx:147-150               │ PASS │ PASS │ same    │ 3                      │
│ R4-tsx-20 │ inside │ zod/packages/docs/components/bronze.tsx:3-8                                    │ PASS │ PASS │ same    │ 1                      │
│ R5-tsx-01 │ past   │ excalidraw/packages/excalidraw/actions/actionDeleteSelected.tsx:311-316        │ FAIL │ FAIL │ same    │ none                   │
│ R5-tsx-02 │ past   │ zod/packages/docs/components/gold.tsx:46-53                                    │ PASS │ PASS │ same    │ 1                      │
│ R5-tsx-03 │ inside │ excalidraw/packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159      │ FAIL │ FAIL │ same    │ none                   │
│ R5-tsx-04 │ past   │ excalidraw/packages/excalidraw/tests/excalidraw.test.tsx:476-488               │ PASS │ PASS │ same    │ 1                      │
│ R5-tsx-05 │ past   │ excalidraw/packages/excalidraw/components/Sidebar/Sidebar.test.tsx:128-139     │ PASS │ PASS │ same    │ 1                      │
│ R5-tsx-06 │ inside │ excalidraw/packages/excalidraw/components/FilledButton.tsx:61-65               │ PASS │ PASS │ same    │ 1                      │
│ R5-tsx-07 │ inside │ excalidraw/packages/excalidraw/tests/stickyNotes.test.tsx:804-809              │ PASS │ PASS │ same    │ 1                      │
│ R5-tsx-08 │ inside │ excalidraw/excalidraw-app/share/ShareDialog.tsx:202-205                        │ PASS │ PASS │ same    │ 1                      │
│ R5-tsx-09 │ past   │ excalidraw/packages/excalidraw/actions/actionFlip.test.tsx:156-158             │ FAIL │ FAIL │ same    │ none                   │
│ R5-tsx-10 │ inside │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:661-664 │ PASS │ PASS │ same    │ 1                      │
└───────────┴────────┴────────────────────────────────────────────────────────────────────────────────┴──────┴──────┴─────────┴────────────────────────┘
  6r1: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 2
                                       Scores (dev set (120 frozen), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6d  │    10 / 11 / 0.711 │   8 / 11 / 0.613 │ 18 / 22 / 0.662 │    25 / 25 / 27 │    10 / 13 / 0.775 │  10 / 14 / 0.767 │ 20 / 27 / 0.771 │    29 / 29 / 29 │
├─────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6r1 │    10 / 13 / 0.728 │   7 / 11 / 0.569 │ 17 / 24 / 0.648 │    25 / 25 / 27 │     7 / 14 / 0.637 │  10 / 14 / 0.772 │ 17 / 28 / 0.705 │    29 / 29 / 29 │
└─────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6d                   span-hit@5 all  XXXXXXXXXXXXXXX.....  22/30  (73%)
  6r1                  span-hit@5 all  XXXXXXXXXXXXXXXX....  24/30  (80%)
──────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), tsx): 6r1 strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R4-tsx-07 (6r1)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:153-211 (anonymous) 
read to 206, unit-hit rank 1  Failed Reason: a hit at rank 9, below rank 5
R4-tsx-10 (6r1)  Expected: packages/docs/app/blog//page.tsx:45-50 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/blog-toc.tsx:41-62 (sync) read to 62, unit-hit rank 3  Failed Reason: a hit at 
rank 21, below rank 5
R4-tsx-14 (6r1)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/scroller.tsx:7-31 (Scroller) read to 31, unit-hit rank 2  Failed Reason: a 
hit at rank 33, below rank 5
R5-tsx-01 (6r1)  Expected: packages/excalidraw/actions/actionDeleteSelected.tsx:311-316 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.selection.ts:498-504 (SelectionChangeOptions) read
to 504, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R5-tsx-03 (6r1)  Expected: packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/hyperlink/Hyperlink.tsx:345-362 (anonymous) read to 
362, unit-hit rank 7  Failed Reason: no top-50 piece's read lines overlap the answer
R5-tsx-09 (6r1)  Expected: packages/excalidraw/actions/actionFlip.test.tsx:156-158 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionFlip.test.tsx:83-128 (anonymous) read to 128, unit-hit 
rank 1  Failed Reason: no top-50 piece's read lines overlap the answer
─────────────────────────────────────────────────────────────────────────────────── held-out (40), python: 10 queries, strict span-hit@5 ───────────────────────────────────────────────────────────────────────────────────
                                          Case Report (held-out (40), python)                                          
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                       ┃ 6d   ┃ 6r1  ┃ Delta ┃ 6r1 span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-python-01 │ inside │ flask/src/flask/debughelpers.py:163-169      │ PASS │ PASS │ same  │ 1                      │
│ R6-python-02 │ past   │ requests/src/requests/models.py:544-546      │ FAIL │ FAIL │ same  │ 17                     │
│ R6-python-03 │ inside │ flask/src/flask/testing.py:59-63             │ PASS │ PASS │ same  │ 1                      │
│ R6-python-04 │ inside │ requests/src/requests/auth.py:169-170        │ PASS │ PASS │ same  │ 1                      │
│ R6-python-05 │ inside │ flask/src/flask/json/tag.py:278-280          │ PASS │ PASS │ same  │ 1                      │
│ R6-python-06 │ past   │ requests/src/requests/cookies.py:259-265     │ PASS │ PASS │ same  │ 1                      │
│ R6-python-07 │ inside │ flask/src/flask/sansio/blueprints.py:306-314 │ PASS │ PASS │ same  │ 3                      │
│ R6-python-08 │ past   │ requests/src/requests/adapters.py:448-453    │ PASS │ PASS │ same  │ 2                      │
│ R6-python-09 │ past   │ flask/src/flask/sessions.py:352-365          │ PASS │ PASS │ same  │ 2                      │
│ R6-python-10 │ past   │ requests/src/requests/utils.py:214-223       │ PASS │ PASS │ same  │ 1                      │
└──────────────┴────────┴──────────────────────────────────────────────┴──────┴──────┴───────┴────────────────────────┘
  6r1: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                       Scores (held-out (40), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6d  │     4 / 5 / 0.867 │   3 / 4 / 0.700 │   7 / 9 / 0.783 │     9 / 10 / 10 │     2 / 5 / 0.580 │   2 / 4 / 0.567 │   4 / 9 / 0.573 │     9 / 10 / 10 │
├─────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6r1 │     4 / 5 / 0.867 │   2 / 4 / 0.600 │   6 / 9 / 0.733 │     9 / 10 / 10 │     2 / 5 / 0.590 │   2 / 4 / 0.556 │   4 / 9 / 0.573 │    10 / 10 / 10 │
└─────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6d                   span-hit@5 all  XXXXXXXXXXXXXXXXXX..  9/10  (90%)
  6r1                  span-hit@5 all  XXXXXXXXXXXXXXXXXX..  9/10  (90%)
────────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), python): 6r1 strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────────
R6-python-02 (6r1)  Expected: src/requests/models.py:544-546 in the read lines of a top-5 piece  Got: top 1 src/requests/cookies.py:60-78 (get_full_url) read to 78, unit-hit rank 9  Failed Reason: a hit at rank 17, below
rank 5
───────────────────────────────────────────────────────────────────────────────── held-out (40), javascript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                            Case Report (held-out (40), javascript)                                             
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                            ┃ 6d   ┃ 6r1  ┃ Delta ┃ 6r1 span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-javascript-01 │ past   │ chartjs/src/core/core.defaults.js:130-140         │ PASS │ PASS │ same  │ 3                      │
│ R6-javascript-02 │ inside │ chartjs/src/core/core.controller.js:490-492       │ PASS │ PASS │ same  │ 2                      │
│ R6-javascript-03 │ past   │ chartjs/src/core/core.scale.js:1196-1202          │ PASS │ PASS │ same  │ 2                      │
│ R6-javascript-04 │ inside │ chartjs/src/plugins/plugin.title.js:35-38         │ FAIL │ FAIL │ same  │ none                   │
│ R6-javascript-05 │ inside │ chartjs/src/core/core.animator.js:81-84           │ PASS │ PASS │ same  │ 1                      │
│ R6-javascript-06 │ inside │ chartjs/src/plugins/plugin.tooltip.js:173-174     │ FAIL │ FAIL │ same  │ 7                      │
│ R6-javascript-07 │ past   │ chartjs/src/controllers/controller.bar.js:345-350 │ PASS │ PASS │ same  │ 1                      │
│ R6-javascript-08 │ past   │ chartjs/src/core/core.config.js:106-110           │ PASS │ PASS │ same  │ 1                      │
│ R6-javascript-09 │ past   │ chartjs/src/core/core.scale.js:860-869            │ FAIL │ FAIL │ same  │ 8                      │
│ R6-javascript-10 │ inside │ chartjs/src/core/core.scale.js:609-611            │ PASS │ PASS │ same  │ 3                      │
└──────────────────┴────────┴───────────────────────────────────────────────────┴──────┴──────┴───────┴────────────────────────┘
  6r1: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                     Scores (held-out (40), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6d  │     1 / 3 / 0.395 │   2 / 4 / 0.562 │   3 / 7 / 0.479 │       9 / 9 / 9 │     0 / 3 / 0.207 │   2 / 4 / 0.573 │   2 / 7 / 0.390 │       9 / 9 / 9 │
├─────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6r1 │     1 / 3 / 0.395 │   2 / 4 / 0.592 │   3 / 7 / 0.493 │       9 / 9 / 9 │     0 / 2 / 0.195 │   2 / 5 / 0.607 │   2 / 7 / 0.401 │       9 / 9 / 9 │
└─────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6d                   span-hit@5 all  XXXXXXXXXXXXXX......  7/10  (70%)
  6r1                  span-hit@5 all  XXXXXXXXXXXXXX......  7/10  (70%)
──────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), javascript): 6r1 strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R6-javascript-04 (6r1)  Expected: src/plugins/plugin.title.js:35-38 in the read lines of a top-5 piece  Got: top 1 src/platform/platform.dom.js:213-224 (entries) read to 224, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R6-javascript-06 (6r1)  Expected: src/plugins/plugin.tooltip.js:173-174 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.tooltip.js:911-963 (Tooltip) read to 962, unit-hit rank 3  Failed Reason: a hit at
rank 7, below rank 5
R6-javascript-09 (6r1)  Expected: src/core/core.scale.js:860-869 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:665-706 (Scale) read to 705, unit-hit rank 5  Failed Reason: a hit at rank 8, below 
rank 5
───────────────────────────────────────────────────────────────────────────────── held-out (40), typescript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                    Case Report (held-out (40), typescript)                                                     
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                            ┃ 6d   ┃ 6r1  ┃ Delta ┃ 6r1 span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/ms.ts:55-60                       │ PASS │ PASS │ same  │ 3                      │
│ R6-typescript-02 │ past   │ excalidraw/packages/common/debug.ts:84-94                         │ PASS │ PASS │ same  │ 1                      │
│ R6-typescript-03 │ inside │ zod/packages/bench/memory/own-props.ts:21-24                      │ FAIL │ FAIL │ same  │ 10                     │
│ R6-typescript-04 │ inside │ excalidraw/packages/excalidraw/charts/charts.helpers.ts:340-343   │ PASS │ PASS │ same  │ 1                      │
│ R6-typescript-05 │ inside │ zod/packages/zod/src/v4/locales/th.ts:79-79                       │ FAIL │ FAIL │ same  │ 7                      │
│ R6-typescript-06 │ past   │ excalidraw/packages/excalidraw/animatedTrail.ts:98-106            │ FAIL │ FAIL │ same  │ 6                      │
│ R6-typescript-07 │ inside │ zod/packages/zod/src/v4/locales/nl.ts:79-79                       │ FAIL │ FAIL │ same  │ none                   │
│ R6-typescript-08 │ past   │ excalidraw/packages/excalidraw/renderer/staticSvgScene.ts:935-937 │ FAIL │ FAIL │ same  │ none                   │
│ R6-typescript-09 │ past   │ zod/packages/zod/src/v4/locales/ta.ts:55-62                       │ FAIL │ FAIL │ same  │ none                   │
│ R6-typescript-10 │ inside │ excalidraw/packages/element/src/embeddable.ts:218-218             │ PASS │ PASS │ same  │ 1                      │
└──────────────────┴────────┴───────────────────────────────────────────────────────────────────┴──────┴──────┴───────┴────────────────────────┘
  6r1: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                     Scores (held-out (40), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6d  │     2 / 2 / 0.400 │   1 / 2 / 0.283 │   3 / 4 / 0.342 │       5 / 7 / 7 │     1 / 2 / 0.300 │   1 / 2 / 0.283 │   2 / 4 / 0.292 │       5 / 8 / 8 │
├─────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6r1 │     2 / 2 / 0.449 │   1 / 2 / 0.300 │   3 / 4 / 0.374 │       7 / 7 / 7 │     1 / 2 / 0.349 │   1 / 2 / 0.300 │   2 / 4 / 0.324 │       7 / 8 / 8 │
└─────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6d                   span-hit@5 all  XXXXXXXX............  4/10  (40%)
  6r1                  span-hit@5 all  XXXXXXXX............  4/10  (40%)
──────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), typescript): 6r1 strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R6-typescript-03 (6r1)  Expected: packages/bench/memory/own-props.ts:21-24 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/json-schema-processors.ts:425-474 (anonymous) read to 474, unit-hit rank 
10  Failed Reason: a hit at rank 10, below rank 5
R6-typescript-05 (6r1)  Expected: packages/zod/src/v4/locales/th.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/be.ts:135-155 (anonymous) read to 155, unit-hit rank 7  Failed Reason: 
a hit at rank 7, below rank 5
R6-typescript-06 (6r1)  Expected: packages/excalidraw/animatedTrail.ts:98-106 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/laserTrails.ts:82-135 (LaserTrails) read to 135, unit-hit rank 6  Failed 
Reason: a hit at rank 6, below rank 5
R6-typescript-07 (6r1)  Expected: packages/zod/src/v4/locales/nl.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:137-165 (anonymous) read to 165, unit-hit rank none  Failed 
Reason: no top-50 piece's read lines overlap the answer
R6-typescript-08 (6r1)  Expected: packages/excalidraw/renderer/staticSvgScene.ts:935-937 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/hostAbstraction.test.tsx:439-488 (anonymous) read to 488, 
unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-typescript-09 (6r1)  Expected: packages/zod/src/v4/locales/ta.ts:55-62 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ckb.ts:52-96 (anonymous) read to 95, unit-hit rank none  Failed Reason:
no top-50 piece's read lines overlap the answer
──────────────────────────────────────────────────────────────────────────────────── held-out (40), tsx: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────────
                                                              Case Report (held-out (40), tsx)                                                               
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                              ┃ 6d   ┃ 6r1  ┃ Delta   ┃ 6r1 span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-tsx-01 │ inside │ excalidraw/excalidraw-app/components/TopErrorBoundary.tsx:63-72                     │ FAIL │ FAIL │ same    │ none                   │
│ R6-tsx-02 │ inside │ excalidraw/packages/excalidraw/tests/elementLocking.test.tsx:69-72                  │ FAIL │ FAIL │ same    │ 24                     │
│ R6-tsx-03 │ past   │ excalidraw/packages/excalidraw/tests/dragCreate.test.tsx:519-529                    │ FAIL │ FAIL │ same    │ none                   │
│ R6-tsx-04 │ past   │ excalidraw/packages/element/tests/frame.test.tsx:114-114                            │ FAIL │ FAIL │ same    │ 22                     │
│ R6-tsx-05 │ past   │ excalidraw/packages/excalidraw/tests/hostAbstraction.test.tsx:263-270               │ PASS │ PASS │ same    │ 1                      │
│ R6-tsx-06 │ past   │ excalidraw/packages/excalidraw/actions/actionProperties.test.tsx:74-84              │ PASS │ PASS │ same    │ 1                      │
│ R6-tsx-07 │ inside │ excalidraw/excalidraw-app/collab/Collab.tsx:173-176                                 │ PASS │ PASS │ same    │ 3                      │
│ R6-tsx-08 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:619-620      │ FAIL │ PASS │ FIXED ✓ │ 5                      │
│ R6-tsx-09 │ inside │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:556-559              │ FAIL │ FAIL │ same    │ none                   │
│ R6-tsx-10 │ inside │ excalidraw/packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 │ FAIL │ FAIL │ same    │ none                   │
└───────────┴────────┴─────────────────────────────────────────────────────────────────────────────────────┴──────┴──────┴─────────┴────────────────────────┘
  6r1: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 1
                                        Scores (held-out (40), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6d  │     0 / 1 / 0.067 │   2 / 2 / 0.429 │   2 / 3 / 0.248 │       4 / 4 / 6 │     0 / 0 / 0.025 │   2 / 3 / 0.500 │   2 / 3 / 0.263 │       5 / 5 / 6 │
├─────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6r1 │     0 / 1 / 0.067 │   2 / 3 / 0.440 │   2 / 4 / 0.253 │       4 / 4 / 6 │     0 / 0 / 0.025 │   2 / 2 / 0.462 │   2 / 2 / 0.243 │       5 / 5 / 6 │
└─────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6d                   span-hit@5 all  XXXXXX..............  3/10  (30%)
  6r1                  span-hit@5 all  XXXXXXXX............  4/10  (40%)
──────────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), tsx): 6r1 strict span-hit@5 misses ────────────────────────────────────────────────────────────────────────────
R6-tsx-01 (6r1)  Expected: excalidraw-app/components/TopErrorBoundary.tsx:63-72 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionClipboard.tsx:59-107 (anonymous) read to 107, unit-hit rank
none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-02 (6r1)  Expected: packages/excalidraw/tests/elementLocking.test.tsx:69-72 in the read lines of a top-5 piece  Got: top 1 packages/element/src/dragElements.ts:155-184 (anonymous) read to 184, unit-hit rank none  
Failed Reason: a hit at rank 24, below rank 5
R6-tsx-03 (6r1)  Expected: packages/excalidraw/tests/dragCreate.test.tsx:519-529 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/regressionTests.test.tsx:947-973 (anonymous) read to 973, unit-hit
rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-04 (6r1)  Expected: packages/element/tests/frame.test.tsx:114-114 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/wheel.test.tsx:423-444 (anonymous) read to 444, unit-hit rank 7  Failed 
Reason: a hit at rank 22, below rank 5
R6-tsx-09 (6r1)  Expected: packages/excalidraw/components/Stats/stats.test.tsx:556-559 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/ConvertElementTypePopup.tsx:161-194 (anonymous) read to
194, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-10 (6r1)  Expected: packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:153-211 
(anonymous) read to 206, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
────────────────────────────────────────────────────────────────────────────────────────────────── Totals and facts (6r1) ──────────────────────────────────────────────────────────────────────────────────────────────────
┏━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃     ┃ dev span-hit@5 run 1 / run  ┃                ┃                          ┃ held-out span-hit@5 run 1 / ┃                     ┃ held-out span              ┃                           ┃ seconds per query (not      ┃
┃ Arm ┃ 2                           ┃ dev unit-hit@5 ┃ dev span recall@10/20/50 ┃ run 2                       ┃ held-out unit-hit@5 ┃ recall@10/20/50            ┃ median top-5 tokens (dev) ┃ compared)                   ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ 6d  │ 99 / 99                     │ 104            │ 105 / 106 / 109          │ 23 / 23                     │ 23                  │ 27 / 30 / 32               │ 1989.0                    │ 6.698                       │
├─────┼─────────────────────────────┼────────────────┼──────────────────────────┼─────────────────────────────┼─────────────────────┼────────────────────────────┼───────────────────────────┼─────────────────────────────┤
│ 6r1 │ 100 / 100                   │ 106            │ 105 / 107 / 109          │ 24 / 24                     │ 22                  │ 29 / 30 / 32               │ 1986.0                    │ 6.861                       │
└─────┴─────────────────────────────┴────────────────┴──────────────────────────┴─────────────────────────────┴─────────────────────┴────────────────────────────┴───────────────────────────┴─────────────────────────────┘
  facts run 1: {'inputs': 8000, 'with_marker': 0, 'no_header': 0, 'cut': 0, 'over_after_cut': 0, 'limit': 1024, 'model': 'jinaai/jina-reranker-v2-base-multilingual', 'revision': 
'9cfeff2df7d40d1b78e75e5e9cebec92a99813c9', 'onnx_sha256': '0ef3f7978f7bc52360864d74edc1a0e03d159af770a7767c4d5943496e616012'}
  Repeat runs: stable (run 1 = run 2, seconds and base run path excluded)
                                                                      Keep rule (QAD19, sign-test bar p < 0.05)                                                                      
┏━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━┓
┃ Step ┃ dev flips run 1 (step hit, base miss / reverse) ┃ dev flips run 2 ┃ net flips ┃ sign test p ┃ languages won ┃ held-out hits step / base (run 1) ┃ held-out flips ┃ verdict ┃
┡━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━┩
│ 6r1  │ 3 / 2                                           │ 3 / 2           │ 1         │ 1.000000    │ 1             │ 24 / 23                           │ 1 / 0          │ dropped │
└──────┴─────────────────────────────────────────────────┴─────────────────┴───────────┴─────────────┴───────────────┴───────────────────────────────────┴────────────────┴─────────┘
╭─────────────────────────────────────────────────────────────────────────────────────────────────────── Conclusion ───────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ Verdict: 6r1: dev span-hit@5 100/120, held-out 24/40. Base 6d: 99, held-out 23. QAD19: dropped                                                                                                                           │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

## Step 6r2 (miss repair 2, against 6d)

Command: `.venv-app/bin/python shared/retrieval.py --print-r6 6r2 shared/data/runs/20261120-115839-p4-r6-6r2 6d shared/data/runs/20261120-103916-p4-r6-6d-3 0.05`, exit 0.

```
╭─────────────────────────────────────────────────────────────────────────────────────────╮
│ P4 round 6, step 6r2 against 6d                                                         │
│ miss repair 2, on 6d: the other windows of the reranked top 10's units join the re-sort │
│ 2 runs × 2 arms × (120 dev + 40 held-out queries); top 50 saved                         │
╰─────────────────────────────────────────────────────────────────────────────────────────╯
  app HEAD 85d985a596b2; queries-r5.json sha256 c7f29ed7516489f3; queries-r6-heldout.json sha256 7a5aee2ba2132b67; chunks r4-chunks-line-windows+name.json sha256 f8868e262dbb769c; threads {'EMBED_THREADS': '8', 
'OMP_NUM_THREADS': '8'}; network_calls 0; gates passed
─────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), python: 30 queries, strict span-hit@5 ────────────────────────────────────────────────────────────────────────────────
                                         Case Report (dev set (120 frozen), python)                                          
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                             ┃ 6d   ┃ 6r2  ┃ Delta ┃ 6r2 span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-python-01 │ inside │ flask/src/flask/views.py:44-45                     │ PASS │ PASS │ same  │ 3                      │
│ R4-python-02 │ inside │ requests/src/requests/models.py:196-197            │ PASS │ PASS │ same  │ 1                      │
│ R4-python-03 │ inside │ flask/src/flask/json/provider.py:38-39             │ PASS │ PASS │ same  │ 1                      │
│ R4-python-04 │ past   │ requests/docs/_themes/flask_theme_support.py:65-65 │ PASS │ PASS │ same  │ 2                      │
│ R4-python-05 │ inside │ flask/src/flask/wrappers.py:33-43                  │ PASS │ PASS │ same  │ 1                      │
│ R4-python-06 │ past   │ requests/src/requests/sessions.py:500-503          │ PASS │ PASS │ same  │ 2                      │
│ R4-python-07 │ past   │ flask/src/flask/templating.py:108-120              │ PASS │ PASS │ same  │ 1                      │
│ R4-python-08 │ inside │ requests/src/requests/structures.py:27-36          │ PASS │ PASS │ same  │ 1                      │
│ R4-python-09 │ past   │ flask/src/flask/blueprints.py:94-95                │ PASS │ PASS │ same  │ 1                      │
│ R4-python-10 │ past   │ requests/src/requests/adapters.py:226-237          │ PASS │ PASS │ same  │ 5                      │
│ R4-python-11 │ inside │ flask/src/flask/ctx.py:271-273                     │ PASS │ PASS │ same  │ 4                      │
│ R4-python-12 │ inside │ requests/src/requests/adapters.py:661-663          │ PASS │ PASS │ same  │ 3                      │
│ R4-python-13 │ inside │ flask/src/flask/sansio/app.py:622-628              │ PASS │ PASS │ same  │ 1                      │
│ R4-python-14 │ past   │ requests/src/requests/models.py:812-816            │ FAIL │ FAIL │ same  │ none                   │
│ R4-python-15 │ past   │ flask/src/flask/sansio/scaffold.py:110-126         │ FAIL │ FAIL │ same  │ 7                      │
│ R4-python-16 │ past   │ requests/src/requests/help.py:115-123              │ PASS │ PASS │ same  │ 2                      │
│ R4-python-17 │ past   │ flask/src/flask/json/provider.py:176-179           │ PASS │ PASS │ same  │ 1                      │
│ R4-python-18 │ past   │ requests/src/requests/auth.py:190-197              │ PASS │ PASS │ same  │ 1                      │
│ R4-python-19 │ inside │ flask/src/flask/helpers.py:440-444                 │ PASS │ PASS │ same  │ 1                      │
│ R4-python-20 │ inside │ requests/src/requests/sessions.py:211-214          │ PASS │ PASS │ same  │ 1                      │
│ R5-python-01 │ past   │ flask/src/flask/cli.py:191-192                     │ PASS │ PASS │ same  │ 2                      │
│ R5-python-02 │ inside │ requests/src/requests/models.py:958-959            │ FAIL │ FAIL │ same  │ 6                      │
│ R5-python-03 │ inside │ flask/src/flask/testing.py:130-133                 │ PASS │ PASS │ same  │ 1                      │
│ R5-python-04 │ past   │ requests/src/requests/cookies.py:89-93             │ PASS │ PASS │ same  │ 1                      │
│ R5-python-05 │ past   │ flask/src/flask/sansio/blueprints.py:98-102        │ PASS │ PASS │ same  │ 1                      │
│ R5-python-06 │ past   │ requests/src/requests/adapters.py:360-363          │ PASS │ PASS │ same  │ 1                      │
│ R5-python-07 │ past   │ flask/src/flask/sessions.py:162-169                │ PASS │ PASS │ same  │ 1                      │
│ R5-python-08 │ inside │ requests/src/requests/models.py:293-295            │ PASS │ PASS │ same  │ 2                      │
│ R5-python-09 │ inside │ flask/src/flask/config.py:69-73                    │ PASS │ PASS │ same  │ 2                      │
│ R5-python-10 │ inside │ requests/tests/testserver/server.py:61-65          │ PASS │ PASS │ same  │ 1                      │
└──────────────┴────────┴────────────────────────────────────────────────────┴──────┴──────┴───────┴────────────────────────┘
  6r2: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                     Scores (dev set (120 frozen), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                      
┏━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6d  │     9 / 14 / 0.739 │   8 / 13 / 0.690 │ 17 / 27 / 0.714 │    29 / 29 / 29 │    10 / 13 / 0.761 │   5 / 14 / 0.591 │ 15 / 27 / 0.676 │    28 / 30 / 30 │
├─────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6r2 │     9 / 14 / 0.739 │   8 / 13 / 0.690 │ 17 / 27 / 0.714 │    29 / 29 / 29 │    10 / 13 / 0.761 │   5 / 14 / 0.591 │ 15 / 27 / 0.676 │    28 / 30 / 30 │
└─────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6d                   span-hit@5 all  XXXXXXXXXXXXXXXXXX..  27/30  (90%)
  6r2                  span-hit@5 all  XXXXXXXXXXXXXXXXXX..  27/30  (90%)
─────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), python): 6r2 strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────
R4-python-14 (6r2)  Expected: src/requests/models.py:812-816 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:239-267 (init_poolmanager) read to 267, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R4-python-15 (6r2)  Expected: src/flask/sansio/scaffold.py:110-126 in the read lines of a top-5 piece  Got: top 1 src/flask/sansio/app.py:869-892 (_find_error_handler) read to 892, unit-hit rank 5  Failed Reason: a hit 
at rank 7, below rank 5
R5-python-02 (6r2)  Expected: src/requests/models.py:958-959 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:138-139 (StreamConsumedError) read to 139, unit-hit rank 6  Failed Reason: a hit at 
rank 6, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), javascript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                             Case Report (dev set (120 frozen), javascript)                                             
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                    ┃ 6d   ┃ 6r2  ┃ Delta ┃ 6r2 span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-javascript-01 │ past   │ chartjs/src/scales/scale.time.js:273-277                  │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-02 │ inside │ excalidraw/scripts/release.js:53-59                       │ PASS │ PASS │ same  │ 2                      │
│ R4-javascript-03 │ inside │ chartjs/src/core/core.scale.js:174-177                    │ FAIL │ FAIL │ same  │ none                   │
│ R4-javascript-04 │ past   │ excalidraw/scripts/woff2/woff2-vite-plugins.js:77-92      │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-05 │ past   │ chartjs/src/scales/scale.timeseries.js:92-98              │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-06 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:156-159 │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:352-357          │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-08 │ inside │ excalidraw/scripts/woff2/woff2-vite-plugins.js:16-18      │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-09 │ past   │ chartjs/src/plugins/plugin.tooltip.js:926-932             │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-10 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:84-91   │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-11 │ inside │ chartjs/src/controllers/controller.bar.js:579-587         │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-12 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:103-111 │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-13 │ inside │ chartjs/src/core/core.controller.js:126-132               │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-14 │ inside │ chartjs/src/elements/element.bar.js:148-154               │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-15 │ inside │ chartjs/src/plugins/plugin.decimation.js:220-234          │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-16 │ inside │ chartjs/src/core/core.scale.js:185-197                    │ FAIL │ FAIL │ same  │ none                   │
│ R4-javascript-17 │ past   │ chartjs/src/core/core.layouts.js:392-403                  │ PASS │ PASS │ same  │ 4                      │
│ R4-javascript-18 │ past   │ chartjs/src/controllers/controller.doughnut.js:100-118    │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-19 │ inside │ chartjs/src/core/core.controller.js:136-137               │ PASS │ PASS │ same  │ 1                      │
│ R4-javascript-20 │ past   │ chartjs/src/elements/element.line.js:333-342              │ PASS │ PASS │ same  │ 1                      │
│ R5-javascript-01 │ inside │ chartjs/src/plugins/plugin.tooltip.js:811-814             │ PASS │ PASS │ same  │ 1                      │
│ R5-javascript-02 │ past   │ chartjs/src/plugins/plugin.decimation.js:276-277          │ PASS │ PASS │ same  │ 1                      │
│ R5-javascript-03 │ past   │ chartjs/src/plugins/plugin.decimation.js:137-142          │ PASS │ PASS │ same  │ 1                      │
│ R5-javascript-04 │ inside │ chartjs/src/core/core.animation.js:67-72                  │ FAIL │ FAIL │ same  │ 25                     │
│ R5-javascript-05 │ inside │ chartjs/src/plugins/plugin.legend.js:305-308              │ PASS │ PASS │ same  │ 2                      │
│ R5-javascript-06 │ past   │ chartjs/src/core/core.controller.js:376-379               │ PASS │ PASS │ same  │ 2                      │
│ R5-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:79-84            │ PASS │ PASS │ same  │ 2                      │
│ R5-javascript-08 │ past   │ chartjs/src/plugins/plugin.tooltip.js:536-543             │ FAIL │ FAIL │ same  │ 6                      │
│ R5-javascript-09 │ past   │ chartjs/src/core/core.scale.js:680-682                    │ PASS │ PASS │ same  │ 1                      │
│ R5-javascript-10 │ inside │ chartjs/src/core/core.scale.js:710-717                    │ PASS │ PASS │ same  │ 2                      │
└──────────────────┴────────┴───────────────────────────────────────────────────────────┴──────┴──────┴───────┴────────────────────────┘
  6r2: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                   Scores (dev set (120 frozen), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                    
┏━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6d  │     8 / 12 / 0.667 │  12 / 14 / 0.861 │ 20 / 26 / 0.764 │    27 / 27 / 28 │     7 / 11 / 0.591 │  10 / 14 / 0.798 │ 17 / 25 / 0.695 │    27 / 28 / 29 │
├─────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6r2 │     8 / 12 / 0.667 │  12 / 14 / 0.861 │ 20 / 26 / 0.764 │    27 / 27 / 28 │     7 / 11 / 0.591 │  10 / 14 / 0.798 │ 17 / 25 / 0.695 │    27 / 28 / 29 │
└─────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6d                   span-hit@5 all  XXXXXXXXXXXXXXXXX...  26/30  (86%)
  6r2                  span-hit@5 all  XXXXXXXXXXXXXXXXX...  26/30  (86%)
───────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), javascript): 6r2 strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────
R4-javascript-03 (6r2)  Expected: src/core/core.scale.js:174-177 in the read lines of a top-5 piece  Got: top 1 src/core/core.config.js:93-104 (dataset) read to 104, unit-hit rank none  Failed Reason: no top-50 piece's 
read lines overlap the answer
R4-javascript-16 (6r2)  Expected: src/core/core.scale.js:185-197 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:345-378 (update) read to 378, unit-hit rank none  Failed Reason: no top-50 piece's 
read lines overlap the answer
R5-javascript-04 (6r2)  Expected: src/core/core.animation.js:67-72 in the read lines of a top-5 piece  Got: top 1 src/core/core.animations.js:73-132 (Animations) read to 132, unit-hit rank none  Failed Reason: a hit at 
rank 25, below rank 5
R5-javascript-08 (6r2)  Expected: src/plugins/plugin.tooltip.js:536-543 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.tooltip.js:576-624 (Tooltip) read to 623, unit-hit rank 1  Failed Reason: a hit at
rank 6, below rank 5
───────────────────────────────────────────────────────────────────────────── dev set (120 frozen), typescript: 30 queries, strict span-hit@5 ──────────────────────────────────────────────────────────────────────────────
                                                  Case Report (dev set (120 frozen), typescript)                                                   
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                             ┃ 6d   ┃ 6r2  ┃ Delta   ┃ 6r2 span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-typescript-01 │ past   │ chartjs/src/helpers/helpers.config.ts:98-106                       │ PASS │ PASS │ same    │ 1                      │
│ R4-typescript-02 │ inside │ excalidraw/packages/excalidraw/components/App.duplicate.ts:292-304 │ PASS │ PASS │ same    │ 1                      │
│ R4-typescript-03 │ inside │ zod/packages/tsc/generate.ts:66-67                                 │ PASS │ PASS │ same    │ 1                      │
│ R4-typescript-04 │ inside │ chartjs/src/helpers/helpers.config.ts:138-145                      │ PASS │ PASS │ same    │ 2                      │
│ R4-typescript-05 │ past   │ excalidraw/packages/element/src/dragElements.ts:99-104             │ PASS │ PASS │ same    │ 1                      │
│ R4-typescript-06 │ inside │ zod/packages/zod/src/v4/core/registries.ts:37-41                   │ PASS │ PASS │ same    │ 5                      │
│ R4-typescript-07 │ past   │ chartjs/src/elements/element.arc.ts:448-464                        │ PASS │ PASS │ same    │ 1                      │
│ R4-typescript-08 │ inside │ excalidraw/packages/element/src/transform.ts:692-701               │ PASS │ PASS │ same    │ 1                      │
│ R4-typescript-09 │ past   │ zod/packages/bench/init.ts:15-19                                   │ FAIL │ FAIL │ same    │ none                   │
│ R4-typescript-10 │ past   │ chartjs/src/helpers/helpers.canvas.ts:237-243                      │ FAIL │ FAIL │ same    │ 13                     │
│ R4-typescript-11 │ past   │ excalidraw/packages/excalidraw/components/App.flowchart.ts:165-165 │ PASS │ PASS │ same    │ 1                      │
│ R4-typescript-12 │ inside │ zod/packages/zod/src/v4/locales/sv.ts:6-12                         │ PASS │ PASS │ same    │ 3                      │
│ R4-typescript-13 │ past   │ chartjs/src/core/core.adapters.ts:57-62                            │ PASS │ PASS │ same    │ 1                      │
│ R4-typescript-14 │ past   │ excalidraw/packages/element/src/arrows/focus.ts:499-501            │ PASS │ PASS │ same    │ 1                      │
│ R4-typescript-15 │ inside │ zod/packages/zod/src/v4/core/json-schema-processors.ts:430-437     │ PASS │ PASS │ same    │ 1                      │
│ R4-typescript-16 │ past   │ chartjs/src/elements/element.arc.ts:183-189                        │ PASS │ PASS │ same    │ 1                      │
│ R4-typescript-17 │ inside │ excalidraw/packages/excalidraw/scene/export.ts:367-377             │ PASS │ PASS │ same    │ 1                      │
│ R4-typescript-18 │ inside │ zod/packages/zod/src/v4/locales/km.ts:6-12                         │ FAIL │ FAIL │ same    │ none                   │
│ R4-typescript-19 │ past   │ chartjs/src/helpers/helpers.extras.ts:129-131                      │ PASS │ PASS │ same    │ 1                      │
│ R4-typescript-20 │ inside │ excalidraw/packages/excalidraw/snapping.ts:932-940                 │ PASS │ PASS │ same    │ 2                      │
│ R5-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/eo.ts:70-72                        │ FAIL │ FAIL │ same    │ none                   │
│ R5-typescript-02 │ inside │ chartjs/src/elements/element.arc.ts:17-21                          │ PASS │ PASS │ same    │ 2                      │
│ R5-typescript-03 │ inside │ excalidraw/packages/excalidraw/components/App.wheel.ts:43-50       │ PASS │ PASS │ same    │ 1                      │
│ R5-typescript-04 │ inside │ zod/packages/zod/src/v4/locales/ja.ts:6-12                         │ PASS │ PASS │ same    │ 5                      │
│ R5-typescript-05 │ past   │ excalidraw/packages/element/src/duplicate.ts:559-564               │ PASS │ PASS │ same    │ 4                      │
│ R5-typescript-06 │ inside │ excalidraw/packages/excalidraw/components/App.selection.ts:568-573 │ PASS │ PASS │ same    │ 1                      │
│ R5-typescript-07 │ past   │ zod/packages/zod/src/v4/locales/gu.ts:105-109                      │ FAIL │ FAIL │ same    │ none                   │
│ R5-typescript-08 │ inside │ chartjs/src/elements/element.point.ts:62-65                        │ PASS │ PASS │ same    │ 4                      │
│ R5-typescript-09 │ past   │ excalidraw/packages/excalidraw/actions/actionStyles.ts:162-170     │ PASS │ PASS │ same    │ 1                      │
│ R5-typescript-10 │ past   │ zod/packages/zod/src/v4/locales/fr.ts:69-69                        │ FAIL │ PASS │ FIXED ✓ │ 1                      │
└──────────────────┴────────┴────────────────────────────────────────────────────────────────────┴──────┴──────┴─────────┴────────────────────────┘
  6r2: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 1
                                   Scores (dev set (120 frozen), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                    
┏━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6d  │     7 / 14 / 0.632 │   9 / 10 / 0.617 │ 16 / 24 / 0.624 │    24 / 25 / 25 │     7 / 13 / 0.599 │   8 / 12 / 0.622 │ 15 / 25 / 0.611 │    25 / 25 / 25 │
├─────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6r2 │     7 / 14 / 0.632 │  10 / 11 / 0.683 │ 17 / 25 / 0.658 │    25 / 26 / 26 │     7 / 13 / 0.596 │   9 / 12 / 0.667 │ 16 / 25 / 0.631 │    25 / 25 / 25 │
└─────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6d                   span-hit@5 all  XXXXXXXXXXXXXXXX....  24/30  (80%)
  6r2                  span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
───────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), typescript): 6r2 strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────
R4-typescript-09 (6r2)  Expected: packages/bench/init.ts:15-19 in the read lines of a top-5 piece  Got: top 1 packages/bench/compile-output.ts:182-190 (nestedClonePath) read to 190, unit-hit rank none  Failed Reason: no 
top-50 piece's read lines overlap the answer
R4-typescript-10 (6r2)  Expected: src/helpers/helpers.canvas.ts:237-243 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.canvas.ts:167-217 (drawPointLegend) read to 217, unit-hit rank 1  Failed Reason: 
a hit at rank 13, below rank 5
R4-typescript-18 (6r2)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:5-29 (anonymous) read to 29, unit-hit rank none  Failed Reason: no
top-50 piece's read lines overlap the answer
R5-typescript-01 (6r2)  Expected: packages/zod/src/v4/locales/eo.ts:70-72 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/sl.ts:50-86 (anonymous) read to 85, unit-hit rank none  Failed Reason: 
no top-50 piece's read lines overlap the answer
R5-typescript-07 (6r2)  Expected: packages/zod/src/v4/locales/gu.ts:105-109 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/errors.ts:98-106 ($ZodIssueInvalidUnionMultipleMatch) read to 106, 
unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
───────────────────────────────────────────────────────────────────────────────── dev set (120 frozen), tsx: 30 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                        Case Report (dev set (120 frozen), tsx)                                                         
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                         ┃ 6d   ┃ 6r2  ┃ Delta   ┃ 6r2 span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R4-tsx-01 │ past   │ excalidraw/packages/excalidraw/tests/pixelSnap.test.tsx:248-254                │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-02 │ past   │ zod/packages/docs/components/platinum.tsx:41-47                                │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-03 │ past   │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:224-237         │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-04 │ inside │ zod/packages/docs/components/github-star-pill.tsx:4-6                          │ FAIL │ FAIL │ same    │ 6                      │
│ R4-tsx-05 │ inside │ excalidraw/packages/excalidraw/tests/fitToContent.test.tsx:276-280             │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-06 │ inside │ zod/packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32                         │ PASS │ PASS │ same    │ 3                      │
│ R4-tsx-07 │ past   │ excalidraw/packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109  │ FAIL │ FAIL │ same    │ 9                      │
│ R4-tsx-08 │ past   │ zod/packages/docs/app/og.png/route.tsx:81-89                                   │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-09 │ inside │ excalidraw/packages/excalidraw/tests/flip.test.tsx:860-872                     │ FAIL │ FAIL │ same    │ 6                      │
│ R4-tsx-10 │ inside │ zod/packages/docs/app/blog//page.tsx:45-50                                     │ FAIL │ FAIL │ same    │ 15                     │
│ R4-tsx-11 │ inside │ excalidraw/packages/excalidraw/tests/onDuplicate.test.tsx:154-162              │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-12 │ inside │ zod/packages/docs/components/silver.tsx:29-34                                  │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-13 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-14 │ past   │ zod/packages/docs/components/blog-toc.tsx:76-78                                │ FAIL │ FAIL │ same    │ 36                     │
│ R4-tsx-15 │ past   │ excalidraw/packages/element/tests/resize.test.tsx:1349-1355                    │ PASS │ PASS │ same    │ 3                      │
│ R4-tsx-16 │ inside │ zod/packages/docs/app/blog/page.tsx:8-10                                       │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-17 │ past   │ excalidraw/packages/excalidraw/tests/search.test.tsx:89-94                     │ PASS │ PASS │ same    │ 4                      │
│ R4-tsx-18 │ inside │ zod/packages/docs/components/blog-toc.tsx:50-53                                │ PASS │ PASS │ same    │ 1                      │
│ R4-tsx-19 │ past   │ excalidraw/excalidraw-app/ExcalidrawPlusIframeExport.tsx:147-150               │ PASS │ PASS │ same    │ 2                      │
│ R4-tsx-20 │ inside │ zod/packages/docs/components/bronze.tsx:3-8                                    │ PASS │ PASS │ same    │ 1                      │
│ R5-tsx-01 │ past   │ excalidraw/packages/excalidraw/actions/actionDeleteSelected.tsx:311-316        │ FAIL │ FAIL │ same    │ none                   │
│ R5-tsx-02 │ past   │ zod/packages/docs/components/gold.tsx:46-53                                    │ PASS │ PASS │ same    │ 1                      │
│ R5-tsx-03 │ inside │ excalidraw/packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159      │ FAIL │ PASS │ FIXED ✓ │ 4                      │
│ R5-tsx-04 │ past   │ excalidraw/packages/excalidraw/tests/excalidraw.test.tsx:476-488               │ PASS │ PASS │ same    │ 1                      │
│ R5-tsx-05 │ past   │ excalidraw/packages/excalidraw/components/Sidebar/Sidebar.test.tsx:128-139     │ PASS │ PASS │ same    │ 1                      │
│ R5-tsx-06 │ inside │ excalidraw/packages/excalidraw/components/FilledButton.tsx:61-65               │ PASS │ PASS │ same    │ 1                      │
│ R5-tsx-07 │ inside │ excalidraw/packages/excalidraw/tests/stickyNotes.test.tsx:804-809              │ PASS │ PASS │ same    │ 1                      │
│ R5-tsx-08 │ inside │ excalidraw/excalidraw-app/share/ShareDialog.tsx:202-205                        │ PASS │ PASS │ same    │ 1                      │
│ R5-tsx-09 │ past   │ excalidraw/packages/excalidraw/actions/actionFlip.test.tsx:156-158             │ FAIL │ PASS │ FIXED ✓ │ 5                      │
│ R5-tsx-10 │ inside │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:661-664 │ PASS │ PASS │ same    │ 1                      │
└───────────┴────────┴────────────────────────────────────────────────────────────────────────────────┴──────┴──────┴─────────┴────────────────────────┘
  6r2: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 2
                                       Scores (dev set (120 frozen), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ span recall all ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ unit recall all ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6d  │    10 / 11 / 0.711 │   8 / 11 / 0.613 │ 18 / 22 / 0.662 │    25 / 25 / 27 │    10 / 13 / 0.775 │  10 / 14 / 0.767 │ 20 / 27 / 0.771 │    29 / 29 / 29 │
├─────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼─────────────────┤
│ 6r2 │    10 / 12 / 0.728 │   8 / 12 / 0.626 │ 18 / 24 / 0.677 │    27 / 28 / 29 │    10 / 14 / 0.783 │  10 / 14 / 0.767 │ 20 / 28 / 0.775 │    29 / 29 / 29 │
└─────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴─────────────────┘
  6d                   span-hit@5 all  XXXXXXXXXXXXXXX.....  22/30  (73%)
  6r2                  span-hit@5 all  XXXXXXXXXXXXXXXX....  24/30  (80%)
──────────────────────────────────────────────────────────────────────── Failure Details (dev set (120 frozen), tsx): 6r2 strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R4-tsx-04 (6r2)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/github-star-pill.tsx:8-10 (GitHubMark) read to 10, unit-hit rank 1  
Failed Reason: a hit at rank 6, below rank 5
R4-tsx-07 (6r2)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:153-211 (anonymous) 
read to 206, unit-hit rank 1  Failed Reason: a hit at rank 9, below rank 5
R4-tsx-09 (6r2)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionFlip.test.tsx:83-128 (anonymous) read to 128, unit-hit rank 6  
Failed Reason: a hit at rank 6, below rank 5
R4-tsx-10 (6r2)  Expected: packages/docs/app/blog//page.tsx:45-50 in the read lines of a top-5 piece  Got: top 1 packages/docs/app/blog//page.tsx:65-101 (Page) read to 100, unit-hit rank 1  Failed Reason: a hit at rank 
15, below rank 5
R4-tsx-14 (6r2)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/scroller.tsx:7-31 (Scroller) read to 31, unit-hit rank 4  Failed Reason: a 
hit at rank 36, below rank 5
R5-tsx-01 (6r2)  Expected: packages/excalidraw/actions/actionDeleteSelected.tsx:311-316 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.selection.ts:498-504 (SelectionChangeOptions) read
to 504, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
─────────────────────────────────────────────────────────────────────────────────── held-out (40), python: 10 queries, strict span-hit@5 ───────────────────────────────────────────────────────────────────────────────────
                                          Case Report (held-out (40), python)                                          
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                       ┃ 6d   ┃ 6r2  ┃ Delta ┃ 6r2 span rank (top 50) ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-python-01 │ inside │ flask/src/flask/debughelpers.py:163-169      │ PASS │ PASS │ same  │ 1                      │
│ R6-python-02 │ past   │ requests/src/requests/models.py:544-546      │ FAIL │ FAIL │ same  │ 13                     │
│ R6-python-03 │ inside │ flask/src/flask/testing.py:59-63             │ PASS │ PASS │ same  │ 1                      │
│ R6-python-04 │ inside │ requests/src/requests/auth.py:169-170        │ PASS │ PASS │ same  │ 1                      │
│ R6-python-05 │ inside │ flask/src/flask/json/tag.py:278-280          │ PASS │ PASS │ same  │ 1                      │
│ R6-python-06 │ past   │ requests/src/requests/cookies.py:259-265     │ PASS │ PASS │ same  │ 1                      │
│ R6-python-07 │ inside │ flask/src/flask/sansio/blueprints.py:306-314 │ PASS │ PASS │ same  │ 3                      │
│ R6-python-08 │ past   │ requests/src/requests/adapters.py:448-453    │ PASS │ PASS │ same  │ 1                      │
│ R6-python-09 │ past   │ flask/src/flask/sessions.py:352-365          │ PASS │ PASS │ same  │ 2                      │
│ R6-python-10 │ past   │ requests/src/requests/utils.py:214-223       │ PASS │ PASS │ same  │ 1                      │
└──────────────┴────────┴──────────────────────────────────────────────┴──────┴──────┴───────┴────────────────────────┘
  6r2: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                       Scores (held-out (40), python): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                       
┏━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6d  │     4 / 5 / 0.867 │   3 / 4 / 0.700 │   7 / 9 / 0.783 │     9 / 10 / 10 │     2 / 5 / 0.580 │   2 / 4 / 0.567 │   4 / 9 / 0.573 │     9 / 10 / 10 │
├─────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6r2 │     4 / 5 / 0.867 │   3 / 4 / 0.700 │   7 / 9 / 0.783 │     9 / 10 / 10 │     2 / 5 / 0.580 │   2 / 4 / 0.567 │   4 / 9 / 0.573 │     9 / 10 / 10 │
└─────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6d                   span-hit@5 all  XXXXXXXXXXXXXXXXXX..  9/10  (90%)
  6r2                  span-hit@5 all  XXXXXXXXXXXXXXXXXX..  9/10  (90%)
────────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), python): 6r2 strict span-hit@5 misses ───────────────────────────────────────────────────────────────────────────
R6-python-02 (6r2)  Expected: src/requests/models.py:544-546 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:507-558 (HTTPAdapter) read to 556, unit-hit rank none  Failed Reason: a hit at rank 13,
below rank 5
───────────────────────────────────────────────────────────────────────────────── held-out (40), javascript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                            Case Report (held-out (40), javascript)                                             
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                            ┃ 6d   ┃ 6r2  ┃ Delta ┃ 6r2 span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-javascript-01 │ past   │ chartjs/src/core/core.defaults.js:130-140         │ PASS │ PASS │ same  │ 5                      │
│ R6-javascript-02 │ inside │ chartjs/src/core/core.controller.js:490-492       │ PASS │ PASS │ same  │ 2                      │
│ R6-javascript-03 │ past   │ chartjs/src/core/core.scale.js:1196-1202          │ PASS │ PASS │ same  │ 2                      │
│ R6-javascript-04 │ inside │ chartjs/src/plugins/plugin.title.js:35-38         │ FAIL │ FAIL │ same  │ none                   │
│ R6-javascript-05 │ inside │ chartjs/src/core/core.animator.js:81-84           │ PASS │ PASS │ same  │ 1                      │
│ R6-javascript-06 │ inside │ chartjs/src/plugins/plugin.tooltip.js:173-174     │ FAIL │ FAIL │ same  │ 7                      │
│ R6-javascript-07 │ past   │ chartjs/src/controllers/controller.bar.js:345-350 │ PASS │ PASS │ same  │ 1                      │
│ R6-javascript-08 │ past   │ chartjs/src/core/core.config.js:106-110           │ PASS │ PASS │ same  │ 1                      │
│ R6-javascript-09 │ past   │ chartjs/src/core/core.scale.js:860-869            │ FAIL │ FAIL │ same  │ 9                      │
│ R6-javascript-10 │ inside │ chartjs/src/core/core.scale.js:609-611            │ PASS │ PASS │ same  │ 3                      │
└──────────────────┴────────┴───────────────────────────────────────────────────┴──────┴──────┴───────┴────────────────────────┘
  6r2: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                     Scores (held-out (40), javascript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6d  │     1 / 3 / 0.395 │   2 / 4 / 0.562 │   3 / 7 / 0.479 │       9 / 9 / 9 │     0 / 3 / 0.207 │   2 / 4 / 0.573 │   2 / 7 / 0.390 │       9 / 9 / 9 │
├─────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6r2 │     1 / 3 / 0.395 │   2 / 4 / 0.562 │   3 / 7 / 0.479 │       9 / 9 / 9 │     0 / 3 / 0.207 │   2 / 4 / 0.573 │   2 / 7 / 0.390 │       9 / 9 / 9 │
└─────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6d                   span-hit@5 all  XXXXXXXXXXXXXX......  7/10  (70%)
  6r2                  span-hit@5 all  XXXXXXXXXXXXXX......  7/10  (70%)
──────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), javascript): 6r2 strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R6-javascript-04 (6r2)  Expected: src/plugins/plugin.title.js:35-38 in the read lines of a top-5 piece  Got: top 1 src/platform/platform.dom.js:213-224 (entries) read to 224, unit-hit rank none  Failed Reason: no top-50 
piece's read lines overlap the answer
R6-javascript-06 (6r2)  Expected: src/plugins/plugin.tooltip.js:173-174 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.tooltip.js:911-963 (Tooltip) read to 962, unit-hit rank 3  Failed Reason: a hit at
rank 7, below rank 5
R6-javascript-09 (6r2)  Expected: src/core/core.scale.js:860-869 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:665-706 (Scale) read to 705, unit-hit rank 6  Failed Reason: a hit at rank 9, below 
rank 5
───────────────────────────────────────────────────────────────────────────────── held-out (40), typescript: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────
                                                     Case Report (held-out (40), typescript)                                                      
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                            ┃ 6d   ┃ 6r2  ┃ Delta   ┃ 6r2 span rank (top 50) ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/ms.ts:55-60                       │ PASS │ PASS │ same    │ 4                      │
│ R6-typescript-02 │ past   │ excalidraw/packages/common/debug.ts:84-94                         │ PASS │ PASS │ same    │ 1                      │
│ R6-typescript-03 │ inside │ zod/packages/bench/memory/own-props.ts:21-24                      │ FAIL │ FAIL │ same    │ 17                     │
│ R6-typescript-04 │ inside │ excalidraw/packages/excalidraw/charts/charts.helpers.ts:340-343   │ PASS │ PASS │ same    │ 1                      │
│ R6-typescript-05 │ inside │ zod/packages/zod/src/v4/locales/th.ts:79-79                       │ FAIL │ FAIL │ same    │ 18                     │
│ R6-typescript-06 │ past   │ excalidraw/packages/excalidraw/animatedTrail.ts:98-106            │ FAIL │ FAIL │ same    │ 6                      │
│ R6-typescript-07 │ inside │ zod/packages/zod/src/v4/locales/nl.ts:79-79                       │ FAIL │ PASS │ FIXED ✓ │ 1                      │
│ R6-typescript-08 │ past   │ excalidraw/packages/excalidraw/renderer/staticSvgScene.ts:935-937 │ FAIL │ FAIL │ same    │ none                   │
│ R6-typescript-09 │ past   │ zod/packages/zod/src/v4/locales/ta.ts:55-62                       │ FAIL │ FAIL │ same    │ none                   │
│ R6-typescript-10 │ inside │ excalidraw/packages/element/src/embeddable.ts:218-218             │ PASS │ PASS │ same    │ 1                      │
└──────────────────┴────────┴───────────────────────────────────────────────────────────────────┴──────┴──────┴─────────┴────────────────────────┘
  6r2: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 1
                                     Scores (held-out (40), typescript): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                     
┏━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6d  │     2 / 2 / 0.400 │   1 / 2 / 0.283 │   3 / 4 / 0.342 │       5 / 7 / 7 │     1 / 2 / 0.300 │   1 / 2 / 0.283 │   2 / 4 / 0.292 │       5 / 8 / 8 │
├─────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6r2 │     3 / 3 / 0.600 │   1 / 2 / 0.283 │   4 / 5 / 0.442 │       6 / 8 / 8 │     1 / 2 / 0.300 │   1 / 2 / 0.283 │   2 / 4 / 0.292 │       5 / 8 / 8 │
└─────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6d                   span-hit@5 all  XXXXXXXX............  4/10  (40%)
  6r2                  span-hit@5 all  XXXXXXXXXX..........  5/10  (50%)
──────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), typescript): 6r2 strict span-hit@5 misses ─────────────────────────────────────────────────────────────────────────
R6-typescript-03 (6r2)  Expected: packages/bench/memory/own-props.ts:21-24 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/json-schema-processors.ts:425-474 (anonymous) read to 474, unit-hit rank 
none  Failed Reason: a hit at rank 17, below rank 5
R6-typescript-05 (6r2)  Expected: packages/zod/src/v4/locales/th.ts:79-79 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/be.ts:135-155 (anonymous) read to 155, unit-hit rank none  Failed 
Reason: a hit at rank 18, below rank 5
R6-typescript-06 (6r2)  Expected: packages/excalidraw/animatedTrail.ts:98-106 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/laserTrails.ts:82-135 (LaserTrails) read to 135, unit-hit rank 6  Failed 
Reason: a hit at rank 6, below rank 5
R6-typescript-08 (6r2)  Expected: packages/excalidraw/renderer/staticSvgScene.ts:935-937 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/hostAbstraction.test.tsx:439-488 (anonymous) read to 488, 
unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-typescript-09 (6r2)  Expected: packages/zod/src/v4/locales/ta.ts:55-62 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ckb.ts:52-96 (anonymous) read to 95, unit-hit rank none  Failed Reason:
no top-50 piece's read lines overlap the answer
──────────────────────────────────────────────────────────────────────────────────── held-out (40), tsx: 10 queries, strict span-hit@5 ─────────────────────────────────────────────────────────────────────────────────────
                                                             Case Report (held-out (40), tsx)                                                              
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                              ┃ 6d   ┃ 6r2  ┃ Delta ┃ 6r2 span rank (top 50) ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━┩
│ R6-tsx-01 │ inside │ excalidraw/excalidraw-app/components/TopErrorBoundary.tsx:63-72                     │ FAIL │ FAIL │ same  │ none                   │
│ R6-tsx-02 │ inside │ excalidraw/packages/excalidraw/tests/elementLocking.test.tsx:69-72                  │ FAIL │ FAIL │ same  │ 27                     │
│ R6-tsx-03 │ past   │ excalidraw/packages/excalidraw/tests/dragCreate.test.tsx:519-529                    │ FAIL │ FAIL │ same  │ none                   │
│ R6-tsx-04 │ past   │ excalidraw/packages/element/tests/frame.test.tsx:114-114                            │ FAIL │ FAIL │ same  │ 42                     │
│ R6-tsx-05 │ past   │ excalidraw/packages/excalidraw/tests/hostAbstraction.test.tsx:263-270               │ PASS │ PASS │ same  │ 1                      │
│ R6-tsx-06 │ past   │ excalidraw/packages/excalidraw/actions/actionProperties.test.tsx:74-84              │ PASS │ PASS │ same  │ 1                      │
│ R6-tsx-07 │ inside │ excalidraw/excalidraw-app/collab/Collab.tsx:173-176                                 │ PASS │ PASS │ same  │ 3                      │
│ R6-tsx-08 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:619-620      │ FAIL │ FAIL │ same  │ 7                      │
│ R6-tsx-09 │ inside │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:556-559              │ FAIL │ FAIL │ same  │ none                   │
│ R6-tsx-10 │ inside │ excalidraw/packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 │ FAIL │ FAIL │ same  │ none                   │
└───────────┴────────┴─────────────────────────────────────────────────────────────────────────────────────┴──────┴──────┴───────┴────────────────────────┘
  6r2: regressions (before PASS → after FAIL) 0, fixes (before FAIL → after PASS) 0
                                        Scores (held-out (40), tsx): hit@1 / hit@5 / MRR@10; recall@10 / @20 / @50                                         
┏━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm ┃ span inside (n=5) ┃ span past (n=5) ┃ span all (n=10) ┃ span recall all ┃ unit inside (n=5) ┃ unit past (n=5) ┃ unit all (n=10) ┃ unit recall all ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 6d  │     0 / 1 / 0.067 │   2 / 2 / 0.429 │   2 / 3 / 0.248 │       4 / 4 / 6 │     0 / 0 / 0.025 │   2 / 3 / 0.500 │   2 / 3 / 0.263 │       5 / 5 / 6 │
├─────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────┼─────────────────┼─────────────────┤
│ 6r2 │     0 / 1 / 0.067 │   2 / 2 / 0.429 │   2 / 3 / 0.248 │       4 / 4 / 6 │     0 / 0 / 0.022 │   2 / 3 / 0.483 │   2 / 3 / 0.253 │       5 / 5 / 6 │
└─────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────┴─────────────────┴─────────────────┘
  6d                   span-hit@5 all  XXXXXX..............  3/10  (30%)
  6r2                  span-hit@5 all  XXXXXX..............  3/10  (30%)
──────────────────────────────────────────────────────────────────────────── Failure Details (held-out (40), tsx): 6r2 strict span-hit@5 misses ────────────────────────────────────────────────────────────────────────────
R6-tsx-01 (6r2)  Expected: excalidraw-app/components/TopErrorBoundary.tsx:63-72 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionClipboard.tsx:59-107 (anonymous) read to 107, unit-hit rank
none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-02 (6r2)  Expected: packages/excalidraw/tests/elementLocking.test.tsx:69-72 in the read lines of a top-5 piece  Got: top 1 packages/element/src/dragElements.ts:155-184 (anonymous) read to 184, unit-hit rank none  
Failed Reason: a hit at rank 27, below rank 5
R6-tsx-03 (6r2)  Expected: packages/excalidraw/tests/dragCreate.test.tsx:519-529 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/regressionTests.test.tsx:852-879 (anonymous) read to 879, unit-hit
rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-04 (6r2)  Expected: packages/element/tests/frame.test.tsx:114-114 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/renderOverrides.test.tsx:387-436 (anonymous) read to 436, unit-hit rank 4 
Failed Reason: a hit at rank 42, below rank 5
R6-tsx-08 (6r2)  Expected: packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:619-620 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:499-511 
(anonymous) read to 511, unit-hit rank 6  Failed Reason: a hit at rank 7, below rank 5
R6-tsx-09 (6r2)  Expected: packages/excalidraw/components/Stats/stats.test.tsx:556-559 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/ConvertElementTypePopup.tsx:161-194 (anonymous) read to
194, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
R6-tsx-10 (6r2)  Expected: packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:152-163 
(anonymous) read to 163, unit-hit rank none  Failed Reason: no top-50 piece's read lines overlap the answer
────────────────────────────────────────────────────────────────────────────────────────────────── Totals and facts (6r2) ──────────────────────────────────────────────────────────────────────────────────────────────────
┏━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃     ┃ dev span-hit@5 run 1 / run  ┃                ┃                          ┃ held-out span-hit@5 run 1 / ┃                     ┃ held-out span              ┃                           ┃ seconds per query (not      ┃
┃ Arm ┃ 2                           ┃ dev unit-hit@5 ┃ dev span recall@10/20/50 ┃ run 2                       ┃ held-out unit-hit@5 ┃ recall@10/20/50            ┃ median top-5 tokens (dev) ┃ compared)                   ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ 6d  │ 99 / 99                     │ 104            │ 105 / 106 / 109          │ 23 / 23                     │ 23                  │ 27 / 30 / 32               │ 1989.0                    │ 6.698                       │
├─────┼─────────────────────────────┼────────────────┼──────────────────────────┼─────────────────────────────┼─────────────────────┼────────────────────────────┼───────────────────────────┼─────────────────────────────┤
│ 6r2 │ 102 / 102                   │ 105            │ 108 / 110 / 112          │ 24 / 24                     │ 23                  │ 28 / 31 / 33               │ 1989.0                    │ 8.533                       │
└─────┴─────────────────────────────┴────────────────┴──────────────────────────┴─────────────────────────────┴─────────────────────┴────────────────────────────┴───────────────────────────┴─────────────────────────────┘
  facts run 1: {'inputs': 9693, 'with_marker': 0, 'no_header': 5287, 'cut': 0, 'over_after_cut': 0, 'limit': 1024, 'model': 'jinaai/jina-reranker-v2-base-multilingual', 'revision': 
'9cfeff2df7d40d1b78e75e5e9cebec92a99813c9', 'onnx_sha256': '0ef3f7978f7bc52360864d74edc1a0e03d159af770a7767c4d5943496e616012'}
  Repeat runs: stable (run 1 = run 2, seconds and base run path excluded)
                                                                      Keep rule (QAD19, sign-test bar p < 0.05)                                                                      
┏━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┳━━━━━━━━━┓
┃ Step ┃ dev flips run 1 (step hit, base miss / reverse) ┃ dev flips run 2 ┃ net flips ┃ sign test p ┃ languages won ┃ held-out hits step / base (run 1) ┃ held-out flips ┃ verdict ┃
┡━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━╇━━━━━━━━━┩
│ 6r2  │ 3 / 0                                           │ 3 / 0           │ 3         │ 0.250000    │ 2             │ 24 / 23                           │ 1 / 0          │ dropped │
└──────┴─────────────────────────────────────────────────┴─────────────────┴───────────┴─────────────┴───────────────┴───────────────────────────────────┴────────────────┴─────────┘
╭─────────────────────────────────────────────────────────────────────────────────────────────────────── Conclusion ───────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ Verdict: 6r2: dev span-hit@5 102/120, held-out 24/40. Base 6d: 99, held-out 23. QAD19: dropped                                                                                                                           │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

╭─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ P4 round 5: strict scoring, collision-free IDs, better search strategies                                                                                                            │
│ baseline / text-splitter-snapped: strict span-hit (answer span overlaps the lines the model read) and unit-hit (piece from the answer's unit); QAD17 point IDs; one index per repo. │
│ 2 runs × 2 arms × 120 queries (4 languages × 30: 15 inside / 15 past the first 512 tokens)                                                                                          │
╰─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
  app HEAD 8626c8b64d69; queries-r5.json sha256 c7f29ed7516489f3d3ad90117903980a2e87fb5cd18306ea674224a58c1d0eb5; tokenizer sha256 d241a60d5e8f04cc; model aa8f8b060edb; rank-bm25 0.2.2; network_calls 0; gates passed for 
every arm-run
───────────────────────────────────────────────────────────────────────────── python: 30 queries, strict span-hit@5 before (baseline) / after ──────────────────────────────────────────────────────────────────────────────
                                                     Case Report (python)                                                      
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                             ┃ baseline ┃ text-splitter-snapped ┃ Delta       ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ R4-python-01 │ inside │ flask/src/flask/views.py:44-45                     │ PASS     │ PASS                  │ same        │
│ R4-python-02 │ inside │ requests/src/requests/models.py:196-197            │ PASS     │ PASS                  │ same        │
│ R4-python-03 │ inside │ flask/src/flask/json/provider.py:38-39             │ PASS     │ PASS                  │ same        │
│ R4-python-04 │ past   │ requests/docs/_themes/flask_theme_support.py:65-65 │ FAIL     │ FAIL                  │ same        │
│ R4-python-05 │ inside │ flask/src/flask/wrappers.py:33-43                  │ PASS     │ PASS                  │ same        │
│ R4-python-06 │ past   │ requests/src/requests/sessions.py:500-503          │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-python-07 │ past   │ flask/src/flask/templating.py:108-120              │ PASS     │ PASS                  │ same        │
│ R4-python-08 │ inside │ requests/src/requests/structures.py:27-36          │ PASS     │ PASS                  │ same        │
│ R4-python-09 │ past   │ flask/src/flask/blueprints.py:94-95                │ PASS     │ PASS                  │ same        │
│ R4-python-10 │ past   │ requests/src/requests/adapters.py:226-237          │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-python-11 │ inside │ flask/src/flask/ctx.py:271-273                     │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-python-12 │ inside │ requests/src/requests/adapters.py:661-663          │ FAIL     │ FAIL                  │ same        │
│ R4-python-13 │ inside │ flask/src/flask/sansio/app.py:622-628              │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-python-14 │ past   │ requests/src/requests/models.py:812-816            │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-python-15 │ past   │ flask/src/flask/sansio/scaffold.py:110-126         │ FAIL     │ FAIL                  │ same        │
│ R4-python-16 │ past   │ requests/src/requests/help.py:115-123              │ FAIL     │ FAIL                  │ same        │
│ R4-python-17 │ past   │ flask/src/flask/json/provider.py:176-179           │ PASS     │ PASS                  │ same        │
│ R4-python-18 │ past   │ requests/src/requests/auth.py:190-197              │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-python-19 │ inside │ flask/src/flask/helpers.py:440-444                 │ PASS     │ PASS                  │ same        │
│ R4-python-20 │ inside │ requests/src/requests/sessions.py:211-214          │ PASS     │ PASS                  │ same        │
│ R5-python-01 │ past   │ flask/src/flask/cli.py:191-192                     │ FAIL     │ PASS                  │ FIXED ✓     │
│ R5-python-02 │ inside │ requests/src/requests/models.py:958-959            │ FAIL     │ FAIL                  │ same        │
│ R5-python-03 │ inside │ flask/src/flask/testing.py:130-133                 │ PASS     │ PASS                  │ same        │
│ R5-python-04 │ past   │ requests/src/requests/cookies.py:89-93             │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R5-python-05 │ past   │ flask/src/flask/sansio/blueprints.py:98-102        │ PASS     │ PASS                  │ same        │
│ R5-python-06 │ past   │ requests/src/requests/adapters.py:360-363          │ FAIL     │ PASS                  │ FIXED ✓     │
│ R5-python-07 │ past   │ flask/src/flask/sessions.py:162-169                │ PASS     │ PASS                  │ same        │
│ R5-python-08 │ inside │ requests/src/requests/models.py:293-295            │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R5-python-09 │ inside │ flask/src/flask/config.py:69-73                    │ PASS     │ PASS                  │ same        │
│ R5-python-10 │ inside │ requests/tests/testserver/server.py:61-65          │ PASS     │ PASS                  │ same        │
└──────────────┴────────┴────────────────────────────────────────────────────┴──────────┴───────────────────────┴─────────────┘
  baseline              : 19/30 strict span-hit@5
  text-splitter-snapped : 21/30 strict span-hit@5
  text-splitter-snapped : regressions (before PASS → after FAIL) 4, fixes (before FAIL → after PASS) 6
                                                            Scores (python): hit@1 / hit@5 / MRR@10                                                             
┏━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┓
┃ Arm                   ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ truncation-class ┃
┡━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━┩
│ baseline              │     7 / 12 / 0.593 │    2 / 7 / 0.283 │  9 / 19 / 0.438 │     6 / 12 / 0.543 │   6 / 11 / 0.537 │ 12 / 23 / 0.540 │ 5                │
├───────────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ text-splitter-snapped │     5 / 11 / 0.506 │   6 / 10 / 0.518 │ 11 / 21 / 0.512 │     6 / 12 / 0.561 │   7 / 13 / 0.606 │ 13 / 25 / 0.583 │ 0                │
└───────────────────────┴────────────────────┴──────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴──────────────────┘
  baseline               span-hit@5 all  XXXXXXXXXXXXX.......  19/30  (63%)
  text-splitter-snapped  span-hit@5 all  XXXXXXXXXXXXXX......  21/30  (70%)
──────────────────────────────────────────────────────────────────────────────────── Failure Details (python): strict span-hit@5 misses ────────────────────────────────────────────────────────────────────────────────────
R4-python-04 (baseline)  Expected: docs/_themes/flask_theme_support.py:65-65 in the read lines of a top-5 piece  Got: top 1 src/requests/status_codes.py:116-118 read to 118, unit-hit rank 2  Failed Reason: 
truncation-class: the answer sits in a top-5 piece's lines, past what the model read
R4-python-06 (baseline)  Expected: src/requests/sessions.py:500-503 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:158-748 read to 211, unit-hit rank 2  Failed Reason: truncation-class: the 
answer sits in a top-5 piece's lines, past what the model read
R4-python-10 (baseline)  Expected: src/requests/adapters.py:226-237 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:158-748 read to 211, unit-hit rank 1  Failed Reason: truncation-class: the 
answer sits in a top-5 piece's lines, past what the model read
R4-python-12 (baseline)  Expected: src/requests/adapters.py:661-663 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:455-510 read to 510, unit-hit rank none  Failed Reason: no top-10 piece's read 
lines overlap the answer
R4-python-13 (baseline)  Expected: src/flask/sansio/app.py:622-628 in the read lines of a top-5 piece  Got: top 1 src/flask/cli.py:1060-1106 read to 1106, unit-hit rank none  Failed Reason: no top-10 piece's read lines 
overlap the answer
R4-python-14 (baseline)  Expected: src/requests/models.py:812-816 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:28-35 read to 35, unit-hit rank 10  Failed Reason: no top-10 piece's read lines 
overlap the answer
R4-python-15 (baseline)  Expected: src/flask/sansio/scaffold.py:110-126 in the read lines of a top-5 piece  Got: top 1 src/flask/sansio/app.py:869-892 read to 892, unit-hit rank none  Failed Reason: no top-10 piece's 
read lines overlap the answer
R4-python-16 (baseline)  Expected: src/requests/help.py:115-123 in the read lines of a top-5 piece  Got: top 1 src/requests/help.py:67-123 read to 114, unit-hit rank 1  Failed Reason: truncation-class: the answer sits in
a top-5 piece's lines, past what the model read
R5-python-01 (baseline)  Expected: src/flask/cli.py:191-192 in the read lines of a top-5 piece  Got: top 1 src/flask/cli.py:120-197 read to 176, unit-hit rank 1  Failed Reason: truncation-class: the answer sits in a 
top-5 piece's lines, past what the model read
R5-python-02 (baseline)  Expected: src/requests/models.py:958-959 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:138-139 read to 139, unit-hit rank none  Failed Reason: no top-10 piece's read 
lines overlap the answer
R5-python-06 (baseline)  Expected: src/requests/adapters.py:360-363 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:78-79 read to 79, unit-hit rank 6  Failed Reason: no top-10 piece's read lines
overlap the answer
R4-python-04 (text-splitter-snapped)  Expected: docs/_themes/flask_theme_support.py:65-65 in the read lines of a top-5 piece  Got: top 1 docs/_themes/flask_theme_support.py:11-44 read to 44, unit-hit rank 1  Failed 
Reason: a hit, but below rank 5
R4-python-11 (text-splitter-snapped)  Expected: src/flask/ctx.py:271-273 in the read lines of a top-5 piece  Got: top 1 src/flask/sansio/app.py:828-856 read to 856, unit-hit rank 5  Failed Reason: a hit, but below rank 5
R4-python-12 (text-splitter-snapped)  Expected: src/requests/adapters.py:661-663 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:455-510 read to 510, unit-hit rank none  Failed Reason: no top-10 
piece's read lines overlap the answer
R4-python-15 (text-splitter-snapped)  Expected: src/flask/sansio/scaffold.py:110-126 in the read lines of a top-5 piece  Got: top 1 src/flask/sansio/app.py:869-892 read to 892, unit-hit rank 5  Failed Reason: no top-10 
piece's read lines overlap the answer
R4-python-16 (text-splitter-snapped)  Expected: src/requests/help.py:115-123 in the read lines of a top-5 piece  Got: top 1 src/requests/help.py:68-108 read to 108, unit-hit rank 1  Failed Reason: a hit, but below rank 5
R4-python-18 (text-splitter-snapped)  Expected: src/requests/auth.py:190-197 in the read lines of a top-5 piece  Got: top 1 src/requests/auth.py:125-157 read to 157, unit-hit rank 1  Failed Reason: a hit, but below rank 
5
R5-python-02 (text-splitter-snapped)  Expected: src/requests/models.py:958-959 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:138-139 read to 139, unit-hit rank none  Failed Reason: no top-10 
piece's read lines overlap the answer
R5-python-04 (text-splitter-snapped)  Expected: src/requests/cookies.py:89-93 in the read lines of a top-5 piece  Got: top 1 src/requests/cookies.py:32-86 read to 86, unit-hit rank 1  Failed Reason: a hit, but below rank
5
R5-python-08 (text-splitter-snapped)  Expected: src/requests/models.py:293-295 in the read lines of a top-5 piece  Got: top 1 src/requests/models.py:186-221 read to 221, unit-hit rank 8  Failed Reason: a hit, but below 
rank 5
─────────────────────────────────────────────────────────────────────────── javascript: 30 queries, strict span-hit@5 before (baseline) / after ────────────────────────────────────────────────────────────────────────────
                                                         Case Report (javascript)                                                         
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                    ┃ baseline ┃ text-splitter-snapped ┃ Delta       ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ R4-javascript-01 │ past   │ chartjs/src/scales/scale.time.js:273-277                  │ PASS     │ PASS                  │ same        │
│ R4-javascript-02 │ inside │ excalidraw/scripts/release.js:53-59                       │ PASS     │ PASS                  │ same        │
│ R4-javascript-03 │ inside │ chartjs/src/core/core.scale.js:174-177                    │ FAIL     │ FAIL                  │ same        │
│ R4-javascript-04 │ past   │ excalidraw/scripts/woff2/woff2-vite-plugins.js:77-92      │ FAIL     │ FAIL                  │ same        │
│ R4-javascript-05 │ past   │ chartjs/src/scales/scale.timeseries.js:92-98              │ PASS     │ PASS                  │ same        │
│ R4-javascript-06 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:156-159 │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:352-357          │ PASS     │ PASS                  │ same        │
│ R4-javascript-08 │ inside │ excalidraw/scripts/woff2/woff2-vite-plugins.js:16-18      │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-javascript-09 │ past   │ chartjs/src/plugins/plugin.tooltip.js:926-932             │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-javascript-10 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:84-91   │ PASS     │ PASS                  │ same        │
│ R4-javascript-11 │ inside │ chartjs/src/controllers/controller.bar.js:579-587         │ PASS     │ PASS                  │ same        │
│ R4-javascript-12 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:103-111 │ PASS     │ PASS                  │ same        │
│ R4-javascript-13 │ inside │ chartjs/src/core/core.controller.js:126-132               │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-javascript-14 │ inside │ chartjs/src/elements/element.bar.js:148-154               │ PASS     │ PASS                  │ same        │
│ R4-javascript-15 │ inside │ chartjs/src/plugins/plugin.decimation.js:220-234          │ PASS     │ PASS                  │ same        │
│ R4-javascript-16 │ inside │ chartjs/src/core/core.scale.js:185-197                    │ FAIL     │ FAIL                  │ same        │
│ R4-javascript-17 │ past   │ chartjs/src/core/core.layouts.js:392-403                  │ FAIL     │ FAIL                  │ same        │
│ R4-javascript-18 │ past   │ chartjs/src/controllers/controller.doughnut.js:100-118    │ FAIL     │ FAIL                  │ same        │
│ R4-javascript-19 │ inside │ chartjs/src/core/core.controller.js:136-137               │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-javascript-20 │ past   │ chartjs/src/elements/element.line.js:333-342              │ FAIL     │ FAIL                  │ same        │
│ R5-javascript-01 │ inside │ chartjs/src/plugins/plugin.tooltip.js:811-814             │ PASS     │ PASS                  │ same        │
│ R5-javascript-02 │ past   │ chartjs/src/plugins/plugin.decimation.js:276-277          │ FAIL     │ PASS                  │ FIXED ✓     │
│ R5-javascript-03 │ past   │ chartjs/src/plugins/plugin.decimation.js:137-142          │ FAIL     │ PASS                  │ FIXED ✓     │
│ R5-javascript-04 │ inside │ chartjs/src/core/core.animation.js:67-72                  │ PASS     │ PASS                  │ same        │
│ R5-javascript-05 │ inside │ chartjs/src/plugins/plugin.legend.js:305-308              │ FAIL     │ PASS                  │ FIXED ✓     │
│ R5-javascript-06 │ past   │ chartjs/src/core/core.controller.js:376-379               │ PASS     │ PASS                  │ same        │
│ R5-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:79-84            │ PASS     │ PASS                  │ same        │
│ R5-javascript-08 │ past   │ chartjs/src/plugins/plugin.tooltip.js:536-543             │ FAIL     │ FAIL                  │ same        │
│ R5-javascript-09 │ past   │ chartjs/src/core/core.scale.js:680-682                    │ FAIL     │ FAIL                  │ same        │
│ R5-javascript-10 │ inside │ chartjs/src/core/core.scale.js:710-717                    │ PASS     │ PASS                  │ same        │
└──────────────────┴────────┴───────────────────────────────────────────────────────────┴──────────┴───────────────────────┴─────────────┘
  baseline              : 17/30 strict span-hit@5
  text-splitter-snapped : 19/30 strict span-hit@5
  text-splitter-snapped : regressions (before PASS → after FAIL) 3, fixes (before FAIL → after PASS) 5
                                                          Scores (javascript): hit@1 / hit@5 / MRR@10                                                           
┏━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┓
┃ Arm                   ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ truncation-class ┃
┡━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━┩
│ baseline              │     6 / 12 / 0.549 │    3 / 5 / 0.248 │  9 / 17 / 0.398 │     5 / 11 / 0.502 │    4 / 9 / 0.425 │  9 / 20 / 0.463 │ 5                │
├───────────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ text-splitter-snapped │     7 / 10 / 0.539 │    4 / 9 / 0.440 │ 11 / 19 / 0.489 │     4 / 10 / 0.439 │   4 / 11 / 0.506 │  8 / 21 / 0.472 │ 0                │
└───────────────────────┴────────────────────┴──────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴──────────────────┘
  baseline               span-hit@5 all  XXXXXXXXXXX.........  17/30  (56%)
  text-splitter-snapped  span-hit@5 all  XXXXXXXXXXXXX.......  19/30  (63%)
────────────────────────────────────────────────────────────────────────────────── Failure Details (javascript): strict span-hit@5 misses ──────────────────────────────────────────────────────────────────────────────────
R4-javascript-03 (baseline)  Expected: src/core/core.scale.js:174-177 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:308-310 read to 310, unit-hit rank none  Failed Reason: no top-10 piece's 
read lines overlap the answer
R4-javascript-04 (baseline)  Expected: scripts/woff2/woff2-vite-plugins.js:77-92 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/fonts/Fonts.ts:312-328 read to 328, unit-hit rank none  Failed Reason: 
no top-10 piece's read lines overlap the answer
R4-javascript-06 (baseline)  Expected: scripts/woff2/woff2-esbuild-plugins.js:156-159 in the read lines of a top-5 piece  Got: top 1 scripts/woff2/woff2-esbuild-plugins.js:95-249 read to 151, unit-hit rank 1  Failed 
Reason: truncation-class: the answer sits in a top-5 piece's lines, past what the model read
R4-javascript-09 (baseline)  Expected: src/plugins/plugin.tooltip.js:926-932 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.tooltip.js:148-221 read to 188, unit-hit rank 8  Failed Reason: no top-10 
piece's read lines overlap the answer
R4-javascript-16 (baseline)  Expected: src/core/core.scale.js:185-197 in the read lines of a top-5 piece  Got: top 1 test/fixtures/core.scale/crossAlignment/cross-align-left-far-clipped.js:18-20 read to 20, unit-hit rank
none  Failed Reason: no top-10 piece's read lines overlap the answer
R4-javascript-17 (baseline)  Expected: src/core/core.layouts.js:392-403 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.legend.js:173-186 read to 186, unit-hit rank none  Failed Reason: no top-10 
piece's read lines overlap the answer
R4-javascript-18 (baseline)  Expected: src/controllers/controller.doughnut.js:100-118 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.legend.js:41-553 read to 109, unit-hit rank 2  Failed Reason: 
truncation-class: the answer sits in a top-5 piece's lines, past what the model read
R4-javascript-20 (baseline)  Expected: src/elements/element.line.js:333-342 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.curve.ts:9-9 read to 9, unit-hit rank none  Failed Reason: a hit, but below 
rank 5
R5-javascript-02 (baseline)  Expected: src/plugins/plugin.decimation.js:276-277 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:904-904 read to 904, unit-hit rank 2  Failed Reason: 
truncation-class: the answer sits in a top-5 piece's lines, past what the model read
R5-javascript-03 (baseline)  Expected: src/plugins/plugin.decimation.js:137-142 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.decimation.js:82-154 read to 123, unit-hit rank 1  Failed Reason: 
truncation-class: the answer sits in a top-5 piece's lines, past what the model read
R5-javascript-05 (baseline)  Expected: src/plugins/plugin.legend.js:305-308 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.legend.js:394-435 read to 431, unit-hit rank none  Failed Reason: no top-10 
piece's read lines overlap the answer
R5-javascript-08 (baseline)  Expected: src/plugins/plugin.tooltip.js:536-543 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.tooltip.js:699-754 read to 753, unit-hit rank 3  Failed Reason: 
truncation-class: the answer sits in a top-5 piece's lines, past what the model read
R5-javascript-09 (baseline)  Expected: src/core/core.scale.js:680-682 in the read lines of a top-5 piece  Got: top 1 test/fixtures/core.scale/crossAlignment/cross-align-left-far-clipped.js:18-20 read to 20, unit-hit rank
10  Failed Reason: no top-10 piece's read lines overlap the answer
R4-javascript-03 (text-splitter-snapped)  Expected: src/core/core.scale.js:174-177 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:308-310 read to 310, unit-hit rank none  Failed Reason: no 
top-10 piece's read lines overlap the answer
R4-javascript-04 (text-splitter-snapped)  Expected: scripts/woff2/woff2-vite-plugins.js:77-92 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/fonts/Fonts.ts:312-328 read to 328, unit-hit rank 8  Failed
Reason: a hit, but below rank 5
R4-javascript-08 (text-splitter-snapped)  Expected: scripts/woff2/woff2-vite-plugins.js:16-18 in the read lines of a top-5 piece  Got: top 1 scripts/woff2/woff2-esbuild-plugins.js:23-35 read to 35, unit-hit rank none  
Failed Reason: no top-10 piece's read lines overlap the answer
R4-javascript-13 (text-splitter-snapped)  Expected: src/core/core.controller.js:126-132 in the read lines of a top-5 piece  Got: top 1 test/specs/helpers.canvas.tests.js:24-33 read to 33, unit-hit rank none  Failed 
Reason: no top-10 piece's read lines overlap the answer
R4-javascript-16 (text-splitter-snapped)  Expected: src/core/core.scale.js:185-197 in the read lines of a top-5 piece  Got: top 1 test/fixtures/core.scale/crossAlignment/cross-align-left-far-clipped.js:18-20 read to 20, 
unit-hit rank none  Failed Reason: no top-10 piece's read lines overlap the answer
R4-javascript-17 (text-splitter-snapped)  Expected: src/core/core.layouts.js:392-403 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.legend.js:173-186 read to 186, unit-hit rank none  Failed Reason: no 
top-10 piece's read lines overlap the answer
R4-javascript-18 (text-splitter-snapped)  Expected: src/controllers/controller.doughnut.js:100-118 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.legend.js:41-104 read to 104, unit-hit rank 2  Failed 
Reason: no top-10 piece's read lines overlap the answer
R4-javascript-19 (text-splitter-snapped)  Expected: src/core/core.controller.js:136-137 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:622-634 read to 634, unit-hit rank none  Failed Reason: 
no top-10 piece's read lines overlap the answer
R4-javascript-20 (text-splitter-snapped)  Expected: src/elements/element.line.js:333-342 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.curve.ts:9-9 read to 9, unit-hit rank none  Failed Reason: a 
hit, but below rank 5
R5-javascript-08 (text-splitter-snapped)  Expected: src/plugins/plugin.tooltip.js:536-543 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.tooltip.js:191-221 read to 221, unit-hit rank 2  Failed Reason: 
no top-10 piece's read lines overlap the answer
R5-javascript-09 (text-splitter-snapped)  Expected: src/core/core.scale.js:680-682 in the read lines of a top-5 piece  Got: top 1 test/fixtures/core.scale/crossAlignment/cross-align-left-far-clipped.js:18-20 read to 20, 
unit-hit rank 8  Failed Reason: a hit, but below rank 5
─────────────────────────────────────────────────────────────────────────── typescript: 30 queries, strict span-hit@5 before (baseline) / after ────────────────────────────────────────────────────────────────────────────
                                                             Case Report (typescript)                                                              
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                             ┃ baseline ┃ text-splitter-snapped ┃ Delta       ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ R4-typescript-01 │ past   │ chartjs/src/helpers/helpers.config.ts:98-106                       │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-typescript-02 │ inside │ excalidraw/packages/excalidraw/components/App.duplicate.ts:292-304 │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-typescript-03 │ inside │ zod/packages/tsc/generate.ts:66-67                                 │ PASS     │ PASS                  │ same        │
│ R4-typescript-04 │ inside │ chartjs/src/helpers/helpers.config.ts:138-145                      │ PASS     │ PASS                  │ same        │
│ R4-typescript-05 │ past   │ excalidraw/packages/element/src/dragElements.ts:99-104             │ FAIL     │ FAIL                  │ same        │
│ R4-typescript-06 │ inside │ zod/packages/zod/src/v4/core/registries.ts:37-41                   │ FAIL     │ FAIL                  │ same        │
│ R4-typescript-07 │ past   │ chartjs/src/elements/element.arc.ts:448-464                        │ PASS     │ PASS                  │ same        │
│ R4-typescript-08 │ inside │ excalidraw/packages/element/src/transform.ts:692-701               │ PASS     │ PASS                  │ same        │
│ R4-typescript-09 │ past   │ zod/packages/bench/init.ts:15-19                                   │ FAIL     │ FAIL                  │ same        │
│ R4-typescript-10 │ past   │ chartjs/src/helpers/helpers.canvas.ts:237-243                      │ FAIL     │ FAIL                  │ same        │
│ R4-typescript-11 │ past   │ excalidraw/packages/excalidraw/components/App.flowchart.ts:165-165 │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-typescript-12 │ inside │ zod/packages/zod/src/v4/locales/sv.ts:6-12                         │ PASS     │ PASS                  │ same        │
│ R4-typescript-13 │ past   │ chartjs/src/core/core.adapters.ts:57-62                            │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-typescript-14 │ past   │ excalidraw/packages/element/src/arrows/focus.ts:499-501            │ PASS     │ PASS                  │ same        │
│ R4-typescript-15 │ inside │ zod/packages/zod/src/v4/core/json-schema-processors.ts:430-437     │ PASS     │ PASS                  │ same        │
│ R4-typescript-16 │ past   │ chartjs/src/elements/element.arc.ts:183-189                        │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-typescript-17 │ inside │ excalidraw/packages/excalidraw/scene/export.ts:367-377             │ PASS     │ PASS                  │ same        │
│ R4-typescript-18 │ inside │ zod/packages/zod/src/v4/locales/km.ts:6-12                         │ FAIL     │ FAIL                  │ same        │
│ R4-typescript-19 │ past   │ chartjs/src/helpers/helpers.extras.ts:129-131                      │ FAIL     │ FAIL                  │ same        │
│ R4-typescript-20 │ inside │ excalidraw/packages/excalidraw/snapping.ts:932-940                 │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R5-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/eo.ts:70-72                        │ FAIL     │ FAIL                  │ same        │
│ R5-typescript-02 │ inside │ chartjs/src/elements/element.arc.ts:17-21                          │ PASS     │ PASS                  │ same        │
│ R5-typescript-03 │ inside │ excalidraw/packages/excalidraw/components/App.wheel.ts:43-50       │ PASS     │ PASS                  │ same        │
│ R5-typescript-04 │ inside │ zod/packages/zod/src/v4/locales/ja.ts:6-12                         │ PASS     │ PASS                  │ same        │
│ R5-typescript-05 │ past   │ excalidraw/packages/element/src/duplicate.ts:559-564               │ FAIL     │ FAIL                  │ same        │
│ R5-typescript-06 │ inside │ excalidraw/packages/excalidraw/components/App.selection.ts:568-573 │ FAIL     │ FAIL                  │ same        │
│ R5-typescript-07 │ past   │ zod/packages/zod/src/v4/locales/gu.ts:105-109                      │ FAIL     │ FAIL                  │ same        │
│ R5-typescript-08 │ inside │ chartjs/src/elements/element.point.ts:62-65                        │ FAIL     │ FAIL                  │ same        │
│ R5-typescript-09 │ past   │ excalidraw/packages/excalidraw/actions/actionStyles.ts:162-170     │ FAIL     │ FAIL                  │ same        │
│ R5-typescript-10 │ past   │ zod/packages/zod/src/v4/locales/fr.ts:69-69                        │ FAIL     │ FAIL                  │ same        │
└──────────────────┴────────┴────────────────────────────────────────────────────────────────────┴──────────┴───────────────────────┴─────────────┘
  baseline              : 12/30 strict span-hit@5
  text-splitter-snapped : 16/30 strict span-hit@5
  text-splitter-snapped : regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 5
                                                          Scores (typescript): hit@1 / hit@5 / MRR@10                                                           
┏━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┓
┃ Arm                   ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ truncation-class ┃
┡━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━┩
│ baseline              │     6 / 10 / 0.499 │    0 / 2 / 0.056 │  6 / 12 / 0.277 │     5 / 10 / 0.454 │    4 / 8 / 0.376 │  9 / 18 / 0.415 │ 7                │
├───────────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ text-splitter-snapped │     4 / 10 / 0.401 │    2 / 6 / 0.217 │  6 / 16 / 0.309 │     3 / 10 / 0.353 │    3 / 6 / 0.298 │  6 / 16 / 0.326 │ 0                │
└───────────────────────┴────────────────────┴──────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴──────────────────┘
  baseline               span-hit@5 all  XXXXXXXX............  12/30  (40%)
  text-splitter-snapped  span-hit@5 all  XXXXXXXXXXX.........  16/30  (53%)
────────────────────────────────────────────────────────────────────────────────── Failure Details (typescript): strict span-hit@5 misses ──────────────────────────────────────────────────────────────────────────────────
R4-typescript-01 (baseline)  Expected: src/helpers/helpers.config.ts:98-106 in the read lines of a top-5 piece  Got: top 1 src/core/core.config.js:383-400 read to 400, unit-hit rank 9  Failed Reason: no top-10 piece's 
read lines overlap the answer
R4-typescript-02 (baseline)  Expected: packages/excalidraw/components/App.duplicate.ts:292-304 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionDuplicateSelection.tsx:38-117 read to 111, 
unit-hit rank none  Failed Reason: no top-10 piece's read lines overlap the answer
R4-typescript-05 (baseline)  Expected: packages/element/src/dragElements.ts:99-104 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.duplicate.ts:368-545 read to 421, unit-hit rank 3  
Failed Reason: truncation-class: the answer sits in a top-5 piece's lines, past what the model read
R4-typescript-06 (baseline)  Expected: packages/zod/src/v4/core/registries.ts:37-41 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:332-363 read to 362, unit-hit rank 6  Failed 
Reason: a hit, but below rank 5
R4-typescript-09 (baseline)  Expected: packages/bench/init.ts:15-19 in the read lines of a top-5 piece  Got: top 1 packages/bench/metabench.ts:219-223 read to 223, unit-hit rank none  Failed Reason: no top-10 piece's 
read lines overlap the answer
R4-typescript-10 (baseline)  Expected: src/helpers/helpers.canvas.ts:237-243 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.canvas.ts:149-154 read to 154, unit-hit rank 2  Failed Reason: 
truncation-class: the answer sits in a top-5 piece's lines, past what the model read
R4-typescript-11 (baseline)  Expected: packages/excalidraw/components/App.flowchart.ts:165-165 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.flowchart.ts:97-166 read to 162, unit-hit 
rank 1  Failed Reason: truncation-class: the answer sits in a top-5 piece's lines, past what the model read
R4-typescript-13 (baseline)  Expected: src/core/core.adapters.ts:57-62 in the read lines of a top-5 piece  Got: top 1 src/core/core.adapters.ts:12-63 read to 53, unit-hit rank 1  Failed Reason: truncation-class: the 
answer sits in a top-5 piece's lines, past what the model read
R4-typescript-16 (baseline)  Expected: src/elements/element.arc.ts:183-189 in the read lines of a top-5 piece  Got: top 1 src/controllers/controller.doughnut.js:37-402 read to 99, unit-hit rank 9  Failed Reason: no 
top-10 piece's read lines overlap the answer
R4-typescript-18 (baseline)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ta.ts:5-117 read to 50, unit-hit rank none  Failed Reason: no 
top-10 piece's read lines overlap the answer
R4-typescript-19 (baseline)  Expected: src/helpers/helpers.extras.ts:129-131 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.extras.ts:88-136 read to 126, unit-hit rank 1  Failed Reason: 
truncation-class: the answer sits in a top-5 piece's lines, past what the model read
R5-typescript-01 (baseline)  Expected: packages/zod/src/v4/locales/eo.ts:70-72 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/el.ts:61-117 read to 84, unit-hit rank none  Failed Reason: no 
top-10 piece's read lines overlap the answer
R5-typescript-05 (baseline)  Expected: packages/element/src/duplicate.ts:559-564 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/onDuplicate.test.tsx:570-816 read to 621, unit-hit rank 4  Failed 
Reason: truncation-class: the answer sits in a top-5 piece's lines, past what the model read
R5-typescript-06 (baseline)  Expected: packages/excalidraw/components/App.selection.ts:568-573 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.selection.ts:514-520 read to 520, unit-hit 
rank none  Failed Reason: no top-10 piece's read lines overlap the answer
R5-typescript-07 (baseline)  Expected: packages/zod/src/v4/locales/gu.ts:105-109 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v3/ZodError.ts:63-66 read to 66, unit-hit rank none  Failed Reason: no 
top-10 piece's read lines overlap the answer
R5-typescript-08 (baseline)  Expected: src/elements/element.point.ts:62-65 in the read lines of a top-5 piece  Got: top 1 src/elements/element.bar.js:203-205 read to 205, unit-hit rank none  Failed Reason: a hit, but 
below rank 5
R5-typescript-09 (baseline)  Expected: packages/excalidraw/actions/actionStyles.ts:162-170 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionStyles.ts:89-249 read to 129, unit-hit rank 1  
Failed Reason: truncation-class: the answer sits in a top-5 piece's lines, past what the model read
R5-typescript-10 (baseline)  Expected: packages/zod/src/v4/locales/fr.ts:69-69 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/errors.ts:530-543 read to 543, unit-hit rank none  Failed Reason: no 
top-10 piece's read lines overlap the answer
R4-typescript-05 (text-splitter-snapped)  Expected: packages/element/src/dragElements.ts:99-104 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.duplicate.ts:343-368 read to 368, unit-hit
rank none  Failed Reason: no top-10 piece's read lines overlap the answer
R4-typescript-06 (text-splitter-snapped)  Expected: packages/zod/src/v4/core/registries.ts:37-41 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:692-717 read to 717, unit-hit 
rank none  Failed Reason: no top-10 piece's read lines overlap the answer
R4-typescript-09 (text-splitter-snapped)  Expected: packages/bench/init.ts:15-19 in the read lines of a top-5 piece  Got: top 1 packages/bench/metabench.ts:219-223 read to 223, unit-hit rank none  Failed Reason: no 
top-10 piece's read lines overlap the answer
R4-typescript-10 (text-splitter-snapped)  Expected: src/helpers/helpers.canvas.ts:237-243 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.canvas.ts:149-154 read to 154, unit-hit rank 7  Failed Reason: 
no top-10 piece's read lines overlap the answer
R4-typescript-18 (text-splitter-snapped)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/vi.ts:5-55 read to 51, unit-hit rank none  Failed 
Reason: no top-10 piece's read lines overlap the answer
R4-typescript-19 (text-splitter-snapped)  Expected: src/helpers/helpers.extras.ts:129-131 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.decimation.js:176-195 read to 195, unit-hit rank 2  Failed 
Reason: no top-10 piece's read lines overlap the answer
R4-typescript-20 (text-splitter-snapped)  Expected: packages/excalidraw/snapping.ts:932-940 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/snapping.ts:698-771 read to 771, unit-hit rank 7  Failed 
Reason: a hit, but below rank 5
R5-typescript-01 (text-splitter-snapped)  Expected: packages/zod/src/v4/locales/eo.ts:70-72 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/util.ts:97-99 read to 99, unit-hit rank none  Failed 
Reason: no top-10 piece's read lines overlap the answer
R5-typescript-05 (text-splitter-snapped)  Expected: packages/element/src/duplicate.ts:559-564 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/onDuplicate.test.tsx:643-687 read to 687, unit-hit 
rank none  Failed Reason: no top-10 piece's read lines overlap the answer
R5-typescript-06 (text-splitter-snapped)  Expected: packages/excalidraw/components/App.selection.ts:568-573 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.selection.ts:514-520 read to 
520, unit-hit rank 10  Failed Reason: a hit, but below rank 5
R5-typescript-07 (text-splitter-snapped)  Expected: packages/zod/src/v4/locales/gu.ts:105-109 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v3/ZodError.ts:63-66 read to 66, unit-hit rank none  Failed 
Reason: no top-10 piece's read lines overlap the answer
R5-typescript-08 (text-splitter-snapped)  Expected: src/elements/element.point.ts:62-65 in the read lines of a top-5 piece  Got: top 1 src/elements/element.bar.js:203-205 read to 205, unit-hit rank none  Failed Reason: a
hit, but below rank 5
R5-typescript-09 (text-splitter-snapped)  Expected: packages/excalidraw/actions/actionStyles.ts:162-170 in the read lines of a top-5 piece  Got: top 1 packages/element/src/transform.ts:296-343 read to 343, unit-hit rank 
none  Failed Reason: no top-10 piece's read lines overlap the answer
R5-typescript-10 (text-splitter-snapped)  Expected: packages/zod/src/v4/locales/fr.ts:69-69 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:5-29 read to 29, unit-hit rank none  Failed 
Reason: no top-10 piece's read lines overlap the answer
─────────────────────────────────────────────────────────────────────────────── tsx: 30 queries, strict span-hit@5 before (baseline) / after ───────────────────────────────────────────────────────────────────────────────
                                                                   Case Report (tsx)                                                                    
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                         ┃ baseline ┃ text-splitter-snapped ┃ Delta       ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ R4-tsx-01 │ past   │ excalidraw/packages/excalidraw/tests/pixelSnap.test.tsx:248-254                │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-tsx-02 │ past   │ zod/packages/docs/components/platinum.tsx:41-47                                │ PASS     │ PASS                  │ same        │
│ R4-tsx-03 │ past   │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:224-237         │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-tsx-04 │ inside │ zod/packages/docs/components/github-star-pill.tsx:4-6                          │ FAIL     │ FAIL                  │ same        │
│ R4-tsx-05 │ inside │ excalidraw/packages/excalidraw/tests/fitToContent.test.tsx:276-280             │ PASS     │ PASS                  │ same        │
│ R4-tsx-06 │ inside │ zod/packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32                         │ FAIL     │ FAIL                  │ same        │
│ R4-tsx-07 │ past   │ excalidraw/packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109  │ FAIL     │ FAIL                  │ same        │
│ R4-tsx-08 │ past   │ zod/packages/docs/app/og.png/route.tsx:81-89                                   │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-tsx-09 │ inside │ excalidraw/packages/excalidraw/tests/flip.test.tsx:860-872                     │ FAIL     │ FAIL                  │ same        │
│ R4-tsx-10 │ inside │ zod/packages/docs/app/blog//page.tsx:45-50                                     │ FAIL     │ FAIL                  │ same        │
│ R4-tsx-11 │ inside │ excalidraw/packages/excalidraw/tests/onDuplicate.test.tsx:154-162              │ PASS     │ PASS                  │ same        │
│ R4-tsx-12 │ inside │ zod/packages/docs/components/silver.tsx:29-34                                  │ PASS     │ PASS                  │ same        │
│ R4-tsx-13 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 │ PASS     │ PASS                  │ same        │
│ R4-tsx-14 │ past   │ zod/packages/docs/components/blog-toc.tsx:76-78                                │ FAIL     │ FAIL                  │ same        │
│ R4-tsx-15 │ past   │ excalidraw/packages/element/tests/resize.test.tsx:1349-1355                    │ FAIL     │ FAIL                  │ same        │
│ R4-tsx-16 │ inside │ zod/packages/docs/app/blog/page.tsx:8-10                                       │ PASS     │ PASS                  │ same        │
│ R4-tsx-17 │ past   │ excalidraw/packages/excalidraw/tests/search.test.tsx:89-94                     │ FAIL     │ FAIL                  │ same        │
│ R4-tsx-18 │ inside │ zod/packages/docs/components/blog-toc.tsx:50-53                                │ PASS     │ PASS                  │ same        │
│ R4-tsx-19 │ past   │ excalidraw/excalidraw-app/ExcalidrawPlusIframeExport.tsx:147-150               │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-tsx-20 │ inside │ zod/packages/docs/components/bronze.tsx:3-8                                    │ PASS     │ PASS                  │ same        │
│ R5-tsx-01 │ past   │ excalidraw/packages/excalidraw/actions/actionDeleteSelected.tsx:311-316        │ FAIL     │ FAIL                  │ same        │
│ R5-tsx-02 │ past   │ zod/packages/docs/components/gold.tsx:46-53                                    │ PASS     │ PASS                  │ same        │
│ R5-tsx-03 │ inside │ excalidraw/packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159      │ FAIL     │ PASS                  │ FIXED ✓     │
│ R5-tsx-04 │ past   │ excalidraw/packages/excalidraw/tests/excalidraw.test.tsx:476-488               │ FAIL     │ PASS                  │ FIXED ✓     │
│ R5-tsx-05 │ past   │ excalidraw/packages/excalidraw/components/Sidebar/Sidebar.test.tsx:128-139     │ PASS     │ PASS                  │ same        │
│ R5-tsx-06 │ inside │ excalidraw/packages/excalidraw/components/FilledButton.tsx:61-65               │ PASS     │ PASS                  │ same        │
│ R5-tsx-07 │ inside │ excalidraw/packages/excalidraw/tests/stickyNotes.test.tsx:804-809              │ PASS     │ PASS                  │ same        │
│ R5-tsx-08 │ inside │ excalidraw/excalidraw-app/share/ShareDialog.tsx:202-205                        │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R5-tsx-09 │ past   │ excalidraw/packages/excalidraw/actions/actionFlip.test.tsx:156-158             │ FAIL     │ FAIL                  │ same        │
│ R5-tsx-10 │ inside │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:661-664 │ PASS     │ PASS                  │ same        │
└───────────┴────────┴────────────────────────────────────────────────────────────────────────────────┴──────────┴───────────────────────┴─────────────┘
  baseline              : 14/30 strict span-hit@5
  text-splitter-snapped : 19/30 strict span-hit@5
  text-splitter-snapped : regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 6
                                                              Scores (tsx): hit@1 / hit@5 / MRR@10                                                              
┏━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┓
┃ Arm                   ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ truncation-class ┃
┡━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━┩
│ baseline              │     4 / 10 / 0.455 │    1 / 4 / 0.149 │  5 / 14 / 0.302 │     3 / 10 / 0.422 │    3 / 4 / 0.263 │  6 / 14 / 0.343 │ 4                │
├───────────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ text-splitter-snapped │     6 / 10 / 0.536 │    1 / 9 / 0.270 │  7 / 19 / 0.403 │     6 / 11 / 0.573 │   4 / 13 / 0.507 │ 10 / 24 / 0.540 │ 0                │
└───────────────────────┴────────────────────┴──────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴──────────────────┘
  baseline               span-hit@5 all  XXXXXXXXX...........  14/30  (46%)
  text-splitter-snapped  span-hit@5 all  XXXXXXXXXXXXX.......  19/30  (63%)
───────────────────────────────────────────────────────────────────────────────────── Failure Details (tsx): strict span-hit@5 misses ──────────────────────────────────────────────────────────────────────────────────────
R4-tsx-01 (baseline)  Expected: packages/excalidraw/tests/pixelSnap.test.tsx:248-254 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/pixelSnap.test.tsx:196-255 read to 242, unit-hit rank 1  
Failed Reason: truncation-class: the answer sits in a top-5 piece's lines, past what the model read
R4-tsx-03 (baseline)  Expected: packages/excalidraw/components/Stats/stats.test.tsx:224-237 in the read lines of a top-5 piece  Got: top 1 packages/element/src/textMeasurements.ts:140-142 read to 142, unit-hit rank none 
Failed Reason: no top-10 piece's read lines overlap the answer
R4-tsx-04 (baseline)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/github-star-pill.tsx:28-50 read to 50, unit-hit rank 8  Failed 
Reason: a hit, but below rank 5
R4-tsx-06 (baseline)  Expected: packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/heading.tsx:12-48 read to 48, unit-hit rank none  Failed Reason: 
no top-10 piece's read lines overlap the answer
R4-tsx-07 (baseline)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/Chat/useChatAgent.ts:22-35 read 
to 35, unit-hit rank none  Failed Reason: no top-10 piece's read lines overlap the answer
R4-tsx-08 (baseline)  Expected: packages/docs/app/og.png/route.tsx:81-89 in the read lines of a top-5 piece  Got: top 1 packages/docs/app/layout.tsx:16-53 read to 53, unit-hit rank none  Failed Reason: no top-10 piece's 
read lines overlap the answer
R4-tsx-09 (baseline)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/flip.test.tsx:419-550 read to 461, unit-hit rank none  Failed 
Reason: no top-10 piece's read lines overlap the answer
R4-tsx-10 (baseline)  Expected: packages/docs/app/blog//page.tsx:45-50 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/blog-toc.tsx:25-134 read to 58, unit-hit rank none  Failed Reason: no top-10 
piece's read lines overlap the answer
R4-tsx-14 (baseline)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/scroller.tsx:23-28 read to 28, unit-hit rank 3  Failed Reason: 
truncation-class: the answer sits in a top-5 piece's lines, past what the model read
R4-tsx-15 (baseline)  Expected: packages/element/tests/resize.test.tsx:1349-1355 in the read lines of a top-5 piece  Got: top 1 packages/element/src/transform.ts:641-678 read to 678, unit-hit rank none  Failed Reason: 
truncation-class: the answer sits in a top-5 piece's lines, past what the model read
R4-tsx-17 (baseline)  Expected: packages/excalidraw/tests/search.test.tsx:89-94 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/search.test.tsx:33-197 read to 78, unit-hit rank 1  Failed Reason: 
truncation-class: the answer sits in a top-5 piece's lines, past what the model read
R4-tsx-19 (baseline)  Expected: excalidraw-app/ExcalidrawPlusIframeExport.tsx:147-150 in the read lines of a top-5 piece  Got: top 1 excalidraw-app/ExcalidrawPlusIframeExport.tsx:157-203 read to 203, unit-hit rank none  
Failed Reason: no top-10 piece's read lines overlap the answer
R5-tsx-01 (baseline)  Expected: packages/excalidraw/actions/actionDeleteSelected.tsx:311-316 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.selection.ts:498-504 read to 504, unit-hit 
rank none  Failed Reason: no top-10 piece's read lines overlap the answer
R5-tsx-03 (baseline)  Expected: packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/hyperlink/Hyperlink.tsx:345-362 read to 362, 
unit-hit rank none  Failed Reason: no top-10 piece's read lines overlap the answer
R5-tsx-04 (baseline)  Expected: packages/excalidraw/tests/excalidraw.test.tsx:476-488 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/excalidraw.test.tsx:271-358 read to 314, unit-hit rank 6  
Failed Reason: a hit, but below rank 5
R5-tsx-09 (baseline)  Expected: packages/excalidraw/actions/actionFlip.test.tsx:156-158 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:334-401 read to 383, 
unit-hit rank 7  Failed Reason: no top-10 piece's read lines overlap the answer
R4-tsx-04 (text-splitter-snapped)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/github-star-pill.tsx:28-50 read to 50, unit-hit rank 
8  Failed Reason: a hit, but below rank 5
R4-tsx-06 (text-splitter-snapped)  Expected: packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32 in the read lines of a top-5 piece  Got: top 1 packages/docs/app/blog//page.tsx:55-89 read to 89, unit-hit rank 2  Failed 
Reason: a hit, but below rank 5
R4-tsx-07 (text-splitter-snapped)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the read lines of a top-5 piece  Got: top 1 
packages/excalidraw/components/TTDDialog/Chat/useChatAgent.ts:22-35 read to 35, unit-hit rank 9  Failed Reason: no top-10 piece's read lines overlap the answer
R4-tsx-09 (text-splitter-snapped)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/flip.test.tsx:419-458 read to 458, unit-hit rank none 
Failed Reason: no top-10 piece's read lines overlap the answer
R4-tsx-10 (text-splitter-snapped)  Expected: packages/docs/app/blog//page.tsx:45-50 in the read lines of a top-5 piece  Got: top 1 packages/docs/app/blog//page.tsx:55-89 read to 89, unit-hit rank 1  Failed Reason: no 
top-10 piece's read lines overlap the answer
R4-tsx-14 (text-splitter-snapped)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/scroller.tsx:23-28 read to 28, unit-hit rank 4  Failed 
Reason: no top-10 piece's read lines overlap the answer
R4-tsx-15 (text-splitter-snapped)  Expected: packages/element/tests/resize.test.tsx:1349-1355 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/resize.test.tsx:1282-1334 read to 1334, unit-hit rank 1 
Failed Reason: a hit, but below rank 5
R4-tsx-17 (text-splitter-snapped)  Expected: packages/excalidraw/tests/search.test.tsx:89-94 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/search.test.tsx:33-78 read to 78, unit-hit rank 1  
Failed Reason: a hit, but below rank 5
R5-tsx-01 (text-splitter-snapped)  Expected: packages/excalidraw/actions/actionDeleteSelected.tsx:311-316 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.selection.ts:498-504 read to 
504, unit-hit rank none  Failed Reason: no top-10 piece's read lines overlap the answer
R5-tsx-08 (text-splitter-snapped)  Expected: excalidraw-app/share/ShareDialog.tsx:202-205 in the read lines of a top-5 piece  Got: top 1 excalidraw-app/App.tsx:1187-1189 read to 1189, unit-hit rank 8  Failed Reason: a 
hit, but below rank 5
R5-tsx-09 (text-splitter-snapped)  Expected: packages/excalidraw/actions/actionFlip.test.tsx:156-158 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionFlip.test.tsx:83-83 read to 83, 
unit-hit rank 1  Failed Reason: no top-10 piece's read lines overlap the answer
──────────────────────────────────────────────────────────────────────────────────────────── Index facts per arm (all 5 repos) ─────────────────────────────────────────────────────────────────────────────────────────────
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Measure                                               ┃ baseline ┃ text-splitter-snapped ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ Chunks made                                           │    11845 │                 19962 │
├───────────────────────────────────────────────────────┼──────────┼───────────────────────┤
│ Chunks indexed (fixed ID)                             │    11845 │                 16674 │
├───────────────────────────────────────────────────────┼──────────┼───────────────────────┤
│ Overwritten under the app ID                          │       20 │                  5596 │
├───────────────────────────────────────────────────────┼──────────┼───────────────────────┤
│ Lost with different text under the fixed ID (gate: 0) │        0 │                     0 │
├───────────────────────────────────────────────────────┼──────────┼───────────────────────┤
│ Merged true duplicates under the fixed ID             │        0 │                  3288 │
├───────────────────────────────────────────────────────┼──────────┼───────────────────────┤
│ Median tokens returned in the top 5                   │   1957.0 │                1318.0 │
├───────────────────────────────────────────────────────┼──────────┼───────────────────────┤
│ Seconds: rank (embed + search), run 1 (not compared)  │    336.5 │                 423.5 │
└───────────────────────────────────────────────────────┴──────────┴───────────────────────┘
─────────────────────────────────────────────────────────────────────── Keyword fairness: the 118 queries sharing no identifier with the answer unit ───────────────────────────────────────────────────────────────────────
  identifier rule: code-shaped token ([A-Za-z_$][A-Za-z0-9_$]* holding _, $, a digit or an inner capital) or the unit's own name, copied whole with case kept (bm25.shared_identifiers)
  baseline               span-hit@5 61/118, unit-hit@5 73/118
  text-splitter-snapped  span-hit@5 74/118, unit-hit@5 84/118
───────────────────────────────────────────────────────────────────────────────── Decision (QAD18): strict span-hit@5 against the baseline ─────────────────────────────────────────────────────────────────────────────────
┏━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━┓
┃ Arm                   ┃ flips run 1 (arm hit, base miss / reverse) ┃ flips run 2 ┃ sign test p ┃ languages won ┃ hit@5 run 1 / run 2 (base 62) ┃ verdict ┃
┡━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━┩
│ text-splitter-snapped │ 22 / 9                                     │ 22 / 9      │ 0.029449    │ 4             │ 75 / 75                       │ propose │
└───────────────────────┴────────────────────────────────────────────┴─────────────┴─────────────┴───────────────┴───────────────────────────────┴─────────┘
───────────────────────────────────────────────────────────────────────────────────────────────────── Overall Summary ──────────────────────────────────────────────────────────────────────────────────────────────────────
  Repeat runs: stable (run 1 = run 2, seconds excluded)
                                           Results per language: span-hit@5 all / span-hit@5 past 512 / unit-hit@5 all                                            
┏━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┓
┃ Arm                   ┃ python                ┃ javascript           ┃ typescript           ┃ tsx                  ┃ span-hit@5 (of 120) ┃ unit-hit@5 (of 120) ┃
┡━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━┩
│ baseline              │ 19/30 | 7/15 | 23/30  │ 17/30 | 5/15 | 20/30 │ 12/30 | 2/15 | 18/30 │ 14/30 | 4/15 | 14/30 │ 62                  │ 75                  │
├───────────────────────┼───────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼─────────────────────┼─────────────────────┤
│ text-splitter-snapped │ 21/30 | 10/15 | 25/30 │ 19/30 | 9/15 | 21/30 │ 16/30 | 6/15 | 16/30 │ 19/30 | 9/15 | 24/30 │ 75                  │ 86                  │
└───────────────────────┴───────────────────────┴──────────────────────┴──────────────────────┴──────────────────────┴─────────────────────┴─────────────────────┘
╭─────────────────────────────────────────────────────────────────────────────────────────────────────── Conclusion ───────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ Verdict: text-splitter-snapped has the most strict span-hits@5, 75/120; baseline: 62. QAD18: text-splitter-snapped → propose.                                                                                            │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯

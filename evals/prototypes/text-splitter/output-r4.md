╭───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ P4 round 4: does splitting help search find the right code?                                                                                                   │
│ baseline / text-splitter-snapped: app embedding (bge-small-en-v1.5, 512-token truncation), one index per repo, exact hit = answer file and overlapping lines. │
│ 2 runs × 2 arms × 80 queries (4 languages × 20: 10 inside / 10 past the first 512 tokens)                                                                     │
╰───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
  app HEAD 8626c8b64d69; unit lists 5667733587d5; queries.json sha256 3b18c8cfcfac080516eb94a731b7ceaf6da54987c9b8d9aee6276bb38f0422d6; units sha256 1b01559272524e43; model aa8f8b060edb sha256 
51f1bd0addd6e859; gates passed for every arm-run
───────────────────────────────────────────────────────────────────────── python: 20 queries, hit@5 before (baseline) / after ──────────────────────────────────────────────────────────────────────────
                                                     Case Report (python)                                                      
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                             ┃ baseline ┃ text-splitter-snapped ┃ Delta       ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ R4-python-01 │ inside │ flask/src/flask/views.py:44-45                     │ PASS     │ PASS                  │ same        │
│ R4-python-02 │ inside │ requests/src/requests/models.py:196-197            │ PASS     │ PASS                  │ same        │
│ R4-python-03 │ inside │ flask/src/flask/json/provider.py:38-39             │ PASS     │ PASS                  │ same        │
│ R4-python-04 │ past   │ requests/docs/_themes/flask_theme_support.py:65-65 │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-python-05 │ inside │ flask/src/flask/wrappers.py:33-43                  │ PASS     │ PASS                  │ same        │
│ R4-python-06 │ past   │ requests/src/requests/sessions.py:500-503          │ PASS     │ PASS                  │ same        │
│ R4-python-07 │ past   │ flask/src/flask/templating.py:108-120              │ PASS     │ PASS                  │ same        │
│ R4-python-08 │ inside │ requests/src/requests/structures.py:27-36          │ PASS     │ PASS                  │ same        │
│ R4-python-09 │ past   │ flask/src/flask/blueprints.py:94-95                │ PASS     │ PASS                  │ same        │
│ R4-python-10 │ past   │ requests/src/requests/adapters.py:226-237          │ PASS     │ PASS                  │ same        │
│ R4-python-11 │ inside │ flask/src/flask/ctx.py:271-273                     │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-python-12 │ inside │ requests/src/requests/adapters.py:661-663          │ FAIL     │ FAIL                  │ same        │
│ R4-python-13 │ inside │ flask/src/flask/sansio/app.py:622-628              │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-python-14 │ past   │ requests/src/requests/models.py:812-816            │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-python-15 │ past   │ flask/src/flask/sansio/scaffold.py:110-126         │ FAIL     │ FAIL                  │ same        │
│ R4-python-16 │ past   │ requests/src/requests/help.py:115-123              │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-python-17 │ past   │ flask/src/flask/json/provider.py:176-179           │ PASS     │ PASS                  │ same        │
│ R4-python-18 │ past   │ requests/src/requests/auth.py:190-197              │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-python-19 │ inside │ flask/src/flask/helpers.py:440-444                 │ PASS     │ PASS                  │ same        │
│ R4-python-20 │ inside │ requests/src/requests/sessions.py:211-214          │ PASS     │ PASS                  │ same        │
└──────────────┴────────┴────────────────────────────────────────────────────┴──────────┴───────────────────────┴─────────────┘
  baseline              : 16/20 hit@5
  text-splitter-snapped : 14/20 hit@5
  text-splitter-snapped : regressions (before PASS → after FAIL) 4, fixes (before FAIL → after PASS) 2
                    Scores (python): hit@1 / hit@5 / MRR@10                     
┏━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┓
┃ Arm                   ┃ inside 512 (n=10) ┃ past 512 (n=10) ┃     all (n=20) ┃
┡━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━┩
│ baseline              │     4 / 8 / 0.570 │   5 / 8 / 0.660 │ 9 / 16 / 0.615 │
├───────────────────────┼───────────────────┼─────────────────┼────────────────┤
│ text-splitter-snapped │     3 / 8 / 0.512 │   3 / 6 / 0.448 │ 6 / 14 / 0.480 │
└───────────────────────┴───────────────────┴─────────────────┴────────────────┘
  baseline               hit@5 past 512  XXXXXXXXXXXXXXXX....  8/10  (80%)
  text-splitter-snapped  hit@5 past 512  XXXXXXXXXXXX........  6/10  (60%)
─────────────────────────────────────────────────────────────────────────────────────── Failure Details (python) ───────────────────────────────────────────────────────────────────────────────────────
R4-python-04 (text-splitter-snapped)  Expected: docs/_themes/flask_theme_support.py:65-65 in the top 5  Got: top 1 docs/_themes/flask_theme_support.py:11-44 (FlaskyStyle), first hit rank 6  Failed 
Reason: a hit, but below rank 5
R4-python-11 (text-splitter-snapped)  Expected: src/flask/ctx.py:271-273 in the top 5  Got: top 1 src/flask/sansio/app.py:828-856 (teardown_appcontext), first hit rank 8  Failed Reason: a hit, but 
below rank 5
R4-python-12 (text-splitter-snapped)  Expected: src/requests/adapters.py:661-663 in the top 5  Got: top 1 src/requests/adapters.py:455-510 (get_connection_with_tls_context), first hit rank none in top
10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-python-15 (text-splitter-snapped)  Expected: src/flask/sansio/scaffold.py:110-126 in the top 5  Got: top 1 src/flask/sansio/app.py:869-892 (_find_error_handler), first hit rank none in top 10  
Failed Reason: no top-10 chunk overlaps the answer lines
R4-python-16 (text-splitter-snapped)  Expected: src/requests/help.py:115-123 in the top 5  Got: top 1 src/requests/help.py:68-108 (info), first hit rank 6  Failed Reason: a hit, but below rank 5
R4-python-18 (text-splitter-snapped)  Expected: src/requests/auth.py:190-197 in the top 5  Got: top 1 src/requests/auth.py:125-157 (HTTPDigestAuth), first hit rank 7  Failed Reason: a hit, but below 
rank 5
─────────────────────────────────────────────────────────────────────── javascript: 20 queries, hit@5 before (baseline) / after ────────────────────────────────────────────────────────────────────────
                                                         Case Report (javascript)                                                         
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                    ┃ baseline ┃ text-splitter-snapped ┃ Delta       ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ R4-javascript-01 │ past   │ chartjs/src/scales/scale.time.js:273-277                  │ PASS     │ PASS                  │ same        │
│ R4-javascript-02 │ inside │ excalidraw/scripts/release.js:53-59                       │ PASS     │ PASS                  │ same        │
│ R4-javascript-03 │ inside │ chartjs/src/core/core.scale.js:174-177                    │ FAIL     │ FAIL                  │ same        │
│ R4-javascript-04 │ past   │ excalidraw/scripts/woff2/woff2-vite-plugins.js:77-92      │ FAIL     │ FAIL                  │ same        │
│ R4-javascript-05 │ past   │ chartjs/src/scales/scale.timeseries.js:92-98              │ PASS     │ PASS                  │ same        │
│ R4-javascript-06 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:156-159 │ PASS     │ PASS                  │ same        │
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
│ R4-javascript-18 │ past   │ chartjs/src/controllers/controller.doughnut.js:100-118    │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-javascript-19 │ inside │ chartjs/src/core/core.controller.js:136-137               │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-javascript-20 │ past   │ chartjs/src/elements/element.line.js:333-342              │ FAIL     │ FAIL                  │ same        │
└──────────────────┴────────┴───────────────────────────────────────────────────────────┴──────────┴───────────────────────┴─────────────┘
  baseline              : 14/20 hit@5
  text-splitter-snapped : 11/20 hit@5
  text-splitter-snapped : regressions (before PASS → after FAIL) 4, fixes (before FAIL → after PASS) 1
                  Scores (javascript): hit@1 / hit@5 / MRR@10                   
┏━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┓
┃ Arm                   ┃ inside 512 (n=10) ┃ past 512 (n=10) ┃     all (n=20) ┃
┡━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━┩
│ baseline              │     4 / 8 / 0.540 │   5 / 6 / 0.579 │ 9 / 14 / 0.560 │
├───────────────────────┼───────────────────┼─────────────────┼────────────────┤
│ text-splitter-snapped │     4 / 5 / 0.433 │   2 / 6 / 0.398 │ 6 / 11 / 0.415 │
└───────────────────────┴───────────────────┴─────────────────┴────────────────┘
  baseline               hit@5 past 512  XXXXXXXXXXXX........  6/10  (60%)
  text-splitter-snapped  hit@5 past 512  XXXXXXXXXXXX........  6/10  (60%)
───────────────────────────────────────────────────────────────────────────────────── Failure Details (javascript) ─────────────────────────────────────────────────────────────────────────────────────
R4-javascript-03 (text-splitter-snapped)  Expected: src/core/core.scale.js:174-177 in the top 5  Got: top 1 src/core/core.controller.js:308-310 (anonymous), first hit rank none in top 10  Failed 
Reason: no top-10 chunk overlaps the answer lines
R4-javascript-04 (text-splitter-snapped)  Expected: scripts/woff2/woff2-vite-plugins.js:77-92 in the top 5  Got: top 1 packages/excalidraw/fonts/Fonts.ts:312-328 (anonymous), first hit rank 6  Failed 
Reason: a hit, but below rank 5
R4-javascript-08 (text-splitter-snapped)  Expected: scripts/woff2/woff2-vite-plugins.js:16-18 in the top 5  Got: top 1 scripts/woff2/woff2-esbuild-plugins.js:23-35 (anonymous), first hit rank none in 
top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-javascript-13 (text-splitter-snapped)  Expected: src/core/core.controller.js:126-132 in the top 5  Got: top 1 test/specs/helpers.canvas.tests.js:24-33 (createAndClearChart), first hit rank none in 
top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-javascript-16 (text-splitter-snapped)  Expected: src/core/core.scale.js:185-197 in the top 5  Got: top 1 test/fixtures/core.scale/crossAlignment/cross-align-left-far-clipped.js:18-20 (axis), first 
hit rank none in top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-javascript-17 (text-splitter-snapped)  Expected: src/core/core.layouts.js:392-403 in the top 5  Got: top 1 src/plugins/plugin.legend.js:173-186 (anonymous), first hit rank none in top 10  Failed 
Reason: no top-10 chunk overlaps the answer lines
R4-javascript-18 (text-splitter-snapped)  Expected: src/controllers/controller.doughnut.js:100-118 in the top 5  Got: top 1 src/plugins/plugin.legend.js:41-104 (Legend), first hit rank none in top 10 
Failed Reason: no top-10 chunk overlaps the answer lines
R4-javascript-19 (text-splitter-snapped)  Expected: src/core/core.controller.js:136-137 in the top 5  Got: top 1 src/core/core.controller.js:622-634 (anonymous), first hit rank none in top 10  Failed 
Reason: no top-10 chunk overlaps the answer lines
R4-javascript-20 (text-splitter-snapped)  Expected: src/elements/element.line.js:333-342 in the top 5  Got: top 1 src/helpers/helpers.curve.ts:9-9 (anonymous), first hit rank 7  Failed Reason: a hit, 
but below rank 5
─────────────────────────────────────────────────────────────────────── typescript: 20 queries, hit@5 before (baseline) / after ────────────────────────────────────────────────────────────────────────
                                                             Case Report (typescript)                                                              
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                             ┃ baseline ┃ text-splitter-snapped ┃ Delta       ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ R4-typescript-01 │ past   │ chartjs/src/helpers/helpers.config.ts:98-106                       │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-typescript-02 │ inside │ excalidraw/packages/excalidraw/components/App.duplicate.ts:292-304 │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-typescript-03 │ inside │ zod/packages/tsc/generate.ts:66-67                                 │ PASS     │ PASS                  │ same        │
│ R4-typescript-04 │ inside │ chartjs/src/helpers/helpers.config.ts:138-145                      │ PASS     │ PASS                  │ same        │
│ R4-typescript-05 │ past   │ excalidraw/packages/element/src/dragElements.ts:99-104             │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-typescript-06 │ inside │ zod/packages/zod/src/v4/core/registries.ts:37-41                   │ FAIL     │ FAIL                  │ same        │
│ R4-typescript-07 │ past   │ chartjs/src/elements/element.arc.ts:448-464                        │ PASS     │ PASS                  │ same        │
│ R4-typescript-08 │ inside │ excalidraw/packages/element/src/transform.ts:692-701               │ PASS     │ PASS                  │ same        │
│ R4-typescript-09 │ past   │ zod/packages/bench/init.ts:15-19                                   │ FAIL     │ FAIL                  │ same        │
│ R4-typescript-10 │ past   │ chartjs/src/helpers/helpers.canvas.ts:237-243                      │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-typescript-11 │ past   │ excalidraw/packages/excalidraw/components/App.flowchart.ts:165-165 │ PASS     │ PASS                  │ same        │
│ R4-typescript-12 │ inside │ zod/packages/zod/src/v4/locales/sv.ts:6-12                         │ PASS     │ PASS                  │ same        │
│ R4-typescript-13 │ past   │ chartjs/src/core/core.adapters.ts:57-62                            │ PASS     │ PASS                  │ same        │
│ R4-typescript-14 │ past   │ excalidraw/packages/element/src/arrows/focus.ts:499-501            │ PASS     │ PASS                  │ same        │
│ R4-typescript-15 │ inside │ zod/packages/zod/src/v4/core/json-schema-processors.ts:430-437     │ PASS     │ PASS                  │ same        │
│ R4-typescript-16 │ past   │ chartjs/src/elements/element.arc.ts:183-189                        │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-typescript-17 │ inside │ excalidraw/packages/excalidraw/scene/export.ts:367-377             │ PASS     │ PASS                  │ same        │
│ R4-typescript-18 │ inside │ zod/packages/zod/src/v4/locales/km.ts:6-12                         │ FAIL     │ FAIL                  │ same        │
│ R4-typescript-19 │ past   │ chartjs/src/helpers/helpers.extras.ts:129-131                      │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-typescript-20 │ inside │ excalidraw/packages/excalidraw/snapping.ts:932-940                 │ PASS     │ FAIL                  │ REGRESSED ✗ │
└──────────────────┴────────┴────────────────────────────────────────────────────────────────────┴──────────┴───────────────────────┴─────────────┘
  baseline              : 14/20 hit@5
  text-splitter-snapped : 13/20 hit@5
  text-splitter-snapped : regressions (before PASS → after FAIL) 4, fixes (before FAIL → after PASS) 3
                  Scores (typescript): hit@1 / hit@5 / MRR@10                   
┏━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┓
┃ Arm                   ┃ inside 512 (n=10) ┃ past 512 (n=10) ┃     all (n=20) ┃
┡━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━┩
│ baseline              │     5 / 7 / 0.562 │   3 / 7 / 0.489 │ 8 / 14 / 0.525 │
├───────────────────────┼───────────────────┼─────────────────┼────────────────┤
│ text-splitter-snapped │     3 / 7 / 0.432 │   2 / 6 / 0.342 │ 5 / 13 / 0.387 │
└───────────────────────┴───────────────────┴─────────────────┴────────────────┘
  baseline               hit@5 past 512  XXXXXXXXXXXXXX......  7/10  (70%)
  text-splitter-snapped  hit@5 past 512  XXXXXXXXXXXX........  6/10  (60%)
───────────────────────────────────────────────────────────────────────────────────── Failure Details (typescript) ─────────────────────────────────────────────────────────────────────────────────────
R4-typescript-05 (text-splitter-snapped)  Expected: packages/element/src/dragElements.ts:99-104 in the top 5  Got: top 1 packages/excalidraw/components/App.duplicate.ts:343-368 (AppDuplicate), first 
hit rank none in top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-typescript-06 (text-splitter-snapped)  Expected: packages/zod/src/v4/core/registries.ts:37-41 in the top 5  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:692-717 (finalize), first hit rank 
none in top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-typescript-09 (text-splitter-snapped)  Expected: packages/bench/init.ts:15-19 in the top 5  Got: top 1 packages/bench/metabench.ts:219-223 (anonymous), first hit rank none in top 10  Failed Reason:
no top-10 chunk overlaps the answer lines
R4-typescript-10 (text-splitter-snapped)  Expected: src/helpers/helpers.canvas.ts:237-243 in the top 5  Got: top 1 src/helpers/helpers.canvas.ts:149-154 (DrawPointOptions), first hit rank none in top 
10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-typescript-18 (text-splitter-snapped)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the top 5  Got: top 1 packages/zod/src/v4/locales/vi.ts:5-55 (anonymous), first hit rank none in top 10  
Failed Reason: no top-10 chunk overlaps the answer lines
R4-typescript-19 (text-splitter-snapped)  Expected: src/helpers/helpers.extras.ts:129-131 in the top 5  Got: top 1 src/plugins/plugin.decimation.js:176-195 (getStartAndCountOfVisiblePointsSimplified),
first hit rank none in top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-typescript-20 (text-splitter-snapped)  Expected: packages/excalidraw/snapping.ts:932-940 in the top 5  Got: top 1 packages/excalidraw/snapping.ts:698-771 (anonymous), first hit rank 6  Failed 
Reason: a hit, but below rank 5
─────────────────────────────────────────────────────────────────────────── tsx: 20 queries, hit@5 before (baseline) / after ───────────────────────────────────────────────────────────────────────────
                                                                   Case Report (tsx)                                                                    
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                         ┃ baseline ┃ text-splitter-snapped ┃ Delta       ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ R4-tsx-01 │ past   │ excalidraw/packages/excalidraw/tests/pixelSnap.test.tsx:248-254                │ PASS     │ PASS                  │ same        │
│ R4-tsx-02 │ past   │ zod/packages/docs/components/platinum.tsx:41-47                                │ PASS     │ PASS                  │ same        │
│ R4-tsx-03 │ past   │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:224-237         │ FAIL     │ FAIL                  │ same        │
│ R4-tsx-04 │ inside │ zod/packages/docs/components/github-star-pill.tsx:4-6                          │ FAIL     │ FAIL                  │ same        │
│ R4-tsx-05 │ inside │ excalidraw/packages/excalidraw/tests/fitToContent.test.tsx:276-280             │ PASS     │ PASS                  │ same        │
│ R4-tsx-06 │ inside │ zod/packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32                         │ FAIL     │ FAIL                  │ same        │
│ R4-tsx-07 │ past   │ excalidraw/packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109  │ FAIL     │ FAIL                  │ same        │
│ R4-tsx-08 │ past   │ zod/packages/docs/app/og.png/route.tsx:81-89                                   │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-tsx-09 │ inside │ excalidraw/packages/excalidraw/tests/flip.test.tsx:860-872                     │ FAIL     │ FAIL                  │ same        │
│ R4-tsx-10 │ inside │ zod/packages/docs/app/blog//page.tsx:45-50                                     │ FAIL     │ FAIL                  │ same        │
│ R4-tsx-11 │ inside │ excalidraw/packages/excalidraw/tests/onDuplicate.test.tsx:154-162              │ PASS     │ PASS                  │ same        │
│ R4-tsx-12 │ inside │ zod/packages/docs/components/silver.tsx:29-34                                  │ PASS     │ PASS                  │ same        │
│ R4-tsx-13 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-tsx-14 │ past   │ zod/packages/docs/components/blog-toc.tsx:76-78                                │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-tsx-15 │ past   │ excalidraw/packages/element/tests/resize.test.tsx:1349-1355                    │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-tsx-16 │ inside │ zod/packages/docs/app/blog/page.tsx:8-10                                       │ PASS     │ PASS                  │ same        │
│ R4-tsx-17 │ past   │ excalidraw/packages/excalidraw/tests/search.test.tsx:89-94                     │ PASS     │ FAIL                  │ REGRESSED ✗ │
│ R4-tsx-18 │ inside │ zod/packages/docs/components/blog-toc.tsx:50-53                                │ PASS     │ PASS                  │ same        │
│ R4-tsx-19 │ past   │ excalidraw/excalidraw-app/ExcalidrawPlusIframeExport.tsx:147-150               │ FAIL     │ PASS                  │ FIXED ✓     │
│ R4-tsx-20 │ inside │ zod/packages/docs/components/bronze.tsx:3-8                                    │ PASS     │ PASS                  │ same        │
└───────────┴────────┴────────────────────────────────────────────────────────────────────────────────┴──────────┴───────────────────────┴─────────────┘
  baseline              : 12/20 hit@5
  text-splitter-snapped : 10/20 hit@5
  text-splitter-snapped : regressions (before PASS → after FAIL) 4, fixes (before FAIL → after PASS) 2
                      Scores (tsx): hit@1 / hit@5 / MRR@10                      
┏━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┓
┃ Arm                   ┃ inside 512 (n=10) ┃ past 512 (n=10) ┃     all (n=20) ┃
┡━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━┩
│ baseline              │     3 / 6 / 0.463 │   3 / 6 / 0.417 │ 6 / 12 / 0.440 │
├───────────────────────┼───────────────────┼─────────────────┼────────────────┤
│ text-splitter-snapped │     4 / 6 / 0.492 │   2 / 4 / 0.294 │ 6 / 10 / 0.393 │
└───────────────────────┴───────────────────┴─────────────────┴────────────────┘
  baseline               hit@5 past 512  XXXXXXXXXXXX........  6/10  (60%)
  text-splitter-snapped  hit@5 past 512  XXXXXXXX............  4/10  (40%)
──────────────────────────────────────────────────────────────────────────────────────── Failure Details (tsx) ─────────────────────────────────────────────────────────────────────────────────────────
R4-tsx-03 (text-splitter-snapped)  Expected: packages/excalidraw/components/Stats/stats.test.tsx:224-237 in the top 5  Got: top 1 packages/excalidraw/components/App.clipboard.ts:583-629 
(AppClipboard), first hit rank none in top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-tsx-04 (text-splitter-snapped)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the top 5  Got: top 1 packages/docs/components/github-star-pill.tsx:28-50 (GitHubStarPill), first hit 
rank 8  Failed Reason: a hit, but below rank 5
R4-tsx-06 (text-splitter-snapped)  Expected: packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32 in the top 5  Got: top 1 packages/docs/app/blog//page.tsx:55-89 (Page), first hit rank 8  Failed Reason:
a hit, but below rank 5
R4-tsx-07 (text-splitter-snapped)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the top 5  Got: top 1 
packages/excalidraw/components/TTDDialog/Chat/useChatAgent.ts:22-35 (anonymous), first hit rank none in top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-tsx-09 (text-splitter-snapped)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the top 5  Got: top 1 packages/excalidraw/tests/flip.test.tsx:419-458 (anonymous), first hit rank none 
in top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-tsx-10 (text-splitter-snapped)  Expected: packages/docs/app/blog//page.tsx:45-50 in the top 5  Got: top 1 packages/docs/app/blog//page.tsx:55-89 (Page), first hit rank none in top 10  Failed 
Reason: no top-10 chunk overlaps the answer lines
R4-tsx-13 (text-splitter-snapped)  Expected: packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 in the top 5  Got: top 1 packages/excalidraw/components/App.wrap.ts:244-301 (AppWrap), 
first hit rank 9  Failed Reason: a hit, but below rank 5
R4-tsx-14 (text-splitter-snapped)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the top 5  Got: top 1 packages/docs/components/scroller.tsx:23-28 (handleScroll), first hit rank none in top
10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-tsx-15 (text-splitter-snapped)  Expected: packages/element/tests/resize.test.tsx:1349-1355 in the top 5  Got: top 1 packages/element/tests/resize.test.tsx:1282-1334 (anonymous), first hit rank none
in top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-tsx-17 (text-splitter-snapped)  Expected: packages/excalidraw/tests/search.test.tsx:89-94 in the top 5  Got: top 1 packages/excalidraw/tests/search.test.tsx:33-78 (anonymous), first hit rank 6  
Failed Reason: a hit, but below rank 5
────────────────────────────────────────────────────────────────────────────────── Index facts per arm (all 5 repos) ───────────────────────────────────────────────────────────────────────────────────
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Measure                                             ┃ baseline ┃ text-splitter-snapped ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ Chunks made                                         │    11845 │                 19962 │
├─────────────────────────────────────────────────────┼──────────┼───────────────────────┤
│ Chunks indexed                                      │    11825 │                 14366 │
├─────────────────────────────────────────────────────┼──────────┼───────────────────────┤
│ Chunks lost to ID collisions (overwritten)          │       20 │                  5596 │
├─────────────────────────────────────────────────────┼──────────┼───────────────────────┤
│ Indexed chunks over 512 tokens (embedder cuts them) │     1067 │                   456 │
├─────────────────────────────────────────────────────┼──────────┼───────────────────────┤
│ Indexed chunks with a name header                   │        0 │                     0 │
├─────────────────────────────────────────────────────┼──────────┼───────────────────────┤
│ Seconds: chunking (not compared)                    │     1.03 │                  17.2 │
├─────────────────────────────────────────────────────┼──────────┼───────────────────────┤
│ Seconds: embed + search, run 1 (not compared)       │    466.1 │                 574.4 │
└─────────────────────────────────────────────────────┴──────────┴───────────────────────┘
─────────────────────────────────────────────────────────────────────────────────────────── Overall Summary ────────────────────────────────────────────────────────────────────────────────────────────
  Repeat runs: stable (run 1 = run 2, seconds excluded)
                                       Results per language: hit@5 all / hit@5 past 512 / MRR@10 all                                       
┏━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┓
┃ Arm                   ┃ python               ┃ javascript           ┃ typescript           ┃ tsx                  ┃ total hit@5 (of 80) ┃
┡━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━┩
│ baseline              │ 16/20 | 8/10 | 0.615 │ 14/20 | 6/10 | 0.560 │ 14/20 | 7/10 | 0.525 │ 12/20 | 6/10 | 0.440 │ 56                  │
├───────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼─────────────────────┤
│ text-splitter-snapped │ 14/20 | 6/10 | 0.480 │ 11/20 | 6/10 | 0.415 │ 13/20 | 6/10 | 0.387 │ 10/20 | 4/10 | 0.393 │ 48                  │
└───────────────────────┴──────────────────────┴──────────────────────┴──────────────────────┴──────────────────────┴─────────────────────┘
╭───────────────────────────────────────────────────────────────────────────────────────────── Conclusion ─────────────────────────────────────────────────────────────────────────────────────────────╮
│ Verdict: baseline finds the answer in the top 5 for 56/80 queries; text-splitter-snapped: 48/80.                                                                                                     │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯

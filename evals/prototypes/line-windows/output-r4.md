╭──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ P4 round 4: does splitting help search find the right code?                                                                                                              │
│ baseline / line-windows / line-windows+name: app embedding (bge-small-en-v1.5, 512-token truncation), one index per repo, exact hit = answer file and overlapping lines. │
│ 2 runs × 3 arms × 80 queries (4 languages × 20: 10 inside / 10 past the first 512 tokens)                                                                                │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
  app HEAD 8626c8b64d69; unit lists 5667733587d5; queries.json sha256 3b18c8cfcfac080516eb94a731b7ceaf6da54987c9b8d9aee6276bb38f0422d6; units sha256 1b01559272524e43; model aa8f8b060edb sha256 
51f1bd0addd6e859; gates passed for every arm-run
───────────────────────────────────────────────────────────────────────── python: 20 queries, hit@5 before (baseline) / after ──────────────────────────────────────────────────────────────────────────
                                                                  Case Report (python)                                                                  
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                             ┃ baseline ┃ line-windows ┃ Delta       ┃ line-windows+name ┃ Delta       ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ R4-python-01 │ inside │ flask/src/flask/views.py:44-45                     │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-python-02 │ inside │ requests/src/requests/models.py:196-197            │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-python-03 │ inside │ flask/src/flask/json/provider.py:38-39             │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-python-04 │ past   │ requests/docs/_themes/flask_theme_support.py:65-65 │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-python-05 │ inside │ flask/src/flask/wrappers.py:33-43                  │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-python-06 │ past   │ requests/src/requests/sessions.py:500-503          │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-python-07 │ past   │ flask/src/flask/templating.py:108-120              │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-python-08 │ inside │ requests/src/requests/structures.py:27-36          │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-python-09 │ past   │ flask/src/flask/blueprints.py:94-95                │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-python-10 │ past   │ requests/src/requests/adapters.py:226-237          │ PASS     │ FAIL         │ REGRESSED ✗ │ PASS              │ same        │
│ R4-python-11 │ inside │ flask/src/flask/ctx.py:271-273                     │ PASS     │ FAIL         │ REGRESSED ✗ │ FAIL              │ REGRESSED ✗ │
│ R4-python-12 │ inside │ requests/src/requests/adapters.py:661-663          │ FAIL     │ FAIL         │ same        │ PASS              │ FIXED ✓     │
│ R4-python-13 │ inside │ flask/src/flask/sansio/app.py:622-628              │ FAIL     │ FAIL         │ same        │ FAIL              │ same        │
│ R4-python-14 │ past   │ requests/src/requests/models.py:812-816            │ FAIL     │ FAIL         │ same        │ FAIL              │ same        │
│ R4-python-15 │ past   │ flask/src/flask/sansio/scaffold.py:110-126         │ FAIL     │ PASS         │ FIXED ✓     │ PASS              │ FIXED ✓     │
│ R4-python-16 │ past   │ requests/src/requests/help.py:115-123              │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-python-17 │ past   │ flask/src/flask/json/provider.py:176-179           │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-python-18 │ past   │ requests/src/requests/auth.py:190-197              │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-python-19 │ inside │ flask/src/flask/helpers.py:440-444                 │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-python-20 │ inside │ requests/src/requests/sessions.py:211-214          │ PASS     │ PASS         │ same        │ PASS              │ same        │
└──────────────┴────────┴────────────────────────────────────────────────────┴──────────┴──────────────┴─────────────┴───────────────────┴─────────────┘
  baseline              : 16/20 hit@5
  line-windows          : 15/20 hit@5
  line-windows+name     : 17/20 hit@5
  line-windows          : regressions (before PASS → after FAIL) 2, fixes (before FAIL → after PASS) 1
  line-windows+name     : regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 2
                  Scores (python): hit@1 / hit@5 / MRR@10                   
┏━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┓
┃ Arm               ┃ inside 512 (n=10) ┃ past 512 (n=10) ┃     all (n=20) ┃
┡━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━┩
│ baseline          │     4 / 8 / 0.570 │   5 / 8 / 0.660 │ 9 / 16 / 0.615 │
├───────────────────┼───────────────────┼─────────────────┼────────────────┤
│ line-windows      │     3 / 7 / 0.483 │   1 / 8 / 0.342 │ 4 / 15 / 0.412 │
├───────────────────┼───────────────────┼─────────────────┼────────────────┤
│ line-windows+name │     3 / 8 / 0.493 │   1 / 9 / 0.357 │ 4 / 17 / 0.425 │
└───────────────────┴───────────────────┴─────────────────┴────────────────┘
  baseline               hit@5 past 512  XXXXXXXXXXXXXXXX....  8/10  (80%)
  line-windows           hit@5 past 512  XXXXXXXXXXXXXXXX....  8/10  (80%)
  line-windows+name      hit@5 past 512  XXXXXXXXXXXXXXXXXX..  9/10  (90%)
─────────────────────────────────────────────────────────────────────────────────────── Failure Details (python) ───────────────────────────────────────────────────────────────────────────────────────
R4-python-10 (line-windows)  Expected: src/requests/adapters.py:226-237 in the top 5  Got: top 1 src/requests/adapters.py:158-210 (HTTPAdapter), first hit rank 10  Failed Reason: a hit, but below rank
5
R4-python-11 (line-windows)  Expected: src/flask/ctx.py:271-273 in the top 5  Got: top 1 src/flask/sansio/app.py:828-856 (teardown_appcontext), first hit rank 7  Failed Reason: a hit, but below rank 5
R4-python-12 (line-windows)  Expected: src/requests/adapters.py:661-663 in the top 5  Got: top 1 src/requests/adapters.py:455-510 (get_connection_with_tls_context), first hit rank 10  Failed Reason: a
hit, but below rank 5
R4-python-13 (line-windows)  Expected: src/flask/sansio/app.py:622-628 in the top 5  Got: top 1 src/flask/cli.py:1060-1106 (routes_command), first hit rank none in top 10  Failed Reason: no top-10 
chunk overlaps the answer lines
R4-python-14 (line-windows)  Expected: src/requests/models.py:812-816 in the top 5  Got: top 1 src/requests/exceptions.py:28-35 (__init__), first hit rank none in top 10  Failed Reason: no top-10 
chunk overlaps the answer lines
R4-python-11 (line-windows+name)  Expected: src/flask/ctx.py:271-273 in the top 5  Got: top 1 src/flask/sansio/app.py:828-856 (teardown_appcontext), first hit rank 7  Failed Reason: a hit, but below 
rank 5
R4-python-13 (line-windows+name)  Expected: src/flask/sansio/app.py:622-628 in the top 5  Got: top 1 src/flask/cli.py:1060-1106 (routes_command), first hit rank none in top 10  Failed Reason: no 
top-10 chunk overlaps the answer lines
R4-python-14 (line-windows+name)  Expected: src/requests/models.py:812-816 in the top 5  Got: top 1 src/requests/exceptions.py:28-35 (__init__), first hit rank none in top 10  Failed Reason: no top-10
chunk overlaps the answer lines
─────────────────────────────────────────────────────────────────────── javascript: 20 queries, hit@5 before (baseline) / after ────────────────────────────────────────────────────────────────────────
                                                                     Case Report (javascript)                                                                      
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                    ┃ baseline ┃ line-windows ┃ Delta       ┃ line-windows+name ┃ Delta       ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ R4-javascript-01 │ past   │ chartjs/src/scales/scale.time.js:273-277                  │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-javascript-02 │ inside │ excalidraw/scripts/release.js:53-59                       │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-javascript-03 │ inside │ chartjs/src/core/core.scale.js:174-177                    │ FAIL     │ FAIL         │ same        │ FAIL              │ same        │
│ R4-javascript-04 │ past   │ excalidraw/scripts/woff2/woff2-vite-plugins.js:77-92      │ FAIL     │ FAIL         │ same        │ FAIL              │ same        │
│ R4-javascript-05 │ past   │ chartjs/src/scales/scale.timeseries.js:92-98              │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-javascript-06 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:156-159 │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:352-357          │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-javascript-08 │ inside │ excalidraw/scripts/woff2/woff2-vite-plugins.js:16-18      │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-javascript-09 │ past   │ chartjs/src/plugins/plugin.tooltip.js:926-932             │ FAIL     │ PASS         │ FIXED ✓     │ PASS              │ FIXED ✓     │
│ R4-javascript-10 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:84-91   │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-javascript-11 │ inside │ chartjs/src/controllers/controller.bar.js:579-587         │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-javascript-12 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:103-111 │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-javascript-13 │ inside │ chartjs/src/core/core.controller.js:126-132               │ PASS     │ FAIL         │ REGRESSED ✗ │ PASS              │ same        │
│ R4-javascript-14 │ inside │ chartjs/src/elements/element.bar.js:148-154               │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-javascript-15 │ inside │ chartjs/src/plugins/plugin.decimation.js:220-234          │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-javascript-16 │ inside │ chartjs/src/core/core.scale.js:185-197                    │ FAIL     │ FAIL         │ same        │ FAIL              │ same        │
│ R4-javascript-17 │ past   │ chartjs/src/core/core.layouts.js:392-403                  │ FAIL     │ FAIL         │ same        │ FAIL              │ same        │
│ R4-javascript-18 │ past   │ chartjs/src/controllers/controller.doughnut.js:100-118    │ PASS     │ FAIL         │ REGRESSED ✗ │ PASS              │ same        │
│ R4-javascript-19 │ inside │ chartjs/src/core/core.controller.js:136-137               │ PASS     │ PASS         │ same        │ FAIL              │ REGRESSED ✗ │
│ R4-javascript-20 │ past   │ chartjs/src/elements/element.line.js:333-342              │ FAIL     │ FAIL         │ same        │ FAIL              │ same        │
└──────────────────┴────────┴───────────────────────────────────────────────────────────┴──────────┴──────────────┴─────────────┴───────────────────┴─────────────┘
  baseline              : 14/20 hit@5
  line-windows          : 13/20 hit@5
  line-windows+name     : 14/20 hit@5
  line-windows          : regressions (before PASS → after FAIL) 2, fixes (before FAIL → after PASS) 1
  line-windows+name     : regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 1
                 Scores (javascript): hit@1 / hit@5 / MRR@10                 
┏━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Arm               ┃ inside 512 (n=10) ┃ past 512 (n=10) ┃      all (n=20) ┃
┡━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ baseline          │     4 / 8 / 0.540 │   5 / 6 / 0.579 │  9 / 14 / 0.560 │
├───────────────────┼───────────────────┼─────────────────┼─────────────────┤
│ line-windows      │     5 / 7 / 0.570 │   4 / 6 / 0.517 │  9 / 13 / 0.544 │
├───────────────────┼───────────────────┼─────────────────┼─────────────────┤
│ line-windows+name │     5 / 7 / 0.570 │   6 / 7 / 0.683 │ 11 / 14 / 0.627 │
└───────────────────┴───────────────────┴─────────────────┴─────────────────┘
  baseline               hit@5 past 512  XXXXXXXXXXXX........  6/10  (60%)
  line-windows           hit@5 past 512  XXXXXXXXXXXX........  6/10  (60%)
  line-windows+name      hit@5 past 512  XXXXXXXXXXXXXX......  7/10  (70%)
───────────────────────────────────────────────────────────────────────────────────── Failure Details (javascript) ─────────────────────────────────────────────────────────────────────────────────────
R4-javascript-03 (line-windows)  Expected: src/core/core.scale.js:174-177 in the top 5  Got: top 1 src/core/core.controller.js:308-310 (anonymous), first hit rank none in top 10  Failed Reason: no 
top-10 chunk overlaps the answer lines
R4-javascript-04 (line-windows)  Expected: scripts/woff2/woff2-vite-plugins.js:77-92 in the top 5  Got: top 1 packages/excalidraw/fonts/Fonts.ts:314-367 (Fonts), first hit rank 6  Failed Reason: a 
hit, but below rank 5
R4-javascript-13 (line-windows)  Expected: src/core/core.controller.js:126-132 in the top 5  Got: top 1 src/platform/platform.dom.js:305-367 (DomPlatform), first hit rank 6  Failed Reason: a hit, but 
below rank 5
R4-javascript-16 (line-windows)  Expected: src/core/core.scale.js:185-197 in the top 5  Got: top 1 test/fixtures/core.scale/crossAlignment/cross-align-left-far-clipped.js:18-20 (axis), first hit rank 
none in top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-javascript-17 (line-windows)  Expected: src/core/core.layouts.js:392-403 in the top 5  Got: top 1 src/plugins/plugin.legend.js:173-186 (anonymous), first hit rank none in top 10  Failed Reason: no 
top-10 chunk overlaps the answer lines
R4-javascript-18 (line-windows)  Expected: src/controllers/controller.doughnut.js:100-118 in the top 5  Got: top 1 src/plugins/plugin.legend.js:41-108 (Legend), first hit rank 9  Failed Reason: a hit,
but below rank 5
R4-javascript-20 (line-windows)  Expected: src/elements/element.line.js:333-342 in the top 5  Got: top 1 src/helpers/helpers.curve.ts:9-9 (anonymous), first hit rank 7  Failed Reason: a hit, but below
rank 5
R4-javascript-03 (line-windows+name)  Expected: src/core/core.scale.js:174-177 in the top 5  Got: top 1 src/core/core.controller.js:308-310 (anonymous), first hit rank none in top 10  Failed Reason: 
no top-10 chunk overlaps the answer lines
R4-javascript-04 (line-windows+name)  Expected: scripts/woff2/woff2-vite-plugins.js:77-92 in the top 5  Got: top 1 packages/excalidraw/fonts/Fonts.ts:314-367 (Fonts), first hit rank 6  Failed Reason: 
a hit, but below rank 5
R4-javascript-16 (line-windows+name)  Expected: src/core/core.scale.js:185-197 in the top 5  Got: top 1 test/fixtures/core.scale/crossAlignment/cross-align-left-far-clipped.js:18-20 (axis), first hit 
rank none in top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-javascript-17 (line-windows+name)  Expected: src/core/core.layouts.js:392-403 in the top 5  Got: top 1 src/plugins/plugin.legend.js:173-186 (anonymous), first hit rank none in top 10  Failed 
Reason: no top-10 chunk overlaps the answer lines
R4-javascript-19 (line-windows+name)  Expected: src/core/core.controller.js:136-137 in the top 5  Got: top 1 src/core/core.controller.js:622-634 (anonymous), first hit rank 6  Failed Reason: a hit, 
but below rank 5
R4-javascript-20 (line-windows+name)  Expected: src/elements/element.line.js:333-342 in the top 5  Got: top 1 src/helpers/helpers.curve.ts:9-9 (anonymous), first hit rank 6  Failed Reason: a hit, but 
below rank 5
─────────────────────────────────────────────────────────────────────── typescript: 20 queries, hit@5 before (baseline) / after ────────────────────────────────────────────────────────────────────────
                                                                          Case Report (typescript)                                                                          
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                             ┃ baseline ┃ line-windows ┃ Delta       ┃ line-windows+name ┃ Delta       ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ R4-typescript-01 │ past   │ chartjs/src/helpers/helpers.config.ts:98-106                       │ FAIL     │ FAIL         │ same        │ PASS              │ FIXED ✓     │
│ R4-typescript-02 │ inside │ excalidraw/packages/excalidraw/components/App.duplicate.ts:292-304 │ FAIL     │ FAIL         │ same        │ FAIL              │ same        │
│ R4-typescript-03 │ inside │ zod/packages/tsc/generate.ts:66-67                                 │ PASS     │ FAIL         │ REGRESSED ✗ │ FAIL              │ REGRESSED ✗ │
│ R4-typescript-04 │ inside │ chartjs/src/helpers/helpers.config.ts:138-145                      │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-typescript-05 │ past   │ excalidraw/packages/element/src/dragElements.ts:99-104             │ PASS     │ FAIL         │ REGRESSED ✗ │ FAIL              │ REGRESSED ✗ │
│ R4-typescript-06 │ inside │ zod/packages/zod/src/v4/core/registries.ts:37-41                   │ FAIL     │ FAIL         │ same        │ FAIL              │ same        │
│ R4-typescript-07 │ past   │ chartjs/src/elements/element.arc.ts:448-464                        │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-typescript-08 │ inside │ excalidraw/packages/element/src/transform.ts:692-701               │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-typescript-09 │ past   │ zod/packages/bench/init.ts:15-19                                   │ FAIL     │ FAIL         │ same        │ FAIL              │ same        │
│ R4-typescript-10 │ past   │ chartjs/src/helpers/helpers.canvas.ts:237-243                      │ PASS     │ FAIL         │ REGRESSED ✗ │ FAIL              │ REGRESSED ✗ │
│ R4-typescript-11 │ past   │ excalidraw/packages/excalidraw/components/App.flowchart.ts:165-165 │ PASS     │ FAIL         │ REGRESSED ✗ │ PASS              │ same        │
│ R4-typescript-12 │ inside │ zod/packages/zod/src/v4/locales/sv.ts:6-12                         │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-typescript-13 │ past   │ chartjs/src/core/core.adapters.ts:57-62                            │ PASS     │ FAIL         │ REGRESSED ✗ │ PASS              │ same        │
│ R4-typescript-14 │ past   │ excalidraw/packages/element/src/arrows/focus.ts:499-501            │ PASS     │ FAIL         │ REGRESSED ✗ │ FAIL              │ REGRESSED ✗ │
│ R4-typescript-15 │ inside │ zod/packages/zod/src/v4/core/json-schema-processors.ts:430-437     │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-typescript-16 │ past   │ chartjs/src/elements/element.arc.ts:183-189                        │ FAIL     │ PASS         │ FIXED ✓     │ PASS              │ FIXED ✓     │
│ R4-typescript-17 │ inside │ excalidraw/packages/excalidraw/scene/export.ts:367-377             │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-typescript-18 │ inside │ zod/packages/zod/src/v4/locales/km.ts:6-12                         │ FAIL     │ FAIL         │ same        │ FAIL              │ same        │
│ R4-typescript-19 │ past   │ chartjs/src/helpers/helpers.extras.ts:129-131                      │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-typescript-20 │ inside │ excalidraw/packages/excalidraw/snapping.ts:932-940                 │ PASS     │ FAIL         │ REGRESSED ✗ │ FAIL              │ REGRESSED ✗ │
└──────────────────┴────────┴────────────────────────────────────────────────────────────────────┴──────────┴──────────────┴─────────────┴───────────────────┴─────────────┘
  baseline              : 14/20 hit@5
  line-windows          : 8/20 hit@5
  line-windows+name     : 11/20 hit@5
  line-windows          : regressions (before PASS → after FAIL) 7, fixes (before FAIL → after PASS) 1
  line-windows+name     : regressions (before PASS → after FAIL) 5, fixes (before FAIL → after PASS) 2
                Scores (typescript): hit@1 / hit@5 / MRR@10                 
┏━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┓
┃ Arm               ┃ inside 512 (n=10) ┃ past 512 (n=10) ┃     all (n=20) ┃
┡━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━┩
│ baseline          │     5 / 7 / 0.562 │   3 / 7 / 0.489 │ 8 / 14 / 0.525 │
├───────────────────┼───────────────────┼─────────────────┼────────────────┤
│ line-windows      │     5 / 5 / 0.514 │   2 / 3 / 0.237 │  7 / 8 / 0.375 │
├───────────────────┼───────────────────┼─────────────────┼────────────────┤
│ line-windows+name │     3 / 5 / 0.417 │   2 / 6 / 0.368 │ 5 / 11 / 0.392 │
└───────────────────┴───────────────────┴─────────────────┴────────────────┘
  baseline               hit@5 past 512  XXXXXXXXXXXXXX......  7/10  (70%)
  line-windows           hit@5 past 512  XXXXXX..............  3/10  (30%)
  line-windows+name      hit@5 past 512  XXXXXXXXXXXX........  6/10  (60%)
───────────────────────────────────────────────────────────────────────────────────── Failure Details (typescript) ─────────────────────────────────────────────────────────────────────────────────────
R4-typescript-01 (line-windows)  Expected: src/helpers/helpers.config.ts:98-106 in the top 5  Got: top 1 src/core/core.config.js:383-400 (getResolver), first hit rank none in top 10  Failed Reason: no
top-10 chunk overlaps the answer lines
R4-typescript-02 (line-windows)  Expected: packages/excalidraw/components/App.duplicate.ts:292-304 in the top 5  Got: top 1 packages/excalidraw/actions/actionFlip.ts:168-204 (anonymous), first hit 
rank 7  Failed Reason: a hit, but below rank 5
R4-typescript-03 (line-windows)  Expected: packages/tsc/generate.ts:66-67 in the top 5  Got: top 1 packages/bench/metabench.ts:148-198 (BenchmarkJS), first hit rank none in top 10  Failed Reason: no 
top-10 chunk overlaps the answer lines
R4-typescript-05 (line-windows)  Expected: packages/element/src/dragElements.ts:99-104 in the top 5  Got: top 1 packages/excalidraw/components/App.duplicate.ts:366-418 (AppDuplicate), first hit rank 
none in top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-typescript-06 (line-windows)  Expected: packages/zod/src/v4/core/registries.ts:37-41 in the top 5  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:695-718 (finalize), first hit rank none in 
top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-typescript-09 (line-windows)  Expected: packages/bench/init.ts:15-19 in the top 5  Got: top 1 packages/bench/metabench.ts:219-223 (anonymous), first hit rank none in top 10  Failed Reason: no 
top-10 chunk overlaps the answer lines
R4-typescript-10 (line-windows)  Expected: src/helpers/helpers.canvas.ts:237-243 in the top 5  Got: top 1 src/helpers/helpers.canvas.ts:149-154 (DrawPointOptions), first hit rank none in top 10  
Failed Reason: no top-10 chunk overlaps the answer lines
R4-typescript-11 (line-windows)  Expected: packages/excalidraw/components/App.flowchart.ts:165-165 in the top 5  Got: top 1 packages/excalidraw/components/App.flowchart.ts:97-161 
(resolveKeyboardEventToOperation), first hit rank none in top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-typescript-13 (line-windows)  Expected: src/core/core.adapters.ts:57-62 in the top 5  Got: top 1 src/core/core.adapters.ts:12-52 (DateAdapter), first hit rank 6  Failed Reason: a hit, but below 
rank 5
R4-typescript-14 (line-windows)  Expected: packages/element/src/arrows/focus.ts:499-501 in the top 5  Got: top 1 packages/element/src/arrows/focus.ts:37-100 (anonymous), first hit rank none in top 10 
Failed Reason: no top-10 chunk overlaps the answer lines
R4-typescript-18 (line-windows)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the top 5  Got: top 1 packages/zod/src/v4/locales/vi.ts:5-50 (anonymous), first hit rank none in top 10  Failed 
Reason: no top-10 chunk overlaps the answer lines
R4-typescript-20 (line-windows)  Expected: packages/excalidraw/snapping.ts:932-940 in the top 5  Got: top 1 packages/excalidraw/tests/dragCreate.test.tsx:387-427 (anonymous), first hit rank none in 
top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-typescript-02 (line-windows+name)  Expected: packages/excalidraw/components/App.duplicate.ts:292-304 in the top 5  Got: top 1 packages/excalidraw/actions/actionFlip.ts:168-204 (anonymous), first 
hit rank 6  Failed Reason: a hit, but below rank 5
R4-typescript-03 (line-windows+name)  Expected: packages/tsc/generate.ts:66-67 in the top 5  Got: top 1 packages/zod/src/v4/core/json-schema-generator.ts:94-127 (JSONSchemaGenerator), first hit rank 
none in top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-typescript-05 (line-windows+name)  Expected: packages/element/src/dragElements.ts:99-104 in the top 5  Got: top 1 packages/excalidraw/components/App.duplicate.ts:366-418 (AppDuplicate), first hit 
rank 7  Failed Reason: a hit, but below rank 5
R4-typescript-06 (line-windows+name)  Expected: packages/zod/src/v4/core/registries.ts:37-41 in the top 5  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:338-371 (extractDefs), first hit rank 
none in top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-typescript-09 (line-windows+name)  Expected: packages/bench/init.ts:15-19 in the top 5  Got: top 1 packages/bench/metabench.ts:219-223 (anonymous), first hit rank none in top 10  Failed Reason: no 
top-10 chunk overlaps the answer lines
R4-typescript-10 (line-windows+name)  Expected: src/helpers/helpers.canvas.ts:237-243 in the top 5  Got: top 1 src/helpers/helpers.canvas.ts:149-154 (DrawPointOptions), first hit rank none in top 10  
Failed Reason: no top-10 chunk overlaps the answer lines
R4-typescript-14 (line-windows+name)  Expected: packages/element/src/arrows/focus.ts:499-501 in the top 5  Got: top 1 packages/element/src/arrows/focus.ts:271-340 (anonymous), first hit rank none in 
top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-typescript-18 (line-windows+name)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the top 5  Got: top 1 packages/zod/src/v4/locales/vi.ts:5-50 (anonymous), first hit rank none in top 10  
Failed Reason: no top-10 chunk overlaps the answer lines
R4-typescript-20 (line-windows+name)  Expected: packages/excalidraw/snapping.ts:932-940 in the top 5  Got: top 1 packages/excalidraw/snapping.ts:446-504 (anonymous), first hit rank none in top 10  
Failed Reason: no top-10 chunk overlaps the answer lines
─────────────────────────────────────────────────────────────────────────── tsx: 20 queries, hit@5 before (baseline) / after ───────────────────────────────────────────────────────────────────────────
                                                                                Case Report (tsx)                                                                                
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                         ┃ baseline ┃ line-windows ┃ Delta       ┃ line-windows+name ┃ Delta       ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ R4-tsx-01 │ past   │ excalidraw/packages/excalidraw/tests/pixelSnap.test.tsx:248-254                │ PASS     │ FAIL         │ REGRESSED ✗ │ PASS              │ same        │
│ R4-tsx-02 │ past   │ zod/packages/docs/components/platinum.tsx:41-47                                │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-tsx-03 │ past   │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:224-237         │ FAIL     │ PASS         │ FIXED ✓     │ PASS              │ FIXED ✓     │
│ R4-tsx-04 │ inside │ zod/packages/docs/components/github-star-pill.tsx:4-6                          │ FAIL     │ FAIL         │ same        │ FAIL              │ same        │
│ R4-tsx-05 │ inside │ excalidraw/packages/excalidraw/tests/fitToContent.test.tsx:276-280             │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-tsx-06 │ inside │ zod/packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32                         │ FAIL     │ FAIL         │ same        │ FAIL              │ same        │
│ R4-tsx-07 │ past   │ excalidraw/packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109  │ FAIL     │ FAIL         │ same        │ FAIL              │ same        │
│ R4-tsx-08 │ past   │ zod/packages/docs/app/og.png/route.tsx:81-89                                   │ FAIL     │ PASS         │ FIXED ✓     │ PASS              │ FIXED ✓     │
│ R4-tsx-09 │ inside │ excalidraw/packages/excalidraw/tests/flip.test.tsx:860-872                     │ FAIL     │ FAIL         │ same        │ FAIL              │ same        │
│ R4-tsx-10 │ inside │ zod/packages/docs/app/blog//page.tsx:45-50                                     │ FAIL     │ FAIL         │ same        │ FAIL              │ same        │
│ R4-tsx-11 │ inside │ excalidraw/packages/excalidraw/tests/onDuplicate.test.tsx:154-162              │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-tsx-12 │ inside │ zod/packages/docs/components/silver.tsx:29-34                                  │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-tsx-13 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 │ PASS     │ PASS         │ same        │ FAIL              │ REGRESSED ✗ │
│ R4-tsx-14 │ past   │ zod/packages/docs/components/blog-toc.tsx:76-78                                │ PASS     │ FAIL         │ REGRESSED ✗ │ FAIL              │ REGRESSED ✗ │
│ R4-tsx-15 │ past   │ excalidraw/packages/element/tests/resize.test.tsx:1349-1355                    │ PASS     │ FAIL         │ REGRESSED ✗ │ FAIL              │ REGRESSED ✗ │
│ R4-tsx-16 │ inside │ zod/packages/docs/app/blog/page.tsx:8-10                                       │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-tsx-17 │ past   │ excalidraw/packages/excalidraw/tests/search.test.tsx:89-94                     │ PASS     │ FAIL         │ REGRESSED ✗ │ FAIL              │ REGRESSED ✗ │
│ R4-tsx-18 │ inside │ zod/packages/docs/components/blog-toc.tsx:50-53                                │ PASS     │ PASS         │ same        │ PASS              │ same        │
│ R4-tsx-19 │ past   │ excalidraw/excalidraw-app/ExcalidrawPlusIframeExport.tsx:147-150               │ FAIL     │ PASS         │ FIXED ✓     │ PASS              │ FIXED ✓     │
│ R4-tsx-20 │ inside │ zod/packages/docs/components/bronze.tsx:3-8                                    │ PASS     │ PASS         │ same        │ PASS              │ same        │
└───────────┴────────┴────────────────────────────────────────────────────────────────────────────────┴──────────┴──────────────┴─────────────┴───────────────────┴─────────────┘
  baseline              : 12/20 hit@5
  line-windows          : 11/20 hit@5
  line-windows+name     : 11/20 hit@5
  line-windows          : regressions (before PASS → after FAIL) 4, fixes (before FAIL → after PASS) 3
  line-windows+name     : regressions (before PASS → after FAIL) 4, fixes (before FAIL → after PASS) 3
                    Scores (tsx): hit@1 / hit@5 / MRR@10                    
┏━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┓
┃ Arm               ┃ inside 512 (n=10) ┃ past 512 (n=10) ┃     all (n=20) ┃
┡━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━┩
│ baseline          │     3 / 6 / 0.463 │   3 / 6 / 0.417 │ 6 / 12 / 0.440 │
├───────────────────┼───────────────────┼─────────────────┼────────────────┤
│ line-windows      │     6 / 6 / 0.639 │   1 / 5 / 0.270 │ 7 / 11 / 0.455 │
├───────────────────┼───────────────────┼─────────────────┼────────────────┤
│ line-windows+name │     6 / 6 / 0.624 │   2 / 5 / 0.343 │ 8 / 11 / 0.483 │
└───────────────────┴───────────────────┴─────────────────┴────────────────┘
  baseline               hit@5 past 512  XXXXXXXXXXXX........  6/10  (60%)
  line-windows           hit@5 past 512  XXXXXXXXXX..........  5/10  (50%)
  line-windows+name      hit@5 past 512  XXXXXXXXXX..........  5/10  (50%)
──────────────────────────────────────────────────────────────────────────────────────── Failure Details (tsx) ─────────────────────────────────────────────────────────────────────────────────────────
R4-tsx-01 (line-windows)  Expected: packages/excalidraw/tests/pixelSnap.test.tsx:248-254 in the top 5  Got: top 1 packages/excalidraw/tests/pixelSnap.test.tsx:196-241 (anonymous), first hit rank none 
in top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-tsx-04 (line-windows)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the top 5  Got: top 1 packages/docs/components/github-star-pill.tsx:28-50 (GitHubStarPill), first hit rank 8  
Failed Reason: a hit, but below rank 5
R4-tsx-06 (line-windows)  Expected: packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32 in the top 5  Got: top 1 packages/docs/app/blog//page.tsx:65-101 (Page), first hit rank 7  Failed Reason: a hit, 
but below rank 5
R4-tsx-07 (line-windows)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the top 5  Got: top 1 packages/excalidraw/components/TTDDialog/Chat/useChatAgent.ts:22-35 
(anonymous), first hit rank none in top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-tsx-09 (line-windows)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the top 5  Got: top 1 packages/excalidraw/tests/flip.test.tsx:419-460 (anonymous), first hit rank 8  Failed 
Reason: a hit, but below rank 5
R4-tsx-10 (line-windows)  Expected: packages/docs/app/blog//page.tsx:45-50 in the top 5  Got: top 1 packages/docs/components/blog-toc.tsx:25-57 (BlogToc), first hit rank none in top 10  Failed Reason:
no top-10 chunk overlaps the answer lines
R4-tsx-14 (line-windows)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the top 5  Got: top 1 packages/docs/components/scroller.tsx:23-28 (handleScroll), first hit rank none in top 10  
Failed Reason: no top-10 chunk overlaps the answer lines
R4-tsx-15 (line-windows)  Expected: packages/element/tests/resize.test.tsx:1349-1355 in the top 5  Got: top 1 packages/element/tests/resize.test.tsx:1282-1333 (anonymous), first hit rank none in top 
10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-tsx-17 (line-windows)  Expected: packages/excalidraw/tests/search.test.tsx:89-94 in the top 5  Got: top 1 packages/excalidraw/tests/search.test.tsx:33-77 (anonymous), first hit rank 6  Failed 
Reason: a hit, but below rank 5
R4-tsx-04 (line-windows+name)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the top 5  Got: top 1 packages/docs/components/github-star-pill.tsx:8-10 (GitHubMark), first hit rank 9  
Failed Reason: a hit, but below rank 5
R4-tsx-06 (line-windows+name)  Expected: packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32 in the top 5  Got: top 1 packages/docs/app/blog//page.tsx:65-101 (Page), first hit rank 8  Failed Reason: a 
hit, but below rank 5
R4-tsx-07 (line-windows+name)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the top 5  Got: top 1 packages/excalidraw/components/TTDDialog/Chat/useChatAgent.ts:22-35
(anonymous), first hit rank none in top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-tsx-09 (line-windows+name)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the top 5  Got: top 1 packages/excalidraw/tests/flip.test.tsx:419-460 (anonymous), first hit rank none in 
top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-tsx-10 (line-windows+name)  Expected: packages/docs/app/blog//page.tsx:45-50 in the top 5  Got: top 1 packages/docs/app/blog/page.tsx:37-61 (BlogIndexPage), first hit rank none in top 10  Failed 
Reason: no top-10 chunk overlaps the answer lines
R4-tsx-13 (line-windows+name)  Expected: packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 in the top 5  Got: top 1 
packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:573-616 (anonymous), first hit rank 10  Failed Reason: a hit, but below rank 5
R4-tsx-14 (line-windows+name)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the top 5  Got: top 1 packages/docs/components/scroller.tsx:23-28 (handleScroll), first hit rank none in top 10 
Failed Reason: no top-10 chunk overlaps the answer lines
R4-tsx-15 (line-windows+name)  Expected: packages/element/tests/resize.test.tsx:1349-1355 in the top 5  Got: top 1 packages/element/tests/resize.test.tsx:1282-1333 (anonymous), first hit rank none in 
top 10  Failed Reason: no top-10 chunk overlaps the answer lines
R4-tsx-17 (line-windows+name)  Expected: packages/excalidraw/tests/search.test.tsx:89-94 in the top 5  Got: top 1 packages/excalidraw/tests/search.test.tsx:33-77 (anonymous), first hit rank 6  Failed 
Reason: a hit, but below rank 5
────────────────────────────────────────────────────────────────────────────────── Index facts per arm (all 5 repos) ───────────────────────────────────────────────────────────────────────────────────
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┓
┃ Measure                                             ┃ baseline ┃ line-windows ┃ line-windows+name ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━┩
│ Chunks made                                         │    11845 │        14396 │             14396 │
├─────────────────────────────────────────────────────┼──────────┼──────────────┼───────────────────┤
│ Chunks indexed                                      │    11825 │        14248 │             14248 │
├─────────────────────────────────────────────────────┼──────────┼──────────────┼───────────────────┤
│ Chunks lost to ID collisions (overwritten)          │       20 │          148 │               148 │
├─────────────────────────────────────────────────────┼──────────┼──────────────┼───────────────────┤
│ Indexed chunks over 512 tokens (embedder cuts them) │     1067 │            5 │              1218 │
├─────────────────────────────────────────────────────┼──────────┼──────────────┼───────────────────┤
│ Indexed chunks with a name header                   │        0 │            0 │              2423 │
├─────────────────────────────────────────────────────┼──────────┼──────────────┼───────────────────┤
│ Seconds: chunking (not compared)                    │     1.03 │        26.37 │             22.87 │
├─────────────────────────────────────────────────────┼──────────┼──────────────┼───────────────────┤
│ Seconds: embed + search, run 1 (not compared)       │    466.1 │        631.1 │             620.2 │
└─────────────────────────────────────────────────────┴──────────┴──────────────┴───────────────────┘
─────────────────────────────────────────────────────────────────────────────────────────── Overall Summary ────────────────────────────────────────────────────────────────────────────────────────────
  Repeat runs: stable (run 1 = run 2, seconds excluded)
                                     Results per language: hit@5 all / hit@5 past 512 / MRR@10 all                                     
┏━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┓
┃ Arm               ┃ python               ┃ javascript           ┃ typescript           ┃ tsx                  ┃ total hit@5 (of 80) ┃
┡━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━┩
│ baseline          │ 16/20 | 8/10 | 0.615 │ 14/20 | 6/10 | 0.560 │ 14/20 | 7/10 | 0.525 │ 12/20 | 6/10 | 0.440 │ 56                  │
├───────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼─────────────────────┤
│ line-windows      │ 15/20 | 8/10 | 0.412 │ 13/20 | 6/10 | 0.544 │ 8/20 | 3/10 | 0.375  │ 11/20 | 5/10 | 0.455 │ 47                  │
├───────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼─────────────────────┤
│ line-windows+name │ 17/20 | 9/10 | 0.425 │ 14/20 | 7/10 | 0.627 │ 11/20 | 6/10 | 0.392 │ 11/20 | 5/10 | 0.483 │ 53                  │
└───────────────────┴──────────────────────┴──────────────────────┴──────────────────────┴──────────────────────┴─────────────────────┘
╭───────────────────────────────────────────────────────────────────────────────────────────── Conclusion ─────────────────────────────────────────────────────────────────────────────────────────────╮
│ Verdict: baseline finds the answer in the top 5 for 56/80 queries; line-windows: 47/80; line-windows+name: 53/80.                                                                                    │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯

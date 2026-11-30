```
╭──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ P4 round 7, model 1: jina-embeddings-v2-base-code under the kept 6d stack                                                                                                                            │
╰─────────────────────────────────────────────────────────────────────── 2 runs x 4 arms x (120 dev + 40 held-out + 40 GitHub) ────────────────────────────────────────────────────────────────────────╯
 Gate: wrapper rerun vs saved round-6 ranks (dev + held-out, all 50  
                             per query)                              
┏━━━━━━━━━━┳━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ arm      ┃ run ┃ queries differing ┃ dev span@5 ┃ held-out span@5 ┃
┡━━━━━━━━━━╇━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ bge-base │ 1   │ 0                 │ 88         │ 19              │
│ bge-base │ 2   │ 0                 │ 88         │ 19              │
│ bge-6d   │ 1   │ 0                 │ 99         │ 23              │
│ bge-6d   │ 2   │ 0                 │ 99         │ 23              │
└──────────┴─────┴───────────────────┴────────────┴─────────────────┘
              dev (all, n=120): strict span-hit@5, with alternates, unit-hit@5, near@10, recall@50               
┏━━━━━━━━━━┳━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━┳━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┓
┃ arm      ┃ run ┃ span@5                    ┃ alt@5 ┃ unit@5 ┃ near@10 ┃ span recall@10/20/50 ┃ unit recall@50 ┃
┡━━━━━━━━━━╇━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━╇━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━┩
│ bge-base │ 1   │ XXXXXXX...  88/120  (73%) │ 90    │ 91     │ 93      │ 97/102/109           │ 113            │
│ bge-base │ 2   │ XXXXXXX...  88/120  (73%) │ 90    │ 91     │ 93      │ 97/102/109           │ 113            │
│ bge-6d   │ 1   │ XXXXXXXX..  99/120  (82%) │ 103   │ 104    │ 101     │ 105/106/109          │ 113            │
│ bge-6d   │ 2   │ XXXXXXXX..  99/120  (82%) │ 103   │ 104    │ 101     │ 105/106/109          │ 113            │
│ m1-base  │ 1   │ XXXXXXX...  87/120  (72%) │ 90    │ 91     │ 91      │ 96/105/111           │ 114            │
│ m1-base  │ 2   │ XXXXXXX...  87/120  (72%) │ 90    │ 91     │ 91      │ 96/105/111           │ 114            │
│ m1-6d    │ 1   │ XXXXXXXX..  98/120  (82%) │ 102   │ 103    │ 100     │ 103/107/111          │ 114            │
│ m1-6d    │ 2   │ XXXXXXXX..  98/120  (82%) │ 102   │ 103    │ 100     │ 103/107/111          │ 114            │
└──────────┴─────┴───────────────────────────┴───────┴────────┴─────────┴──────────────────────┴────────────────┘
                                                dev per language (run 1): span hit@1/hit@5/MRR@10 | unit hit@5 | positions span@5 | span recall@10/20/50                                                
┏━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ arm      ┃ python                                       ┃ javascript                                   ┃ typescript                                   ┃ tsx                                          ┃
┡━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ bge-base │ 11/25/0.551 | 25 | inside:13/15 past:12/15 | │ 18/25/0.722 | 23 | past:13/15 inside:12/15 | │ 9/18/0.453 | 17 | past:8/15 inside:10/15 |   │ 13/20/0.527 | 26 | past:9/15 inside:11/15 |  │
│          │ 27/28/29                                     │ 26/28/28                                     │ 22/24/25                                     │ 22/22/27                                     │
│ bge-6d   │ 17/27/0.714 | 27 | inside:14/15 past:13/15 | │ 20/26/0.764 | 25 | past:14/15 inside:12/15 | │ 16/24/0.624 | 25 | past:10/15 inside:14/15 | │ 18/22/0.662 | 27 | past:11/15 inside:11/15 | │
│          │ 29/29/29                                     │ 27/27/28                                     │ 24/25/25                                     │ 25/25/27                                     │
│ m1-base  │ 15/24/0.641 | 27 | inside:13/15 past:11/15 | │ 17/25/0.670 | 24 | past:13/15 inside:12/15 | │ 11/17/0.461 | 15 | past:9/15 inside:8/15 |   │ 12/21/0.529 | 25 | past:10/15 inside:11/15 | │
│          │ 26/29/30                                     │ 26/28/29                                     │ 21/22/24                                     │ 23/26/28                                     │
│ m1-6d    │ 17/27/0.714 | 27 | inside:14/15 past:13/15 | │ 20/26/0.764 | 25 | past:14/15 inside:12/15 | │ 16/22/0.609 | 23 | past:10/15 inside:12/15 | │ 18/23/0.668 | 28 | past:11/15 inside:12/15 | │
│          │ 29/30/30                                     │ 27/28/29                                     │ 22/23/24                                     │ 25/26/28                                     │
└──────────┴──────────────────────────────────────────────┴──────────────────────────────────────────────┴──────────────────────────────────────────────┴──────────────────────────────────────────────┘
  dev: m1-6d vs bge-6d per question, strict span-hit@5 (run 1; run 2  
                            checked below)                            
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━┓
┃ id               ┃ bge-6d ┃ m1-6d ┃ delta     ┃ m1-base ┃ bge-base ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━┩
│ R4-python-01     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-python-02     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-python-03     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-python-04     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-python-05     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-python-06     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-python-07     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-python-08     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-python-09     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-python-10     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-python-11     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-python-12     │ PASS   │ PASS  │ same      │ FAIL    │ FAIL     │
│ R4-python-13     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-python-14     │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R4-python-15     │ FAIL   │ FAIL  │ same      │ FAIL    │ PASS     │
│ R4-python-16     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-python-17     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-python-18     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-python-19     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-python-20     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-javascript-01 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-javascript-02 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-javascript-03 │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R4-javascript-04 │ PASS   │ PASS  │ same      │ FAIL    │ PASS     │
│ R4-javascript-05 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-javascript-06 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-javascript-07 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-javascript-08 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-javascript-09 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-javascript-10 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-javascript-11 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-javascript-12 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-javascript-13 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-javascript-14 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-javascript-15 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-javascript-16 │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R4-javascript-17 │ PASS   │ PASS  │ same      │ PASS    │ FAIL     │
│ R4-javascript-18 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-javascript-19 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-javascript-20 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-typescript-01 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-typescript-02 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-typescript-03 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-typescript-04 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-typescript-05 │ PASS   │ PASS  │ same      │ FAIL    │ PASS     │
│ R4-typescript-06 │ PASS   │ PASS  │ same      │ FAIL    │ FAIL     │
│ R4-typescript-07 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-typescript-08 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-typescript-09 │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R4-typescript-10 │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R4-typescript-11 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-typescript-12 │ PASS   │ FAIL  │ REGRESSED │ FAIL    │ PASS     │
│ R4-typescript-13 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-typescript-14 │ PASS   │ PASS  │ same      │ PASS    │ FAIL     │
│ R4-typescript-15 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-typescript-16 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-typescript-17 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-typescript-18 │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R4-typescript-19 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-typescript-20 │ PASS   │ PASS  │ same      │ PASS    │ FAIL     │
│ R4-tsx-01        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-tsx-02        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-tsx-03        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-tsx-04        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R4-tsx-05        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-tsx-06        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-tsx-07        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R4-tsx-08        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-tsx-09        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R4-tsx-10        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R4-tsx-11        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-tsx-12        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-tsx-13        │ PASS   │ PASS  │ same      │ PASS    │ FAIL     │
│ R4-tsx-14        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R4-tsx-15        │ PASS   │ PASS  │ same      │ PASS    │ FAIL     │
│ R4-tsx-16        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-tsx-17        │ PASS   │ PASS  │ same      │ FAIL    │ PASS     │
│ R4-tsx-18        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-tsx-19        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R4-tsx-20        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-python-01     │ PASS   │ PASS  │ same      │ FAIL    │ FAIL     │
│ R5-python-02     │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R5-python-03     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-python-04     │ PASS   │ PASS  │ same      │ FAIL    │ FAIL     │
│ R5-python-05     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-python-06     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-python-07     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-python-08     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-python-09     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-python-10     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-javascript-01 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-javascript-02 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-javascript-03 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-javascript-04 │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R5-javascript-05 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-javascript-06 │ PASS   │ PASS  │ same      │ FAIL    │ FAIL     │
│ R5-javascript-07 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-javascript-08 │ FAIL   │ FAIL  │ same      │ PASS    │ PASS     │
│ R5-javascript-09 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-javascript-10 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-typescript-01 │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R5-typescript-02 │ PASS   │ PASS  │ same      │ FAIL    │ FAIL     │
│ R5-typescript-03 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-typescript-04 │ PASS   │ FAIL  │ REGRESSED │ FAIL    │ PASS     │
│ R5-typescript-05 │ PASS   │ PASS  │ same      │ PASS    │ FAIL     │
│ R5-typescript-06 │ PASS   │ PASS  │ same      │ FAIL    │ PASS     │
│ R5-typescript-07 │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R5-typescript-08 │ PASS   │ PASS  │ same      │ FAIL    │ FAIL     │
│ R5-typescript-09 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-typescript-10 │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R5-tsx-01        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R5-tsx-02        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-tsx-03        │ FAIL   │ PASS  │ FIXED     │ FAIL    │ FAIL     │
│ R5-tsx-04        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-tsx-05        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-tsx-06        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-tsx-07        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-tsx-08        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R5-tsx-09        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R5-tsx-10        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
└──────────────────┴────────┴───────┴───────────┴─────────┴──────────┘
dev totals: m1-6d 98 passes, bge-6d 99; fixes 1 ['R5-tsx-03']; regressions 2 ['R4-typescript-12', 'R5-typescript-04']
dev secondary (no verdict) m1-base vs bge-base: fixes 6, losses 7
dev failure details (m1-6d misses):
  R4-python-14: expected requests/src/requests/models.py:812-816; got top1 src/requests/adapters.py:239-267; no strict hit in the top 10
  R4-python-15: expected flask/src/flask/sansio/scaffold.py:110-126; got top1 src/flask/sansio/app.py:869-892; first strict hit at rank 7
  R4-javascript-03: expected chartjs/src/core/core.scale.js:174-177; got top1 src/core/core.config.js:93-104; no strict hit in the top 10
  R4-javascript-16: expected chartjs/src/core/core.scale.js:185-197; got top1 src/core/core.layouts.js:345-378; no strict hit in the top 10
  R4-typescript-09: expected zod/packages/bench/init.ts:15-19; got top1 packages/bench/compile-output.ts:182-190; no strict hit in the top 10
  R4-typescript-10: expected chartjs/src/helpers/helpers.canvas.ts:237-243; got top1 src/helpers/helpers.canvas.ts:167-217; no strict hit in the top 10
  R4-typescript-12: expected zod/packages/zod/src/v4/locales/sv.ts:6-12; got top1 packages/zod/src/v4/locales/no.ts:5-47; no strict hit in the top 10
  R4-typescript-18: expected zod/packages/zod/src/v4/locales/km.ts:6-12; got top1 packages/zod/src/v4/locales/he.ts:5-29; no strict hit in the top 10
  R4-tsx-04: expected zod/packages/docs/components/github-star-pill.tsx:4-6; got top1 packages/docs/components/github-star-pill.tsx:8-10; first strict hit at rank 6
  R4-tsx-07: expected excalidraw/packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109; got top1 packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:153-206; first strict hit at 
rank 9
  R4-tsx-09: expected excalidraw/packages/excalidraw/tests/flip.test.tsx:860-872; got top1 packages/excalidraw/actions/actionFlip.test.tsx:83-128; no strict hit in the top 10
  R4-tsx-10: expected zod/packages/docs/app/blog//page.tsx:45-50; got top1 packages/docs/app/blog//page.tsx:65-100; no strict hit in the top 10
  R4-tsx-14: expected zod/packages/docs/components/blog-toc.tsx:76-78; got top1 packages/docs/components/scroller.tsx:7-31; no strict hit in the top 10
  R5-python-02: expected requests/src/requests/models.py:958-959; got top1 src/requests/exceptions.py:138-139; first strict hit at rank 6
  R5-javascript-04: expected chartjs/src/core/core.animation.js:67-72; got top1 src/core/core.animations.js:73-132; no strict hit in the top 10
  R5-javascript-08: expected chartjs/src/plugins/plugin.tooltip.js:536-543; got top1 src/plugins/plugin.tooltip.js:576-623; first strict hit at rank 6
  R5-typescript-01: expected zod/packages/zod/src/v4/locales/eo.ts:70-72; got top1 packages/zod/src/v4/locales/hr.ts:75-102; no strict hit in the top 10
  R5-typescript-04: expected zod/packages/zod/src/v4/locales/ja.ts:6-12; got top1 packages/zod/src/v4/locales/ur.ts:5-39; no strict hit in the top 10
  R5-typescript-07: expected zod/packages/zod/src/v4/locales/gu.ts:105-109; got top1 packages/zod/src/v4/core/errors.ts:98-106; no strict hit in the top 10
  R5-typescript-10: expected zod/packages/zod/src/v4/locales/fr.ts:69-69; got top1 packages/zod/src/v4/locales/he.ts:5-29; no strict hit in the top 10
  R5-tsx-01: expected excalidraw/packages/excalidraw/actions/actionDeleteSelected.tsx:311-316; got top1 packages/excalidraw/components/App.selection.ts:498-504; no strict hit in the top 10
  R5-tsx-09: expected excalidraw/packages/excalidraw/actions/actionFlip.test.tsx:156-158; got top1 packages/excalidraw/actions/actionFlip.test.tsx:83-128; no strict hit in the top 10
                                                      dev: gold (span) in a leg's own top 200 but not in the fused 50, run 1                                                       
┏━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ arm      ┃ vector leg ┃ bm25 leg ┃ either leg ┃ ids (either)                                                                                                                    ┃
┡━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ bge-base │ 7          │ 6        │ 9          │ R4-javascript-03 R4-python-14 R4-typescript-18 R5-tsx-01 R5-tsx-03 R5-tsx-09 R5-typescript-01 R5-typescript-07 R5-typescript-10 │
│ m1-base  │ 7          │ 3        │ 8          │ R4-javascript-16 R4-tsx-09 R4-typescript-12 R5-tsx-09 R5-typescript-01 R5-typescript-04 R5-typescript-07 R5-typescript-10       │
└──────────┴────────────┴──────────┴────────────┴─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
            heldout (all, n=40): strict span-hit@5, with alternates, unit-hit@5, near@10, recall@50             
┏━━━━━━━━━━┳━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━┳━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┓
┃ arm      ┃ run ┃ span@5                   ┃ alt@5 ┃ unit@5 ┃ near@10 ┃ span recall@10/20/50 ┃ unit recall@50 ┃
┡━━━━━━━━━━╇━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━╇━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━┩
│ bge-base │ 1   │ XXXXX.....  19/40  (48%) │ -     │ 21     │ 21      │ 24/29/32             │ 33             │
│ bge-base │ 2   │ XXXXX.....  19/40  (48%) │ -     │ 21     │ 21      │ 24/29/32             │ 33             │
│ bge-6d   │ 1   │ XXXXXX....  23/40  (57%) │ -     │ 23     │ 25      │ 27/30/32             │ 33             │
│ bge-6d   │ 2   │ XXXXXX....  23/40  (57%) │ -     │ 23     │ 25      │ 27/30/32             │ 33             │
│ m1-base  │ 1   │ XXXX......  18/40  (45%) │ -     │ 24     │ 23      │ 26/29/32             │ 33             │
│ m1-base  │ 2   │ XXXX......  18/40  (45%) │ -     │ 24     │ 23      │ 26/29/32             │ 33             │
│ m1-6d    │ 1   │ XXXXXX....  23/40  (57%) │ -     │ 22     │ 25      │ 27/31/32             │ 33             │
│ m1-6d    │ 2   │ XXXXXX....  23/40  (57%) │ -     │ 22     │ 25      │ 27/31/32             │ 33             │
└──────────┴─────┴──────────────────────────┴───────┴────────┴─────────┴──────────────────────┴────────────────┘
                                              heldout per language (run 1): span hit@1/hit@5/MRR@10 | unit hit@5 | positions span@5 | span recall@10/20/50                                              
┏━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ arm      ┃ python                                        ┃ javascript                                    ┃ typescript                                  ┃ tsx                                         ┃
┡━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ bge-base │ 3/8/0.518 | 7 | inside:4/5 past:4/5 | 9/10/10 │ 4/5/0.477 | 6 | past:3/5 inside:2/5 | 8/9/9   │ 2/3/0.248 | 5 | past:1/5 inside:2/5 | 4/6/7 │ 1/3/0.200 | 3 | inside:1/5 past:2/5 | 3/4/6 │
│ bge-6d   │ 7/9/0.783 | 9 | inside:5/5 past:4/5 | 9/10/10 │ 3/7/0.479 | 7 | past:4/5 inside:3/5 | 9/9/9   │ 3/4/0.342 | 4 | past:2/5 inside:2/5 | 5/7/7 │ 2/3/0.248 | 3 | inside:1/5 past:2/5 | 4/4/6 │
│ m1-base  │ 4/5/0.528 | 6 | inside:3/5 past:2/5 |         │ 3/6/0.462 | 7 | past:4/5 inside:2/5 | 8/10/10 │ 2/5/0.320 | 7 | past:2/5 inside:3/5 | 5/5/6 │ 2/2/0.212 | 4 | inside:1/5 past:1/5 | 3/4/6 │
│          │ 10/10/10                                      │                                               │                                             │                                             │
│ m1-6d    │ 7/9/0.783 | 9 | inside:5/5 past:4/5 | 9/10/10 │ 3/7/0.492 | 7 | past:4/5 inside:3/5 | 9/10/10 │ 3/4/0.320 | 4 | past:2/5 inside:2/5 | 4/5/6 │ 2/3/0.245 | 2 | inside:1/5 past:2/5 | 5/6/6 │
└──────────┴───────────────────────────────────────────────┴───────────────────────────────────────────────┴─────────────────────────────────────────────┴─────────────────────────────────────────────┘
heldout: m1-6d vs bge-6d per question, strict span-hit@5 (run 1; run 2
                            checked below)                            
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━┓
┃ id               ┃ bge-6d ┃ m1-6d ┃ delta     ┃ m1-base ┃ bge-base ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━┩
│ R6-python-01     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R6-python-02     │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R6-python-03     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R6-python-04     │ PASS   │ PASS  │ same      │ FAIL    │ PASS     │
│ R6-python-05     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R6-python-06     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R6-python-07     │ PASS   │ PASS  │ same      │ FAIL    │ FAIL     │
│ R6-python-08     │ PASS   │ PASS  │ same      │ FAIL    │ PASS     │
│ R6-python-09     │ PASS   │ PASS  │ same      │ FAIL    │ PASS     │
│ R6-python-10     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R6-javascript-01 │ PASS   │ PASS  │ same      │ FAIL    │ FAIL     │
│ R6-javascript-02 │ PASS   │ PASS  │ same      │ FAIL    │ FAIL     │
│ R6-javascript-03 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R6-javascript-04 │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R6-javascript-05 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R6-javascript-06 │ FAIL   │ FAIL  │ same      │ FAIL    │ PASS     │
│ R6-javascript-07 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R6-javascript-08 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R6-javascript-09 │ FAIL   │ FAIL  │ same      │ PASS    │ FAIL     │
│ R6-javascript-10 │ PASS   │ PASS  │ same      │ PASS    │ FAIL     │
│ R6-typescript-01 │ PASS   │ FAIL  │ REGRESSED │ FAIL    │ FAIL     │
│ R6-typescript-02 │ PASS   │ PASS  │ same      │ PASS    │ FAIL     │
│ R6-typescript-03 │ FAIL   │ FAIL  │ same      │ PASS    │ FAIL     │
│ R6-typescript-04 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R6-typescript-05 │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R6-typescript-06 │ FAIL   │ PASS  │ FIXED     │ PASS    │ PASS     │
│ R6-typescript-07 │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R6-typescript-08 │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R6-typescript-09 │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R6-typescript-10 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R6-tsx-01        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R6-tsx-02        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R6-tsx-03        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R6-tsx-04        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R6-tsx-05        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R6-tsx-06        │ PASS   │ PASS  │ same      │ FAIL    │ FAIL     │
│ R6-tsx-07        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R6-tsx-08        │ FAIL   │ FAIL  │ same      │ FAIL    │ PASS     │
│ R6-tsx-09        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R6-tsx-10        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
└──────────────────┴────────┴───────┴───────────┴─────────┴──────────┘
heldout totals: m1-6d 23 passes, bge-6d 23; fixes 1 ['R6-typescript-06']; regressions 1 ['R6-typescript-01']
heldout secondary (no verdict) m1-base vs bge-base: fixes 4, losses 5
heldout failure details (m1-6d misses):
  R6-python-02: expected requests/src/requests/models.py:544-546; got top1 src/requests/adapters.py:507-556; no strict hit in the top 10
  R6-javascript-04: expected chartjs/src/plugins/plugin.title.js:35-38; got top1 src/platform/platform.dom.js:213-224; no strict hit in the top 10
  R6-javascript-06: expected chartjs/src/plugins/plugin.tooltip.js:173-174; got top1 src/plugins/plugin.tooltip.js:911-962; first strict hit at rank 7
  R6-javascript-09: expected chartjs/src/core/core.scale.js:860-869; got top1 src/core/core.scale.js:665-705; first strict hit at rank 9
  R6-typescript-01: expected zod/packages/zod/src/v4/locales/ms.ts:55-60; got top1 packages/zod/src/v4/locales/az.ts:61-84; no strict hit in the top 10
  R6-typescript-03: expected zod/packages/bench/memory/own-props.ts:21-24; got top1 packages/zod/src/v4/core/json-schema-processors.ts:425-474; no strict hit in the top 10
  R6-typescript-05: expected zod/packages/zod/src/v4/locales/th.ts:79-79; got top1 packages/zod/src/v4/locales/be.ts:135-155; no strict hit in the top 10
  R6-typescript-07: expected zod/packages/zod/src/v4/locales/nl.ts:79-79; got top1 packages/zod/src/v4/locales/he.ts:137-165; no strict hit in the top 10
  R6-typescript-08: expected excalidraw/packages/excalidraw/renderer/staticSvgScene.ts:935-937; got top1 packages/excalidraw/tests/hostAbstraction.test.tsx:439-488; no strict hit in the top 10
  R6-typescript-09: expected zod/packages/zod/src/v4/locales/ta.ts:55-62; got top1 packages/zod/src/v4/locales/ckb.ts:52-95; no strict hit in the top 10
  R6-tsx-01: expected excalidraw/excalidraw-app/components/TopErrorBoundary.tsx:63-72; got top1 packages/excalidraw/components/ConfirmDialog.tsx:62-74; first strict hit at rank 9
  R6-tsx-02: expected excalidraw/packages/excalidraw/tests/elementLocking.test.tsx:69-72; got top1 packages/element/src/dragElements.ts:155-184; no strict hit in the top 10
  R6-tsx-03: expected excalidraw/packages/excalidraw/tests/dragCreate.test.tsx:519-529; got top1 packages/excalidraw/components/App.pan.ts:223-274; no strict hit in the top 10
  R6-tsx-04: expected excalidraw/packages/element/tests/frame.test.tsx:114-114; got top1 packages/element/tests/frame.test.tsx:1163-1221; no strict hit in the top 10
  R6-tsx-08: expected excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:619-620; got top1 packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:499-511; first strict hit at 
rank 7
  R6-tsx-09: expected excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:556-559; got top1 packages/excalidraw/components/ConvertElementTypePopup.tsx:161-194; no strict hit in the top 10
  R6-tsx-10: expected excalidraw/packages/excalidraw/components/TTDDialog/MermaidToExcalidraw.tsx:197-210; got top1 packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:152-163; no strict hit in
the top 10
                                     heldout: gold (span) in a leg's own top 200 but not in the fused 50, run 1                                      
┏━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ arm      ┃ vector leg ┃ bm25 leg ┃ either leg ┃ ids (either)                                                                                      ┃
┡━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ bge-base │ 6          │ 2        │ 6          │ R6-javascript-04 R6-tsx-01 R6-tsx-03 R6-typescript-07 R6-typescript-08 R6-typescript-09           │
│ m1-base  │ 5          │ 4        │ 7          │ R6-tsx-03 R6-tsx-04 R6-tsx-10 R6-typescript-01 R6-typescript-05 R6-typescript-07 R6-typescript-09 │
└──────────┴────────────┴──────────┴────────────┴───────────────────────────────────────────────────────────────────────────────────────────────────┘
             github (all, n=40): strict span-hit@5, with alternates, unit-hit@5, near@10, recall@50             
┏━━━━━━━━━━┳━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━┳━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┓
┃ arm      ┃ run ┃ span@5                   ┃ alt@5 ┃ unit@5 ┃ near@10 ┃ span recall@10/20/50 ┃ unit recall@50 ┃
┡━━━━━━━━━━╇━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━╇━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━┩
│ bge-base │ 1   │ XXXXXX....  24/40  (60%) │ -     │ 22     │ 25      │ 29/31/32             │ 33             │
│ bge-base │ 2   │ XXXXXX....  24/40  (60%) │ -     │ 22     │ 25      │ 29/31/32             │ 33             │
│ bge-6d   │ 1   │ XXXXXXX...  28/40  (70%) │ -     │ 22     │ 30      │ 29/32/32             │ 33             │
│ bge-6d   │ 2   │ XXXXXXX...  28/40  (70%) │ -     │ 22     │ 30      │ 29/32/32             │ 33             │
│ m1-base  │ 1   │ XXXXXXX...  27/40  (68%) │ -     │ 21     │ 28      │ 31/33/34             │ 30             │
│ m1-base  │ 2   │ XXXXXXX...  27/40  (68%) │ -     │ 21     │ 28      │ 31/33/34             │ 30             │
│ m1-6d    │ 1   │ XXXXXXX...  28/40  (70%) │ -     │ 21     │ 30      │ 30/32/34             │ 30             │
│ m1-6d    │ 2   │ XXXXXXX...  28/40  (70%) │ -     │ 21     │ 30      │ 30/32/34             │ 30             │
└──────────┴─────┴──────────────────────────┴───────┴────────┴─────────┴──────────────────────┴────────────────┘
          github (reachable, n=40): strict span-hit@5, with alternates, unit-hit@5, near@10, recall@50          
┏━━━━━━━━━━┳━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━┳━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┓
┃ arm      ┃ run ┃ span@5                   ┃ alt@5 ┃ unit@5 ┃ near@10 ┃ span recall@10/20/50 ┃ unit recall@50 ┃
┡━━━━━━━━━━╇━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━╇━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━┩
│ bge-base │ 1   │ XXXXXX....  24/40  (60%) │ -     │ 22     │ 25      │ 29/31/32             │ 33             │
│ bge-base │ 2   │ XXXXXX....  24/40  (60%) │ -     │ 22     │ 25      │ 29/31/32             │ 33             │
│ bge-6d   │ 1   │ XXXXXXX...  28/40  (70%) │ -     │ 22     │ 30      │ 29/32/32             │ 33             │
│ bge-6d   │ 2   │ XXXXXXX...  28/40  (70%) │ -     │ 22     │ 30      │ 29/32/32             │ 33             │
│ m1-base  │ 1   │ XXXXXXX...  27/40  (68%) │ -     │ 21     │ 28      │ 31/33/34             │ 30             │
│ m1-base  │ 2   │ XXXXXXX...  27/40  (68%) │ -     │ 21     │ 28      │ 31/33/34             │ 30             │
│ m1-6d    │ 1   │ XXXXXXX...  28/40  (70%) │ -     │ 21     │ 30      │ 30/32/34             │ 30             │
│ m1-6d    │ 2   │ XXXXXXX...  28/40  (70%) │ -     │ 21     │ 30      │ 30/32/34             │ 30             │
└──────────┴─────┴──────────────────────────┴───────┴────────┴─────────┴──────────────────────┴────────────────┘
                                             github per language (run 1): span hit@1/hit@5/MRR@10 | unit hit@5 | positions span@5 | span recall@10/20/50                                             
┏━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ arm      ┃ python                                   ┃ javascript                                  ┃ typescript                                      ┃ tsx                                         ┃
┡━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ bge-base │ 6/9/0.687 | 8 | inside:9/10 | 9/10/10    │ 4/9/0.608 | 8 | inside:8/9 past:1/1 | 9/9/9 │ 2/2/0.271 | 2 | inside:2/9 crossing:0/1 | 7/8/8 │ 2/4/0.245 | 4 | past:2/4 inside:2/6 | 4/4/5 │
│ bge-6d   │ 6/10/0.753 | 8 | inside:10/10 | 10/10/10 │ 7/8/0.750 | 8 | inside:7/9 past:1/1 | 8/9/9 │ 1/6/0.267 | 4 | inside:6/9 crossing:0/1 | 6/8/8 │ 1/4/0.223 | 2 | past:1/4 inside:3/6 | 5/5/5 │
│ m1-base  │ 6/10/0.758 | 8 | inside:10/10 | 10/10/10 │ 4/7/0.537 | 7 | inside:7/9 past:0/1 | 9/9/9 │ 2/7/0.411 | 4 | inside:6/9 crossing:1/1 | 8/9/9 │ 2/3/0.237 | 2 | past:1/4 inside:2/6 | 4/5/6 │
│ m1-6d    │ 6/10/0.753 | 8 | inside:10/10 | 10/10/10 │ 7/8/0.750 | 8 | inside:7/9 past:1/1 | 8/9/9 │ 1/5/0.258 | 3 | inside:5/9 crossing:0/1 | 6/7/9 │ 1/5/0.249 | 2 | past:2/4 inside:3/6 | 6/6/6 │
└──────────┴──────────────────────────────────────────┴─────────────────────────────────────────────┴─────────────────────────────────────────────────┴─────────────────────────────────────────────┘
github: m1-6d vs bge-6d per question, strict span-hit@5 (run 1; run 2 
                            checked below)                            
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━┓
┃ id               ┃ bge-6d ┃ m1-6d ┃ delta     ┃ m1-base ┃ bge-base ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━┩
│ R7-python-01     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-python-02     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-python-03     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-python-04     │ PASS   │ PASS  │ same      │ PASS    │ FAIL     │
│ R7-python-05     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-python-06     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-python-07     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-python-08     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-python-09     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-python-10     │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-javascript-01 │ PASS   │ PASS  │ same      │ FAIL    │ PASS     │
│ R7-javascript-02 │ PASS   │ PASS  │ same      │ FAIL    │ PASS     │
│ R7-javascript-03 │ FAIL   │ FAIL  │ same      │ PASS    │ PASS     │
│ R7-javascript-04 │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R7-javascript-05 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-javascript-06 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-javascript-07 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-javascript-08 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-javascript-09 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-javascript-10 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-typescript-01 │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R7-typescript-02 │ FAIL   │ FAIL  │ same      │ PASS    │ FAIL     │
│ R7-typescript-03 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-typescript-04 │ PASS   │ PASS  │ same      │ PASS    │ FAIL     │
│ R7-typescript-05 │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-typescript-06 │ PASS   │ PASS  │ same      │ PASS    │ FAIL     │
│ R7-typescript-07 │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R7-typescript-08 │ PASS   │ PASS  │ same      │ PASS    │ FAIL     │
│ R7-typescript-09 │ PASS   │ FAIL  │ REGRESSED │ FAIL    │ FAIL     │
│ R7-typescript-10 │ FAIL   │ FAIL  │ same      │ PASS    │ FAIL     │
│ R7-tsx-01        │ FAIL   │ PASS  │ FIXED     │ FAIL    │ PASS     │
│ R7-tsx-02        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-tsx-03        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R7-tsx-04        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R7-tsx-05        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-tsx-06        │ PASS   │ PASS  │ same      │ FAIL    │ FAIL     │
│ R7-tsx-07        │ PASS   │ PASS  │ same      │ PASS    │ PASS     │
│ R7-tsx-08        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R7-tsx-09        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
│ R7-tsx-10        │ FAIL   │ FAIL  │ same      │ FAIL    │ FAIL     │
└──────────────────┴────────┴───────┴───────────┴─────────┴──────────┘
github totals: m1-6d 28 passes, bge-6d 28; fixes 1 ['R7-tsx-01']; regressions 1 ['R7-typescript-09']
github secondary (no verdict) m1-base vs bge-base: fixes 6, losses 3
github failure details (m1-6d misses):
  R7-javascript-03: expected chartjs/src/core/core.datasetController.js:1064-1072; got top1 src/core/core.datasetController.js:1027-1036; no strict hit in the top 10
  R7-javascript-04: expected chartjs/src/core/core.defaults.js:47-53; got top1 src/platform/platform.dom.js:242-249; no strict hit in the top 10
  R7-typescript-01: expected zod/packages/zod/src/v4/core/errors.ts:517-525; got top1 packages/zod/src/v4/core/errors.ts:530-543; no strict hit in the top 10
  R7-typescript-02: expected zod/packages/zod/src/v4/core/util.ts:327-334; got top1 packages/zod/src/v3/ZodError.ts:136-139; no strict hit in the top 10
  R7-typescript-07: expected zod/packages/zod/src/v4/locales/en.ts:90-95; got top1 packages/bench/discriminated-union.ts:146-150; no strict hit in the top 10
  R7-typescript-09: expected zod/packages/zod/src/v4/core/checks.ts:14-17; got top1 packages/zod/src/v4/core/to-json-schema.ts:543-568; first strict hit at rank 6
  R7-typescript-10: expected zod/packages/zod/src/v4/core/to-json-schema.ts:39-74; got top1 packages/zod/src/v4/core/to-json-schema.ts:79-79; no strict hit in the top 10
  R7-tsx-03: expected excalidraw/packages/excalidraw/components/LayerUI.tsx:441-447; got top1 packages/excalidraw/components/Sidebar/Sidebar.tsx:114-123; no strict hit in the top 10
  R7-tsx-04: expected excalidraw/packages/excalidraw/components/Actions.tsx:172-176; got top1 packages/element/tests/collision.test.tsx:395-422; no strict hit in the top 10
  R7-tsx-08: expected excalidraw/packages/excalidraw/components/TTDDialog/TTDDialog.tsx:30-47; got top1 examples/with-nextjs/src/excalidrawWrapper.tsx:9-21; no strict hit in the top 10
  R7-tsx-09: expected excalidraw/packages/excalidraw/index.tsx:127-136; got top1 packages/excalidraw/components/MobileToolbar.tsx:205-257; first strict hit at rank 8
  R7-tsx-10: expected excalidraw/excalidraw-app/App.tsx:1127-1128; got top1 packages/excalidraw/components/CommandPalette/CommandPalette.tsx:252-311; no strict hit in the top 10
                                  github: gold (span) in a leg's own top 200 but not in the fused 50, run 1                                   
┏━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ arm      ┃ vector leg ┃ bm25 leg ┃ either leg ┃ ids (either)                                                                               ┃
┡━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ bge-base │ 5          │ 4        │ 7          │ R7-javascript-04 R7-tsx-03 R7-tsx-04 R7-tsx-09 R7-tsx-10 R7-typescript-01 R7-typescript-07 │
│ m1-base  │ 2          │ 4        │ 5          │ R7-javascript-04 R7-tsx-03 R7-tsx-04 R7-tsx-10 R7-typescript-01                            │
└──────────┴────────────┴──────────┴────────────┴────────────────────────────────────────────────────────────────────────────────────────────┘
repeat bge-base: run 1 vs run 2 ranked lists differing per set {'dev': 0, 'heldout': 0, 'github': 0} (stable; seconds excluded); network_calls 0, 0; seconds {'rank': 341.9, 'per_query': 2.137} / 
{'rank': 263.6, 'per_query': 1.648}
repeat bge-6d: run 1 vs run 2 ranked lists differing per set {'dev': 0, 'heldout': 0, 'github': 0} (stable; seconds excluded); network_calls 0, 0; seconds {'load': 1.3, 'rank': 1384.8, 'per_query': 
8.655} / {'load': 1.2, 'rank': 1424.5, 'per_query': 8.903}
repeat m1-base: run 1 vs run 2 ranked lists differing per set {'dev': 0, 'heldout': 0, 'github': 0} (stable; seconds excluded); network_calls 0, 0; seconds {'rank': 24.0, 'per_query': 0.15} / {'rank':
15.2, 'per_query': 0.095}
repeat m1-6d: run 1 vs run 2 ranked lists differing per set {'dev': 0, 'heldout': 0, 'github': 0} (stable; seconds excluded); network_calls 0, 0; seconds {'load': 1.4, 'rank': 1350.9, 'per_query': 
8.443} / {'load': 1.3, 'rank': 1280.4, 'per_query': 8.003}
╭────────────────────────────────────────────────────────────────────────────────────────────── Verdict ───────────────────────────────────────────────────────────────────────────────────────────────╮
│ keep bge-small (owner keep rule, dev only: >= 6 fixes, 0 losses, >= 3 languages, both runs). run 1: fixes 1, losses 2 ['R4-typescript-12', 'R5-typescript-04'], languages 1; run 2: fixes 1, losses  │
│ 2 ['R4-typescript-12', 'R5-typescript-04'], languages 1. Side flips (no verdict): {"heldout": [[1, 1], [1, 1]], "github": [[1, 1], [1, 1]]}                                                          │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
GAP-01 unreachable gold: dev 0, held-out 0, GitHub 0: 
vectors run 2 vs run 1 (passage): {'compared': 500, 'max_abs_diff': 0.0, 'match': True}
vectors run 2 vs run 1 (query): {'compared': 200, 'max_abs_diff': 0.0, 'match': True}
cut at 2048 by model 1: excalidraw/packages/excalidraw/components/ExcalidrawLogo.tsx:11-11 (2421 tokens); model 1 reads to line 11, bge to 11; gold lines only past model 1's read: []
cut at 2048 by model 1: excalidraw/packages/excalidraw/components/ExcalidrawLogo.tsx:29-29 (3046 tokens); model 1 reads to line 29, bge to 29; gold lines only past model 1's read: []
cut at 2048 by model 1: excalidraw/packages/excalidraw/components/ExcalidrawLogo.tsx:37-37 (10758 tokens); model 1 reads to line 37, bge to 37; gold lines only past model 1's read: []
vector bytes: 14396 chunks (14385 stored) x 768 x 4 = 44224512 (bge x 384 x 4 = 22112256)
embed run 1 passage: 13936 embedded of 13936 unique, lengths {'count': 13936, 'min': 11, 'median': 101.0, 'p95': 455, 'max': 10758, 'over_512': 68, 'over_2048': 3, 'over_8192': 1}, cut at cap 2048: 3,
embed 804.6 s, peak RSS 3780.2 MB, threads 8, network_calls 0
embed run 1 query: 200 embedded of 200 unique, lengths {'count': 200, 'min': 13, 'median': 21.5, 'p95': 41, 'max': 64, 'over_512': 0, 'over_2048': 0, 'over_8192': 0}, cut at cap 2048: 0, embed 3.8 s, 
peak RSS 1510.5 MB, threads 8, network_calls 0
embed run 2 passage: 500 embedded of 500 unique, lengths {'count': 500, 'min': 13, 'median': 93.0, 'p95': 452, 'max': 664, 'over_512': 1, 'over_2048': 0, 'over_8192': 0}, cut at cap 2048: 0, embed 
42.1 s, peak RSS 1704.7 MB, threads 8, network_calls 0
embed run 2 query: 200 embedded of 200 unique, lengths {'count': 200, 'min': 13, 'median': 21.5, 'p95': 41, 'max': 64, 'over_512': 0, 'over_2048': 0, 'over_8192': 0}, cut at cap 2048: 0, embed 3.8 s, 
peak RSS 1510.0 MB, threads 8, network_calls 0
```

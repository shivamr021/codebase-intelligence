╭────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ P4 round 5: strict scoring, collision-free IDs, better search strategies                                                                                                                                       │
│ baseline / line-windows+name / bm25 / hybrid / small-to-big: strict span-hit (answer span overlaps the lines the model read) and unit-hit (piece from the answer's unit); QAD17 point IDs; one index per repo. │
│ 2 runs × 5 arms × 120 queries (4 languages × 30: 15 inside / 15 past the first 512 tokens)                                                                                                                     │
╰────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
  app HEAD 8626c8b64d69; queries-r5.json sha256 c7f29ed7516489f3d3ad90117903980a2e87fb5cd18306ea674224a58c1d0eb5; tokenizer sha256 d241a60d5e8f04cc; model aa8f8b060edb; rank-bm25 0.2.2; network_calls 0; gates passed for 
every arm-run
───────────────────────────────────────────────────────────────────────────── python: 30 queries, strict span-hit@5 before (baseline) / after ──────────────────────────────────────────────────────────────────────────────
                                                                                        Case Report (python)                                                                                        
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ #            ┃ Where  ┃ Answer                                             ┃ baseline ┃ line-windows+name ┃ Delta       ┃ bm25 ┃ Delta       ┃ hybrid ┃ Delta       ┃ small-to-big ┃ Delta       ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ R4-python-01 │ inside │ flask/src/flask/views.py:44-45                     │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ FAIL         │ REGRESSED ✗ │
│ R4-python-02 │ inside │ requests/src/requests/models.py:196-197            │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-python-03 │ inside │ flask/src/flask/json/provider.py:38-39             │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-python-04 │ past   │ requests/docs/_themes/flask_theme_support.py:65-65 │ FAIL     │ PASS              │ FIXED ✓     │ FAIL │ same        │ PASS   │ FIXED ✓     │ FAIL         │ same        │
│ R4-python-05 │ inside │ flask/src/flask/wrappers.py:33-43                  │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-python-06 │ past   │ requests/src/requests/sessions.py:500-503          │ FAIL     │ PASS              │ FIXED ✓     │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R4-python-07 │ past   │ flask/src/flask/templating.py:108-120              │ PASS     │ PASS              │ same        │ FAIL │ REGRESSED ✗ │ PASS   │ same        │ PASS         │ same        │
│ R4-python-08 │ inside │ requests/src/requests/structures.py:27-36          │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-python-09 │ past   │ flask/src/flask/blueprints.py:94-95                │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-python-10 │ past   │ requests/src/requests/adapters.py:226-237          │ FAIL     │ PASS              │ FIXED ✓     │ FAIL │ same        │ PASS   │ FIXED ✓     │ FAIL         │ same        │
│ R4-python-11 │ inside │ flask/src/flask/ctx.py:271-273                     │ PASS     │ FAIL              │ REGRESSED ✗ │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-python-12 │ inside │ requests/src/requests/adapters.py:661-663          │ FAIL     │ PASS              │ FIXED ✓     │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R4-python-13 │ inside │ flask/src/flask/sansio/app.py:622-628              │ FAIL     │ FAIL              │ same        │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R4-python-14 │ past   │ requests/src/requests/models.py:812-816            │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R4-python-15 │ past   │ flask/src/flask/sansio/scaffold.py:110-126         │ FAIL     │ PASS              │ FIXED ✓     │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R4-python-16 │ past   │ requests/src/requests/help.py:115-123              │ FAIL     │ PASS              │ FIXED ✓     │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ FAIL         │ same        │
│ R4-python-17 │ past   │ flask/src/flask/json/provider.py:176-179           │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-python-18 │ past   │ requests/src/requests/auth.py:190-197              │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ FAIL         │ REGRESSED ✗ │
│ R4-python-19 │ inside │ flask/src/flask/helpers.py:440-444                 │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-python-20 │ inside │ requests/src/requests/sessions.py:211-214          │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R5-python-01 │ past   │ flask/src/flask/cli.py:191-192                     │ FAIL     │ PASS              │ FIXED ✓     │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R5-python-02 │ inside │ requests/src/requests/models.py:958-959            │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R5-python-03 │ inside │ flask/src/flask/testing.py:130-133                 │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R5-python-04 │ past   │ requests/src/requests/cookies.py:89-93             │ PASS     │ PASS              │ same        │ FAIL │ REGRESSED ✗ │ FAIL   │ REGRESSED ✗ │ FAIL         │ REGRESSED ✗ │
│ R5-python-05 │ past   │ flask/src/flask/sansio/blueprints.py:98-102        │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R5-python-06 │ past   │ requests/src/requests/adapters.py:360-363          │ FAIL     │ PASS              │ FIXED ✓     │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R5-python-07 │ past   │ flask/src/flask/sessions.py:162-169                │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R5-python-08 │ inside │ requests/src/requests/models.py:293-295            │ PASS     │ FAIL              │ REGRESSED ✗ │ FAIL │ REGRESSED ✗ │ PASS   │ same        │ PASS         │ same        │
│ R5-python-09 │ inside │ flask/src/flask/config.py:69-73                    │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R5-python-10 │ inside │ requests/tests/testserver/server.py:61-65          │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
└──────────────┴────────┴────────────────────────────────────────────────────┴──────────┴───────────────────┴─────────────┴──────┴─────────────┴────────┴─────────────┴──────────────┴─────────────┘
  baseline              : 19/30 strict span-hit@5
  line-windows+name     : 25/30 strict span-hit@5
  bm25                  : 21/30 strict span-hit@5
  hybrid                : 25/30 strict span-hit@5
  small-to-big          : 20/30 strict span-hit@5
  line-windows+name     : regressions (before PASS → after FAIL) 2, fixes (before FAIL → after PASS) 8
  bm25                  : regressions (before PASS → after FAIL) 3, fixes (before FAIL → after PASS) 5
  hybrid                : regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 7
  small-to-big          : regressions (before PASS → after FAIL) 3, fixes (before FAIL → after PASS) 4
                                                          Scores (python): hit@1 / hit@5 / MRR@10                                                           
┏━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┓
┃ Arm               ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ truncation-class ┃
┡━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━┩
│ baseline          │     7 / 12 / 0.593 │    2 / 7 / 0.283 │  9 / 19 / 0.438 │     6 / 12 / 0.543 │   6 / 11 / 0.537 │ 12 / 23 / 0.540 │ 5                │
├───────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ line-windows+name │     5 / 11 / 0.511 │   4 / 14 / 0.493 │  9 / 25 / 0.502 │     5 / 11 / 0.505 │   7 / 12 / 0.614 │ 12 / 23 / 0.559 │ 0                │
├───────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ bm25              │     7 / 12 / 0.588 │    5 / 9 / 0.478 │ 12 / 21 / 0.533 │     7 / 11 / 0.586 │   9 / 11 / 0.656 │ 16 / 22 / 0.621 │ 0                │
├───────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ hybrid            │     8 / 13 / 0.665 │   3 / 12 / 0.437 │ 11 / 25 / 0.551 │     8 / 13 / 0.676 │   9 / 12 / 0.697 │ 17 / 25 / 0.686 │ 0                │
├───────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ small-to-big      │     8 / 12 / 0.644 │    3 / 8 / 0.327 │ 11 / 20 / 0.485 │     8 / 13 / 0.677 │   9 / 12 / 0.698 │ 17 / 25 / 0.688 │ 0                │
└───────────────────┴────────────────────┴──────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴──────────────────┘
  baseline               span-hit@5 all  XXXXXXXXXXXXX.......  19/30  (63%)
  line-windows+name      span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
  bm25                   span-hit@5 all  XXXXXXXXXXXXXX......  21/30  (70%)
  hybrid                 span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
  small-to-big           span-hit@5 all  XXXXXXXXXXXXX.......  20/30  (66%)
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
R4-python-11 (line-windows+name)  Expected: src/flask/ctx.py:271-273 in the read lines of a top-5 piece  Got: top 1 src/flask/sansio/app.py:828-856 read to 856, unit-hit rank 4  Failed Reason: a hit, but below rank 5
R4-python-13 (line-windows+name)  Expected: src/flask/sansio/app.py:622-628 in the read lines of a top-5 piece  Got: top 1 src/flask/cli.py:1060-1106 read to 1106, unit-hit rank none  Failed Reason: no top-10 piece's 
read lines overlap the answer
R4-python-14 (line-windows+name)  Expected: src/requests/models.py:812-816 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:28-35 read to 35, unit-hit rank 8  Failed Reason: no top-10 piece's 
read lines overlap the answer
R5-python-02 (line-windows+name)  Expected: src/requests/models.py:958-959 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:138-139 read to 139, unit-hit rank none  Failed Reason: a hit, but 
below rank 5
R5-python-08 (line-windows+name)  Expected: src/requests/models.py:293-295 in the read lines of a top-5 piece  Got: top 1 src/requests/models.py:652-696 read to 694, unit-hit rank 8  Failed Reason: a hit, but below rank 
5
R4-python-04 (bm25)  Expected: docs/_themes/flask_theme_support.py:65-65 in the read lines of a top-5 piece  Got: top 1 docs/_themes/flask_theme_support.py:71-86 read to 86, unit-hit rank 1  Failed Reason: a hit, but 
below rank 5
R4-python-07 (bm25)  Expected: src/flask/templating.py:108-120 in the read lines of a top-5 piece  Got: top 1 src/flask/sansio/app.py:371-409 read to 409, unit-hit rank none  Failed Reason: no top-10 piece's read lines 
overlap the answer
R4-python-10 (bm25)  Expected: src/requests/adapters.py:226-237 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:158-210 read to 210, unit-hit rank 1  Failed Reason: a hit, but below rank 5
R4-python-12 (bm25)  Expected: src/requests/adapters.py:661-663 in the read lines of a top-5 piece  Got: top 1 src/requests/sessions.py:458-507 read to 505, unit-hit rank none  Failed Reason: no top-10 piece's read lines
overlap the answer
R4-python-14 (bm25)  Expected: src/requests/models.py:812-816 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:239-267 read to 267, unit-hit rank none  Failed Reason: no top-10 piece's read lines 
overlap the answer
R5-python-01 (bm25)  Expected: src/flask/cli.py:191-192 in the read lines of a top-5 piece  Got: top 1 src/flask/sansio/app.py:60-103 read to 103, unit-hit rank none  Failed Reason: no top-10 piece's read lines overlap 
the answer
R5-python-02 (bm25)  Expected: src/requests/models.py:958-959 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:138-139 read to 139, unit-hit rank 9  Failed Reason: a hit, but below rank 5
R5-python-04 (bm25)  Expected: src/requests/cookies.py:89-93 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:366-415 read to 413, unit-hit rank none  Failed Reason: no top-10 piece's read lines 
overlap the answer
R5-python-08 (bm25)  Expected: src/requests/models.py:293-295 in the read lines of a top-5 piece  Got: top 1 src/requests/sessions.py:704-741 read to 741, unit-hit rank 7  Failed Reason: a hit, but below rank 5
R4-python-12 (hybrid)  Expected: src/requests/adapters.py:661-663 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:455-510 read to 510, unit-hit rank none  Failed Reason: no top-10 piece's read 
lines overlap the answer
R4-python-14 (hybrid)  Expected: src/requests/models.py:812-816 in the read lines of a top-5 piece  Got: top 1 src/requests/sessions.py:370-392 read to 392, unit-hit rank 7  Failed Reason: no top-10 piece's read lines 
overlap the answer
R5-python-01 (hybrid)  Expected: src/flask/cli.py:191-192 in the read lines of a top-5 piece  Got: top 1 src/flask/cli.py:120-175 read to 175, unit-hit rank 1  Failed Reason: a hit, but below rank 5
R5-python-02 (hybrid)  Expected: src/requests/models.py:958-959 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:138-139 read to 139, unit-hit rank 10  Failed Reason: a hit, but below rank 5
R5-python-04 (hybrid)  Expected: src/requests/cookies.py:89-93 in the read lines of a top-5 piece  Got: top 1 src/requests/sessions.py:237-278 read to 278, unit-hit rank 7  Failed Reason: no top-10 piece's read lines 
overlap the answer
R4-python-01 (small-to-big)  Expected: src/flask/views.py:44-45 in the read lines of a top-5 piece  Got: top 1 src/flask/views.py:16-135 read to 112, unit-hit rank 1  Failed Reason: no top-10 piece's read lines overlap 
the answer
R4-python-04 (small-to-big)  Expected: docs/_themes/flask_theme_support.py:65-65 in the read lines of a top-5 piece  Got: top 1 docs/_themes/flask_theme_support.py:7-86 read to 86, unit-hit rank 1  Failed Reason: no 
top-10 piece's read lines overlap the answer
R4-python-10 (small-to-big)  Expected: src/requests/adapters.py:226-237 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:158-748 read to 210, unit-hit rank 1  Failed Reason: no top-10 piece's read 
lines overlap the answer
R4-python-12 (small-to-big)  Expected: src/requests/adapters.py:661-663 in the read lines of a top-5 piece  Got: top 1 src/requests/adapters.py:455-510 read to 510, unit-hit rank none  Failed Reason: no top-10 piece's 
read lines overlap the answer
R4-python-14 (small-to-big)  Expected: src/requests/models.py:812-816 in the read lines of a top-5 piece  Got: top 1 src/requests/sessions.py:370-392 read to 392, unit-hit rank 7  Failed Reason: no top-10 piece's read 
lines overlap the answer
R4-python-16 (small-to-big)  Expected: src/requests/help.py:115-123 in the read lines of a top-5 piece  Got: top 1 src/requests/help.py:67-123 read to 113, unit-hit rank 1  Failed Reason: no top-10 piece's read lines 
overlap the answer
R4-python-18 (small-to-big)  Expected: src/requests/auth.py:190-197 in the read lines of a top-5 piece  Got: top 1 src/requests/auth.py:124-354 read to 173, unit-hit rank 1  Failed Reason: no top-10 piece's read lines 
overlap the answer
R5-python-01 (small-to-big)  Expected: src/flask/cli.py:191-192 in the read lines of a top-5 piece  Got: top 1 src/flask/cli.py:120-197 read to 175, unit-hit rank 1  Failed Reason: no top-10 piece's read lines overlap 
the answer
R5-python-02 (small-to-big)  Expected: src/requests/models.py:958-959 in the read lines of a top-5 piece  Got: top 1 src/requests/exceptions.py:138-139 read to 139, unit-hit rank 8  Failed Reason: a hit, but below rank 5
R5-python-04 (small-to-big)  Expected: src/requests/cookies.py:89-93 in the read lines of a top-5 piece  Got: top 1 src/requests/sessions.py:186-307 read to 278, unit-hit rank 6  Failed Reason: no top-10 piece's read 
lines overlap the answer
─────────────────────────────────────────────────────────────────────────── javascript: 30 queries, strict span-hit@5 before (baseline) / after ────────────────────────────────────────────────────────────────────────────
                                                                                           Case Report (javascript)                                                                                            
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                    ┃ baseline ┃ line-windows+name ┃ Delta       ┃ bm25 ┃ Delta       ┃ hybrid ┃ Delta       ┃ small-to-big ┃ Delta       ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ R4-javascript-01 │ past   │ chartjs/src/scales/scale.time.js:273-277                  │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-javascript-02 │ inside │ excalidraw/scripts/release.js:53-59                       │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-javascript-03 │ inside │ chartjs/src/core/core.scale.js:174-177                    │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R4-javascript-04 │ past   │ excalidraw/scripts/woff2/woff2-vite-plugins.js:77-92      │ FAIL     │ FAIL              │ same        │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R4-javascript-05 │ past   │ chartjs/src/scales/scale.timeseries.js:92-98              │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-javascript-06 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:156-159 │ FAIL     │ PASS              │ FIXED ✓     │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R4-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:352-357          │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-javascript-08 │ inside │ excalidraw/scripts/woff2/woff2-vite-plugins.js:16-18      │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-javascript-09 │ past   │ chartjs/src/plugins/plugin.tooltip.js:926-932             │ FAIL     │ PASS              │ FIXED ✓     │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R4-javascript-10 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:84-91   │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-javascript-11 │ inside │ chartjs/src/controllers/controller.bar.js:579-587         │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-javascript-12 │ past   │ excalidraw/scripts/woff2/woff2-esbuild-plugins.js:103-111 │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-javascript-13 │ inside │ chartjs/src/core/core.controller.js:126-132               │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-javascript-14 │ inside │ chartjs/src/elements/element.bar.js:148-154               │ PASS     │ PASS              │ same        │ FAIL │ REGRESSED ✗ │ PASS   │ same        │ PASS         │ same        │
│ R4-javascript-15 │ inside │ chartjs/src/plugins/plugin.decimation.js:220-234          │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-javascript-16 │ inside │ chartjs/src/core/core.scale.js:185-197                    │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R4-javascript-17 │ past   │ chartjs/src/core/core.layouts.js:392-403                  │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R4-javascript-18 │ past   │ chartjs/src/controllers/controller.doughnut.js:100-118    │ FAIL     │ PASS              │ FIXED ✓     │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ FAIL         │ same        │
│ R4-javascript-19 │ inside │ chartjs/src/core/core.controller.js:136-137               │ PASS     │ FAIL              │ REGRESSED ✗ │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-javascript-20 │ past   │ chartjs/src/elements/element.line.js:333-342              │ FAIL     │ FAIL              │ same        │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R5-javascript-01 │ inside │ chartjs/src/plugins/plugin.tooltip.js:811-814             │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R5-javascript-02 │ past   │ chartjs/src/plugins/plugin.decimation.js:276-277          │ FAIL     │ PASS              │ FIXED ✓     │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R5-javascript-03 │ past   │ chartjs/src/plugins/plugin.decimation.js:137-142          │ FAIL     │ PASS              │ FIXED ✓     │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R5-javascript-04 │ inside │ chartjs/src/core/core.animation.js:67-72                  │ PASS     │ FAIL              │ REGRESSED ✗ │ FAIL │ REGRESSED ✗ │ FAIL   │ REGRESSED ✗ │ FAIL         │ REGRESSED ✗ │
│ R5-javascript-05 │ inside │ chartjs/src/plugins/plugin.legend.js:305-308              │ FAIL     │ PASS              │ FIXED ✓     │ FAIL │ same        │ PASS   │ FIXED ✓     │ FAIL         │ same        │
│ R5-javascript-06 │ past   │ chartjs/src/core/core.controller.js:376-379               │ PASS     │ PASS              │ same        │ FAIL │ REGRESSED ✗ │ FAIL   │ REGRESSED ✗ │ FAIL         │ REGRESSED ✗ │
│ R5-javascript-07 │ inside │ chartjs/src/scales/scale.radialLinear.js:79-84            │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R5-javascript-08 │ past   │ chartjs/src/plugins/plugin.tooltip.js:536-543             │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ PASS   │ FIXED ✓     │ FAIL         │ same        │
│ R5-javascript-09 │ past   │ chartjs/src/core/core.scale.js:680-682                    │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R5-javascript-10 │ inside │ chartjs/src/core/core.scale.js:710-717                    │ PASS     │ PASS              │ same        │ FAIL │ REGRESSED ✗ │ PASS   │ same        │ PASS         │ same        │
└──────────────────┴────────┴───────────────────────────────────────────────────────────┴──────────┴───────────────────┴─────────────┴──────┴─────────────┴────────┴─────────────┴──────────────┴─────────────┘
  baseline              : 17/30 strict span-hit@5
  line-windows+name     : 21/30 strict span-hit@5
  bm25                  : 20/30 strict span-hit@5
  hybrid                : 25/30 strict span-hit@5
  small-to-big          : 22/30 strict span-hit@5
  line-windows+name     : regressions (before PASS → after FAIL) 2, fixes (before FAIL → after PASS) 6
  bm25                  : regressions (before PASS → after FAIL) 4, fixes (before FAIL → after PASS) 7
  hybrid                : regressions (before PASS → after FAIL) 2, fixes (before FAIL → after PASS) 10
  small-to-big          : regressions (before PASS → after FAIL) 2, fixes (before FAIL → after PASS) 7
                                                        Scores (javascript): hit@1 / hit@5 / MRR@10                                                         
┏━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┓
┃ Arm               ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ truncation-class ┃
┡━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━┩
│ baseline          │     6 / 12 / 0.549 │    3 / 5 / 0.248 │  9 / 17 / 0.398 │     5 / 11 / 0.502 │    4 / 9 / 0.425 │  9 / 20 / 0.463 │ 5                │
├───────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ line-windows+name │     7 / 11 / 0.591 │   7 / 10 / 0.580 │ 14 / 21 / 0.585 │     6 / 10 / 0.533 │   6 / 10 / 0.540 │ 12 / 20 / 0.536 │ 0                │
├───────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ bm25              │      4 / 9 / 0.405 │   5 / 11 / 0.523 │  9 / 20 / 0.464 │      2 / 9 / 0.306 │   6 / 13 / 0.596 │  8 / 22 / 0.451 │ 0                │
├───────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ hybrid            │     9 / 12 / 0.700 │   9 / 13 / 0.744 │ 18 / 25 / 0.722 │     7 / 11 / 0.590 │   3 / 12 / 0.495 │ 10 / 23 / 0.542 │ 0                │
├───────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ small-to-big      │     9 / 11 / 0.667 │   9 / 11 / 0.667 │ 18 / 22 / 0.667 │     7 / 12 / 0.613 │   3 / 12 / 0.501 │ 10 / 24 / 0.557 │ 0                │
└───────────────────┴────────────────────┴──────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴──────────────────┘
  baseline               span-hit@5 all  XXXXXXXXXXX.........  17/30  (56%)
  line-windows+name      span-hit@5 all  XXXXXXXXXXXXXX......  21/30  (70%)
  bm25                   span-hit@5 all  XXXXXXXXXXXXX.......  20/30  (66%)
  hybrid                 span-hit@5 all  XXXXXXXXXXXXXXXXX...  25/30  (83%)
  small-to-big           span-hit@5 all  XXXXXXXXXXXXXXX.....  22/30  (73%)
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
R4-javascript-03 (line-windows+name)  Expected: src/core/core.scale.js:174-177 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:308-310 read to 310, unit-hit rank none  Failed Reason: no top-10 
piece's read lines overlap the answer
R4-javascript-04 (line-windows+name)  Expected: scripts/woff2/woff2-vite-plugins.js:77-92 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/fonts/Fonts.ts:314-367 read to 365, unit-hit rank none  Failed 
Reason: a hit, but below rank 5
R4-javascript-16 (line-windows+name)  Expected: src/core/core.scale.js:185-197 in the read lines of a top-5 piece  Got: top 1 test/fixtures/core.scale/crossAlignment/cross-align-left-far-clipped.js:18-20 read to 20, 
unit-hit rank none  Failed Reason: no top-10 piece's read lines overlap the answer
R4-javascript-17 (line-windows+name)  Expected: src/core/core.layouts.js:392-403 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.legend.js:173-186 read to 186, unit-hit rank none  Failed Reason: no 
top-10 piece's read lines overlap the answer
R4-javascript-19 (line-windows+name)  Expected: src/core/core.controller.js:136-137 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:622-634 read to 634, unit-hit rank none  Failed Reason: a 
hit, but below rank 5
R4-javascript-20 (line-windows+name)  Expected: src/elements/element.line.js:333-342 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.curve.ts:9-9 read to 9, unit-hit rank 10  Failed Reason: a hit, but 
below rank 5
R5-javascript-04 (line-windows+name)  Expected: src/core/core.animation.js:67-72 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:259-262 read to 262, unit-hit rank 6  Failed Reason: a hit, but 
below rank 5
R5-javascript-08 (line-windows+name)  Expected: src/plugins/plugin.tooltip.js:536-543 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.tooltip.js:729-779 read to 779, unit-hit rank 1  Failed Reason: no 
top-10 piece's read lines overlap the answer
R5-javascript-09 (line-windows+name)  Expected: src/core/core.scale.js:680-682 in the read lines of a top-5 piece  Got: top 1 test/fixtures/core.scale/crossAlignment/cross-align-left-far-clipped.js:18-20 read to 20, 
unit-hit rank none  Failed Reason: a hit, but below rank 5
R4-javascript-03 (bm25)  Expected: src/core/core.scale.js:174-177 in the read lines of a top-5 piece  Got: top 1 src/core/core.typedRegistry.js:24-53 read to 53, unit-hit rank none  Failed Reason: no top-10 piece's read 
lines overlap the answer
R4-javascript-14 (bm25)  Expected: src/elements/element.bar.js:148-154 in the read lines of a top-5 piece  Got: top 1 src/elements/element.bar.js:54-71 read to 71, unit-hit rank none  Failed Reason: no top-10 piece's 
read lines overlap the answer
R4-javascript-16 (bm25)  Expected: src/core/core.scale.js:185-197 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:345-378 read to 378, unit-hit rank none  Failed Reason: no top-10 piece's read 
lines overlap the answer
R4-javascript-17 (bm25)  Expected: src/core/core.layouts.js:392-403 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:345-378 read to 378, unit-hit rank 1  Failed Reason: a hit, but below rank 5
R5-javascript-04 (bm25)  Expected: src/core/core.animation.js:67-72 in the read lines of a top-5 piece  Got: top 1 src/core/core.animations.js:13-37 read to 37, unit-hit rank none  Failed Reason: no top-10 piece's read 
lines overlap the answer
R5-javascript-05 (bm25)  Expected: src/plugins/plugin.legend.js:305-308 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:622-634 read to 634, unit-hit rank 8  Failed Reason: a hit, but below 
rank 5
R5-javascript-06 (bm25)  Expected: src/core/core.controller.js:376-379 in the read lines of a top-5 piece  Got: top 1 src/types/layout.d.ts:5-65 read to 65, unit-hit rank none  Failed Reason: no top-10 piece's read lines
overlap the answer
R5-javascript-08 (bm25)  Expected: src/plugins/plugin.tooltip.js:536-543 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.tooltip.js:576-624 read to 623, unit-hit rank 1  Failed Reason: a hit, but below 
rank 5
R5-javascript-09 (bm25)  Expected: src/core/core.scale.js:680-682 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:393-447 read to 447, unit-hit rank 10  Failed Reason: a hit, but below rank 5
R5-javascript-10 (bm25)  Expected: src/core/core.scale.js:710-717 in the read lines of a top-5 piece  Got: top 1 src/core/core.scale.js:1147-1183 read to 1183, unit-hit rank 7  Failed Reason: a hit, but below rank 5
R4-javascript-03 (hybrid)  Expected: src/core/core.scale.js:174-177 in the read lines of a top-5 piece  Got: top 1 src/core/core.config.js:40-53 read to 53, unit-hit rank none  Failed Reason: no top-10 piece's read lines
overlap the answer
R4-javascript-16 (hybrid)  Expected: src/core/core.scale.js:185-197 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:345-378 read to 378, unit-hit rank none  Failed Reason: no top-10 piece's read 
lines overlap the answer
R4-javascript-17 (hybrid)  Expected: src/core/core.layouts.js:392-403 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:85-103 read to 103, unit-hit rank 2  Failed Reason: a hit, but below rank 5
R5-javascript-04 (hybrid)  Expected: src/core/core.animation.js:67-72 in the read lines of a top-5 piece  Got: top 1 src/core/core.animations.js:73-132 read to 132, unit-hit rank none  Failed Reason: no top-10 piece's 
read lines overlap the answer
R5-javascript-06 (hybrid)  Expected: src/core/core.controller.js:376-379 in the read lines of a top-5 piece  Got: top 1 src/types/layout.d.ts:5-65 read to 65, unit-hit rank 6  Failed Reason: no top-10 piece's read lines 
overlap the answer
R4-javascript-03 (small-to-big)  Expected: src/core/core.scale.js:174-177 in the read lines of a top-5 piece  Got: top 1 src/core/core.config.js:40-53 read to 53, unit-hit rank none  Failed Reason: no top-10 piece's read
lines overlap the answer
R4-javascript-16 (small-to-big)  Expected: src/core/core.scale.js:185-197 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:345-454 read to 378, unit-hit rank none  Failed Reason: no top-10 piece's 
read lines overlap the answer
R4-javascript-17 (small-to-big)  Expected: src/core/core.layouts.js:392-403 in the read lines of a top-5 piece  Got: top 1 src/core/core.layouts.js:85-103 read to 103, unit-hit rank 2  Failed Reason: no top-10 piece's 
read lines overlap the answer
R4-javascript-18 (small-to-big)  Expected: src/controllers/controller.doughnut.js:100-118 in the read lines of a top-5 piece  Got: top 1 src/controllers/controller.doughnut.js:37-402 read to 98, unit-hit rank 1  Failed 
Reason: no top-10 piece's read lines overlap the answer
R5-javascript-04 (small-to-big)  Expected: src/core/core.animation.js:67-72 in the read lines of a top-5 piece  Got: top 1 src/core/core.animations.js:6-132 read to 132, unit-hit rank none  Failed Reason: no top-10 
piece's read lines overlap the answer
R5-javascript-05 (small-to-big)  Expected: src/plugins/plugin.legend.js:305-308 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.legend.js:41-553 read to 429, unit-hit rank 5  Failed Reason: no top-10 
piece's read lines overlap the answer
R5-javascript-06 (small-to-big)  Expected: src/core/core.controller.js:376-379 in the read lines of a top-5 piece  Got: top 1 src/types/layout.d.ts:5-65 read to 65, unit-hit rank 6  Failed Reason: no top-10 piece's read 
lines overlap the answer
R5-javascript-08 (small-to-big)  Expected: src/plugins/plugin.tooltip.js:536-543 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.tooltip.js:457-1221 read to 623, unit-hit rank 1  Failed Reason: no 
top-10 piece's read lines overlap the answer
─────────────────────────────────────────────────────────────────────────── typescript: 30 queries, strict span-hit@5 before (baseline) / after ────────────────────────────────────────────────────────────────────────────
                                                                                                Case Report (typescript)                                                                                                
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ #                ┃ Where  ┃ Answer                                                             ┃ baseline ┃ line-windows+name ┃ Delta       ┃ bm25 ┃ Delta       ┃ hybrid ┃ Delta       ┃ small-to-big ┃ Delta       ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ R4-typescript-01 │ past   │ chartjs/src/helpers/helpers.config.ts:98-106                       │ FAIL     │ PASS              │ FIXED ✓     │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R4-typescript-02 │ inside │ excalidraw/packages/excalidraw/components/App.duplicate.ts:292-304 │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R4-typescript-03 │ inside │ zod/packages/tsc/generate.ts:66-67                                 │ PASS     │ FAIL              │ REGRESSED ✗ │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-typescript-04 │ inside │ chartjs/src/helpers/helpers.config.ts:138-145                      │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-typescript-05 │ past   │ excalidraw/packages/element/src/dragElements.ts:99-104             │ FAIL     │ FAIL              │ same        │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R4-typescript-06 │ inside │ zod/packages/zod/src/v4/core/registries.ts:37-41                   │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R4-typescript-07 │ past   │ chartjs/src/elements/element.arc.ts:448-464                        │ PASS     │ PASS              │ same        │ FAIL │ REGRESSED ✗ │ PASS   │ same        │ PASS         │ same        │
│ R4-typescript-08 │ inside │ excalidraw/packages/element/src/transform.ts:692-701               │ PASS     │ PASS              │ same        │ FAIL │ REGRESSED ✗ │ PASS   │ same        │ PASS         │ same        │
│ R4-typescript-09 │ past   │ zod/packages/bench/init.ts:15-19                                   │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R4-typescript-10 │ past   │ chartjs/src/helpers/helpers.canvas.ts:237-243                      │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R4-typescript-11 │ past   │ excalidraw/packages/excalidraw/components/App.flowchart.ts:165-165 │ FAIL     │ PASS              │ FIXED ✓     │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R4-typescript-12 │ inside │ zod/packages/zod/src/v4/locales/sv.ts:6-12                         │ PASS     │ PASS              │ same        │ FAIL │ REGRESSED ✗ │ PASS   │ same        │ PASS         │ same        │
│ R4-typescript-13 │ past   │ chartjs/src/core/core.adapters.ts:57-62                            │ FAIL     │ PASS              │ FIXED ✓     │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ FAIL         │ same        │
│ R4-typescript-14 │ past   │ excalidraw/packages/element/src/arrows/focus.ts:499-501            │ PASS     │ FAIL              │ REGRESSED ✗ │ FAIL │ REGRESSED ✗ │ FAIL   │ REGRESSED ✗ │ FAIL         │ REGRESSED ✗ │
│ R4-typescript-15 │ inside │ zod/packages/zod/src/v4/core/json-schema-processors.ts:430-437     │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-typescript-16 │ past   │ chartjs/src/elements/element.arc.ts:183-189                        │ FAIL     │ PASS              │ FIXED ✓     │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R4-typescript-17 │ inside │ excalidraw/packages/excalidraw/scene/export.ts:367-377             │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-typescript-18 │ inside │ zod/packages/zod/src/v4/locales/km.ts:6-12                         │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R4-typescript-19 │ past   │ chartjs/src/helpers/helpers.extras.ts:129-131                      │ FAIL     │ PASS              │ FIXED ✓     │ FAIL │ same        │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R4-typescript-20 │ inside │ excalidraw/packages/excalidraw/snapping.ts:932-940                 │ PASS     │ FAIL              │ REGRESSED ✗ │ PASS │ same        │ FAIL   │ REGRESSED ✗ │ FAIL         │ REGRESSED ✗ │
│ R5-typescript-01 │ past   │ zod/packages/zod/src/v4/locales/eo.ts:70-72                        │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R5-typescript-02 │ inside │ chartjs/src/elements/element.arc.ts:17-21                          │ PASS     │ FAIL              │ REGRESSED ✗ │ FAIL │ REGRESSED ✗ │ FAIL   │ REGRESSED ✗ │ PASS         │ same        │
│ R5-typescript-03 │ inside │ excalidraw/packages/excalidraw/components/App.wheel.ts:43-50       │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R5-typescript-04 │ inside │ zod/packages/zod/src/v4/locales/ja.ts:6-12                         │ PASS     │ PASS              │ same        │ FAIL │ REGRESSED ✗ │ PASS   │ same        │ PASS         │ same        │
│ R5-typescript-05 │ past   │ excalidraw/packages/element/src/duplicate.ts:559-564               │ FAIL     │ FAIL              │ same        │ PASS │ FIXED ✓     │ FAIL   │ same        │ FAIL         │ same        │
│ R5-typescript-06 │ inside │ excalidraw/packages/excalidraw/components/App.selection.ts:568-573 │ FAIL     │ FAIL              │ same        │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R5-typescript-07 │ past   │ zod/packages/zod/src/v4/locales/gu.ts:105-109                      │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R5-typescript-08 │ inside │ chartjs/src/elements/element.point.ts:62-65                        │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R5-typescript-09 │ past   │ excalidraw/packages/excalidraw/actions/actionStyles.ts:162-170     │ FAIL     │ PASS              │ FIXED ✓     │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R5-typescript-10 │ past   │ zod/packages/zod/src/v4/locales/fr.ts:69-69                        │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
└──────────────────┴────────┴────────────────────────────────────────────────────────────────────┴──────────┴───────────────────┴─────────────┴──────┴─────────────┴────────┴─────────────┴──────────────┴─────────────┘
  baseline              : 12/30 strict span-hit@5
  line-windows+name     : 14/30 strict span-hit@5
  bm25                  : 14/30 strict span-hit@5
  hybrid                : 18/30 strict span-hit@5
  small-to-big          : 18/30 strict span-hit@5
  line-windows+name     : regressions (before PASS → after FAIL) 4, fixes (before FAIL → after PASS) 6
  bm25                  : regressions (before PASS → after FAIL) 6, fixes (before FAIL → after PASS) 8
  hybrid                : regressions (before PASS → after FAIL) 3, fixes (before FAIL → after PASS) 9
  small-to-big          : regressions (before PASS → after FAIL) 2, fixes (before FAIL → after PASS) 8
                                                        Scores (typescript): hit@1 / hit@5 / MRR@10                                                         
┏━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┓
┃ Arm               ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ truncation-class ┃
┡━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━┩
│ baseline          │     6 / 10 / 0.499 │    0 / 2 / 0.056 │  6 / 12 / 0.277 │     5 / 10 / 0.454 │    4 / 8 / 0.376 │  9 / 18 / 0.415 │ 7                │
├───────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ line-windows+name │      4 / 7 / 0.388 │    2 / 7 / 0.278 │  6 / 14 / 0.333 │      6 / 7 / 0.453 │    3 / 8 / 0.329 │  9 / 15 / 0.391 │ 0                │
├───────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ bm25              │      3 / 7 / 0.306 │    3 / 7 / 0.315 │  6 / 14 / 0.310 │      4 / 8 / 0.352 │    4 / 7 / 0.369 │  8 / 15 / 0.360 │ 0                │
├───────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ hybrid            │     5 / 10 / 0.515 │    4 / 8 / 0.391 │  9 / 18 / 0.453 │      6 / 9 / 0.528 │    4 / 8 / 0.401 │ 10 / 17 / 0.464 │ 0                │
├───────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ small-to-big      │     5 / 11 / 0.512 │    4 / 7 / 0.356 │  9 / 18 / 0.434 │     6 / 11 / 0.545 │   4 / 10 / 0.410 │ 10 / 21 / 0.478 │ 0                │
└───────────────────┴────────────────────┴──────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴──────────────────┘
  baseline               span-hit@5 all  XXXXXXXX............  12/30  (40%)
  line-windows+name      span-hit@5 all  XXXXXXXXX...........  14/30  (46%)
  bm25                   span-hit@5 all  XXXXXXXXX...........  14/30  (46%)
  hybrid                 span-hit@5 all  XXXXXXXXXXXX........  18/30  (60%)
  small-to-big           span-hit@5 all  XXXXXXXXXXXX........  18/30  (60%)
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
R4-typescript-02 (line-windows+name)  Expected: packages/excalidraw/components/App.duplicate.ts:292-304 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionFlip.ts:168-204 read to 204, 
unit-hit rank 6  Failed Reason: a hit, but below rank 5
R4-typescript-03 (line-windows+name)  Expected: packages/tsc/generate.ts:66-67 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/json-schema-generator.ts:94-127 read to 127, unit-hit rank none  
Failed Reason: no top-10 piece's read lines overlap the answer
R4-typescript-05 (line-windows+name)  Expected: packages/element/src/dragElements.ts:99-104 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.duplicate.ts:366-418 read to 417, unit-hit 
rank 6  Failed Reason: a hit, but below rank 5
R4-typescript-06 (line-windows+name)  Expected: packages/zod/src/v4/core/registries.ts:37-41 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:338-371 read to 368, unit-hit rank 7 
Failed Reason: no top-10 piece's read lines overlap the answer
R4-typescript-09 (line-windows+name)  Expected: packages/bench/init.ts:15-19 in the read lines of a top-5 piece  Got: top 1 packages/bench/metabench.ts:219-223 read to 223, unit-hit rank none  Failed Reason: no top-10 
piece's read lines overlap the answer
R4-typescript-10 (line-windows+name)  Expected: src/helpers/helpers.canvas.ts:237-243 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.canvas.ts:149-154 read to 154, unit-hit rank 2  Failed Reason: no 
top-10 piece's read lines overlap the answer
R4-typescript-14 (line-windows+name)  Expected: packages/element/src/arrows/focus.ts:499-501 in the read lines of a top-5 piece  Got: top 1 packages/element/src/arrows/focus.ts:271-340 read to 340, unit-hit rank 4  
Failed Reason: no top-10 piece's read lines overlap the answer
R4-typescript-18 (line-windows+name)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/vi.ts:5-50 read to 50, unit-hit rank none  Failed Reason: 
no top-10 piece's read lines overlap the answer
R4-typescript-20 (line-windows+name)  Expected: packages/excalidraw/snapping.ts:932-940 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/snapping.ts:446-504 read to 504, unit-hit rank none  Failed 
Reason: no top-10 piece's read lines overlap the answer
R5-typescript-01 (line-windows+name)  Expected: packages/zod/src/v4/locales/eo.ts:70-72 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/ca.ts:50-84 read to 83, unit-hit rank none  Failed 
Reason: no top-10 piece's read lines overlap the answer
R5-typescript-02 (line-windows+name)  Expected: src/elements/element.arc.ts:17-21 in the read lines of a top-5 piece  Got: top 1 src/elements/element.arc.ts:215-244 read to 244, unit-hit rank 7  Failed Reason: a hit, but
below rank 5
R5-typescript-05 (line-windows+name)  Expected: packages/element/src/duplicate.ts:559-564 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/onDuplicate.test.tsx:669-723 read to 722, unit-hit rank 
none  Failed Reason: no top-10 piece's read lines overlap the answer
R5-typescript-06 (line-windows+name)  Expected: packages/excalidraw/components/App.selection.ts:568-573 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.selection.ts:514-520 read to 520, 
unit-hit rank 10  Failed Reason: a hit, but below rank 5
R5-typescript-07 (line-windows+name)  Expected: packages/zod/src/v4/locales/gu.ts:105-109 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v3/ZodError.ts:63-66 read to 66, unit-hit rank none  Failed 
Reason: no top-10 piece's read lines overlap the answer
R5-typescript-08 (line-windows+name)  Expected: src/elements/element.point.ts:62-65 in the read lines of a top-5 piece  Got: top 1 src/elements/element.bar.js:203-205 read to 205, unit-hit rank none  Failed Reason: a 
hit, but below rank 5
R5-typescript-10 (line-windows+name)  Expected: packages/zod/src/v4/locales/fr.ts:69-69 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:5-29 read to 29, unit-hit rank 9  Failed Reason: no
top-10 piece's read lines overlap the answer
R4-typescript-02 (bm25)  Expected: packages/excalidraw/components/App.duplicate.ts:292-304 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/renderer/staticScene.ts:93-144 read to 144, unit-hit rank none
Failed Reason: no top-10 piece's read lines overlap the answer
R4-typescript-06 (bm25)  Expected: packages/zod/src/v4/core/registries.ts:37-41 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:695-718 read to 718, unit-hit rank none  Failed 
Reason: no top-10 piece's read lines overlap the answer
R4-typescript-07 (bm25)  Expected: src/elements/element.arc.ts:448-464 in the read lines of a top-5 piece  Got: top 1 src/scales/scale.radialLinear.js:49-87 read to 87, unit-hit rank none  Failed Reason: no top-10 
piece's read lines overlap the answer
R4-typescript-08 (bm25)  Expected: packages/element/src/transform.ts:692-701 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionGroup.tsx:92-150 read to 150, unit-hit rank 5  Failed Reason: 
no top-10 piece's read lines overlap the answer
R4-typescript-09 (bm25)  Expected: packages/bench/init.ts:15-19 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/memoizer.ts:12-16 read to 16, unit-hit rank none  Failed Reason: no top-10 piece's 
read lines overlap the answer
R4-typescript-10 (bm25)  Expected: src/helpers/helpers.canvas.ts:237-243 in the read lines of a top-5 piece  Got: top 1 src/plugins/plugin.decimation.js:50-80 read to 80, unit-hit rank none  Failed Reason: no top-10 
piece's read lines overlap the answer
R4-typescript-12 (bm25)  Expected: packages/zod/src/v4/locales/sv.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/checks.ts:613-633 read to 633, unit-hit rank none  Failed Reason: no 
top-10 piece's read lines overlap the answer
R4-typescript-14 (bm25)  Expected: packages/element/src/arrows/focus.ts:499-501 in the read lines of a top-5 piece  Got: top 1 packages/element/src/utils.ts:810-873 read to 873, unit-hit rank 6  Failed Reason: a hit, but
below rank 5
R4-typescript-18 (bm25)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/checks.ts:613-633 read to 633, unit-hit rank none  Failed Reason: no 
top-10 piece's read lines overlap the answer
R4-typescript-19 (bm25)  Expected: src/helpers/helpers.extras.ts:129-131 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:1196-1239 read to 1239, unit-hit rank 9  Failed Reason: a hit, but below
rank 5
R5-typescript-01 (bm25)  Expected: packages/zod/src/v4/locales/eo.ts:70-72 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/core.ts:210-222 read to 222, unit-hit rank none  Failed Reason: no top-10
piece's read lines overlap the answer
R5-typescript-02 (bm25)  Expected: src/elements/element.arc.ts:17-21 in the read lines of a top-5 piece  Got: top 1 src/elements/element.arc.ts:41-57 read to 57, unit-hit rank none  Failed Reason: no top-10 piece's read 
lines overlap the answer
R5-typescript-04 (bm25)  Expected: packages/zod/src/v4/locales/ja.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:112-141 read to 141, unit-hit rank none  Failed Reason: 
no top-10 piece's read lines overlap the answer
R5-typescript-07 (bm25)  Expected: packages/zod/src/v4/locales/gu.ts:105-109 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v3/ZodError.ts:63-66 read to 66, unit-hit rank none  Failed Reason: no top-10 
piece's read lines overlap the answer
R5-typescript-08 (bm25)  Expected: src/elements/element.point.ts:62-65 in the read lines of a top-5 piece  Got: top 1 src/scales/scale.radialLinear.js:49-87 read to 87, unit-hit rank none  Failed Reason: no top-10 
piece's read lines overlap the answer
R5-typescript-10 (bm25)  Expected: packages/zod/src/v4/locales/fr.ts:69-69 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/json-schema-processors.ts:650-674 read to 674, unit-hit rank none  Failed
Reason: no top-10 piece's read lines overlap the answer
R4-typescript-06 (hybrid)  Expected: packages/zod/src/v4/core/registries.ts:37-41 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:695-718 read to 718, unit-hit rank 9  Failed 
Reason: a hit, but below rank 5
R4-typescript-09 (hybrid)  Expected: packages/bench/init.ts:15-19 in the read lines of a top-5 piece  Got: top 1 packages/bench/metabench.ts:174-180 read to 180, unit-hit rank none  Failed Reason: no top-10 piece's read 
lines overlap the answer
R4-typescript-10 (hybrid)  Expected: src/helpers/helpers.canvas.ts:237-243 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.curve.ts:186-223 read to 223, unit-hit rank none  Failed Reason: no top-10 
piece's read lines overlap the answer
R4-typescript-14 (hybrid)  Expected: packages/element/src/arrows/focus.ts:499-501 in the read lines of a top-5 piece  Got: top 1 packages/element/src/arrows/focus.ts:271-340 read to 340, unit-hit rank 5  Failed Reason: a
hit, but below rank 5
R4-typescript-18 (hybrid)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/checks.ts:568-585 read to 585, unit-hit rank none  Failed Reason: no 
top-10 piece's read lines overlap the answer
R4-typescript-20 (hybrid)  Expected: packages/excalidraw/snapping.ts:932-940 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/snapping.ts:446-504 read to 504, unit-hit rank 6  Failed Reason: a hit, but 
below rank 5
R5-typescript-01 (hybrid)  Expected: packages/zod/src/v4/locales/eo.ts:70-72 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/util.ts:1059-1080 read to 1080, unit-hit rank none  Failed Reason: no 
top-10 piece's read lines overlap the answer
R5-typescript-02 (hybrid)  Expected: src/elements/element.arc.ts:17-21 in the read lines of a top-5 piece  Got: top 1 src/elements/element.arc.ts:41-57 read to 57, unit-hit rank 7  Failed Reason: a hit, but below rank 5
R5-typescript-05 (hybrid)  Expected: packages/element/src/duplicate.ts:559-564 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.duplicate.ts:419-476 read to 476, unit-hit rank 6  Failed 
Reason: no top-10 piece's read lines overlap the answer
R5-typescript-07 (hybrid)  Expected: packages/zod/src/v4/locales/gu.ts:105-109 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v3/ZodError.ts:63-66 read to 66, unit-hit rank none  Failed Reason: no top-10
piece's read lines overlap the answer
R5-typescript-08 (hybrid)  Expected: src/elements/element.point.ts:62-65 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:1196-1239 read to 1239, unit-hit rank none  Failed Reason: no top-10 
piece's read lines overlap the answer
R5-typescript-10 (hybrid)  Expected: packages/zod/src/v4/locales/fr.ts:69-69 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:5-29 read to 29, unit-hit rank none  Failed Reason: no top-10 
piece's read lines overlap the answer
R4-typescript-06 (small-to-big)  Expected: packages/zod/src/v4/core/registries.ts:37-41 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/to-json-schema.ts:570-761 read to 718, unit-hit rank 7  
Failed Reason: a hit, but below rank 5
R4-typescript-09 (small-to-big)  Expected: packages/bench/init.ts:15-19 in the read lines of a top-5 piece  Got: top 1 packages/bench/metabench.ts:174-180 read to 180, unit-hit rank none  Failed Reason: no top-10 piece's
read lines overlap the answer
R4-typescript-10 (small-to-big)  Expected: src/helpers/helpers.canvas.ts:237-243 in the read lines of a top-5 piece  Got: top 1 src/helpers/helpers.curve.ts:186-223 read to 223, unit-hit rank none  Failed Reason: no 
top-10 piece's read lines overlap the answer
R4-typescript-13 (small-to-big)  Expected: src/core/core.adapters.ts:57-62 in the read lines of a top-5 piece  Got: top 1 src/core/core.adapters.ts:12-63 read to 52, unit-hit rank 1  Failed Reason: no top-10 piece's read
lines overlap the answer
R4-typescript-14 (small-to-big)  Expected: packages/element/src/arrows/focus.ts:499-501 in the read lines of a top-5 piece  Got: top 1 packages/element/src/arrows/focus.ts:211-340 read to 340, unit-hit rank 4  Failed 
Reason: no top-10 piece's read lines overlap the answer
R4-typescript-18 (small-to-big)  Expected: packages/zod/src/v4/locales/km.ts:6-12 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/checks.ts:568-585 read to 585, unit-hit rank none  Failed Reason: 
no top-10 piece's read lines overlap the answer
R4-typescript-20 (small-to-big)  Expected: packages/excalidraw/snapping.ts:932-940 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/snapping.ts:446-614 read to 504, unit-hit rank 3  Failed Reason: no 
top-10 piece's read lines overlap the answer
R5-typescript-01 (small-to-big)  Expected: packages/zod/src/v4/locales/eo.ts:70-72 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/util.ts:1059-1080 read to 1080, unit-hit rank none  Failed 
Reason: no top-10 piece's read lines overlap the answer
R5-typescript-05 (small-to-big)  Expected: packages/element/src/duplicate.ts:559-564 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.duplicate.ts:56-546 read to 476, unit-hit rank 5  
Failed Reason: no top-10 piece's read lines overlap the answer
R5-typescript-07 (small-to-big)  Expected: packages/zod/src/v4/locales/gu.ts:105-109 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v3/ZodError.ts:63-66 read to 66, unit-hit rank none  Failed Reason: no 
top-10 piece's read lines overlap the answer
R5-typescript-08 (small-to-big)  Expected: src/elements/element.point.ts:62-65 in the read lines of a top-5 piece  Got: top 1 src/core/core.controller.js:1196-1239 read to 1239, unit-hit rank none  Failed Reason: no 
top-10 piece's read lines overlap the answer
R5-typescript-10 (small-to-big)  Expected: packages/zod/src/v4/locales/fr.ts:69-69 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/locales/he.ts:5-248 read to 29, unit-hit rank none  Failed Reason: no 
top-10 piece's read lines overlap the answer
─────────────────────────────────────────────────────────────────────────────── tsx: 30 queries, strict span-hit@5 before (baseline) / after ───────────────────────────────────────────────────────────────────────────────
                                                                                                     Case Report (tsx)                                                                                                      
┏━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ #         ┃ Where  ┃ Answer                                                                        ┃ baseline ┃ line-windows+name ┃ Delta       ┃ bm25 ┃ Delta       ┃ hybrid ┃ Delta       ┃ small-to-big ┃ Delta       ┃
┡━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ R4-tsx-01 │ past   │ excalidraw/packages/excalidraw/tests/pixelSnap.test.tsx:248-254               │ FAIL     │ PASS              │ FIXED ✓     │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ FAIL         │ same        │
│ R4-tsx-02 │ past   │ zod/packages/docs/components/platinum.tsx:41-47                               │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-tsx-03 │ past   │ excalidraw/packages/excalidraw/components/Stats/stats.test.tsx:224-237        │ FAIL     │ PASS              │ FIXED ✓     │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R4-tsx-04 │ inside │ zod/packages/docs/components/github-star-pill.tsx:4-6                         │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R4-tsx-05 │ inside │ excalidraw/packages/excalidraw/tests/fitToContent.test.tsx:276-280            │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-tsx-06 │ inside │ zod/packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32                        │ FAIL     │ FAIL              │ same        │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ FAIL         │ same        │
│ R4-tsx-07 │ past   │ excalidraw/packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 │ FAIL     │ FAIL              │ same        │ PASS │ FIXED ✓     │ FAIL   │ same        │ FAIL         │ same        │
│ R4-tsx-08 │ past   │ zod/packages/docs/app/og.png/route.tsx:81-89                                  │ FAIL     │ PASS              │ FIXED ✓     │ FAIL │ same        │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R4-tsx-09 │ inside │ excalidraw/packages/excalidraw/tests/flip.test.tsx:860-872                    │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R4-tsx-10 │ inside │ zod/packages/docs/app/blog//page.tsx:45-50                                    │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R4-tsx-11 │ inside │ excalidraw/packages/excalidraw/tests/onDuplicate.test.tsx:154-162             │ PASS     │ PASS              │ same        │ FAIL │ REGRESSED ✗ │ PASS   │ same        │ PASS         │ same        │
│ R4-tsx-12 │ inside │ zod/packages/docs/components/silver.tsx:29-34                                 │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-tsx-13 │ past   │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-7… │ PASS     │ FAIL              │ REGRESSED ✗ │ PASS │ same        │ FAIL   │ REGRESSED ✗ │ FAIL         │ REGRESSED ✗ │
│ R4-tsx-14 │ past   │ zod/packages/docs/components/blog-toc.tsx:76-78                               │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R4-tsx-15 │ past   │ excalidraw/packages/element/tests/resize.test.tsx:1349-1355                   │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R4-tsx-16 │ inside │ zod/packages/docs/app/blog/page.tsx:8-10                                      │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-tsx-17 │ past   │ excalidraw/packages/excalidraw/tests/search.test.tsx:89-94                    │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R4-tsx-18 │ inside │ zod/packages/docs/components/blog-toc.tsx:50-53                               │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R4-tsx-19 │ past   │ excalidraw/excalidraw-app/ExcalidrawPlusIframeExport.tsx:147-150              │ FAIL     │ PASS              │ FIXED ✓     │ FAIL │ same        │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R4-tsx-20 │ inside │ zod/packages/docs/components/bronze.tsx:3-8                                   │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R5-tsx-01 │ past   │ excalidraw/packages/excalidraw/actions/actionDeleteSelected.tsx:311-316       │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R5-tsx-02 │ past   │ zod/packages/docs/components/gold.tsx:46-53                                   │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R5-tsx-03 │ inside │ excalidraw/packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159     │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R5-tsx-04 │ past   │ excalidraw/packages/excalidraw/tests/excalidraw.test.tsx:476-488              │ FAIL     │ PASS              │ FIXED ✓     │ PASS │ FIXED ✓     │ PASS   │ FIXED ✓     │ PASS         │ FIXED ✓     │
│ R5-tsx-05 │ past   │ excalidraw/packages/excalidraw/components/Sidebar/Sidebar.test.tsx:128-139    │ PASS     │ PASS              │ same        │ FAIL │ REGRESSED ✗ │ PASS   │ same        │ PASS         │ same        │
│ R5-tsx-06 │ inside │ excalidraw/packages/excalidraw/components/FilledButton.tsx:61-65              │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R5-tsx-07 │ inside │ excalidraw/packages/excalidraw/tests/stickyNotes.test.tsx:804-809             │ PASS     │ FAIL              │ REGRESSED ✗ │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R5-tsx-08 │ inside │ excalidraw/excalidraw-app/share/ShareDialog.tsx:202-205                       │ PASS     │ FAIL              │ REGRESSED ✗ │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
│ R5-tsx-09 │ past   │ excalidraw/packages/excalidraw/actions/actionFlip.test.tsx:156-158            │ FAIL     │ FAIL              │ same        │ FAIL │ same        │ FAIL   │ same        │ FAIL         │ same        │
│ R5-tsx-10 │ inside │ excalidraw/packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:661-6… │ PASS     │ PASS              │ same        │ PASS │ same        │ PASS   │ same        │ PASS         │ same        │
└───────────┴────────┴───────────────────────────────────────────────────────────────────────────────┴──────────┴───────────────────┴─────────────┴──────┴─────────────┴────────┴─────────────┴──────────────┴─────────────┘
  baseline              : 14/30 strict span-hit@5
  line-windows+name     : 16/30 strict span-hit@5
  bm25                  : 17/30 strict span-hit@5
  hybrid                : 20/30 strict span-hit@5
  small-to-big          : 18/30 strict span-hit@5
  line-windows+name     : regressions (before PASS → after FAIL) 3, fixes (before FAIL → after PASS) 5
  bm25                  : regressions (before PASS → after FAIL) 2, fixes (before FAIL → after PASS) 5
  hybrid                : regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 7
  small-to-big          : regressions (before PASS → after FAIL) 1, fixes (before FAIL → after PASS) 5
                                                            Scores (tsx): hit@1 / hit@5 / MRR@10                                                            
┏━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┓
┃ Arm               ┃ span inside (n=15) ┃ span past (n=15) ┃ span all (n=30) ┃ unit inside (n=15) ┃ unit past (n=15) ┃ unit all (n=30) ┃ truncation-class ┃
┡━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━┩
│ baseline          │     4 / 10 / 0.455 │    1 / 4 / 0.149 │  5 / 14 / 0.302 │     3 / 10 / 0.422 │    3 / 4 / 0.263 │  6 / 14 / 0.343 │ 4                │
├───────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ line-windows+name │      7 / 8 / 0.527 │    4 / 8 / 0.396 │ 11 / 16 / 0.461 │     7 / 11 / 0.594 │   9 / 13 / 0.702 │ 16 / 24 / 0.648 │ 0                │
├───────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ bm25              │     7 / 10 / 0.525 │    2 / 7 / 0.272 │  9 / 17 / 0.399 │     8 / 11 / 0.605 │    1 / 8 / 0.280 │  9 / 19 / 0.443 │ 0                │
├───────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ hybrid            │     8 / 11 / 0.622 │    5 / 9 / 0.431 │ 13 / 20 / 0.527 │     8 / 13 / 0.680 │   6 / 13 / 0.551 │ 14 / 26 / 0.616 │ 0                │
├───────────────────┼────────────────────┼──────────────────┼─────────────────┼────────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ small-to-big      │     8 / 10 / 0.600 │    5 / 8 / 0.401 │ 13 / 18 / 0.500 │     8 / 13 / 0.680 │   6 / 13 / 0.554 │ 14 / 26 / 0.617 │ 0                │
└───────────────────┴────────────────────┴──────────────────┴─────────────────┴────────────────────┴──────────────────┴─────────────────┴──────────────────┘
  baseline               span-hit@5 all  XXXXXXXXX...........  14/30  (46%)
  line-windows+name      span-hit@5 all  XXXXXXXXXXX.........  16/30  (53%)
  bm25                   span-hit@5 all  XXXXXXXXXXX.........  17/30  (56%)
  hybrid                 span-hit@5 all  XXXXXXXXXXXXX.......  20/30  (66%)
  small-to-big           span-hit@5 all  XXXXXXXXXXXX........  18/30  (60%)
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
R4-tsx-04 (line-windows+name)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/github-star-pill.tsx:8-10 read to 10, unit-hit rank 1  
Failed Reason: a hit, but below rank 5
R4-tsx-06 (line-windows+name)  Expected: packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32 in the read lines of a top-5 piece  Got: top 1 packages/docs/app/blog//page.tsx:65-101 read to 100, unit-hit rank 2  Failed 
Reason: a hit, but below rank 5
R4-tsx-07 (line-windows+name)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the read lines of a top-5 piece  Got: top 1 
packages/excalidraw/components/TTDDialog/Chat/useChatAgent.ts:22-35 read to 35, unit-hit rank none  Failed Reason: no top-10 piece's read lines overlap the answer
R4-tsx-09 (line-windows+name)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/flip.test.tsx:419-460 read to 460, unit-hit rank none  
Failed Reason: no top-10 piece's read lines overlap the answer
R4-tsx-10 (line-windows+name)  Expected: packages/docs/app/blog//page.tsx:45-50 in the read lines of a top-5 piece  Got: top 1 packages/docs/app/blog/page.tsx:37-61 read to 61, unit-hit rank 4  Failed Reason: no top-10 
piece's read lines overlap the answer
R4-tsx-13 (line-windows+name)  Expected: packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 in the read lines of a top-5 piece  Got: top 1 
packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:573-616 read to 616, unit-hit rank 5  Failed Reason: a hit, but below rank 5
R4-tsx-14 (line-windows+name)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/scroller.tsx:23-28 read to 28, unit-hit rank 3  Failed Reason: 
no top-10 piece's read lines overlap the answer
R4-tsx-15 (line-windows+name)  Expected: packages/element/tests/resize.test.tsx:1349-1355 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/resize.test.tsx:1282-1333 read to 1333, unit-hit rank 1  
Failed Reason: no top-10 piece's read lines overlap the answer
R4-tsx-17 (line-windows+name)  Expected: packages/excalidraw/tests/search.test.tsx:89-94 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/search.test.tsx:33-77 read to 77, unit-hit rank 1  Failed 
Reason: a hit, but below rank 5
R5-tsx-01 (line-windows+name)  Expected: packages/excalidraw/actions/actionDeleteSelected.tsx:311-316 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.selection.ts:498-504 read to 504, 
unit-hit rank none  Failed Reason: no top-10 piece's read lines overlap the answer
R5-tsx-03 (line-windows+name)  Expected: packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/hyperlink/Hyperlink.tsx:345-362 read 
to 362, unit-hit rank none  Failed Reason: no top-10 piece's read lines overlap the answer
R5-tsx-07 (line-windows+name)  Expected: packages/excalidraw/tests/stickyNotes.test.tsx:804-809 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/resize.test.tsx:884-924 read to 923, unit-hit rank 6  
Failed Reason: a hit, but below rank 5
R5-tsx-08 (line-windows+name)  Expected: excalidraw-app/share/ShareDialog.tsx:202-205 in the read lines of a top-5 piece  Got: top 1 excalidraw-app/App.tsx:1187-1189 read to 1189, unit-hit rank none  Failed Reason: no 
top-10 piece's read lines overlap the answer
R5-tsx-09 (line-windows+name)  Expected: packages/excalidraw/actions/actionFlip.test.tsx:156-158 in the read lines of a top-5 piece  Got: top 1 packages/element/src/arrowEndpointText.ts:185-227 read to 226, unit-hit rank
2  Failed Reason: no top-10 piece's read lines overlap the answer
R4-tsx-04 (bm25)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/github-star-pill.tsx:8-10 read to 10, unit-hit rank 1  Failed Reason: 
no top-10 piece's read lines overlap the answer
R4-tsx-08 (bm25)  Expected: packages/docs/app/og.png/route.tsx:81-89 in the read lines of a top-5 piece  Got: top 1 packages/docs/app/blog//page.tsx:124-147 read to 147, unit-hit rank 8  Failed Reason: a hit, but below 
rank 5
R4-tsx-09 (bm25)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.wrap.ts:155-209 read to 209, unit-hit rank none  Failed 
Reason: no top-10 piece's read lines overlap the answer
R4-tsx-10 (bm25)  Expected: packages/docs/app/blog//page.tsx:45-50 in the read lines of a top-5 piece  Got: top 1 packages/zod/src/v4/core/visit.ts:121-166 read to 163, unit-hit rank none  Failed Reason: no top-10 
piece's read lines overlap the answer
R4-tsx-11 (bm25)  Expected: packages/excalidraw/tests/onDuplicate.test.tsx:154-162 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/onDuplicate.test.tsx:203-257 read to 257, unit-hit rank 1  
Failed Reason: a hit, but below rank 5
R4-tsx-14 (bm25)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/scroller.tsx:7-31 read to 31, unit-hit rank none  Failed Reason: no top-10 
piece's read lines overlap the answer
R4-tsx-15 (bm25)  Expected: packages/element/tests/resize.test.tsx:1349-1355 in the read lines of a top-5 piece  Got: top 1 packages/element/tests/duplicate.test.tsx:1234-1280 read to 1279, unit-hit rank none  Failed 
Reason: no top-10 piece's read lines overlap the answer
R4-tsx-17 (bm25)  Expected: packages/excalidraw/tests/search.test.tsx:89-94 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/LibraryMenuItems.tsx:407-415 read to 415, unit-hit rank 2  Failed 
Reason: a hit, but below rank 5
R4-tsx-19 (bm25)  Expected: excalidraw-app/ExcalidrawPlusIframeExport.tsx:147-150 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/hostAbstraction.test.tsx:439-488 read to 488, unit-hit rank 7  
Failed Reason: a hit, but below rank 5
R5-tsx-01 (bm25)  Expected: packages/excalidraw/actions/actionDeleteSelected.tsx:311-316 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.selection.ts:498-504 read to 504, unit-hit rank 
none  Failed Reason: no top-10 piece's read lines overlap the answer
R5-tsx-03 (bm25)  Expected: packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.host.ts:126-175 read to 174, unit-hit rank 6  
Failed Reason: no top-10 piece's read lines overlap the answer
R5-tsx-05 (bm25)  Expected: packages/excalidraw/components/Sidebar/Sidebar.test.tsx:128-139 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/Sidebar/Sidebar.test.tsx:58-66 read to 66, 
unit-hit rank 10  Failed Reason: a hit, but below rank 5
R5-tsx-09 (bm25)  Expected: packages/excalidraw/actions/actionFlip.test.tsx:156-158 in the read lines of a top-5 piece  Got: top 1 packages/element/src/transform.ts:973-1023 read to 1023, unit-hit rank none  Failed 
Reason: no top-10 piece's read lines overlap the answer
R4-tsx-04 (hybrid)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/github-star-pill.tsx:8-10 read to 10, unit-hit rank 1  Failed 
Reason: no top-10 piece's read lines overlap the answer
R4-tsx-07 (hybrid)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/types.ts:27-45 read to 45, unit-hit
rank 5  Failed Reason: no top-10 piece's read lines overlap the answer
R4-tsx-09 (hybrid)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionFlip.test.tsx:83-128 read to 128, unit-hit rank none  Failed 
Reason: no top-10 piece's read lines overlap the answer
R4-tsx-10 (hybrid)  Expected: packages/docs/app/blog//page.tsx:45-50 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/blog-toc.tsx:25-57 read to 57, unit-hit rank 6  Failed Reason: no top-10 
piece's read lines overlap the answer
R4-tsx-13 (hybrid)  Expected: packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:573-616 read to
616, unit-hit rank 2  Failed Reason: a hit, but below rank 5
R4-tsx-14 (hybrid)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/scroller.tsx:7-31 read to 31, unit-hit rank 3  Failed Reason: no top-10 
piece's read lines overlap the answer
R4-tsx-15 (hybrid)  Expected: packages/element/tests/resize.test.tsx:1349-1355 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.wrap.ts:351-396 read to 395, unit-hit rank 5  Failed 
Reason: a hit, but below rank 5
R5-tsx-01 (hybrid)  Expected: packages/excalidraw/actions/actionDeleteSelected.tsx:311-316 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.selection.ts:498-504 read to 504, unit-hit rank
none  Failed Reason: no top-10 piece's read lines overlap the answer
R5-tsx-03 (hybrid)  Expected: packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/hyperlink/Hyperlink.tsx:345-362 read to 362, 
unit-hit rank 5  Failed Reason: no top-10 piece's read lines overlap the answer
R5-tsx-09 (hybrid)  Expected: packages/excalidraw/actions/actionFlip.test.tsx:156-158 in the read lines of a top-5 piece  Got: top 1 packages/element/src/transform.ts:1024-1084 read to 1079, unit-hit rank none  Failed 
Reason: no top-10 piece's read lines overlap the answer
R4-tsx-01 (small-to-big)  Expected: packages/excalidraw/tests/pixelSnap.test.tsx:248-254 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/pixelSnap.test.tsx:52-297 read to 231, unit-hit rank 2  
Failed Reason: no top-10 piece's read lines overlap the answer
R4-tsx-04 (small-to-big)  Expected: packages/docs/components/github-star-pill.tsx:4-6 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/github-star-pill.tsx:4-10 read to 10, unit-hit rank 1  Failed 
Reason: no top-10 piece's read lines overlap the answer
R4-tsx-06 (small-to-big)  Expected: packages/docs/app/(doc)/[[...slug]]/page.tsx:28-32 in the read lines of a top-5 piece  Got: top 1 packages/docs/app/blog//page.tsx:36-113 read to 100, unit-hit rank 2  Failed Reason: 
no top-10 piece's read lines overlap the answer
R4-tsx-07 (small-to-big)  Expected: packages/excalidraw/components/TTDDialog/TextToDiagram.tsx:105-109 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/TTDDialog/types.ts:27-45 read to 45, 
unit-hit rank 5  Failed Reason: no top-10 piece's read lines overlap the answer
R4-tsx-09 (small-to-big)  Expected: packages/excalidraw/tests/flip.test.tsx:860-872 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/actions/actionFlip.test.tsx:83-211 read to 128, unit-hit rank none  
Failed Reason: no top-10 piece's read lines overlap the answer
R4-tsx-10 (small-to-big)  Expected: packages/docs/app/blog//page.tsx:45-50 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/blog-toc.tsx:25-134 read to 57, unit-hit rank 6  Failed Reason: no top-10
piece's read lines overlap the answer
R4-tsx-13 (small-to-big)  Expected: packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:745-751 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/tests/arrowEndpointTextBinding.test.tsx:573-621 
read to 616, unit-hit rank 2  Failed Reason: a hit, but below rank 5
R4-tsx-14 (small-to-big)  Expected: packages/docs/components/blog-toc.tsx:76-78 in the read lines of a top-5 piece  Got: top 1 packages/docs/components/scroller.tsx:7-31 read to 31, unit-hit rank 3  Failed Reason: no 
top-10 piece's read lines overlap the answer
R4-tsx-15 (small-to-big)  Expected: packages/element/tests/resize.test.tsx:1349-1355 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.wrap.ts:301-431 read to 395, unit-hit rank 5  Failed 
Reason: no top-10 piece's read lines overlap the answer
R5-tsx-01 (small-to-big)  Expected: packages/excalidraw/actions/actionDeleteSelected.tsx:311-316 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/App.selection.ts:498-504 read to 504, 
unit-hit rank none  Failed Reason: no top-10 piece's read lines overlap the answer
R5-tsx-03 (small-to-big)  Expected: packages/excalidraw/components/hyperlink/Hyperlink.tsx:157-159 in the read lines of a top-5 piece  Got: top 1 packages/excalidraw/components/hyperlink/Hyperlink.tsx:345-362 read to 
362, unit-hit rank 5  Failed Reason: no top-10 piece's read lines overlap the answer
R5-tsx-09 (small-to-big)  Expected: packages/excalidraw/actions/actionFlip.test.tsx:156-158 in the read lines of a top-5 piece  Got: top 1 packages/element/src/transform.ts:680-1220 read to 1079, unit-hit rank none  
Failed Reason: no top-10 piece's read lines overlap the answer
──────────────────────────────────────────────────────────────────────────────────────────── Index facts per arm (all 5 repos) ─────────────────────────────────────────────────────────────────────────────────────────────
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━┓
┃ Measure                                               ┃ baseline ┃ line-windows+name ┃   bm25 ┃ hybrid ┃ small-to-big ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━┩
│ Chunks made                                           │    11845 │             14396 │  14396 │  14396 │        14396 │
├───────────────────────────────────────────────────────┼──────────┼───────────────────┼────────┼────────┼──────────────┤
│ Chunks indexed (fixed ID)                             │    11845 │             14385 │  14385 │  14385 │        14385 │
├───────────────────────────────────────────────────────┼──────────┼───────────────────┼────────┼────────┼──────────────┤
│ Overwritten under the app ID                          │       20 │               148 │    148 │    148 │          148 │
├───────────────────────────────────────────────────────┼──────────┼───────────────────┼────────┼────────┼──────────────┤
│ Lost with different text under the fixed ID (gate: 0) │        0 │                 0 │      0 │      0 │            0 │
├───────────────────────────────────────────────────────┼──────────┼───────────────────┼────────┼────────┼──────────────┤
│ Merged true duplicates under the fixed ID             │        0 │                11 │     11 │     11 │           11 │
├───────────────────────────────────────────────────────┼──────────┼───────────────────┼────────┼────────┼──────────────┤
│ Median tokens returned in the top 5                   │   1957.0 │            1765.5 │ 1975.5 │ 2024.0 │       6048.0 │
├───────────────────────────────────────────────────────┼──────────┼───────────────────┼────────┼────────┼──────────────┤
│ Seconds: rank (embed + search), run 1 (not compared)  │    336.5 │             436.2 │    8.0 │    7.9 │          6.8 │
└───────────────────────────────────────────────────────┴──────────┴───────────────────┴────────┴────────┴──────────────┘
───────────────────────────────────────────────────────────────── small-to-big at an equal budget: top 5 cut to 2024 tokens (hybrid's median top-5 count) ──────────────────────────────────────────────────────────────────
┏━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Language   ┃ span all: hit@1 / hit@5 / MRR ┃ unit all: hit@1 / hit@5 / MRR ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ python     │ 11 / 14 / 0.411               │ 17 / 22 / 0.639               │
├────────────┼───────────────────────────────┼───────────────────────────────┤
│ javascript │ 16 / 20 / 0.600               │ 10 / 18 / 0.467               │
├────────────┼───────────────────────────────┼───────────────────────────────┤
│ typescript │ 9 / 14 / 0.383                │ 10 / 15 / 0.417               │
├────────────┼───────────────────────────────┼───────────────────────────────┤
│ tsx        │ 12 / 15 / 0.444               │ 14 / 20 / 0.556               │
└────────────┴───────────────────────────────┴───────────────────────────────┘
  equal budget: span-hit@5 63/120, unit-hit@5 75/120, median top-5 tokens 2024.0
─────────────────────────────────────────────────────────────────────── Keyword fairness: the 118 queries sharing no identifier with the answer unit ───────────────────────────────────────────────────────────────────────
  identifier rule: code-shaped token ([A-Za-z_$][A-Za-z0-9_$]* holding _, $, a digit or an inner capital) or the unit's own name, copied whole with case kept (bm25.shared_identifiers)
  baseline               span-hit@5 61/118, unit-hit@5 73/118
  line-windows+name      span-hit@5 74/118, unit-hit@5 80/118
  bm25                   span-hit@5 70/118, unit-hit@5 76/118
  hybrid                 span-hit@5 86/118, unit-hit@5 89/118
  small-to-big           span-hit@5 77/118, unit-hit@5 94/118
───────────────────────────────────────────────────────────────────────────────── Decision (QAD18): strict span-hit@5 against the baseline ─────────────────────────────────────────────────────────────────────────────────
┏━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Arm               ┃ flips run 1 (arm hit, base miss / reverse) ┃ flips run 2 ┃ sign test p ┃ languages won ┃ hit@5 run 1 / run 2 (base 62) ┃ verdict               ┃
┡━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━┩
│ line-windows+name │ 25 / 11                                    │ 25 / 11     │ 0.028817    │ 4             │ 76 / 76                       │ propose               │
├───────────────────┼────────────────────────────────────────────┼─────────────┼─────────────┼───────────────┼───────────────────────────────┼───────────────────────┤
│ bm25              │ 25 / 15                                    │ 25 / 15     │ 0.153860    │ 4             │ 72 / 72                       │ keep the app's search │
├───────────────────┼────────────────────────────────────────────┼─────────────┼─────────────┼───────────────┼───────────────────────────────┼───────────────────────┤
│ hybrid            │ 33 / 7                                     │ 33 / 7      │ 0.000042    │ 4             │ 88 / 88                       │ propose               │
├───────────────────┼────────────────────────────────────────────┼─────────────┼─────────────┼───────────────┼───────────────────────────────┼───────────────────────┤
│ small-to-big      │ 24 / 8                                     │ 24 / 8      │ 0.007000    │ 4             │ 78 / 78                       │ propose               │
└───────────────────┴────────────────────────────────────────────┴─────────────┴─────────────┴───────────────┴───────────────────────────────┴───────────────────────┘
───────────────────────────────────────────────────────────────────────────────────────────────────── Overall Summary ──────────────────────────────────────────────────────────────────────────────────────────────────────
  Repeat runs: 1 arm results differ
                                          Results per language: span-hit@5 all / span-hit@5 past 512 / unit-hit@5 all                                          
┏━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━┓
┃ Arm               ┃ python                ┃ javascript            ┃ typescript           ┃ tsx                  ┃ span-hit@5 (of 120) ┃ unit-hit@5 (of 120) ┃
┡━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━┩
│ baseline          │ 19/30 | 7/15 | 23/30  │ 17/30 | 5/15 | 20/30  │ 12/30 | 2/15 | 18/30 │ 14/30 | 4/15 | 14/30 │ 62                  │ 75                  │
├───────────────────┼───────────────────────┼───────────────────────┼──────────────────────┼──────────────────────┼─────────────────────┼─────────────────────┤
│ line-windows+name │ 25/30 | 14/15 | 23/30 │ 21/30 | 10/15 | 20/30 │ 14/30 | 7/15 | 15/30 │ 16/30 | 8/15 | 24/30 │ 76                  │ 82                  │
├───────────────────┼───────────────────────┼───────────────────────┼──────────────────────┼──────────────────────┼─────────────────────┼─────────────────────┤
│ bm25              │ 21/30 | 9/15 | 22/30  │ 20/30 | 11/15 | 22/30 │ 14/30 | 7/15 | 15/30 │ 17/30 | 7/15 | 19/30 │ 72                  │ 78                  │
├───────────────────┼───────────────────────┼───────────────────────┼──────────────────────┼──────────────────────┼─────────────────────┼─────────────────────┤
│ hybrid            │ 25/30 | 12/15 | 25/30 │ 25/30 | 13/15 | 23/30 │ 18/30 | 8/15 | 17/30 │ 20/30 | 9/15 | 26/30 │ 88                  │ 91                  │
├───────────────────┼───────────────────────┼───────────────────────┼──────────────────────┼──────────────────────┼─────────────────────┼─────────────────────┤
│ small-to-big      │ 20/30 | 8/15 | 25/30  │ 22/30 | 11/15 | 24/30 │ 18/30 | 7/15 | 21/30 │ 18/30 | 8/15 | 26/30 │ 78                  │ 96                  │
└───────────────────┴───────────────────────┴───────────────────────┴──────────────────────┴──────────────────────┴─────────────────────┴─────────────────────┘
╭─────────────────────────────────────────────────────────────────────────────────────────────────────── Conclusion ───────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ Verdict: hybrid has the most strict span-hits@5, 88/120; baseline: 62; line-windows+name: 76; bm25: 72; small-to-big: 78. QAD18: line-windows+name → propose; bm25 → keep the app's search; hybrid → propose;            │
│ small-to-big → propose.                                                                                                                                                                                                  │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯

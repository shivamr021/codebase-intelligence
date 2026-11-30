| arm / variant | dev strict | dev +alt | held-out | GitHub | unit@5 dev | near@10 dev | recall@50 dev | dev hit@5 py/js/ts/tsx | changed dev/ho/gh |
|---|---|---|---|---|---|---|---|---|---|
| 6d | 99 | 103 | 23 | 28 | 104 | 101 | 109 | 27/26/24/22 | 0/0/0 |
| L1 (PICK) | 99 | 103 | 24 | 28 | 104 | 101 | 111 | 27/26/24/22 | 2/1/0 |
| L2 delta=0.1 (PICK) | 99 | 103 | 23 | 28 | 104 | 101 | 109 | 27/26/24/22 | 3/2/0 |
| L2 delta=0.3 | 99 | 103 | 23 | 28 | 104 | 101 | 109 | 27/26/24/22 | 3/3/0 |
| L2 delta=0.7 | 99 | 103 | 24 | 28 | 104 | 101 | 109 | 27/26/24/22 | 3/4/0 |
| T1 beta=0.05 ungated | 98 | 102 | 23 | 27 | 104 | 100 | 109 | 27/25/23/23 | 83/30/28 |
| T1 beta=0.1 ungated (PICK) | 99 | 103 | 23 | 27 | 103 | 100 | 109 | 27/25/23/24 | 106/36/35 |
| T1 beta=0.2 ungated | 95 | 97 | 23 | 25 | 101 | 97 | 109 | 26/25/21/23 | 115/38/38 |
| T1 beta=0.4 ungated | 89 | 91 | 22 | 24 | 96 | 91 | 109 | 24/23/19/23 | 118/39/39 |
| T1 beta=0.05 gated | 98 | 102 | 23 | 27 | 104 | 100 | 109 | 27/25/23/23 | 22/8/5 |
| T1 beta=0.1 gated | 98 | 102 | 23 | 27 | 104 | 100 | 109 | 27/25/23/23 | 25/9/7 |
| T1 beta=0.2 gated | 96 | 100 | 23 | 26 | 103 | 98 | 109 | 27/25/22/22 | 28/9/7 |
| T1 beta=0.4 gated | 93 | 97 | 22 | 26 | 102 | 95 | 109 | 27/23/21/22 | 28/10/7 |
| S1 L1 beta=0.1 ungated (PICK) | 99 | 103 | 24 | 27 | 103 | 100 | 111 | 27/25/23/24 | 106/37/35 |
| G-B (replay ref) | 103 | 106 | 26 | 27 | 105 | 106 | 112 | 28/26/25/24 | 99/39/32 |
| S1+G-B (secondary) | 104 | 106 | 25 | 26 | 103 | 106 | 114 | 28/26/24/26 | 114/40/40 |

| arm / variant | dev fix / loss (languages of fixes) | held-out fix / loss | GitHub fix / loss |
|---|---|---|---|
| L1 (PICK) | +0 / -0 (-) ids: - / - | +1 R6-typescript-09 / -0 - | +0 - / -0 - |
| L2 delta=0.1 (PICK) | +0 / -0 (-) ids: - / - | +0 - / -0 - | +0 - / -0 - |
| L2 delta=0.3 | +0 / -0 (-) ids: - / - | +0 - / -0 - | +0 - / -0 - |
| L2 delta=0.7 | +0 / -0 (-) ids: - / - | +1 R6-typescript-05 / -0 - | +0 - / -0 - |
| T1 beta=0.05 ungated | +1 / -2 (tsx) ids: R4-tsx-09 / R4-javascript-17,R5-typescript-05 | +0 - / -0 - | +0 - / -1 R7-python-04 |
| T1 beta=0.1 ungated (PICK) | +2 / -2 (tsx) ids: R4-tsx-04,R4-tsx-09 / R4-javascript-17,R5-typescript-05 | +0 - / -0 - | +0 - / -1 R7-python-04 |
| T1 beta=0.2 ungated | +2 / -6 (tsx) ids: R4-tsx-04,R4-tsx-09 / R4-javascript-17,R4-python-10,R4-tsx-15,R4-typescript-03,R4-typescript-06,R5-typescript-05 | +0 - / -0 - | +0 - / -3 R7-python-04,R7-tsx-07,R7-typescript-06 |
| T1 beta=0.4 ungated | +2 / -12 (tsx) ids: R4-tsx-04,R4-tsx-09 / R4-javascript-08,R4-javascript-13,R4-javascript-17,R4-python-01,R4-python-10,R4-python-11,R4-tsx-15,R4-typescript-01,R4-typescript-03,R4-typescript-06,R4-typescript-17,R5-typescript-05 | +1 R6-javascript-06 / -2 R6-javascript-01,R6-javascript-10 | +0 - / -4 R7-python-04,R7-tsx-07,R7-typescript-04,R7-typescript-06 |
| T1 beta=0.05 gated | +1 / -2 (tsx) ids: R4-tsx-09 / R4-javascript-17,R5-typescript-05 | +0 - / -0 - | +0 - / -1 R7-python-04 |
| T1 beta=0.1 gated | +1 / -2 (tsx) ids: R4-tsx-09 / R4-javascript-17,R5-typescript-05 | +0 - / -0 - | +0 - / -1 R7-python-04 |
| T1 beta=0.2 gated | +1 / -4 (tsx) ids: R4-tsx-09 / R4-javascript-17,R4-tsx-15,R4-typescript-03,R5-typescript-05 | +0 - / -0 - | +0 - / -2 R7-python-04,R7-typescript-06 |
| T1 beta=0.4 gated | +1 / -7 (tsx) ids: R4-tsx-09 / R4-javascript-08,R4-javascript-13,R4-javascript-17,R4-tsx-15,R4-typescript-01,R4-typescript-03,R5-typescript-05 | +0 - / -1 R6-javascript-10 | +0 - / -2 R7-python-04,R7-typescript-06 |
| S1 L1 beta=0.1 ungated (PICK) | +2 / -2 (tsx) ids: R4-tsx-04,R4-tsx-09 / R4-javascript-17,R5-typescript-05 | +1 R6-typescript-09 / -0 - | +0 - / -1 R7-python-04 |
| G-B (replay ref) | +4 / -0 (python,tsx,typescript) ids: R4-tsx-09,R5-python-02,R5-tsx-03,R5-typescript-10 / - | +3 R6-javascript-06,R6-tsx-08,R6-typescript-07 / -0 - | +0 - / -1 R7-python-04 |
| S1+G-B (secondary) | +6 / -1 (python,tsx,typescript) ids: R4-tsx-04,R4-tsx-09,R5-python-02,R5-tsx-03,R5-tsx-09,R5-typescript-10 / R5-typescript-05 | +3 R6-javascript-06,R6-tsx-08,R6-typescript-07 / -1 R6-javascript-10 | +0 - / -2 R7-python-04,R7-typescript-06 |

| id | 6d | L1 | L2 pick | T1 pick | S1 |
|---|---|---|---|---|---|
| R4-tsx-09 | 6 | 6 | 6 | 4 | 4 |
| R5-javascript-04 | 25 | 25 | 25 | 25 | 25 |
| R6-python-02 | 13 | 13 | 13 | 12 | 12 |
| R6-tsx-02 | 26 | 26 | 26 | 29 | 29 |
| R6-typescript-03 | 17 | 17 | 17 | 18 | 18 |
| R4-typescript-18 | OUT | OUT | OUT | OUT | OUT |
| R5-typescript-01 | OUT | 6 | OUT | OUT | 6 |
| R5-typescript-07 | OUT | 10 | OUT | OUT | 10 |
| R5-typescript-10 | OUT | OUT | OUT | OUT | OUT |
| R6-typescript-05 | 18 | 18 | 18 | 19 | 19 |
| R6-typescript-07 | OUT | OUT | OUT | OUT | OUT |
| R6-typescript-09 | OUT | 5 | OUT | OUT | 5 |

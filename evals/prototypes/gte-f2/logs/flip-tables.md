
**dev**: questions where any arm differs from 6d (hit = strict span-hit@5; run 2 identical to run 1 for all four arms: True)

| question | lang | 6d | F2 | gte-6d | gte-F2 | gte-F2 vs 6d |
|---|---|---|---|---|---|---|
| R4-python-14 | python | miss | miss | miss | hit | fix |
| R4-python-15 | python | miss | miss | hit | hit | fix |
| R4-typescript-10 | typescript | miss | miss | hit | hit | fix |
| R4-typescript-12 | typescript | hit | hit | miss | miss | LOSS |
| R4-tsx-07 | tsx | miss | miss | hit | hit | fix |
| R4-tsx-09 | tsx | miss | miss | hit | hit | fix |
| R5-python-02 | python | miss | hit | hit | hit | fix |
| R5-python-08 | python | hit | hit | miss | miss | LOSS |
| R5-typescript-04 | typescript | hit | miss | miss | miss | LOSS |
| R5-tsx-03 | tsx | miss | hit | miss | hit | fix |
| R5-tsx-09 | tsx | miss | hit | miss | hit | fix |

**heldout**: questions where any arm differs from 6d (hit = strict span-hit@5; run 2 identical to run 1 for all four arms: True)

| question | lang | 6d | F2 | gte-6d | gte-F2 | gte-F2 vs 6d |
|---|---|---|---|---|---|---|
| R6-python-02 | python | miss | miss | hit | hit | fix |
| R6-javascript-01 | javascript | hit | miss | hit | hit | same |
| R6-typescript-01 | typescript | hit | hit | miss | miss | LOSS |
| R6-typescript-03 | typescript | miss | miss | hit | hit | fix |
| R6-typescript-05 | typescript | miss | miss | hit | miss | same |
| R6-typescript-06 | typescript | miss | miss | hit | hit | fix |
| R6-tsx-01 | tsx | miss | miss | miss | hit | fix |
| R6-tsx-03 | tsx | miss | hit | miss | hit | fix |
| R6-tsx-04 | tsx | miss | miss | hit | miss | same |
| R6-tsx-08 | tsx | miss | miss | hit | hit | fix |
| R6-tsx-10 | tsx | miss | miss | miss | hit | fix |

**github**: questions where any arm differs from 6d (hit = strict span-hit@5; run 2 identical to run 1 for all four arms: True)

| question | lang | 6d | F2 | gte-6d | gte-F2 | gte-F2 vs 6d |
|---|---|---|---|---|---|---|
| R7-javascript-01 | javascript | hit | hit | miss | miss | LOSS |
| R7-javascript-03 | javascript | miss | miss | hit | hit | fix |
| R7-typescript-09 | typescript | hit | miss | hit | hit | same |
| R7-tsx-01 | tsx | miss | miss | miss | hit | fix |

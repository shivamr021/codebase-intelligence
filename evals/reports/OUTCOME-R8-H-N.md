# Outcome: P4 round 8 run H (kept apart from RULING-R8-H-N.md, which the run pins by sha256)

- Outcome: OWNER 2026-11-25: "ok, drop them." Run H is dropped; setup N stays.
- Why: run H failed the keep rule on dev (80 to 80, 3 fixes R4-javascript-17, R4-python-14, R4-tsx-04 vs 3 losses R4-typescript-01/02/03; parts 1 and 2 fail).
- Proof: ruled while the lane `qf-p4-h-green` was still scoring the unseen sets (info only); no verifier lane has run on H.
- Final step: the first unseen judge stopped `BLOCKED read-once heldout: brief-changed`, because the orchestrator appended these lines to the pinned ruling mid-run. The ruling was restored to sha256 `58a33cb3…3570`, and the owner chose "Restore, re-run check (Recommended)".
- Re-judge: `judge-unseen-2.log` exit 0, `report-2.log` exit 0; flips 0 in held-out, GitHub and r10.
- Unseen, info only: held-out 20 to 22, GitHub 23 to 22, r10 20 to 28; `UNSEEN 105 fixes 10 losses 1 p 0.01171875`.
- `OUTCOME part1 fails part2 fails part3 fails part4 holds part5 holds label none info-only yes decision: owner`.
- Base change: OWNER 2026-11-25, Lavish note "But we keep the header for all chunks as it is correct method." and chat ruling "Make H the base (Recommended)". Run H (header on every piece) replaces setup N as the base later runs are measured against: dev 80/100, held-out 22/32, GitHub 22/33, r10 28/40, dev TypeScript 19/27. This overrides the keep-rule drop above for H only; run A stays dropped.

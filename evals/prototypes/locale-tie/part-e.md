**Gap to 114/120 (dev, strict).** `6d` 99 (15 short). Every kept-or-not arm of this lane stays at 99 (15 short). Reference rows: G-B 103 (11 short); S1+G-B 104 (10 short). The target was never tuned for.

**Problems touched (P1–P9).**
- P5 (locale files lose to generic pieces): L1 and L2 fix 0 dev questions. L1 gets 2 of 4 dev locale misses into the pool but only to rank 6 and 10; the other 2 are not reachable by a name token. Closing P5 needs another route, not a stronger boost.
- P3 (near ties, shared-word tilt): T1 fixes 2 and loses 2 on dev, no net change on held-out, one loss on GitHub. It does not close P3.
- Other P-problems: not touched.

**Where the work stops.** All pre-registered arms have dev, with-alternates, held-out and GitHub numbers from 2 matching runs with `network_calls: 0`; the Gate re-sort matches 160/160 (and GitHub 40/40); the suite exits 0; Mutation Check 26/26. One open item for the owner: the 1012-line size overrun in section 1.

NEXT: Owner decides whether to accept the lane despite the 1012-line size overrun, then stops locale and tie work and keeps 6d.

REPORT COMPLETE

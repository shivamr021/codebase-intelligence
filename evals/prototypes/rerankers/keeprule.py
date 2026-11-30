"""Owner keep rule (fixed 2026-11-21, before any measured run): an arm is kept only if, against
6d on dev strict span-hit@5, in both runs: at least 6 fixes (6d miss -> arm hit), 0 losses
(6d hit -> arm miss), fixes in at least 3 languages. Otherwise "keep 6d"."""
KEEP_FIXES, KEEP_LANGUAGES = 6, 3


def flips(queries, new, old):
    """(fixes, losses): ids old missed and new hit; ids old hit and new missed. Hits: {id: bool}."""
    return ([x["id"] for x in queries if new[x["id"]] and not old[x["id"]]],
            [x["id"] for x in queries if old[x["id"]] and not new[x["id"]]])


def keep_rule(queries, arm_runs, base_runs, arm):
    lang = {x["id"]: x["language"] for x in queries}
    runs = []
    for new, old in zip(arm_runs, base_runs):
        fixes, losses = flips(queries, new, old)
        runs.append({"fixes": fixes, "losses": losses, "languages": len({lang[i] for i in fixes}),
                     "ok": len(fixes) >= KEEP_FIXES and not losses and len({lang[i] for i in fixes}) >= KEEP_LANGUAGES})
    return {"verdict": f"keep {arm}" if len(runs) == 2 and all(r["ok"] for r in runs) else "keep 6d", "runs": runs}


MATCH_TOL = 1e-4  # brief: scores of run 2 within 1e-4 of run 1


def runs_match(run1, run2, tol=MATCH_TOL):
    """(max abs diff, match, pairs compared) over the pairs run 2 re-scored; each must be in run 1."""
    diff = max(abs(run2[k] - run1[k]) for k in run2)
    return diff, diff <= tol, len(run2)

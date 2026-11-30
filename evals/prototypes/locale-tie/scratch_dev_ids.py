import sys; sys.path.insert(0, "/home/anshu0312/personal/ai-feature-lab/p4-chunking/locale-tie")
import lt_eval as E
A = E.Arms(1)
for qid in ["R4-typescript-18","R5-typescript-01","R5-typescript-07","R5-typescript-10","R4-tsx-09","R5-javascript-04"]:
    q = A.w.Q[qid]
    print(qid, "|", q["question"][:140], "|", q["file"])
    for kind in ("std","l1"):
        es, sc = A.order(qid, kind)
        r = E.span_rank(q, es)
        print("  ", kind, "span rank in pool", r, "pool", len(es), "top5 files", [e["file"].rsplit('/',1)[1] for e in es[:5]])
    ids_std = {e["id"] for e in A.order(qid,"std")[0]}; ids_l1 = {e["id"] for e in A.order(qid,"l1")[0]}
    print("   new in l1 pool:", [ (e["file"].rsplit('/',1)[1]) for e in A.order(qid,"l1")[0] if e["id"] not in ids_std][:6])

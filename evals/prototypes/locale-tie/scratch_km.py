import sys; sys.path.insert(0, "/home/anshu0312/personal/ai-feature-lab/p4-chunking/locale-tie")
import lt_eval as E, lt_core as C
A = E.Arms(1)
w=A.w
for qid in ["R4-typescript-18","R5-typescript-10"]:
    q=w.Q[qid]
    for nm,idx in (("std",w.std["zod"]),("l1",w.l1["zod"])):
        leg=C.bm25_leg(idx,q["question"], 200)
        files=[w.D.by_id[i]["file"].rsplit("/",1)[1]+":"+str(w.D.by_id[i]["start_line"]) for i in leg]
        ans=[i for i in leg if C.R.span_hit(w.entry(i),q)]
        print(qid,nm,"bm25 top10",files[:10],"answer bm25 rank",[leg.index(a)+1 for a in ans])
    vec=[i for i,_ in A.lg[qid]["vector"]]
    ans=[i for i in vec if C.R.span_hit(w.entry(i),q)]
    print("  vector rank of answer", [vec.index(a)+1 for a in ans], "answer window", q["start_line"], q["end_line"])

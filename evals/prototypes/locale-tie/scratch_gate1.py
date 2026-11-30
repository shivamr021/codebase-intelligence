import sys; sys.path.insert(0, "/home/anshu0312/personal/ai-feature-lab/p4-chunking/locale-tie")
import time, json
t0=time.time()
import lt_world as W
w=W.World(); print("world", round(time.time()-t0,1))
lg=W.legs(1); sb=W.saved_base(1)
bad_bm=bad_pool=0
for qid,q in w.Q.items():
    idx=w.std[q["repo"]]
    bm=C=None
    import lt_core as C
    bm=C.bm25_leg(idx,q["question"])
    if bm[:50]!=[i for i,_ in lg[qid]["bm25"]][:50]: bad_bm+=1
    if w.pool(qid,"std",lg)!=[e["id"] for e in sb[qid]]: bad_pool+=1
print("bm25 leg mismatches",bad_bm,"pool mismatches",bad_pool,"of",len(w.Q))
for r in w.names: print(r, len(w.names[r]), w.unmapped[r], w.folders[r])

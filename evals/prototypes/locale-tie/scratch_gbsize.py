import sys; sys.path.insert(0, "/home/anshu0312/personal/ai-feature-lab/p4-chunking/locale-tie")
import lt_gb as G, lt_eval as E0, statistics
A = E0.Arms(1); E = G.build_env(A, 1)
n = [len(G.I.pipe(q, expand=G.gb_expand())) for q in A.w.Q]
print("G-B merged pool size per question: mean", round(statistics.mean(n),1), "max", max(n), "min", min(n))

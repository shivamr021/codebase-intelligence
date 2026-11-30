import sys; sys.path.insert(0, "/home/anshu0312/personal/ai-feature-lab/p4-chunking/locale-tie")
import lt_world as W
w=W.World()
fs=sorted({c["file"] for c in w.D.index["zod"] if "/locales/" in c["file"]})
print(len(fs)); print([ (f.rsplit("/",1)[1], w.names["zod"].get(f)) for f in fs])

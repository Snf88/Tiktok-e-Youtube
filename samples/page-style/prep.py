import json,numpy as np
from PIL import Image,ImageFilter
r=np.random.default_rng(3)
def n(w,h):return Image.fromarray(r.integers(0,255,(h,w),dtype=np.uint8)).resize((1080,1920),Image.BICUBIC)
a=np.asarray(n(8,14)).astype(np.int16)//12+np.asarray(n(540,960)).astype(np.int16)//22
base=np.array([222,206,170]);im=np.clip(base+a[...,None],0,255).astype(np.uint8)
Image.fromarray(im).save("paper.jpg",quality=92)
w=json.load(open("w.json"));T="Someone raced twelve bees against twelve pigeons. This is the real page, from 1888. In Westphalia, Germany, they rolled the bees in flour, to mark them. Then they let everyone loose, about a league from home. You'd bet on the pigeons, right? The first bee got home a quarter of a minute before the first pigeon. And a New Zealand newspaper says the winner was a drone: the bee that never gathers honey. Page two eighty-seven. Look it up.".split()
o=[]
for x in w:
    if x[0]=="from 1888": o+=[["from",x[1],x[1]+.25],["1888.",x[1]+.26,x[2]]]
    else:o.append(x)
assert len(o)==len(T);o=[[a,b[1],b[2]] for a,b in zip(T,o)]
open("words.js","w").write("const WORDS="+json.dumps(o))

import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from anim import *; import klipler
for ad in ("cekic","kubikiri","asa","tirpan"):
    Ks,_,_ = klipler.set_(ad); scene(); arm = armature_silah()
    for K in Ks:
        L=bake(arm,K); hz=K.vur
        for i in range(1,len(L)):
            x=math.degrees(L[i]['b'].angle(L[i-1]['b']))
            if x>45: print(K.ad, "t%.2f"%(i/30), "vur",K.vur, round(x), [round(v,2) for v in L[i-1]['b']], [round(v,2) for v in L[i]['b']], [round(v,2) for v in L[i]['G']], [round(v,2) for v in L[i]['P']['Head']])

import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from anim import *; import klipler
for ad in ("cekic","kubikiri","asa","tirpan"):
    Ks,_,_ = klipler.set_(ad); scene(); arm = armature_silah()
    for K in Ks: d = olc(K, bake(arm, K)); print(d["ad"], "govde", d["govde"], "sic", d["sicrama"], "bilek", d["bilek"], d["bilek_vurus"], "menzil", d["menzil"], "kisa", d["kisa"], "ayak", d["ayak"])

"""bak_k.py <no> [m|f] [durus,kosu] [hepsi|on|yakin] : k<no>_son.npz → sahne → çizim → pafta parçaları (_tmp/kiyafet_bl/c<no>_<cins>_<poz>_<açı>.png)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, takim as TK, sahne
from PIL import Image
no = int(sys.argv[1]); cins = sys.argv[2]; pozlar = sys.argv[3].split(","); ne = sys.argv[4].split(","); boy = int(sys.argv[5]) if len(sys.argv) > 5 else 1000
AC = {"on": "0,3", "arka": "180,5", "yan": "90,3", "uc": "35,6", "uca": "145,8"}; T = TK.yukle(no); G = K.Govde("m")
if cins == "f": T, G = TK.kadina(T)
ol = 1.0 if cins == "m" else 0.91; EKP = {}
try: import importlib; EKP = importlib.import_module("ekpoz").EK.get(no, {})
except ImportError: pass
out = []
for p in pozlar:
    q = {"durus": K.durus(), "kosu": K.kosu()}[p]; M = TK.tam_mat(G, T, q, ekp=EKP.get(p)); s = "k%d_%s_%s" % (no, cins, p); giz = T["gizle"]
    sahne.kur(os.path.join(K.TMP, s + ".npz"), G, q, [("kiy", T["v"], T["n"], T["f"], T["c"], T["uv"], T["W"], os.path.join(K.TMP, "kumas_firca.png"))], giz, M=M)
    gor = []
    for a in ne:
        if a in AC: gor.append("%s:%s,%s,%s,%s,%s" % (a, AC[a], 0, .865 * ol, (0 if p == "durus" else -.05), 1.86 * ol))
        elif a == "omuz": gor += ["omuzon:20,8,.05,%f,0,.50" % (1.36 * ol), "omuzar:200,14,.05,%f,0,.50" % (1.36 * ol)]
        elif ":" in a: gor.append(a.replace("/", ","))
    en = int(boy * 0.62); TK.blender("cek.py", os.path.join(K.TMP, s + ".npz"), os.path.join(K.TMP, "c%d_%s_%s" % (no, cins, p)), str(en), str(boy), *gor); out += ["c%d_%s_%s_%s.png" % (no, cins, p, g.split(":")[0]) for g in gor]
L = [Image.open(os.path.join(K.TMP, o)).convert("RGB") for o in out]; h = L[0].height; n = Image.new("RGB", (sum(i.width for i in L), h)); x = 0
for i in L: n.paste(i, (x, 0)); x += i.width
n.save(os.path.join(K.TMP, "s.jpg"), quality=90); print(n.size)

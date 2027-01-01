"""Elektrik hattı AÇIKLIĞI: iki direk arası 3 enerji teli + 1 telefon teli, L parametreli (zincirlenebilir).
Kök = başlangıç direğinin wire_b boşu; teller +X yönünde L metre uzanıp öbür direğin wire_a boşunda biter
(ara direkte L = direk arası - 0,10). Teller zincir eğrisi yerine parabol, sarkma = L/30 (orta noktada).
Rüzgâr: her tel kendi kirişi (iki uç noktasını birleştiren doğru) çevresinde sarkaç gibi hafifçe salınır -> uçlar
matematiksel olarak sabit (dönme ekseni uçlardan geçer). Ağır enerji telleri az, hafif telefon teli biraz fazla, faz kaymalı.
Enerji tellerinde uçlara 1,2 m mesafede titreşim sönümleyici (Stockbridge). 4 sn, 240 kare, tek aksiyon <asset>_loop.
Çıktı: prop_power_span (L=30), prop_power_span_20, prop_power_span_40; POWER_SPAN_L=<m> ile tek özel uzunluk.
Çarpışma yok (teller).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
import _power_kit as P
from mathutils import Vector as V

N = 240


def build(name, L):
    K.reset()
    root = K.root(name)
    m = P.mats()
    sag = L / 30.0
    rig = A.Rig(root, name)
    wires = []
    for nm, off in P.WIRE_OFF:
        a = V(off)
        b = a + V((L, 0, 0))
        rig.bone("w_" + nm, tuple(a), tuple(b), roll_z=(0, 0, 1))
        wires.append((nm, a, b))
    rig.done()
    for nm, a, b in wires:
        n = max(24, int(L * 1.2))
        o, pts = A.sag_rope(root, "wire_" + nm, a, b, sag, P.WIRE_R[nm], m["wire"], n=n, segs=5)
        parts = [o]
        if nm != "tel":
            for t in (1.2 / L, 1 - 1.2 / L):
                p = a.lerp(b, t); p.z -= sag * 4 * t * (1 - t)
                parts.append(A.pipe(root, "damp_%s_%.2f" % (nm, t), (p.x, p.y, p.z - 0.01), (p.x, p.y, p.z - 0.07), 0.006, m["steel"], segs=4))
                parts.append(A.pipe(root, "dampb_%s_%.2f" % (nm, t), (p.x - 0.2, p.y, p.z - 0.08), (p.x + 0.2, p.y, p.z - 0.08), 0.006, m["steel"], segs=4))
                for s in (-1, 1):
                    parts.append(K.cyl(root, "dampw_%s_%.2f_%d" % (nm, t, s), (p.x + s * 0.2, p.y, p.z - 0.08), 0.022, 0.09, m["steel"], segs=8, axis='X'))
                parts.append(K.box(root, "dampc_%s_%.2f" % (nm, t), (p.x, p.y, p.z), (0.05, 0.03, 0.03), m["steel"]))
        ob = A.merge(root, "wire_" + nm + "_m", parts)
        rig.bind_rigid(ob, "w_" + nm)
    amp = {"L": 4.0, "R": 4.0, "C": 3.5, "tel": 6.5}
    phs = {"L": 0.0, "R": 0.35, "C": 0.8, "tel": 1.7}

    def pose(f, ph):
        out = {}
        for nm, _a, _b in wires:
            th = math.radians(amp[nm]) * math.sin(ph + phs[nm]) + math.radians(amp[nm] * 0.3) * math.sin(2 * ph + phs[nm] * 2.3)
            out["w_" + nm] = (0, th, 0)
        return out

    rig.animate(N, pose)
    A.finish_anim(root, name, rig, N, check_frames=(0, 60, 120, 180), view=(0, 8), zoom=0.55)


envL = os.environ.get("POWER_SPAN_L")
if envL:
    build("prop_power_span_%s" % envL.replace(".", "_"), float(envL))
else:
    build("prop_power_span", 30.0)
    build("prop_power_span_20", 20.0)
    build("prop_power_span_40", 40.0)

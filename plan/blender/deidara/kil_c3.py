"""Buyuyen kil bebek (Shi Suri): kendi tasarimimiz. Top gibi yuvarlak govde, ustunde kucuk yuvarlak bas; basin tepesinde uc kil topuz,
iki yarik goz, yanaktan yanaga genis sirit olugu; govdenin yaninda sarkan kisa kollar, yuvarlak yumruklar; kisa kalin bacak kutuklari.
Iskeletsiz tek parca (atilir, havada dev boyuta buyur, iner). on +Y, z yukari, metre (boy 2.6). blender -b --python kil_c3.py"""
import sys, os
B0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B0, '../yasli_kurbaga'))
import kit
kit.ROOT = os.path.normpath(os.path.join(B0, '../../../_tmp/dei_bl'))
from ortak import *
from y_uv import finish2
AD = 'kil_c3'


def build():
    reset(); d = outdir(AD); s = Sculpt(); B = [("root", (0, 0, 0), (0, 0, 1), None)]
    s.ell((0, 0, .95), (.88, .82, .86), "govde", ["root"], k=.4)                                          # top gibi govde
    s.ell((0, .02, 2.02), (.50, .46, .48), "bas", ["root"], k=.25)                                         # kucuk yuvarlak bas
    for i, (x0, z0) in enumerate(((-.24, 2.42), (0, 2.52), (.24, 2.42))):                                  # tepede uc topuz
        s.ell((x0, -.02, z0), (.14, .14, .14), "topuz", ["root"], k=.06)
    for q in (1, -1):
        s.ell((q * .17, .43, 2.10), (.085, .05, .022), "", [], k=.015, op="sub")                            # yarik gozler
    pts = [(math.sin(a_) * .40, math.cos(a_) * .44 + .02, 1.88 - .06 * math.cos(a_ * 2.2)) for a_ in np.linspace(-1.0, 1.0, 9)]
    s.tube(pts, [.035] * 9, "", [], k=.015, op="sub")                                                      # genis sirit olugu
    for q in (1, -1):                                                                                     # yanda sarkan kisa kollar + yumruk
        s.tube([(q * .78, .02, 1.30), (q * .98, .06, 1.02), (q * 1.02, .10, .72)], [.20, .17, .15], "kol", ["root"], k=.06)
        s.ell((q * 1.03, .12, .58), (.19, .19, .19), "el", ["root"], k=.05)
        s.tube([(q * .34, .02, .25), (q * .36, .04, 0.0), (q * .37, .06, -.22)], [.24, .22, .21], "bacak", ["root"], k=.08)   # kalin bacak kutuklari
        s.ell((q * .38, .14, -.30), (.25, .32, .10), "bacak", ["root"], k=.05)
    P, T = sculpt_to_mesh(s, .02, 7000, disp=lambda P, N: .006 * (fbm(P, 5.0, 2, 1) - .5), dens=lambda P: .5 + .5 * sstep(1.7, 1.9, P[:, 2]) * (P[:, 1] > .2))
    oy, _ = oyma_alani(s, P)
    M = Model(AD, B); M.add(P, T, np.ones((len(P), 1)), "govde"); M.oy = oy
    finish2(M, 1024, [((0, .45, 2.0), .5, .8)], np.zeros(len(M.P)), tur=1)
    t = M.t; X = t["P"]; v = light_val(t, .04, 1.5); w = lambda m, q, c: np.where(np.asarray(m)[:, None], q, c)
    c = tones(v, [C(h) for h in ("#959bab", "#bcc1cc", "#dfe1e4", "#f8f6f0")], (.40, .58, .78), .02)
    o = M.texel(M.oy); c = w(o < -.006, C("#18181d"), c); c = w((o < .012) & (o >= -.006), C("#5c606b"), c)
    cu = t["curv"]; c = w(cu < -.16, mix(c, C("#7c818c"), .8), c)                                           # kol / parmak / bacak ayrim cizgisi
    img = M.save_tex(AD + "_renk", c, os.path.join(d, "tex")); M.obj.data.materials.append(mat_tex("M_" + AD, img))
    export_glb(os.path.join(d, AD + ".glb"), [M.obj]); log("BITTI", AD, len(M.T))


build()

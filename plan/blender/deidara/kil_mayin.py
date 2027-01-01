"""C2 kara mayini (anime: refs/fx/shi_tsu/C2_C2_Mines.png): beyaz kil top, iki goz deligi + agiz deligi, kilin yogrulma dikis
cizgileri. Iskeletsiz tek parca. blender -b --python kil_mayin.py"""
import sys, os
B0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B0, '../yasli_kurbaga'))
import kit
kit.ROOT = os.path.normpath(os.path.join(B0, '../../../_tmp/dei_bl'))
from ortak import *
from y_uv import finish2
AD = 'kil_mayin'


def build():
    reset(); d = outdir(AD); s = Sculpt(); B = [("root", (0, 0, 0), (0, 0, 1), None)]
    s.ell((0, 0, .50), (.52, .50, .48), "top", ["root"], k=.1)
    for q in (1, -1):
        s.ell((q * .17, .40, .66), (.085, .12, .085), "", [], k=.02, op="sub")
    s.ell((0, .44, .40), (.11, .10, .075), "", [], k=.02, op="sub")
    P, T = sculpt_to_mesh(s, .018, 1400, disp=lambda P, N: .006 * (fbm(P, 6.0, 2, 1) - .5)); oy, _ = oyma_alani(s, P)
    M = Model(AD, B); M.add(P, T, np.ones((len(P), 1)), "top"); M.oy = oy
    finish2(M, 512, [], np.zeros(len(M.P)), tur=1)
    t = M.t; X = t["P"]; v = light_val(t, .04, 3.0); w = lambda m, q, c: np.where(np.asarray(m)[:, None], q, c)
    c = tones(v, [C(h) for h in ("#9aa0ad", "#c4c8d0", "#e3e4e6", "#f8f6f0")], (.40, .58, .80), .02)
    o = M.texel(M.oy); c = w(o < -.005, C("#18181d"), c); c = w((o < .012) & (o >= -.005), C("#5c606b"), c)
    a = np.arctan2(X[:, 0], -X[:, 1]); h = X[:, 2] - .5                                                # yogrulma dikisleri: dalgali iki serit
    for k, (a0, f) in enumerate(((.9, 5.0), (-2.2, 4.0))):
        z = .18 * np.sin((a - a0) * f) * np.exp(-((a - a0) ** 2) * .5) - .05 * k
        c = w((np.abs(h - z) < .010) & (np.abs(a - a0) < 1.6), C("#7a7f8a"), c)
    img = M.save_tex(AD + "_renk", c, os.path.join(d, "tex")); M.obj.data.materials.append(mat_tex("M_" + AD, img))
    export_glb(os.path.join(d, AD + ".glb"), [M.obj]); log("BITTI", AD, len(M.T))


build()

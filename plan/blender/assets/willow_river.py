"""Nehir söğüdü (10_ASSET_LISTESI N "söğüt"; nehir / dere kıyısı). Var olan flora_sogut (9 m, kümeli küçük söğüt) ile
aynı değil: bu, nehir kenarının BÜYÜK salkım söğüdü - taç tepesinden yere yakın sarkan uzun dal perdesi.
Kaynak: gerçek salkım söğüt biçimi + onaylı anime ağaç hattı (refs/cw04/flora/willow__* dosyaları ağaç değil, Kimimaro
tekniği - kullanılmadı): kalın, eğri, yarıklı koyu gövde suya doğru eğilir; taç = yumuşak kubbe, kubbenin her yerinden ince
sarkan açık sarı-yeşil dal perdeleri neredeyse yere değer, perdenin dibi dağınık uçlu.
Yapı: _giant.Tree gövde + ana kollar + basık kütleler (flora_leaf_willow kartları); her kütlenin alt / dış yarısından sarkan
şerit kartlar (flora_leaf_willow dikey sürgün dokusu), kütle başına 3 kemikli ortak zincir (perde dalga gibi salınır).
willow_a: 15 m, nehre (+X) eğik gövde, 6 kütle, uzun perde (dibi yerden ~1 m).
willow_b: 12 m, gövde 3 m'de ikiye ayrılır, geniş yassı kubbe, daha kısa perde.
Kullanım: blender -b --python willow_river.py -- [a b]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector as V
import _giant as Gt
import _biome_kit as B
import asset_kit as K
import _cliff_kit as CK
K._cam = CK._cam_fit      # görüntü sayfası: dikey sığdırma

WIL = dict(key="willowriver", bark="bark_pine", btint=(0.56, 0.52, 0.46), leaf="flora_leaf_willow", ltone=(0.92, 1.0, 0.80),
           moss=(0.40, 0.50, 0.26), moss_amt=0.35, moss_rgb=(0.42, 0.56, 0.26), flat=0.62, dens=0.6, card=2.2, card_f=0.45,
           tones=(1.0, 0.76, 0.56), dark_lo=0.8, streak=0.25, tile=2.0)

SPECS = {
    "a": dict(WIL, seed=601, tr=0.85, flare=1.6, ridges=(5, 0.16, 0.2), taper=0.45, tsegs=14,
              trunk=[(0, 0, -0.8), (0.4, 0, 2.5), (1.6, 0.2, 5.0), (2.4, 0.1, 7.5)],
              roots=[(2.2, 1.2, 0.55)] * 5, surf_roots=2, col_top=7.0,
              branches=[dict(z=5.0, az=0.2, L=5.5, r=0.42, rise=0.45, droop=0.02, tip=3.0, segs=8, lumps=2),
                        dict(z=5.6, az=2.6, L=4.8, r=0.38, rise=0.55, droop=0.02, tip=2.8, segs=8, lumps=2),
                        dict(z=6.2, az=4.4, L=4.4, r=0.36, rise=0.6, droop=0.02, tip=2.8, segs=8, lumps=2)],
              leaders=[dict(z=7.0, to=(4.6, 2.0, 12.6), r=0.35, R=3.4, lumps=2), dict(z=7.2, to=(0.0, -2.2, 13.2), r=0.32, R=3.2, lumps=2),
                       dict(z=7.4, to=(2.0, 0.3, 14.2), r=0.32, R=3.4, lumps=2)],
              curtain=dict(n_per=40, ground=1.0, W=(0.9, 1.3))),
    "b": dict(WIL, seed=611, tr=0.95, flare=1.7, ridges=(6, 0.18, 1.0), taper=0.4, tsegs=14, flat=0.55,
              trunk=[(0, 0, -0.8), (0, 0, 1.5), (-0.4, 0.3, 3.0)],
              roots=[(2.4, 1.3, 0.55)] * 6, surf_roots=3, col_top=3.0,
              branches=[dict(z=2.8, az=0.6, L=6.5, r=0.55, rise=0.55, droop=0.03, tip=3.2, segs=8, lumps=3),
                        dict(z=2.9, az=3.4, L=6.0, r=0.52, rise=0.55, droop=0.03, tip=3.2, segs=8, lumps=3),
                        dict(z=3.0, az=5.0, L=5.0, r=0.45, rise=0.7, droop=0.03, tip=3.0, segs=8, lumps=2)],
              leaders=[dict(z=2.95, to=(1.0, 2.4, 10.2), r=0.48, R=3.6, lumps=3), dict(z=3.0, to=(-1.2, -0.6, 11.0), r=0.45, R=3.4, lumps=2)],
              curtain=dict(n_per=34, ground=1.8, W=(0.9, 1.3))),
}


def build(v):
    name = "willow_" + v
    sp = SPECS[v]
    t = Gt.Tree(name, sp)
    rnd = random.Random(sp["seed"] + 5)
    t.trunk(); t.roots()
    for bi, b in enumerate(sp["branches"]):
        t.branch(bi, b)
    for li, l in enumerate(sp["leaders"]):
        t.leader(li, l)
    # ---- perde: her kütlenin kemiğine 3 kemikli zincir; şeritler kütlenin alt-dış yarısından sarkar
    cu = sp["curtain"]
    by_bone = {}
    for (c, r, mb) in t.lumps:
        by_bone.setdefault(mb, []).append((c, r))
    for mb, ls in by_bone.items():
        c0 = ls[0][0]
        top = c0.copy()
        L0 = max(2.0, top.z - cu["ground"])
        names = []
        for k in range(3):
            nm = "%s_cv%d" % (mb, k)
            t.rig.bone(nm, tuple(top - V((0, 0, L0 * k / 3))), tuple(top - V((0, 0, L0 * (k + 1) / 3))), names[-1] if names else mb)
            t.bones_kind[nm] = "vine%d" % k
            names.append(nm)
        n = cu["n_per"] * len(ls) // 3 + 4
        for j in range(n):
            c, r = rnd.choice(ls)
            az = rnd.uniform(0, 6.28)
            el = rnd.uniform(-0.5, 0.75)                          # kütlenin alt-dış kuşağı
            d = V((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
            p = c + V((d.x * r[0], d.y * r[1], d.z * r[2])) * 0.92
            out = V((d.x, d.y, 0)).normalized()
            ln = max(1.2, (p.z - cu["ground"]) * rnd.uniform(0.55, 1.0))
            W = rnd.uniform(*cu["W"])
            tone = rnd.uniform(0.82, 1.0)
            ztop = top.z

            def wfn(tt, p=p, ln=ln, ztop=ztop):
                z = p.z - ln * tt
                return B.chain_w(names, max(0.0, min(1.0, (ztop - z) / L0)))
            ct = tuple(x * tone * 0.86 for x in (1.0, 1.0, 0.95)); cb = tuple(x * tone for x in (1.0, 1.0, 0.95))
            B.hang_card(t.g.m0, p - out * 0.1, ln, W, out, 1, wfn, ct, cb, segs=4, bend=out * 0.35)
            if j % 4 == 0:
                B.hang_card(t.g.m1, p - out * 0.1, ln, W * 1.6, out, 1, wfn, ct, cb, segs=2, bend=out * 0.35)
    return t.finish(amp={"mass": 1.2, "vine0": 2.5, "vine1": 4.0, "vine2": 5.5}, closeups=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["a", "b"]):
        build(v)

"""Tundra huşu (01_HARITA §4 Don/Demir/1 "Tundra (ot, taş, cılız huş)").
Kaynak: gerçek tüylü / cüce huş (Betula pubescens, tundra kenarı) + Land_of_Frost (refs/cw04/flora/Land_of_Frost__*):
cılız, rüzgârdan eğilmiş, dipten 2-4 ince beyaz gövde öbeği (siyah lentisel çizgili beyaz kabuk), seyrek küçük sarı-yeşil
yapraklı dağınık taç; gövde dibinde koyu, kabuğu soyulmuş. Kısa yaz: yapraklar kenarda sararmış.
Yapı: öbek gövdeleri (bio_bark_birch) + her gövdeden 3-5 ince yukarı-dışa kol, kol uçlarında küçük seyrek kütleler
(bio_leaf_birch). Çarpışma: yalnız gövdeler (-colonly). Aksiyon <ad>_loop (ince gövdeler belirgin sallanır).
birch_tundra_a: 6 m, 3 gövdeli öbek.  birch_tundra_b: 4,5 m, tek eğik gövde + 1 kırık kuru gövde.
Kullanım: blender -b --python birch_tundra.py -- [a b]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector as V, noise
import asset_kit as K
import _flora_kit as F
import _nature as N
import _giant as Gt
import _biome_kit as B

SPECS = {
    "a": dict(seed=1201, stems=[dict(base=(0, 0), top=(0.5, 0.3, 6.0), r=0.13), dict(base=(0.25, 0.2), top=(1.8, 1.0, 5.2), r=0.11),
                                dict(base=(-0.2, 0.15), top=(-1.4, 0.9, 4.6), r=0.10)], dead=None),
    "b": dict(seed=1211, stems=[dict(base=(0, 0), top=(1.4, -0.4, 4.5), r=0.12)], dead=dict(base=(-0.3, 0.2), top=(-0.6, 0.6, 2.6), r=0.09)),
}


def build(v):
    sp = SPECS[v]
    name = "birch_tundra_" + v
    P = B.Plant(name, sp["seed"])
    rnd = P.rnd
    m_bark = F.tex_vc_mat("M_bark_birch", "bio_bark_birch", (1, 1, 1))
    m_leaf = F.leaf_mat("M_leaf_birch", "bio_leaf_birch")

    def colf(q, o, t):
        k = 0.55 + 0.45 * min(1.0, max(0.0, q.z) / 0.9)       # dipte koyu, soyulmuş
        return (k, k * 0.98, k * 0.95)
    lumps = []
    for si, st in enumerate(sp["stems"]):
        base = V((st["base"][0], st["base"][1], -0.4)); top = V(st["top"])
        bn = "s%d" % si
        P.bone(bn, base + V((0, 0, 0.6)), top, "root", "trunk")
        pts = N.curve(base, top, bend=V((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 0)), n=8)
        pts = [p + V((0.06 * math.sin(i * 2.1 + si), 0.06 * math.cos(i * 1.7), 0)) for i, p in enumerate(pts)]
        r0 = st["r"]
        P.tube(pts, lambda i, t, o, r0=r0: r0 * (1.3 if i == 0 else 1 - 0.65 * t) + 0.01, 0, 8, 5,
               lambda i, t, p, bn=bn: {bn: t ** 1.1, "root": 1 - t ** 1.1}, colf, u_rep=1, v_len=1.0)
        P.col(bn, base + V((0, 0, 0.4)), pts[5], r0)
        nk = 4 if si == 0 else 3
        for k in range(nk):
            i = 3 + k if k < 4 else 6
            s = pts[min(i, 7)]
            az = rnd.uniform(0, 6.28)
            d = V((math.cos(az), math.sin(az), 0.9)).normalized()
            L = rnd.uniform(1.0, 1.8) * (1 - 0.1 * k)
            e = s + d * L
            kb = "%s_k%d" % (bn, k)
            P.bone(kb, s, e, bn, "branch")
            P.tube(N.curve(s, e, bend=V((0, 0, 0.2)), n=4), lambda i_, tt, o: 0.04 * (1 - 0.6 * tt) + 0.01, 0, 4, 3,
                   lambda i_, tt, p, kb=kb, bn=bn: {kb: tt, bn: 1 - tt}, colf, u_rep=1, v_len=1.0, lod1=k % 2 == 0)
            R = rnd.uniform(0.7, 1.0)
            lumps.append((e + V((0, 0, R * 0.2)), (R, R, R * 0.8), kb))
        lumps.append((pts[-1] + V((0, 0, 0.5)), (0.9, 0.9, 0.9), bn))
    if sp["dead"]:
        st = sp["dead"]
        base = V((st["base"][0], st["base"][1], -0.4)); top = V(st["top"])
        pts = N.curve(base, top, n=5)
        P.tube(pts, lambda i, t, o: st["r"] * (1 - 0.3 * t), 0, 7, 4, {"root": 1.0}, lambda q, o, t: (0.62, 0.60, 0.58), u_rep=1, v_len=1.0,
               cap=False)
        F.broken_cap(P.g.m0, pts[-1], pts[-1] - pts[-2], st["r"] * 0.75, 0, {"root": 1.0}, rnd, col=(0.55, 0.45, 0.35), jag=2.0)
        P.col("dead", base + V((0, 0, 0.4)), top, st["r"])
    B.leaves(P, lumps, 1, card=1.0, card_f=0.8, dens=1.2, tones=(1.0, 0.78, 0.56), dark_lo=0.85, flat_bottom=0.8, up_tilt=0.2)
    return P.finish([m_bark, m_leaf], {"trunk": 1.2, "branch": 2.5, "mass": 2.5},
                    closeups=[((0, 0, 1.2), (2.4, -3.0, 0.4), "base", 30)])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["a", "b"]):
        build(v)

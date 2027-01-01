"""Rüzgârla eğilmiş BÜYÜK kıyı çamı (01_HARITA §4 Su/3 "Kıyı çam ormanı"; 10_ASSET_LISTESI N "rüzgârla eğilmiş kıyı çamı
büyük"). Var olan flora_ruzgar_cami (8 m çalımsı) / flora_egik_cam (10 m eğik) ile aynı değil: bu, 14-17 m, gövdesi denizden
karaya doğru yay gibi bükülmüş Japon kara çamı (kuromatsu) - yastık taçlar rüzgâraltına dizilir, rüzgâr yanı çıplak dal kalır.
Kaynak: gerçek kıyı kara çamı (Pinus thunbergii, Japon sahil korulukları) + anime arka plan çamı (koyu yeşil yassı bulut
yastıklar, üstü açık altı koyu; kırmızımsı kahve pullu gövde).
Deniz -X tarafında: rüzgâr -X'ten eser, gövde ve yastıklar +X'e (karaya) yatar.
Çarpışma: gövde boyunca silindirler + kalın alt dal (-colonly). Aksiyon <ad>_loop (yastıklar ağır ağır sallanır).
pine_coast_wind_a: 16 m, tek yay gövde, 6 yastık.   pine_coast_wind_b: 13 m, dipten iki gövde, biri neredeyse yatay.
Kullanım: blender -b --python pine_coast_wind.py -- [a b]"""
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
    "a": dict(seed=1001, stems=[dict(ctrl=[(0, 0, -0.6), (0.4, 0, 4.0), (2.2, 0.3, 8.5), (5.4, 0.6, 12.0), (8.6, 0.4, 13.8)], r=0.5,
                                     pads=[(0.45, 1.0, 3.6, 1.0), (0.55, -1.2, 3.4, 0.8), (0.68, 0.4, 3.8, 1.4), (0.78, -0.6, 3.2, 1.2),
                                           (0.9, 1.0, 3.0, 1.0), (1.0, 0.0, 3.6, 0.9)])],
              stubs=3),
    "b": dict(seed=1011, stems=[dict(ctrl=[(0, 0, -0.6), (0.3, 0.1, 3.0), (1.6, 0.4, 6.6), (4.2, 0.6, 9.6), (6.8, 0.2, 11.0)], r=0.42,
                                     pads=[(0.6, 1.0, 3.2, 1.0), (0.75, -0.8, 3.0, 1.0), (0.9, 0.6, 2.8, 1.0), (1.0, -0.2, 3.2, 0.9)]),
                                dict(ctrl=[(0.2, -0.2, 0.6), (1.6, -1.2, 2.4), (4.6, -2.0, 3.4), (8.4, -2.6, 3.6)], r=0.32, fork=True,
                                     pads=[(0.55, 0.9, 2.8, 0.8), (0.8, -0.9, 2.6, 0.8), (1.0, 0.0, 3.0, 0.7)])],
              stubs=2),
}


def build(v):
    sp = SPECS[v]
    name = "pine_coast_wind_" + v
    P = B.Plant(name, sp["seed"])
    rnd = P.rnd
    m_bark = F.tex_vc_mat("M_bark_coastpine", "bark_pine", (0.86, 0.72, 0.62))
    m_leaf = F.leaf_mat("M_leaf_coastpine", "bio_leaf_pine_coast")
    colf = B.bark_fn(0.6, (0.42, 0.50, 0.30), 0.15, 0.8)
    lumps = []
    for si, st in enumerate(sp["stems"]):
        pts = Gt.catmull(st["ctrl"], 3)
        bn = "s%d" % si
        P.bone(bn, pts[1], pts[-1], "root", "trunk")
        r0 = st["r"]; n = len(pts)

        def rfn(i, t, o, r0=r0, pts=pts):
            return r0 * (1 - 0.7 * t) * (1 + 0.5 * math.exp(-max(0.0, pts[i].z) / 0.6)) * (1 + 0.05 * noise.noise(o * 2 + V((i, 0, 0)))) + 0.03
        P.tube(pts, rfn, 0, 11, 6, lambda i, t, p, bn=bn: {bn: t ** 1.3, "root": 1 - t ** 1.3}, colf, u_rep=2, v_len=1.6)
        for k in range(0, n - 2, 3):
            P.col("%s_%d" % (bn, k), pts[k] if k else pts[0] + V((0, 0, 0.6)), pts[min(k + 3, n - 1)], rfn(k, k / (n - 1), V((1, 0, 0))) * 0.95)
        # yastıklar: gövde boyunca t noktasında, side (+-Y) yönünde kısa dal + yassı yastık; hepsi rüzgâraltına (+X) kayık
        for pi, (t, sd, R, up) in enumerate(st["pads"]):
            i = min(n - 1, int(t * (n - 1)))
            s = pts[i]
            d = (V((0.9, sd, 0))).normalized()
            L = R * 0.9 if t < 0.99 else R * 0.3
            e = s + d * L + V((0, 0, up))
            pb = "%s_p%d" % (bn, pi)
            P.bone(pb, s, e, bn, "branch")
            bp = N.curve(s, e, bend=V((0, 0, 0.5)), n=5)
            P.tube(bp, lambda i_, tt, o, r=r0 * 0.4: r * (1 - 0.6 * tt) + 0.04, 0, 6, 4, lambda i_, tt, p, pb=pb, bn=bn: {pb: tt, bn: 1 - tt},
                   colf, u_rep=1, v_len=1.6)
            # yastık: yassı ana kütle + 2 yan yumru (bulut yastık)
            c = e + V((R * 0.25, 0, R * 0.08))
            lumps.append((c, (R, R * 0.8, R * 0.34), pb))
            for j in range(2):
                a = rnd.uniform(0, 6.28)
                lumps.append((c + V((math.cos(a) * R * 0.6, math.sin(a) * R * 0.5, R * 0.1)), (R * 0.6, R * 0.55, R * 0.28), pb))
        if st.get("fork") is None:
            # rüzgâr yanı (deniz, -X) kurumuş çıplak dal kalıntıları
            for k in range(sp["stubs"]):
                i = int((0.35 + 0.18 * k) * (n - 1))
                s = pts[i]; e = s + V((-rnd.uniform(1.2, 2.2), rnd.uniform(-1, 1), rnd.uniform(0.2, 0.8)))
                P.tube([s, s.lerp(e, 0.5), e], lambda i_, tt, o: 0.09 * (1 - 0.7 * tt) + 0.02, 0, 5, 3, {bn: 1.0}, colf, u_rep=1, v_len=1.6,
                       lod1=False)
    B.leaves(P, lumps, 1, card=1.8, card_f=0.6, dens=1.6, tones=(1.0, 0.68, 0.42), dark_lo=0.8, flat_bottom=0.55, up_tilt=0.35)
    return P.finish([m_bark, m_leaf], {"trunk": 0.25, "branch": 1.6},
                    closeups=[(V(sp["stems"][0]["ctrl"][2]), (6.0, -7.5, -2.0), "under", 24)])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["a", "b"]):
        build(v)

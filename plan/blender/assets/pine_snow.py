"""Kar yüklü çam (01_HARITA §4 Don/Demir/2 "Karlı çam ormanı"; Shimo / Tetsu çevresi).
Var olan flora_ladin (kar zeminli katalogdaki karsız ladin) ile aynı değil: bu, dallarının üstü kalın kar yastıklarıyla
örtülü, kar ağırlığıyla aşağı sarkmış dallı kış çamı.
Kaynak: refs/cw04/flora/Land_of_Snow__*.jpg, Land_of_Frost__Land_of_Frost_Daimyo.png (anime Kar ülkesi: koyu mavi-yeşil
katlı konik iğne yapraklılar, her katın üstünde yumuşak yuvarlak beyaz kar kümeleri, kar gölgesi soğuk mavi).
Yapı: düz gövde, alt %20 çıplak; katlar halinde gövdeden ışınsal çıkan, kar yüküyle uca doğru sarkan dallar; dalın üstünde
yassı iğne yastığı (flora_leaf_spruce kartları) + yastığın üstüne oturan kar kümesi (kenarı yastıktan taşan, dalgalı alçak
kubbe; üst açık beyaz, yan / alt soğuk mavi). Tepede kar başlığı. Dibinde rüzgârla yığılmış kar tümseği.
Kar kendi dalının kemiğinde (dal salınınca kar da gider); salınım genliği küçük (kar yükü ağır).
pine_snow_a: 12 m klasik koni.  pine_snow_b: 18 m uzun ince, seyrek katlı.  pine_snow_c: 7 m genç, karla neredeyse kaplı.
Kullanım: blender -b --python pine_snow.py -- [a b c]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector as V, noise
import asset_kit as K
import _flora_kit as F
import _nature as N
import _giant as Gt
import _biome_kit as B

SNOW_TOP = (0.97, 0.98, 1.0); SNOW_SIDE = (0.78, 0.86, 0.96); SNOW_LOW = (0.58, 0.68, 0.86)


def snow_cap(mb, c, rx, ry, h, wd, seed, mat, segs=14, rings=3, droop=0.25):
    """kar kümesi: alçak dalgalı kubbe, kenar aşağı kıvrılır (yastığın kenarını örter)."""
    c = V(c)
    top = mb.vert(c + V((0, 0, h)), wd, cn=V((0, 0, 1)), col=SNOW_TOP)
    prev = None
    for i in range(1, rings + 1):
        t = i / rings
        ring = []
        for s in range(segs):
            a = 2 * math.pi * s / segs
            k = 1 + 0.30 * noise.noise(V((math.cos(a) * 2.6, math.sin(a) * 2.6, seed))) + 0.12 * math.sin(a * 6 + seed)
            z = h * (1 - t ** 2) - droop * h * t ** 6
            p = c + V((math.cos(a) * rx * t * k, math.sin(a) * ry * t * k, z))
            n = V((math.cos(a) * t / rx, math.sin(a) * t / ry, (1 - t) / max(0.05, h) + 0.3)).normalized()
            col = SNOW_TOP if n.z > 0.55 else (SNOW_SIDE if n.z > 0.2 else SNOW_LOW)
            ring.append(mb.vert(p, wd, cn=n, col=col))
        if prev is None:
            for s in range(segs):
                mb.face((top, ring[s], ring[(s + 1) % segs]), [(0.5, 0.5), (0, 0), (1, 0)], mat)
        else:
            for s in range(segs):
                s1 = (s + 1) % segs
                mb.face((prev[s], ring[s], ring[s1], prev[s1]), [(0, 0), (0, 1), (1, 1), (1, 0)], mat)
        prev = ring
    # alt kapak (kenardan içe, koyu): kar kalınlığı alttan bakınca görünsün
    cb = mb.vert(c + V((0, 0, -h * 0.25)), wd, cn=V((0, 0, -1)), col=SNOW_LOW)
    for s in range(segs):
        mb.face((prev[(s + 1) % segs], prev[s], cb), [(0, 0), (1, 0), (0.5, 1)], mat)


SPECS = {
    "a": dict(seed=1101, H=12.0, tr=0.32, R=2.7, tiers=10, z0=0.16, snow=1.0, cover=0.75, lean=(0.2, 0.1)),
    "b": dict(seed=1111, H=18.0, tr=0.40, R=3.0, tiers=11, z0=0.30, snow=0.85, cover=0.6, lean=(-0.4, 0.3)),
    "c": dict(seed=1121, H=7.0, tr=0.2, R=2.0, tiers=7, z0=0.08, snow=1.3, cover=0.95, lean=(0.1, -0.2)),
}


def build(v):
    sp = SPECS[v]
    name = "pine_snow_" + v
    P = B.Plant(name, sp["seed"])
    rnd = P.rnd
    m_bark = F.tex_vc_mat("M_bark_snowpine", "bark_pine", (0.62, 0.56, 0.54))
    m_leaf = F.leaf_mat("M_leaf_snowpine", "flora_leaf_spruce")
    m_snow = N.vc_mat("M_snow", (1, 1, 1), rough=0.9, two_sided=False)
    H = sp["H"]; tr = sp["tr"]
    top = V((sp["lean"][0], sp["lean"][1], H))
    P.bone("trunk", (0, 0, 0.3), top * 0.97, "root", "trunk")
    tpts = N.curve(V((0, 0, -0.5)), top, n=10)
    colf = B.bark_fn(0.6, None, 0, 0.5)
    P.tube(tpts, lambda i, t, o: tr * (1.4 if i == 0 else 1.0 - 0.9 * t) + 0.02, 0, 10, 6,
           lambda i, t, p: {"trunk": t ** 1.2, "root": 1 - t ** 1.2}, colf, u_rep=2, v_len=1.2)
    P.col("trunk0", (0, 0, 0.4), tpts[5], tr * 1.05)

    def trunk_at(z):
        return V((0, 0, -0.5)).lerp(top, (z + 0.5) / (H + 0.5))
    lumps = []
    snows = []
    k = 0
    z0 = H * sp["z0"]
    for ti in range(sp["tiers"]):
        f = ti / (sp["tiers"] - 1)
        z = z0 + (H * 0.88 - z0) * f
        L = sp["R"] * (1 - f) ** 0.85 + 0.6
        nb = 6 if ti < sp["tiers"] - 3 else (5 if ti < sp["tiers"] - 1 else 4)
        a0 = rnd.uniform(0, 6.28)
        for j in range(nb):
            a = a0 + 2 * math.pi * j / nb + rnd.uniform(-0.25, 0.25)
            d = V((math.cos(a), math.sin(a), 0))
            s = trunk_at(z)
            e = s + d * L + V((0, 0, -L * 0.32 * sp["snow"]))           # kar yüküyle sarkar
            bn = "b%d" % k; k += 1
            P.bone(bn, s, e, "trunk", "branch")
            bp = N.curve(s, e, bend=V((0, 0, L * 0.16)), n=5)
            br = tr * 0.26 * (1 - 0.5 * f) + 0.02
            P.tube(bp, lambda i, t, o, br=br: br * (1 - 0.8 * t) + 0.01, 0, 5, 3, lambda i, t, p, bn=bn: {bn: t ** 1.2, "trunk": 1 - t ** 1.2},
                   colf, u_rep=1, v_len=1.2, lod1=ti % 2 == 0)
            c = s.lerp(e, 0.6) + V((0, 0, 0.12))
            rr = (L * 0.46, L * 0.38, 0.30 + 0.08 * L)
            lumps.append((c, rr, bn))
            if rnd.random() < sp["cover"]:
                snows.append((c + V((0, 0, rr[2] * 0.85)), rr[0] * rnd.uniform(0.72, 0.92) * min(1.15, sp["snow"]),
                              rr[1] * rnd.uniform(0.72, 0.92) * min(1.15, sp["snow"]), (0.12 + 0.04 * L) * sp["snow"], bn, d))
    # tepe
    P.bone("tip", trunk_at(H * 0.86), top + V((0, 0, 1.0)), "trunk", "tip")
    for i in range(3):
        c = trunk_at(H * (0.89 + 0.045 * i)) + V((0, 0, 0.1))
        rr = 0.75 - 0.2 * i
        lumps.append((c, (rr, rr, rr * 1.6), "tip"))
    snows.append((trunk_at(H * 0.89) + V((0, 0, 0.55)), 0.62, 0.55, 0.22 * sp["snow"], "tip", V((1, 0, 0))))
    B.leaves(P, lumps, 1, card=1.5, card_f=0.65, dens=0.72, tones=(1.0, 0.74, 0.50), dark_lo=0.75, flat_bottom=0.6, up_tilt=0.5)
    for si, (c, rx, ry, h, bn, d) in enumerate(snows):
        # yastığın uç tarafına doğru kaydır (kar dalın dış yarısında birikir)
        cc = c + V((d.x, d.y, 0)) * rx * 0.12
        snow_cap(P.g.m0, cc, rx, ry, h, {bn: 1.0}, si * 1.7 + sp["seed"], 2, segs=12, rings=2)
        snow_cap(P.g.m1, cc, rx, ry, h, {bn: 1.0}, si * 1.7 + sp["seed"], 2, segs=7, rings=1)
    # dipte kar tümseği (gövdeyi saran, rüzgârla bir yana yığılmış)
    snow_cap(P.g.m0, V((0.3, 0.1, -0.15)), sp["R"] * 0.7, sp["R"] * 0.55, 0.45 * sp["snow"], {"root": 1.0}, 3.3, 2, segs=18, rings=3, droop=0.0)
    snow_cap(P.g.m1, V((0.3, 0.1, -0.15)), sp["R"] * 0.7, sp["R"] * 0.55, 0.45 * sp["snow"], {"root": 1.0}, 3.3, 2, segs=8, rings=1, droop=0.0)
    return P.finish([m_bark, m_leaf, m_snow], {"trunk": 0.25, "branch": 0.9, "tip": 1.4},
                    closeups=[((0, 0, H * 0.4), (3.5, -4.5, 0.5), "close", 28)])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["a", "b", "c"]):
        build(v)

"""Mangrov (01_HARITA §4 Su/1 "Sisli bataklık (mangrov kökleri)"; 10_ASSET_LISTESI N "mangrov").
Kaynak: gerçek kırmızı mangrov (Rhizophora) biçimi + onaylı anime ağaç hattı: gövde sudan ~2 m yukarıda başlar, gövde dibinden
ve alt dallardan çıkan çok sayıda kemer (payanda) kök suya iner -> ağaç kökleri üstünde "yürür"; dallardan dik sarkan ince
hava kökleri; taç koyu yeşil, kalın deri gibi oval yapraklar (bio_leaf_mangrove), basık yuvarlak kütleler. Kökler su
çizgisinin altında koyu ve ıslak, üstünde açık gri-kahve. Orijin = su yüzeyi (z=0), kökler -1,2 m'ye iner.
Çarpışma: gövde + kalın kemer köklerin üst yayı (üstünden yürünür / zıplanır); yaprakta fizik yok. Aksiyon <ad>_loop.
mangrove_a: 9 m, tek gövde, 12 kemer kök, 4 kütle.   mangrove_b: 7 m geniş, iki gövde kolu, 16 kemer kök + dallardan hava kökü.
Kullanım: blender -b --python mangrove_swamp.py -- [a b]"""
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
    "a": dict(seed=801, trunk_base=2.2, H=7.0, tr=0.32, roots=12, root_r=(2.6, 4.6), lean=V((0.4, 0.2, 0)),
              arms=[(4.6, 0.3, 3.0, 2.4, 1.6), (5.0, 2.4, 2.8, 2.2, 1.8), (5.4, 4.3, 3.0, 2.2, 1.6), (6.2, 1.2, 1.4, 2.6, 2.4)],
              aerial=4),
    "b": dict(seed=811, trunk_base=1.8, H=5.2, tr=0.36, roots=16, root_r=(3.0, 5.6), lean=V((-0.3, 0.4, 0)), twin=True,
              arms=[(3.6, 0.6, 4.4, 2.6, 1.0), (3.8, 2.8, 4.0, 2.5, 1.2), (4.2, 4.6, 4.2, 2.4, 1.0), (4.8, 5.6, 2.2, 2.4, 1.6),
                    (5.0, 1.8, 2.0, 2.6, 2.0)],
              aerial=8),
}


def build(v):
    sp = SPECS[v]
    name = "mangrove_" + v
    P = B.Plant(name, sp["seed"])
    rnd = P.rnd
    m_bark = F.tex_vc_mat("M_bark_mangrove", "flora_bark_smooth", (0.64, 0.58, 0.50))
    m_leaf = F.leaf_mat("M_leaf_mangrove", "bio_leaf_mangrove")

    def colf(q, o, t):          # su çizgisi: altı koyu ıslak, hemen üstünde açık tuz / yosun bandı
        if q.z < -0.05:
            return (0.42, 0.40, 0.36)
        if q.z < 0.35:
            return (0.70, 0.74, 0.58)
        k = 0.88 + 0.12 * min(1.0, q.z / 3)
        return (k, k * 0.97, k * 0.94)
    tb = sp["trunk_base"]; H = sp["H"]; tr = sp["tr"]; lean = sp["lean"]
    # gövde: tb'den başlar (altı kökler), üstte hafif eğik
    base = V((0, 0, tb - 1.1))
    top = V((0, 0, H)) + lean
    P.bone("trunk", base, top, "root", "trunk")
    tpts = N.curve(base, top, bend=V((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 0)), n=8)

    def trf(i, t, o):
        return tr * (1.25 - 0.55 * t) * min(1.0, 0.35 + t * 6) * (1 + 0.06 * noise.noise(o * 2 + V((i * 0.5, 0, 0))))
    P.tube(tpts, trf, 0, 12, 7, lambda i, t, p: {"trunk": t, "root": 1 - t}, colf, u_rep=2, v_len=1.6)
    P.col("trunk", tpts[0], tpts[-2], tr * 1.05)
    trunk2 = None
    if sp.get("twin"):
        s2 = tpts[2]; e2 = s2 + V((-2.4, -1.2, H * 0.55))
        P.bone("trunk2", s2, e2, "trunk", "trunk")
        p2 = N.curve(s2, e2, bend=V((-0.3, 0, 0.4)), n=6)
        P.tube(p2, lambda i, t, o: tr * 0.8 * (1 - 0.5 * t), 0, 10, 6, lambda i, t, p: {"trunk2": t, "trunk": 1 - t}, colf, u_rep=2, v_len=1.6)
        P.col("trunk2", p2[0], p2[-2], tr * 0.75)
        trunk2 = p2
    # kemer kökler: gövdenin alt 1,5 m'sinden çıkar, yukarı-dışa kavis yapıp suya dalar (+ bazıları çatallanır)
    for k in range(sp["roots"]):
        az = 2 * math.pi * k / sp["roots"] + rnd.uniform(-0.2, 0.2)
        d = V((math.cos(az), math.sin(az), 0))
        z0 = tb - 0.3 + rnd.uniform(0.0, 1.4)
        Rr = rnd.uniform(*sp["root_r"])
        p0 = d * tr * 0.7 + V((0, 0, z0))
        apex = d * Rr * 0.38 + V((0, 0, z0 + rnd.uniform(0.3, 0.8)))
        p3 = d * Rr + V((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), -1.2))
        mid2 = d * Rr * 0.8 + V((0, 0, z0 * 0.5))
        pts = Gt.catmull([p0, apex, mid2, p3], 3)
        rr = rnd.uniform(0.09, 0.15)
        P.tube(pts, lambda i, t, o, rr=rr: rr * (1.25 - 0.45 * t), 0, 6, 4, {"root": 1.0}, colf, u_rep=1, v_len=1.6, lod1=k % 2 == 0,
               step1=3)
        if k % 3 == 0:
            P.col("root%d" % k, pts[1], pts[5], rr * 1.1)
        if k % 2 == 0:       # çatal: yayın tepesinden ikinci iniş
            q0 = pts[3]
            q2 = q0 + d * rnd.uniform(0.8, 1.4) + V((-d.y, d.x, 0)) * rnd.uniform(-0.8, 0.8) + V((0, 0, -q0.z - 1.0))
            sp_ = Gt.catmull([q0, q0.lerp(q2, 0.5) + V((0, 0, 0.25)) + d * 0.3, q2], 3)
            P.tube(sp_, lambda i, t, o, rr=rr: rr * (0.8 - 0.3 * t), 0, 5, 3, {"root": 1.0}, colf, u_rep=1, v_len=1.6, lod1=False)
    # kollar + kütleler
    lumps = []
    arm_pts = []
    for ai, (z, az, L, R, up) in enumerate(sp["arms"]):
        src_pts = trunk2 if (trunk2 is not None and ai % 2 == 1) else tpts
        src_b = "trunk2" if src_pts is trunk2 else "trunk"
        s = min(src_pts, key=lambda q: abs(q.z - z))
        d = V((math.cos(az), math.sin(az), 0))
        e = s + d * L + V((0, 0, up))
        bn = "a%d" % ai
        P.bone(bn, s, e, src_b, "arm")
        pts = N.curve(s, e, bend=V((0, 0, 0.5)), n=6)
        P.tube(pts, lambda i, t, o: 0.16 * (1 - 0.6 * t) + 0.04, 0, 7, 4, lambda i, t, p, bn=bn: {bn: t ** 1.3, src_b: 1 - t ** 1.3}, colf,
               u_rep=1, v_len=1.6)
        arm_pts.append((pts, bn))
        B.mass(P, e + V((0, 0, R * 0.3)), R, pts[-3], bn, 3, flat=0.55, lumps=lumps)
    tp = tpts[-1]
    B.mass(P, tp + V((0, 0, 1.2)), 2.6, tpts[-3], "trunk", 3, flat=0.6, lumps=lumps)
    # hava kökleri: kolların altından dik iner, suya girer (sarkıyor, sallanmaz: kemer kök gibi sabit)
    for k in range(sp["aerial"]):
        pts, bn = arm_pts[k % len(arm_pts)]
        q = pts[rnd.randint(2, 4)] - V((0, 0, 0.12))
        e = V((q.x + rnd.uniform(-0.2, 0.2), q.y + rnd.uniform(-0.2, 0.2), -0.8))
        P.tube([q, q.lerp(e, 0.5) + V((0.1, 0, 0)), e], lambda i, t, o: 0.05 + 0.02 * t, 0, 4, 3, {"root": 1.0}, colf, u_rep=1, v_len=1.6,
               lod1=k % 3 == 0)
    B.leaves(P, lumps, 1, card=2.0, card_f=0.55, dens=1.3, tones=(1.0, 0.70, 0.46), dark_lo=0.75)
    return P.finish([m_bark, m_leaf], {"trunk": 0.15, "arm": 0.4, "mass": 1.3},
                    closeups=[((0, 0, 1.0), (5.5, -6.5, 0.6), "roots", 26)])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["a", "b"]):
        build(v)

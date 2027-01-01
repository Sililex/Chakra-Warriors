"""Yağmur ülkesi ölü ağaçları (01_HARITA §4 Yağmur/3 "Ölü orman (yapraksız, sisli)"; 10_ASSET_LISTESI N "ölü ağaç (Ame)").
Kaynak: refs/ame/Amegakure.png, Pain_confronts_Hanzo.png (Ame: sürekli yağmur, koyu gri-siyah ıslak yüzeyler, soğuk mavi
ışık) + ölü orman tarifi: yapraksız, kara, ıslak (yüzeyde soğuk parlak şerit), çarpık-sivri dallar, kırık uçlar.
Yapı: gövde + 3 kuşak özyinelemeli dal (her dal ebeveyninden çıkar, uçlar incelir, sivri biter; bazı uçlar kırık / dişli);
ıslak görünüş = düşük pürüz (0,32) + köşe renginde dikey açık akış şeritleri. Yapraksız: yalnız ana dallar çok az sallanır.
Çarpışma: gövde + kalın alt dallar (-colonly). Aksiyon <ad>_loop.
dead_tree_ame_a: 10 m dik, sivri taç.  dead_tree_ame_b: 7 m eğik, tepesi kırık, uzun yan dal.  dead_tree_ame_c: 13 m ikiz gövde, sarkan kırık dal.
Kullanım: blender -b --python dead_tree_ame.py -- [a b c]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector as V, noise
import asset_kit as K
import _flora_kit as F
import _nature as N
import _giant as Gt
import _biome_kit as B


def colf(q, o, t):
    """kara ıslak kabuk: dikey akış şeritleri (açık mavi-gri), dipte daha koyu."""
    az = math.atan2(o.y, o.x)
    st = noise.noise(V((math.cos(az) * 2.5, math.sin(az) * 2.5, q.z * 0.12)))
    k = 0.30 + 0.18 * max(0.0, st) + 0.08 * max(0.0, o.z)
    if q.z < 0.6:
        k *= 0.75
    return (k * 0.92, k * 0.96, k * 1.05)


def gnarl_pts(s, d, L, n, rnd, curl=0.35, up=0.25):
    pts = [V(s)]
    d = V(d).normalized()
    p = V(s)
    for j in range(1, n + 1):
        d = (d + V((rnd.uniform(-curl, curl), rnd.uniform(-curl, curl), rnd.uniform(-curl * 0.6, curl * 0.6) + up * 0.3))).normalized()
        p = p + d * (L / n)
        pts.append(p.copy())
    return pts


def branch(P, s, d, L, r, level, bone, rnd, maxl, n_child, spec, collide=False):
    n = max(3, 7 - level * 2)
    pts = gnarl_pts(s, d, L, n, rnd, curl=spec["curl"] * (1 + 0.3 * level), up=spec["up"])
    bn = bone
    if level == 1:
        bn = "b%d" % len(P.kind)
        P.bone(bn, pts[0], pts[-1], bone, "branch")
    wf = (lambda i, t, p, bn=bn, bone=bone: {bn: t ** 1.2, bone: 1 - t ** 1.2}) if level == 1 else {bn: 1.0}
    tip = rnd.random() < spec["broken"] and level >= 1
    P.tube(pts, lambda i, t, o: r * (1 - (0.75 if not tip else 0.45) * t) + 0.01, 0, max(4, 9 - level * 2), max(3, 5 - level), wf, colf,
           u_rep=1, v_len=1.5, lod1=level <= 1, cap=True)
    if tip:
        F.broken_cap(P.g.m0, pts[-1], pts[-1] - pts[-2], r * 0.55, 0, {bn: 1.0}, rnd, col=(0.46, 0.42, 0.40), segs=5, jag=1.6)
    if collide:
        P.col("br%d" % len(P.cols), pts[0], pts[len(pts) // 2], r * 0.9)
    if level >= maxl:
        return
    for c in range(n_child):
        k = rnd.randint(max(1, n // 3), n - 1)
        s2 = pts[k]
        dd = (pts[k] - pts[k - 1]).normalized()
        side = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.uniform(0.1, 0.8))).normalized()
        d2 = (dd * 0.4 + side).normalized()
        branch(P, s2, d2, L * rnd.uniform(0.45, 0.65), r * 0.5, level + 1, bn if level >= 1 else bone, rnd, maxl,
               max(1, n_child - 1), spec)


SPECS = {
    "a": dict(seed=901, H=10.0, tr=0.38, lean=V((0.3, 0.0, 0)), curl=0.22, up=0.6, broken=0.25,
              mains=[(3.0, 0.3, 4.2), (4.2, 2.4, 3.8), (5.2, 4.3, 3.6), (6.6, 1.2, 3.0), (7.6, 3.6, 2.6)], top_broken=False, child=3),
    "b": dict(seed=911, H=7.0, tr=0.42, lean=V((2.2, 0.6, 0)), curl=0.3, up=0.35, broken=0.4,
              mains=[(2.2, 3.4, 6.0), (3.4, 0.6, 3.4), (4.6, 5.2, 2.8)], top_broken=True, child=3),
    "c": dict(seed=921, H=13.0, tr=0.5, lean=V((-0.6, 0.4, 0)), curl=0.25, up=0.5, broken=0.35, twin=True,
              mains=[(4.0, 1.0, 4.6), (5.8, 3.0, 4.2), (7.8, 5.0, 3.6), (9.6, 0.4, 3.0)], top_broken=False, child=3, hang=True),
}


def build(v):
    sp = SPECS[v]
    name = "dead_tree_ame_" + v
    P = B.Plant(name, sp["seed"])
    rnd = P.rnd
    m_bark = F.tex_vc_mat("M_bark_dead_ame", "bark_pine", (0.62, 0.62, 0.66), rough=0.32)
    H = sp["H"]; tr = sp["tr"]
    top = V((0, 0, H)) + sp["lean"]
    P.bone("trunk", (0, 0, 0.3), top, "root", "trunk")
    tpts = N.curve(V((0, 0, -0.6)), top, bend=V((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), 0)) + sp["lean"] * 0.2, n=10)
    tpts = [p + V((0.15 * math.sin(i * 1.7), 0.15 * math.cos(i * 1.3), 0)) * (i / 9) for i, p in enumerate(tpts)]

    def trf(i, t, o):
        az = math.atan2(o.y, o.x)
        flare = 1 + 0.9 * math.exp(-max(0.0, tpts[i].z) / 0.8) * (1 + 0.3 * math.cos(5 * az))
        return tr * (1 - 0.82 * t) * flare + 0.02
    P.tube(tpts, trf, 0, 12, 7, lambda i, t, p: {"trunk": t ** 1.2, "root": 1 - t ** 1.2}, colf, u_rep=2, v_len=1.5,
           cap=not sp["top_broken"])
    if sp["top_broken"]:
        F.broken_cap(P.g.m0, tpts[-1], tpts[-1] - tpts[-2], trf(9, 1.0, V((1, 0, 0))) * 1.6, 0, {"trunk": 1.0}, rnd, col=(0.50, 0.45, 0.42), jag=2.2)
    for k in range(0, 8, 3):
        P.col("trunk%d" % k, tpts[k] if k else V((0, 0, 0.4)), tpts[min(k + 3, 9)], trf(k, k / 9, V((1, 0, 0))) * 0.95)
    for k in range(5):          # yüzey kökleri
        az = k * 1.25 + rnd.uniform(-0.2, 0.2); d = V((math.cos(az), math.sin(az), 0))
        pts = Gt.catmull([d * tr * 0.6 + V((0, 0, 0.5)), d * tr * 2.2 + V((0, 0, 0.12)), d * tr * 4.0 + V((0, 0, -0.3))], 2)
        P.tube(pts, lambda i, t, o: tr * 0.55 * (1 - 0.7 * t) + 0.04, 0, 6, 4, {"root": 1.0}, colf, u_rep=1, v_len=1.5)

    def trunk_at(z):
        return min(tpts, key=lambda q: abs(q.z - z))
    for mi, (z, az, L) in enumerate(sp["mains"]):
        s = trunk_at(z)
        d = V((math.cos(az), math.sin(az), sp["up"]))
        branch(P, s, d, L, tr * 0.45 * (1 - z / H * 0.5), 1, "trunk", rnd, 3, sp["child"], sp, collide=z < H * 0.5)
    if sp.get("twin"):
        s = trunk_at(H * 0.32)
        branch(P, s, V((-0.5, -0.6, 1.4)), H * 0.55, tr * 0.6, 1, "trunk", rnd, 3, 3, sp, collide=True)
    if sp.get("hang"):        # yarı kopmuş, aşağı sarkan kırık dal (ölü ormanın simgesi)
        s = trunk_at(H * 0.55)
        hp = [s, s + V((1.2, -0.4, 0.1)), s + V((1.6, -0.6, -1.4)), s + V((1.7, -0.7, -3.2))]
        P.bone("hang0", hp[0], hp[1], "trunk", "hang0"); P.bone("hang1", hp[1], hp[-1], "hang0", "hang1")
        P.tube(Gt.catmull(hp, 2), lambda i, t, o: 0.14 * (1 - 0.6 * t) + 0.02, 0, 6, 4, lambda i, t, p: Gt.chain_w(["hang0", "hang1"], t), colf,
               u_rep=1, v_len=1.5)
    return P.finish([m_bark], {"trunk": 0.25, "branch": 0.9, "hang0": 2.0, "hang1": 3.5},
                    closeups=[((0, 0, H * 0.5), (5.0, -6.0, -H * 0.3), "under", 24)])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["a", "b", "c"]):
        build(v)

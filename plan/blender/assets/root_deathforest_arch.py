"""Ölüm Ormanı kök kemerleri (01_HARITA §4 Ateş/2: "devasa kökler"; kaynak refs/cw04/flora/Forest_of_Death__*.png - yere
inip yeniden çıkan, yosunlu, insan boyunun kat kat üstünde kemer yapan kökler). Altından geçilir (net açıklık >= 4,5 m),
üstünde yürünür / koşulur (şekli izleyen çarpışma). Kalın uç dev ağaca bakan taraf (topraktan kabararak çıkar), ince uç
toprağa dalar ve 3 köke çatallanır. Üst yüz yosunlu (köşe rengi + yosun yastıkları), alt yüzden sarkan ince kökçükler /
sarmaşıklar rüzgârda sallanır (<ad>_loop). Kurucu: _giant.py.
A: 18 m simetrik kemer. B: 24 m, yanlara S kıvrımlı, yüksek ve asimetrik + yan kemer kolu.
Kullanım: blender -b --python root_deathforest_arch.py -- [a b]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector as V, noise
import asset_kit as K
import _prop_anim as A
import _nature as N
import _flora_kit as F
import _giant as Gt

MOSS = (0.40, 0.60, 0.20)
W = lambda i, t, p: {"root": 1.0}


class _Host:      # Tree.vines'ın kullandığı alanlar (rig, g, kemik türleri, yaprak tonu)
    def __init__(self, rig, g):
        self.rig = rig; self.g = g; self.bones_kind = {}; self.sp = {"ltone": (0.70, 0.86, 0.72)}


def arch_path(span, lift, n, y_amp=0.0, skew=0.0, z_end=-1.3):
    pts = []
    for i in range(n):
        t = i / (n - 1)
        ts = t + skew * math.sin(math.pi * t) * 0.25       # tepeyi bir uca kaydır
        x = -span / 2 + span * t
        z = z_end + (lift - z_end) * math.sin(math.pi * min(1.0, max(0.0, ts))) ** 0.7
        y = y_amp * math.sin(2 * math.pi * t) * (0.6 + 0.4 * t)
        pts.append(V((x, y, z)))
    return pts


def build(v):
    name = "root_deathforest_arch_" + v
    rnd = random.Random(900 + ord(v))
    K.reset()
    root = K.root(name)
    m_bark = F.tex_vc_mat("M_bark_deathforest", "flora_bark_smooth", (0.62, 0.55, 0.46))
    m_leaf = F.leaf_mat("M_leaf_deathforest", "flora_leaf_oak", (1, 1, 1))
    m_moss = F.vc_only_mat("M_moss_deathforest", (0.24, 0.37, 0.13))
    g = Gt.G()
    rig = A.Rig(root, name)
    rig.bone("root", (0, 0, -1), (0, 0, 1))
    host = _Host(rig, g)
    colf = Gt.bark_colfn(MOSS, 2.3, base_dark=0.6, ground_z=0.8, streak=0.15, moss_hi=4.0)
    if v == "a":
        span, lift, n, y_amp, skew = 18.0, 7.0, 17, 0.8, 0.0
        r_thick, r_mid, r_thin = 2.4, 1.45, 1.2
    else:
        span, lift, n, y_amp, skew = 24.0, 8.6, 21, 2.6, 0.6
        r_thick, r_mid, r_thin = 2.7, 1.6, 1.25
    pts = arch_path(span, lift, n, y_amp, skew)
    # uçlar toprağın altına dalarak sürer (yerin üstünde kesik ağız kalmasın)
    d0 = (pts[0] - pts[1]); d1 = (pts[-1] - pts[-2])
    pts = [pts[0] + d0 * 2.2 + V((0, 0, -2.2))] + pts + [pts[-1] + d1 * 2.2 + V((0, 0, -2.0))]
    n = len(pts)

    def rad(t):
        # kalın uç (t=0) kabararak topraktan çıkar, ince uç (t=1) toprağa dalar
        base = r_thick + (r_thin - r_thick) * t
        mid = r_mid + (base - r_mid) * abs(2 * t - 1) ** 1.6
        swell = 1 + 0.55 * math.exp(-t / 0.06)
        return mid * swell

    def rfn(i, t, o):
        az = math.atan2(o.z, o.y)
        return rad(t) * (1 + 0.12 * math.cos(5 * az + i * 0.3)) * (1 + 0.06 * noise.noise(V((i * 0.4, az, 0))))
    circ = 2 * math.pi * r_mid
    g.tube(pts, rfn, 0, 16, 8, W, colf, 3, circ / 3, step1=2)
    cols = []
    for k in range(0, n - 1, 2):
        k2 = min(k + 2, n - 1)
        t = (k + k2) / 2 / (n - 1)
        cols.append(("seg%d" % k, pts[k], pts[k2], rad(t) * 0.95))
    clear = min(p.z - rad(i / (n - 1)) for i, p in enumerate(pts) if abs(p.x) < 2.0)
    print("CLEARANCE", name, "%.2f" % clear, flush=True)
    # kalın uçta yanlara açılan yüzey kökleri, ince uçta toprağa dalan çatal
    for end, dvec, rr0, cnt in ((pts[0], pts[0] - pts[2], r_thick * 0.55, 3), (pts[-1], pts[-1] - pts[-3], r_thin * 0.6, 3)):
        dvec = V((dvec.x, dvec.y, 0)).normalized()
        for j in range(cnt):
            a = math.atan2(dvec.y, dvec.x) + (j - (cnt - 1) / 2) * 0.8 + rnd.uniform(-0.15, 0.15)
            dd = V((math.cos(a), math.sin(a), 0))
            s = end + V((0, 0, 1.4))
            q = s + dd * rnd.uniform(3.0, 4.5) + V((0, 0, -2.2))
            rp = N.curve(s, q, bend=V((0, 0, 0.9)), n=6)
            g.tube(rp, lambda i, t, o, rr0=rr0: rr0 * (1 - 0.8 * t) + 0.08, 0, 9, 5, W, colf, 1, 2.0)
    if v == "b":      # yan kemer kolu: ana kemerin %35'inden çıkıp yana inen ikinci kök
        s = pts[int(n * 0.35)]
        q = s + V((3.5, -11.0, 0)); q.z = -0.6
        m1 = s.lerp(q, 0.42) + V((0, 0, 0.0)); m1.z = s.z + 0.6
        m2 = s.lerp(q, 0.8) + V((0.8, 0, 0.0)); m2.z = 2.6
        sp = Gt.catmull([s - V((0, -0.6, 0.3)), m1, m2, q, q + V((0.6, -2.0, -2.2))], 4)
        m = len(sp)
        g.tube(sp, lambda i, t, o: 1.15 * (1 - 0.4 * t) + 0.3 * math.exp(-t / 0.06), 0, 12, 6, W, colf, 2, 3.0)
        for k in range(0, m - 1, 3):
            k2 = min(k + 3, m - 1)
            cols.append(("side%d" % k, sp[k], sp[k2], 0.9 * (1 - 0.45 * k2 / (m - 1))))
    # üst sırtta yosun örtüsü (kenarı dalgalı)
    Gt.moss_mantle(g.m0, pts, lambda i: rad(i / (n - 1)) * 1.02, 2, lambda i: {"root": 1.0}, 3, theta=(0.55, 1.3), across=10, lift=0.1,
                   i0=1, i1=n - 1)
    # alt yüzden sarkan kökçük / sarmaşık (sallanır)
    anchors = []
    for k in range(7 if v == "a" else 10):
        i = rnd.randint(int(n * 0.22), int(n * 0.78))
        t = i / (n - 1)
        p = pts[i] - V((0, 0, rad(t) * 0.85)) + V((0, rnd.uniform(-0.5, 0.5), 0))
        Lv = min(p.z - 1.8, rnd.uniform(1.8, 4.0))
        if Lv > 1.0:
            anchors.append((p, "root", Lv))
    Gt.Tree.vines(host, anchors, rnd)
    Gt.static_finish(root, name, g, [m_bark, m_leaf, m_moss], cols, rig=rig, kinds=host.bones_kind,
                     closeups=[((0, 0, 3.0), (2.0, -14.0, -1.3), "under", 24),
                               (tuple(pts[n // 2] + V((0, 0, 2))), (-9.0, -9.0, 5.0), "top", 28)])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["a", "b"]):
        build(v)

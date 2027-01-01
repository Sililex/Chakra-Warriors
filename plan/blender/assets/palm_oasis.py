"""Vaha palmiyeleri (01_HARITA §4 Rüzgâr/4 "Vaha: palmiye, yeşil su, çadır kasaba"; 10_ASSET_LISTESI N "hurma, palmiye").
Kaynak: Suna anime arka planlarındaki vaha palmiyeleri (ince halkalı kıvrık gövde, tepede yıldız gibi açılıp sarkan tüysü
yapraklar, gövde dibinde kalın kök topu) + gerçek hurma ağacı (düz kalın gövde, gövdede kesilmiş yaprak sapı dipçikleri,
dik-gri yapraklar, taç altında kuru kahve yaprak eteği, turuncu hurma salkımları).
Yapı: gövde = halka dokulu konik boru (u 1 tur, v halka bantları), tepede şişkin taç yumrusu; yaprak = orta damarı yukarıda
V katlı şerit (3 köşe enine), dipten kalkıp uca doğru sarkar, iki kemikli zincir (salınım); taç ortasında dik genç yapraklar.
Çarpışma: gövde boyunca silindirler (-colonly); yaprakta fizik yok. Aksiyon <ad>_loop (3 sn).
palm_oasis_a: 12 m kıvrık eğik gövde, 18 yaprak, hindistan cevizi salkımı.  palm_oasis_b: 9 m iki gövdeli öbek (8 + 6 m).
date_palm_a: 14 m düz kalın gövde, dipçikli, gri-yeşil dik yapraklar, kuru yaprak eteği, hurma salkımları.
Kullanım: blender -b --python palm_oasis.py -- [a b date]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector as V, noise
import asset_kit as K
import _flora_kit as F
import _nature as N
import _giant as Gt
import _biome_kit as B


def frond(P, base, d, L, W, lift, droop, parent, idx, mat, col_base, col_tip, segs=7, fold=0.28, twist=0.0, dead=False):
    """tüysü yaprak: base'den d yönünde (yatay birim) L uzunluk; önce lift ile kalkar, uca doğru droop kadar sarkar.
    Enine 3 köşe (kenar - orta damar - kenar), orta damar W*fold kadar yukarıda (V kat)."""
    d = V((d.x, d.y, 0)).normalized()
    side = V((-d.y, d.x, 0))
    pts = []
    for k in range(segs + 1):
        t = k / segs
        p = V(base) + d * (L * t) + V((0, 0, lift * L * math.sin(math.pi * t * 0.55) - droop * L * t ** 2.2))
        pts.append(p)
    mid = pts[segs // 2]
    b0 = "f%d_0" % idx; b1 = "f%d_1" % idx
    P.bone(b0, pts[0], mid, parent, "frond0")
    P.bone(b1, mid, pts[-1], b0, "frond1")
    for mb, step in ((P.g.m0, 1), (P.g.m1, 2)):
        rows = []
        for k in range(0, segs + 1, step):
            t = k / segs
            p = pts[k]
            tg = pts[min(k + 1, segs)] - pts[max(k - 1, 0)]
            up = tg.cross(side).normalized() * -1
            if up.z < 0:
                up = -up
            w = W * (0.35 + 0.65 * math.sin(math.pi * min(1.0, 0.12 + t)) ** 0.7) * (1 - 0.25 * t)
            tw = side * math.cos(twist * t) + up * math.sin(twist * t)
            wd = Gt.chain_w([b0, b1], t)
            col = tuple(a + (b - a) * t for a, b in zip(col_base, col_tip))
            cm = tuple(x * 1.08 for x in col)
            dk = tuple(x * 0.8 for x in col)
            e0 = p - tw * w / 2 - up * w * fold * (0.5 + 0.5 * t)
            e1 = p + tw * w / 2 - up * w * fold * (0.5 + 0.5 * t)
            rows.append((mb.vert(e0, wd, cn=(up - tw * 0.6).normalized(), col=dk), mb.vert(p, wd, cn=up, col=cm),
                         mb.vert(e1, wd, cn=(up + tw * 0.6).normalized(), col=col), t))
        for (a0, a1, a2, t0), (c0, c1, c2, t1) in zip(rows[:-1], rows[1:]):
            mb.face((a0, a1, c1, c0), [(0, t0), (0.5, t0), (0.5, t1), (0, t1)], mat)
            mb.face((a1, a2, c2, c1), [(0.5, t0), (1, t0), (1, t1), (0.5, t1)], mat)
    return pts


def trunk(P, pts, r0, r1, bone, parent, colf, ring_v=1.6, segs=12, collide=True, stubs=0, m_stub=0):
    n = len(pts)
    P.bone(bone, pts[0] + V((0, 0, 0.4)), pts[-1], parent, "trunk")

    def rfn(i, t, o):
        r = r0 + (r1 - r0) * t
        r *= 1 + 0.45 * math.exp(-t * 14)                   # dipte kök topu
        return r * (1 + 0.025 * math.sin(i * 2.7))
    P.tube(pts, rfn, 0, segs, 7, lambda i, t, p: {bone: t ** 1.1, parent: 1 - t ** 1.1}, colf, u_rep=1, v_len=ring_v)
    if collide:
        for k in range(0, n - 1, 3):
            k2 = min(k + 3, n - 1)
            P.col("%s_%d" % (bone, k), pts[k] if k else pts[0] + V((0, 0, 0.6)), pts[k2], r1 + (r0 - r1) * (1 - k / n) * 0.9)
    rnd = P.rnd
    for s in range(stubs):        # hurma: kesilmiş yaprak sapı dipçikleri (çapraz sıralı)
        t = 0.25 + 0.7 * s / max(1, stubs - 1)
        i = int(t * (n - 1))
        p = pts[i]
        az = s * 2.4
        o = V((math.cos(az), math.sin(az), 0))
        r = r0 + (r1 - r0) * t
        q0 = p + o * r * 0.85 - V((0, 0, 0.1)); q1 = p + o * (r + 0.16) + V((0, 0, 0.30))
        P.tube([q0, q0.lerp(q1, 0.5), q1], lambda i_, tt, oo: 0.13 * (1 - 0.5 * tt), m_stub, 4, 3, {bone: t}, lambda q, oo, tt: (0.62, 0.52, 0.38),
               lod1=s % 3 == 0)


def fruit_bunch(P, c, n, r, col, bone, mat, spread=0.35, hang=0.6):
    """salkım: c'den sarkan sap + küçük top meyveler (hindistan cevizi / hurma)."""
    rnd = P.rnd
    c = V(c)
    P.tube([c, c + V((0, 0, -hang * 0.5)), c + V((0.05, 0, -hang))], lambda i, t, o: 0.05, mat, 4, 3, {bone: 1.0}, lambda q, o, t: (0.80, 0.62, 0.30),
           lod1=False)
    for k in range(n):
        p = c + V((rnd.uniform(-spread, spread), rnd.uniform(-spread, spread), -hang * rnd.uniform(0.3, 1.0)))
        rr = r * rnd.uniform(0.85, 1.15)
        for mb, sg in ((P.g.m0, 6),):
            ring = []
            for lat in range(1, 3):
                th = math.pi * lat / 3
                ring.append([mb.vert(p + V((math.sin(th) * math.cos(2 * math.pi * s / sg), math.sin(th) * math.sin(2 * math.pi * s / sg), math.cos(th))) * rr,
                                     {bone: 1.0}, cn=V((math.sin(th) * math.cos(2 * math.pi * s / sg), math.sin(th) * math.sin(2 * math.pi * s / sg), math.cos(th))),
                                     col=tuple(x * (1.08 if lat == 1 else 0.82) for x in col)) for s in range(sg)])
            tp = mb.vert(p + V((0, 0, rr)), {bone: 1.0}, cn=V((0, 0, 1)), col=tuple(x * 1.1 for x in col))
            bt = mb.vert(p - V((0, 0, rr)), {bone: 1.0}, cn=V((0, 0, -1)), col=tuple(x * 0.7 for x in col))
            for s in range(sg):
                s1 = (s + 1) % sg
                mb.face((tp, ring[0][s], ring[0][s1]), [(0, 0), (1, 0), (0.5, 1)], mat)
                mb.face((ring[0][s], ring[1][s], ring[1][s1], ring[0][s1]), [(0, 0), (0, 1), (1, 1), (1, 0)], mat)
                mb.face((ring[1][s1], ring[1][s], bt), [(0, 0), (1, 0), (0.5, 1)], mat)


def crown(P, top, up, n, L, W, bone, mat, rnd, cols, lift=0.35, droop=0.55, young=3, fold=0.28, dead=0, dead_cols=None, idx0=0):
    """taç: tepede yumru + n yaprak (altın oran açısı), ortada dik genç yapraklar, isteğe bağlı kuru etek."""
    k = idx0
    for i in range(n):
        az = i * 2.39996 + rnd.uniform(-0.15, 0.15)
        layer = i / n
        d = V((math.cos(az), math.sin(az), 0))
        base = V(top) + d * 0.25 + V((0, 0, -0.3 * layer))
        Li = L * rnd.uniform(0.85, 1.1) * (1 - 0.25 * (1 - layer) * 0)
        lf = lift * (1.4 - layer)
        dr = droop * (0.6 + 0.9 * layer) * rnd.uniform(0.85, 1.15)
        c0, c1 = rnd.choice(cols)
        frond(P, base, d, Li, W, lf, dr, bone, k, mat, c0, c1, fold=fold, twist=rnd.uniform(-0.3, 0.3)); k += 1
    for i in range(young):
        az = rnd.uniform(0, 6.28); d = V((math.cos(az), math.sin(az), 0))
        frond(P, V(top) + V((0, 0, 0.2)), d, L * 0.55, W * 0.6, 1.6, 0.4, bone, k, mat, cols[0][0], cols[0][1], fold=0.45); k += 1
    for i in range(dead):
        az = i * 2.39996 + 1.0; d = V((math.cos(az), math.sin(az), 0))
        frond(P, V(top) + d * 0.3 + V((0, 0, -0.7)), d, L * 0.7, W * 0.7, -0.4, 0.25, bone, k, mat, dead_cols[0], dead_cols[1], fold=0.2); k += 1
    return k


GREEN = [((0.70, 0.86, 0.52), (0.92, 1.0, 0.72)), ((0.64, 0.80, 0.48), (0.86, 0.96, 0.66))]
GREY = [((0.80, 0.86, 0.78), (0.96, 1.0, 0.92)), ((0.76, 0.82, 0.74), (0.92, 0.96, 0.88))]


def palm(v):
    name = "palm_oasis_" + v if v != "date" else "date_palm_a"
    P = B.Plant(name, {"a": 501, "b": 511, "date": 521}[v])
    rnd = P.rnd
    m_bark = F.tex_vc_mat("M_bark_palm", "bio_bark_palm", (1, 1, 1))
    m_leaf = F.leaf_mat("M_leaf_palm" if v != "date" else "M_leaf_date", "bio_palm_frond" if v != "date" else "bio_date_frond")
    m_fruit = N.vc_mat("M_palm_fruit", (1, 1, 1), two_sided=False)
    colf = B.bark_fn(0.7, None, 0.0, 0.8)
    trunks = []
    if v == "a":
        trunks = [dict(H=12.0, lean=V((3.2, 0.8, 0)), r0=0.34, r1=0.24, n=18, L=5.4, W=2.3, fruit=(0.17, (0.55, 0.45, 0.22), 9))]
    elif v == "b":
        trunks = [dict(H=8.5, lean=V((1.6, -0.4, 0)), r0=0.30, r1=0.22, n=15, L=4.6, W=2.0, fruit=None, base=V((0.3, 0, 0))),
                  dict(H=6.2, lean=V((-2.0, 1.2, 0)), r0=0.26, r1=0.19, n=13, L=4.0, W=1.8, fruit=(0.15, (0.50, 0.58, 0.24), 6), base=V((-0.3, 0.2, 0)))]
    else:
        trunks = [dict(H=14.0, lean=V((0.5, 0.3, 0)), r0=0.50, r1=0.40, n=24, L=5.2, W=2.0, fruit=(0.06, (0.92, 0.48, 0.14), 26), stubs=40,
                       dead=8)]
    fk = 0
    tops = []
    for ti, tsp in enumerate(trunks):
        base = tsp.get("base", V((0, 0, 0)))
        H = tsp["H"]; lean = tsp["lean"]
        pts = []
        for j in range(12):
            t = j / 11
            pts.append(base + V((0, 0, -0.5 + (H + 0.5) * t)) + lean * (t ** 1.8) + V((math.sin(t * 5 + ti) * 0.12, 0, 0)))
        bn = "t%d" % ti
        trunk(P, pts, tsp["r0"], tsp["r1"], bn, "root", colf, ring_v=1.4 if v != "date" else 1.1, stubs=tsp.get("stubs", 0))
        top = pts[-1]
        # taç yumrusu
        cb = "cr%d" % ti
        P.bone(cb, top - V((0, 0, 0.6)), top + V((0, 0, 0.8)), bn, "crown")
        P.tube([top - V((0, 0, 0.9)), top - V((0, 0, 0.3)), top + V((0, 0, 0.35))], [tsp["r1"] * 1.05, tsp["r1"] * 1.45, tsp["r1"] * 0.6], 0, 10, 6,
               {cb: 1.0}, lambda q, o, t: (0.62, 0.58, 0.40), u_rep=1, v_len=1.4)
        if v == "date":
            fk = crown(P, top, V((0, 0, 1)), tsp["n"], tsp["L"], tsp["W"], cb, 1, rnd, GREY, lift=0.75, droop=0.38, young=5, fold=0.22,
                       dead=tsp["dead"], dead_cols=((0.66, 0.52, 0.34), (0.80, 0.66, 0.44)), idx0=fk)
        else:
            fk = crown(P, top, V((0, 0, 1)), tsp["n"], tsp["L"], tsp["W"], cb, 1, rnd, GREEN, lift=0.42, droop=0.62, young=3, idx0=fk)
        if tsp["fruit"]:
            fr, col, nf = tsp["fruit"]
            for b in range(2 if v != "date" else 4):
                az = b * 2.6 + 0.5
                c = top + V((math.cos(az) * 0.35, math.sin(az) * 0.35, -0.55))
                fruit_bunch(P, c, nf // (1 if v != "date" else 1), fr, col, cb, 2, spread=0.25 if v != "date" else 0.32,
                            hang=0.35 if v != "date" else 0.9)
        tops.append(top)
    t0 = tops[0]
    return P.finish([m_bark, m_leaf, m_fruit], {"trunk": 0.6, "crown": 0.9, "frond0": 3.0, "frond1": 5.5},
                    closeups=[(t0 + V((0, 0, -0.5)), (4.5, -5.5, -3.0), "crown", 26)])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["a", "b", "date"]):
        palm(v)

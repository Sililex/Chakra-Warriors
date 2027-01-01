"""Dev mantarlar (01_HARITA §4 Nehirler/2 Shikkotsu mantar ormanı; §5 Myōboku Dağı) - 10_ASSET_LISTESI N "dev mantar".
Kaynak: _tmp/bioref/myoboku.png (Myōbokuzan, naruto.fandom): her şey yosun yeşili, kocaman sarkık yaprak / şapka kütleleri
(alt yüzü koyu, kalın damarlı), kubbe şapkalarda kırmızı-kahve benekler, yağ şelaleleri; Shikkotsu: nemli, dev mantar
şapkaları ışık sızdıran soluk saplar üstünde (boyutu 6-20 m), lamelleri gece hafif parlar.
Yapı: sap = hafif kıvrık konik boru, dipte soğan (volva) + şapka altında etek (annulus); şapka = üst kubbe (benekli doku,
UV u = çevre, v = merkezden kenara) + kenarda yuvarlanan dudak + alt yüzde lamel dokusu (isteğe bağlı ışıma = emission).
Çarpışma: sap silindiri + şapka üstü (basık koni, üstüne çıkılır) -colonly. Hareket: şapka çok az sallanır, küçükler daha çok.
mushroom_giant_a: 6 m tek, turuncu-ten şapka, krem benekler, parlamaz.
mushroom_giant_b: 12 m ince uzun sap, geniş şemsiye eflatun-pembe şapka, turkuaz parlayan lamel, dipte 3 yavru mantar.
mushroom_giant_c: 20 m dev + iki eğik orta boy öbek, zeytin-kahve şapkalar, yeşil parlayan lamel.
mushroom_myoboku_tree: 25 m yosunlu burgu gövde, 4 kol ucunda sarkık yaprak-şapkalar (üstte kırmızı benek, altta koyu damar).
Kullanım: blender -b --python mushroom_giant.py -- [a b c myoboku]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy, bmesh
from mathutils import Vector as V, Matrix, noise
import asset_kit as K
import _flora_kit as F
import _nature as N
import _biome_kit as B


def glow_mat(name, tex, tint, glow, strength=1.2):
    m = F.tex_vc_mat(name, tex, tint, rough=0.8)
    b = m.node_tree.nodes["Principled BSDF"]
    if glow is not None:
        b.inputs["Emission Color"].default_value = (*tuple(K._lin(c) for c in glow), 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def cap(P, c, axis, R, h, droop, bone, rs, top_col, under_col, segs=28, rings=8, mt=1, mu=2, lip=0.10, wav=0.06, seed=0,
        spots_rep=3, vein=0.0, lod_segs=12):
    """şapka: merkez c (üst kubbe tepesi h altında), axis = şapka ekseni (eğik şapka). R yarıçap, droop kenar sarkması,
    rs sap yarıçapı. top_col(t, az) / under_col(t) köşe rengi. Kemik ağırlığı {bone: 1}."""
    axis = V(axis).normalized()
    a1, a2 = F._frame(axis)
    wd = {bone: 1.0}
    c = V(c)

    def P3(r, z, az):
        w = 1 + wav * math.sin(az * 5 + seed) + wav * 0.6 * noise.noise(V((math.cos(az) * 2, math.sin(az) * 2, seed)))
        return c + (a1 * math.cos(az) + a2 * math.sin(az)) * r * w + axis * z

    for mb, sg, rg in ((P.g.m0, segs, rings), (P.g.m1, lod_segs, 3)):
        top_rings = []
        for i in range(rg + 1):
            t = i / rg
            r = R * t
            z = h * (1 - t * t) - droop * t ** 4
            ring = []
            for s in range(sg + 1):
                az = 2 * math.pi * s / sg
                p = P3(r, z, az)
                dz = -2 * h * t - 4 * droop * t ** 3          # dz/dt
                n = (axis * R - (a1 * math.cos(az) + a2 * math.sin(az)) * dz).normalized() if t > 0 else axis
                ring.append(mb.vert(p, wd, cn=n, col=top_col(t, az)))
            top_rings.append(ring)
        for i in range(rg):
            for s in range(sg):
                v0 = i / rg; v1 = (i + 1) / rg
                u0 = s / sg * spots_rep; u1 = (s + 1) / sg * spots_rep
                mb.face((top_rings[i][s], top_rings[i + 1][s], top_rings[i + 1][s + 1], top_rings[i][s + 1]),
                        [(u0, 1 - v0), (u0, 1 - v1), (u1, 1 - v1), (u1, 1 - v0)], mt)
        # dudak: kenardan içe kıvrılan kalın bant
        rim_z = h * 0 - droop
        lipr = []
        for s in range(sg + 1):
            az = 2 * math.pi * s / sg
            p = P3(R * (1 - lip * 0.5), rim_z - R * lip * 0.55, az)
            lipr.append(mb.vert(p, wd, cn=-axis, col=under_col(1.0)))
        for s in range(sg):
            mb.face((top_rings[-1][s], lipr[s], lipr[s + 1], top_rings[-1][s + 1]), [(0, 0), (0, 1), (1, 1), (1, 0)], mt)
        # alt yüz (lamel): dudaktan sapa doğru yükselir
        prev = lipr
        un = 3 if mb is P.g.m0 else 1
        for k in range(1, un + 1):
            t = 1 - k / un
            r = rs * 1.05 + (R * (1 - lip * 0.5) - rs * 1.05) * t
            z = (rim_z - R * lip * 0.55) + (h * 0.42 - (rim_z - R * lip * 0.55)) * (1 - t) ** 0.8
            ring = []
            for s in range(sg + 1):
                az = 2 * math.pi * s / sg
                ring.append(mb.vert(P3(r, z, az), wd, cn=-axis, col=under_col(t)))
            for s in range(sg):
                tv0 = 1 - (k - 1) / un; tv1 = 1 - k / un
                mb.face((prev[s], prev[s + 1], ring[s + 1], ring[s]),
                        [(s / sg * 8, tv0), ((s + 1) / sg * 8, tv0), ((s + 1) / sg * 8, tv1), (s / sg * 8, tv1)], mu)
            prev = ring
        if vein > 0 and mb is P.g.m0:      # alt yüzde kalın damarlar (Myōboku yaprak-şapka)
            for s in range(0, sg, max(1, sg // 9)):
                az = 2 * math.pi * s / sg
                pts = []
                for j in range(5):
                    t = 0.15 + 0.85 * j / 4
                    r = R * t * 0.97
                    z = (h * 0.42) * (1 - t) + (rim_z - R * lip * 0.6) * t - vein
                    pts.append(P3(r, z, az))
                Gt_tube(P, pts, vein, mu, wd, under_col(0.6))


def Gt_tube(P, pts, r, mat, wd, col):
    import _giant as Gt
    Gt.tube(P.g.m0, pts, lambda i, t, o: r * (1 - 0.6 * t), mat, 5, wfn=lambda i, t, p: wd, colfn=lambda q, o, t: col)


def stalk(P, base, top, rs, bone, parent, mat=0, bulb=1.5, ring_t=0.86, col=(0.94, 0.90, 0.80), bend=V((0, 0, 0)), segs=14,
          collide=True):
    """sap kemiği + borusu. dipte soğan, şapka altında etek."""
    base = V(base); top = V(top)
    P.bone(bone, base + V((0, 0, 0.5)), top, parent, "stalk")
    pts = N.curve(base + V((0, 0, -0.6)), top, bend=bend, n=9)
    L = (top - base).length

    def rfn(i, t, o):
        k = 1 + (bulb - 1) * math.exp(-t * 9)
        return rs * k * (1 - 0.18 * t) * (1 + 0.04 * noise.noise(o * 3 + V((i, 0, 0))))

    def colfn(q, o, t):
        k = 0.72 + 0.28 * min(1.0, max(0.0, (q.z - base.z) / 1.5))
        return tuple(x * k * (0.92 + 0.08 * o.dot(V((-0.5, -0.6, 0.6)).normalized())) for x in col)
    circ = 2 * math.pi * rs
    P.tube(pts, rfn, mat, segs, 8, lambda i, t, p: {bone: t ** 1.2, parent: 1 - t ** 1.2}, colfn, u_rep=max(1, round(circ / 2.5)),
           v_len=circ / max(1, round(circ / 2.5)))
    # etek (annulus): şapkanın altında sarkan kısa kesik koni halka
    q = pts[int(ring_t * 8)]
    d = (pts[-1] - pts[-2]).normalized()
    a1, a2 = F._frame(d)
    for mb, sg in ((P.g.m0, segs), (P.g.m1, 0)):
        if not sg:
            continue
        r0 = []; r1 = []
        for s in range(sg + 1):
            az = 2 * math.pi * s / sg
            o = a1 * math.cos(az) + a2 * math.sin(az)
            r0.append(mb.vert(q + o * rs * 0.95, {bone: 1.0}, cn=o, col=tuple(x * 0.95 for x in col)))
            r1.append(mb.vert(q + o * rs * (1.45 + 0.08 * math.sin(az * 6)) - d * L * 0.06, {bone: 1.0}, cn=o, col=tuple(x * 0.8 for x in col)))
        for s in range(sg):
            mb.face((r0[s], r1[s], r1[s + 1], r0[s + 1]), [(0, 0), (0, 1), (1, 1), (1, 0)], mat)
    if collide:
        P.col(bone, base, top, rs * 0.95)
    return pts


def cap_col(P, nm, c, axis, R, h, droop):
    """şapka üstü çarpışması: basık koni (kenar - tepe), alt yüz kapalı."""
    axis = V(axis).normalized(); a1, a2 = F._frame(axis)
    bm = bmesh.new()
    sg = 12
    tip = bm.verts.new(V(c) + axis * h)
    rim = [bm.verts.new(V(c) + (a1 * math.cos(2 * math.pi * s / sg) + a2 * math.sin(2 * math.pi * s / sg)) * R * 0.95 - axis * droop * 0.7) for s in range(sg)]
    mid = [bm.verts.new(V(c) + (a1 * math.cos(2 * math.pi * s / sg) + a2 * math.sin(2 * math.pi * s / sg)) * R * 0.6 + axis * h * 0.62) for s in range(sg)]
    bot = bm.verts.new(V(c) + axis * (-droop * 0.7 - R * 0.08))
    for s in range(sg):
        s1 = (s + 1) % sg
        bm.faces.new((tip, mid[s], mid[s1]))
        bm.faces.new((mid[s], rim[s], rim[s1], mid[s1]))
        bm.faces.new((rim[s1], rim[s], bot))
    P.col_meshes.append(B.col_mesh(P.root, P.name + "_" + nm, bm))


# ---------------------------------------------------------------------------------------------- Shikkotsu mantarları
SPEC = {
    "a": dict(seed=401, cap_rgb=(0.92, 0.56, 0.30), under=(0.86, 0.78, 0.66), stalk=(0.97, 0.88, 0.72), glow=None,
              shrooms=[dict(base=(0, 0, 0), top=(0.4, 0.2, 5.0), rs=0.55, R=3.0, h=0.95, droop=0.55, bend=(0.5, 0, 0), tilt=(0.08, 0.04))],
              babies=[(1.6, -0.9, 0.9, 0.5), (-1.3, 1.1, 0.7, 0.4)]),
    "b": dict(seed=411, cap_rgb=(0.78, 0.62, 0.86), under=(0.70, 0.86, 0.88), stalk=(0.95, 0.90, 0.82), glow=(0.30, 0.95, 0.90),
              shrooms=[dict(base=(0, 0, 0), top=(-0.6, 0.4, 11.0), rs=0.6, R=4.8, h=0.9, droop=0.7, bend=(-1.2, 0.6, 0), tilt=(-0.06, 0.03))],
              babies=[(1.7, 0.6, 1.4, 0.7), (-1.2, -1.6, 2.2, 1.0), (2.1, -1.4, 0.9, 0.45)]),
    "c": dict(seed=421, cap_rgb=(0.66, 0.56, 0.34), under=(0.74, 0.86, 0.56), stalk=(0.90, 0.86, 0.72), glow=(0.55, 1.0, 0.40),
              shrooms=[dict(base=(0, 0, 0), top=(0.8, -0.4, 18.5), rs=1.25, R=8.0, h=1.7, droop=1.2, bend=(1.5, -0.5, 0), tilt=(0.05, -0.02)),
                       dict(base=(4.2, 2.6, 0), top=(7.8, 4.4, 10.0), rs=0.75, R=4.2, h=0.9, droop=0.6, bend=(1.0, 0.5, 0), tilt=(0.35, 0.2)),
                       dict(base=(-3.6, 2.2, 0), top=(-6.2, 3.8, 7.0), rs=0.6, R=3.2, h=0.8, droop=0.5, bend=(-0.6, 0.4, 0), tilt=(-0.35, 0.2))],
              babies=[(2.4, -2.8, 1.6, 0.8), (-2.6, -1.8, 1.0, 0.55), (-1.0, 3.4, 1.3, 0.6)]),
}


def shikkotsu(v):
    sp = SPEC[v]
    name = "mushroom_giant_" + v
    P = B.Plant(name, sp["seed"])
    rnd = P.rnd
    m_stalk = F.tex_vc_mat("M_mush_stalk", "bio_mush_stalk", (1, 1, 1))
    m_cap = F.tex_vc_mat("M_mush_cap_" + v, "bio_mush_cap", (1, 1, 1))
    m_gill = glow_mat("M_mush_gill_" + v + ("_glow" if sp["glow"] else ""), "bio_mush_gill", (1, 1, 1), sp["glow"], 1.4)
    capc = sp["cap_rgb"]

    def top_col(t, az):
        k = (1.06 - 0.30 * t ** 2.2 + 0.05 * math.sin(az * 3)) * 1.3
        c = [x * k for x in capc]
        m = max(c)
        return tuple(x / m for x in c) if m > 1 else tuple(c)

    def under_col(t):
        return tuple(x * (0.62 + 0.28 * t) for x in sp["under"])
    items = [(s, 1.0) for s in sp["shrooms"]] + [(dict(base=(b[0], b[1], 0), top=(b[0] + 0.1, b[1], b[2]), rs=b[3] * 0.28, R=b[3],
                                                         h=b[3] * 0.32, droop=b[3] * 0.18, bend=(0.1, 0, 0), tilt=(0, 0)), 0.0) for b in sp["babies"]]
    max_top = 0
    for k, (s, big) in enumerate(items):
        bn = "s%d" % k
        pts = stalk(P, s["base"], s["top"], s["rs"], bn, "root", 0, bend=V(s["bend"]), col=sp["stalk"], collide=big > 0,
                    segs=14 if big else 8)
        axis = (V((s["tilt"][0], s["tilt"][1], 1.0))).normalized()
        cb = "c%d" % k
        top = V(s["top"])
        P.bone(cb, top - axis * 0.3, top + axis * s["R"] * 0.6, bn, "cap" if big else "small")
        cap(P, top - axis * s["h"] * 0.25, axis, s["R"], s["h"], s["droop"], cb, s["rs"], top_col, under_col,
            segs=30 if big else 14, rings=9 if big else 4, mt=1, mu=2, seed=k + sp["seed"], spots_rep=4 if s["R"] > 4 else 3,
            lod_segs=12 if big else 6)
        if big:
            cap_col(P, "cap%d" % k, top - axis * s["h"] * 0.25, axis, s["R"], s["h"], s["droop"])
        max_top = max(max_top, top.z)
    sh = SPEC[v]["shrooms"][0]
    return P.finish([m_stalk, m_cap, m_gill], {"stalk": 0.25, "cap": 0.5, "small": 1.6},
                    closeups=[((sh["top"][0], sh["top"][1], sh["top"][2] * 0.85), (sh["R"] * 1.3, -sh["R"] * 1.6, -sh["top"][2] * 0.6 + 1.6), "under", 24)])


# ---------------------------------------------------------------------------------------------- Myōboku mantar-ağaç
def myoboku():
    name = "mushroom_myoboku_tree"
    P = B.Plant(name, 431)
    rnd = P.rnd
    m_bark = F.tex_vc_mat("M_bark_myoboku", "flora_bark_smooth", (0.66, 0.74, 0.48))
    m_cap = F.tex_vc_mat("M_myoboku_cap", "bio_myoboku_cap", (1, 1, 1))
    m_under = F.tex_vc_mat("M_myoboku_under", "bio_myoboku_under", (1, 1, 1))
    moss = (0.46, 0.62, 0.22)
    colf = B.bark_fn(0.55, moss, 0.9, 1.5)
    # gövde: burgu, dipte geniş kök ayakları (yağ şelalesi kaynağının yanında dev bitki)
    P.bone("trunk", (0, 0, 0.5), (0.8, 0.4, 15.0), "root", "trunk")
    tpts = []
    for j in range(13):
        t = j / 12
        tpts.append(V((math.sin(t * 3.2) * 1.3 + 0.6 * t, math.cos(t * 2.6) * 0.9 - 0.9, -0.8 + 16.5 * t)))

    def trf(i, t, o):
        az = math.atan2(o.y, o.x)
        return (2.1 * (1 - 0.5 * t) + 2.2 * math.exp(-t * 10)) * (1 + 0.12 * math.cos(5 * az + t * 9))
    P.tube(tpts, trf, 0, 18, 9, lambda i, t, p: {"trunk": t ** 1.4, "root": 1 - t ** 1.4}, colf, u_rep=4, v_len=3.5)
    for k in range(0, 12, 3):
        P.col("trunk%d" % k, tpts[k] if k else V((0, 0, 0.5)), tpts[min(k + 3, 12)], trf(k, k / 12, V((1, 0, 0))) * 0.85)
    for k in range(6):       # kök ayakları
        az = k * 1.047 + 0.3; d = V((math.cos(az), math.sin(az), 0))
        pts = [d * 1.6 + V((0, 0, 2.6)), d * 3.4 + V((0, 0, 1.0)), d * 5.2 + V((0, 0, 0.1)), d * 6.4 + V((0, 0, -0.6))]
        pts = Gt_catmull(pts)
        P.tube(pts, lambda i, t, o: 1.05 * (1 - 0.75 * t) + 0.15, 0, 9, 5, {"root": 1.0}, colf, u_rep=1, v_len=3.5)
    # kollar + yaprak-şapkalar (alttaki geniş, üsttekiler küçük; hepsi sarkık)
    arms = [(5.5, 0.4, 9.0, 7.5, 9.5), (8.0, 2.6, 8.0, 6.6, 12.5), (10.5, 4.4, 7.0, 6.0, 15.5), (12.5, 1.5, 4.5, 5.4, 17.5),
            (14.0, 3.6, 2.5, 4.6, 21.5)]
    def top_col(t, az):
        k = 1.0 - 0.22 * t ** 2
        return (k, k, k)

    def under_col(t):
        k = 0.8 + 0.2 * t
        return (k, k, k)
    for ai, (z, az, L, R, zt) in enumerate(arms):
        s = tpts[0].lerp(tpts[-1], (z + 0.8) / 16.5)
        d = V((math.cos(az), math.sin(az), 0))
        e = s + d * L + V((0, 0, zt - z))
        bn = "a%d" % ai
        P.bone(bn, s, e, "trunk", "arm")
        pts = N.curve(s, e, bend=V((0, 0, 1.2)) - d * 0.8, n=7)
        P.tube(pts, lambda i, t, o: 0.85 * (1 - 0.55 * t) + 0.25, 0, 10, 6, lambda i, t, p, bn=bn: {bn: t ** 1.3, "trunk": 1 - t ** 1.3}, colf,
               u_rep=1, v_len=3.5)
        if ai < 3:
            P.col(bn, pts[1], pts[4], 0.7)
        axis = (V((0, 0, 1)) + d * 0.32).normalized()
        cb = "m%d" % ai
        P.bone(cb, e, e + axis * R * 0.5, bn, "cap")
        cap(P, e + axis * 0.4, axis, R, R * 0.24, R * 0.26, cb, 0.6, top_col, under_col, segs=30, rings=9, mt=1, mu=2, seed=ai,
            spots_rep=3, vein=0.16, lip=0.06, wav=0.15)
        cap_col(P, "cap%d" % ai, e + axis * 0.4, axis, R, R * 0.24, R * 0.26)
    # tepe şapkası
    tp = tpts[-1]
    P.bone("mt", tp, tp + V((0, 0, 3)), "trunk", "cap")
    cap(P, tp + V((0, 0, 0.6)), V((0.05, 0.0, 1)), 6.2, 2.0, 1.5, "mt", 0.8, top_col, under_col, segs=30, rings=9, seed=9, spots_rep=3,
        vein=0.18, lip=0.06, wav=0.08)
    cap_col(P, "cap_top", tp + V((0, 0, 0.6)), V((0.05, 0.0, 1)), 6.2, 2.0, 1.5)
    return P.finish([m_bark, m_cap, m_under], {"trunk": 0.12, "arm": 0.35, "cap": 0.6},
                    closeups=[((0, 0, 8), (14, -16, -4), "under", 24)])


def Gt_catmull(pts):
    import _giant as Gt
    return Gt.catmull(pts, 3)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["a", "b", "c", "myoboku"]):
        if v == "myoboku":
            myoboku()
        else:
            shikkotsu(v)

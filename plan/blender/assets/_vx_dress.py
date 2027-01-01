"""GECE 2026-12-16: hizmet yapılarının işlevini gösteren donatı (tezgâh, raf, kumaş topu, kavanoz, ilan panosu, parşömen
rafı, zar levhası, hedef, mezar taşı, pazar tezgâhı). Köy malzemesi P ile çizilir; gövde köyün kendi betiğinde.
Konum: (x, y, rot) — rot Z ekseni çevresinde (radyan); yerel +Y = donatının arkası, -Y = önü (müşteri tarafı)."""
import math
from mathutils import Vector
import big_kit as BK
import _vx_kit as V


class Tf:
    def __init__(self, x, y, rot=0.0, z=0.0):
        self.x, self.y, self.z, self.r = x, y, z, rot
        self.R = BK.rotm((0, 0, rot))

    def p(self, dx, dy, dz):
        v = self.R @ Vector((dx, dy, dz))
        return (self.x + v.x, self.y + v.y, self.z + v.z)

    def box(self, G, m, c, s, col=False, rot=0.0):
        G.box(m, self.p(*c), s, rot=(0, 0, self.r + rot), col=col)

    def seg(self, G, m, a, b, w, h, col=False):
        G.seg_box(m, self.p(*a), self.p(*b), w, h, col=col)

    def cyl(self, G, m, c, r, d, segs=10, axis='Z', col=False, r2=None):
        rot = None if axis == 'Z' else (0, 0, self.r)
        G.cyl(m, self.p(*c), r, d, segs=segs, axis=axis, rot=rot, col=col, r2=r2)


def counter(G, P, T, w=3.0, d=0.7, h=1.05, stools=4, top=None):
    T.box(G, P["wood_dk"], (0, 0, h / 2 - 0.05), (w, d, h - 0.1), col=True)
    T.box(G, top or P["wood"], (0, -0.05, h - 0.03), (w + 0.12, d + 0.2, 0.07), col=True)
    for k in range(stools):
        u = -w / 2 + w * (k + 0.5) / stools
        px, py, _ = T.p(u, -d / 2 - 0.55, 0)
        V.stool(G, P, px, py)
    # tezgâh üstü kâseler + çubuk kabı
    for k in range(max(1, stools - 1)):
        u = -w / 2 + w * (k + 0.75) / stools
        x, y, z = T.p(u, -0.05, h)
        G.lathe(P["c2"], x, y, [(0, z), (0.07, z), (0.13, z + 0.08), (0.12, z + 0.09), (0.0, z + 0.03)], 10)
    x, y, z = T.p(w / 2 - 0.25, 0.1, h)
    G.cyl(P["wood"], (x, y, z + 0.1), 0.06, 0.2, segs=8)


def menu_board(G, P, T, w=1.4, h=0.9, z=1.6, key="shoku"):
    Mf = V.S.pframe(T.p(0, 0, z), tuple(T.R @ Vector((0, -1, 0))))
    V.board(G, P, Mf, 0, 0, w, h, key)


def weapon_rack(G, P, T, w=1.8, n=5):
    for s in (-1, 1):
        T.seg(G, P["wood_dk"], (s * w / 2, -0.35, 0), (s * w / 2, 0.0, 1.6), 0.09, 0.09, col=True)
        T.seg(G, P["wood_dk"], (s * w / 2, 0.35, 0), (s * w / 2, 0.0, 1.6), 0.09, 0.09, col=True)
    for z, dy in ((0.55, -0.2), (1.15, -0.06)):
        T.box(G, P["wood"], (0, dy, z), (w, 0.07, 0.07))
    T.box(G, P["wood"], (0, 0.0, 1.6), (w + 0.2, 0.09, 0.09))
    for k in range(n):
        u = -w / 2 + 0.2 + (w - 0.4) * k / max(1, n - 1)
        if k % 2 == 0:   # kılıç: kın + kabza
            T.seg(G, P["wood_dk"], (u, -0.14, 0.25), (u, -0.02, 1.35), 0.07, 0.03)
            T.seg(G, P["c1"], (u, -0.02, 1.35), (u, 0.02, 1.62), 0.045, 0.045)
            T.box(G, P["gold"], (u, -0.01, 1.36), (0.14, 0.05, 0.03))
        else:            # mızrak / naginata
            T.seg(G, P["wood"], (u, -0.18, 0.05), (u, 0.02, 2.0), 0.035, 0.035)
            T.seg(G, P["iron"], (u, 0.02, 2.0), (u, 0.05, 2.35), 0.05, 0.012)
    # kunai sepeti
    x, y, _ = T.p(w / 2 + 0.45, -0.1, 0)
    V.barrel(G, P, x, y, r=0.22, h=0.5)
    for k in range(6):
        a = k * 1.05
        G.seg_box(P["iron"], (x + 0.07 * math.cos(a), y + 0.07 * math.sin(a), 0.5),
                  (x + 0.14 * math.cos(a), y + 0.14 * math.sin(a), 0.75), 0.05, 0.01)


def target_round(G, P, T, z=1.3, r=0.45):
    for s in (-1, 1):
        T.seg(G, P["wood_dk"], (s * 0.25, 0.15, 0), (s * 0.18, 0.0, z + r), 0.08, 0.08, col=True)
    for k, (rr, m) in enumerate(((r, P["c2"]), (r * 0.7, P["c1"]), (r * 0.4, P["c2"]), (r * 0.15, P["c1"]))):
        x, y, zz = T.p(0, -0.06 - 0.01 * k, z)
        G.cyl(m, (x, y, zz), rr, 0.08, segs=18, axis='Y', rot=(0, 0, T.r), col=k == 0)
    x, y, zz = T.p(0.12, -0.2, z + 0.1)
    G.seg_box(P["iron"], (x, y, zz), T.p(0.12, -0.45, z + 0.12), 0.04, 0.02)


def dummy(G, P, T, h=1.7):
    x, y, _ = T.p(0, 0, 0)
    G.cyl(P["wood"], (x, y, h / 2), 0.16, h, segs=10, col=True)
    T.seg(G, P["wood"], (-0.55, 0, h * 0.72), (0.55, 0, h * 0.72), 0.1, 0.1, col=True)
    for z in (h * 0.4, h * 0.85):
        G.cyl(P["rope"], (x, y, z), 0.175, 0.08, segs=10)
    G.cyl(P["c2"], (x, y, h * 0.6), 0.2, 0.35, segs=10)


def bolts_rack(G, P, T, w=1.6, cols=None):
    cols = cols or [P["c1"], P["c2"], P["c3"], P["c1"], P["c3"]]
    for s in (-1, 1):
        T.box(G, P["wood_dk"], (s * w / 2, 0, 0.8), (0.08, 0.5, 1.6), col=True)
    for z in (0.35, 0.85, 1.35):
        T.box(G, P["wood"], (0, 0, z - 0.06), (w, 0.5, 0.04), col=True)
        n = 5
        for k in range(n):
            u = -w / 2 + 0.16 + (w - 0.32) * k / (n - 1)
            T.cyl(G, cols[(k + int(z * 3)) % len(cols)], (u, -0.02, z + 0.1), 0.12, 0.46, segs=10, axis='Y')


def mannequin(G, P, T, m=None):
    x, y, _ = T.p(0, 0, 0)
    G.cyl(P["wood_dk"], (x, y, 0.03), 0.22, 0.06, segs=10)
    G.cyl(P["wood_dk"], (x, y, 0.55), 0.03, 1.0, segs=6)
    G.lathe(m or P["c3"], x, y, [(0, 0.95), (0.2, 1.0), (0.24, 1.2), (0.22, 1.45), (0.26, 1.55), (0.1, 1.65), (0, 1.66)], 12)
    G.sphere(P["wood"], (x, y, 1.75), 0.09, segs=8, rings=5)


def jar_shelf(G, P, T, w=1.6, h=1.8, jars=None):
    jars = jars or [P["c2"], P["band"], P["c3"], P["gold"]]
    for s in (-1, 1):
        T.box(G, P["wood_dk"], (s * w / 2, 0, h / 2), (0.08, 0.42, h), col=True)
    T.box(G, P["wood_dk"], (0, 0.19, h / 2), (w, 0.04, h), col=True)
    for i, z in enumerate((0.1, 0.55, 1.0, 1.45)):
        T.box(G, P["wood"], (0, 0, z), (w, 0.42, 0.04), col=True)
        if z > h - 0.2:
            continue
        for k in range(4):
            u = -w / 2 + 0.22 + (w - 0.44) * k / 3
            x, y, zz = T.p(u, -0.02, z + 0.02)
            r = 0.1 + 0.03 * ((k + i) % 2)
            hh = 0.22 + 0.08 * ((k * 3 + i) % 3)
            G.lathe(jars[(k + i) % len(jars)], x, y, [(0, zz), (r, zz), (r * 1.15, zz + hh * 0.5), (r * 0.6, zz + hh * 0.9),
                                                      (r * 0.62, zz + hh), (0, zz + hh)], 10)


def herb_rack(G, P, T, w=2.0, z=2.0):
    for s in (-1, 1):
        T.box(G, P["wood_dk"], (s * w / 2, 0, z / 2), (0.07, 0.07, z), col=True)
    T.box(G, P["wood"], (0, 0, z), (w + 0.2, 0.06, 0.06))
    for k in range(7):
        u = -w / 2 + 0.15 + (w - 0.3) * k / 6
        x, y, zz = T.p(u, 0, z - 0.05)
        G.seg_box(P["rope"], (x, y, zz), (x, y, zz - 0.12), 0.01, 0.01)
        G.cyl(P["leaf"] if k % 2 else P["succ"], (x, y, zz - 0.32), 0.07, 0.4, segs=6, r2=0.02)


def notice_board(G, P, T, w=2.4, h=1.4, z0=0.9, roof=None):
    for s in (-1, 1):
        T.box(G, P["wood_dk"], (s * (w / 2 + 0.08), 0, (z0 + h + 0.4) / 2), (0.14, 0.14, z0 + h + 0.4), col=True)
    T.box(G, P["wood"], (0, 0, z0 + h / 2), (w, 0.08, h), col=True)
    rm = roof or P["wood_dk"]
    T.box(G, rm, (0, -0.1, z0 + h + 0.45), (w + 0.6, 0.7, 0.08), rot=0.0)
    T.box(G, rm, (0, -0.1, z0 + h + 0.52), (w + 0.7, 0.12, 0.12))
    rnd = [0.13, 0.37, 0.71, 0.29, 0.83, 0.55, 0.19, 0.91, 0.45, 0.63]
    for k in range(9):
        u = -w / 2 + 0.3 + (w - 0.6) * ((k % 3) + rnd[k] * 0.3) / 3
        v = z0 + 0.25 + (h - 0.5) * ((k // 3) + rnd[k + 1] * 0.3) / 3
        T.box(G, P["c2"], (u, -0.05, v), (0.32, 0.02, 0.42))
        T.box(G, P["ink"], (u, -0.062, v + 0.08), (0.2, 0.005, 0.03))
        T.box(G, P["red"], (u + 0.1, -0.063, v - 0.12), (0.06, 0.005, 0.06))


def scroll_rack(G, P, T, w=2.0, h=2.0, rows=5, cols=6):
    for s in (-1, 1):
        T.box(G, P["wood_dk"], (s * w / 2, 0, h / 2), (0.08, 0.5, h), col=True)
    T.box(G, P["wood_dk"], (0, 0.23, h / 2), (w, 0.04, h), col=True)
    for i in range(rows + 1):
        z = 0.1 + (h - 0.2) * i / rows
        T.box(G, P["wood"], (0, 0, z), (w, 0.5, 0.04), col=True)
    for i in range(rows):
        z = 0.1 + (h - 0.2) * (i + 0.5) / rows
        for k in range(cols):
            u = -w / 2 + 0.17 + (w - 0.34) * k / (cols - 1)
            for j in range(2):
                T.cyl(G, P["c2"] if (i + k + j) % 3 else P["gold"], (u + (j - 0.5) * 0.11, -0.05, z - 0.04 + 0.08 * j), 0.05, 0.44,
                      segs=6, axis='Y')


def dice_sign(G, P, T, z=2.6, s=0.55):
    for k, dx in enumerate((-0.38, 0.38)):
        c = T.p(dx, 0, z + (0.08 if k else 0))
        G.box(P["c2"], c, (s, s, s), rot=(0.3 * (k * 2 - 1), 0.2, T.r + 0.4 * k))
        for j in range(k * 2 + 1):
            cc = T.p(dx - 0.12 + 0.12 * j, -s / 2 - 0.01, z + (0.08 if k else 0) + 0.1 * (j % 2))
            G.sphere(P["red"] if j == 0 else P["ink"], cc, 0.05, segs=8, rings=4)


def grave(G, P, T, style="slab", m=None):
    m = m or P["stone"]
    if style == "stele":      # Suna: yuvarlak başlı yassı dikili taş
        T.box(G, P["band"], (0, 0, 0.12), (0.9, 0.5, 0.24), col=True)
        T.box(G, m, (0, 0, 0.85), (0.6, 0.22, 1.3), col=True)
        T.cyl(G, m, (0, 0, 1.5), 0.3, 0.22, segs=12, axis='Y')
    elif style == "pillar":   # Kiri / Kumo: kare sütun taş (Japon haka)
        T.box(G, P["band"], (0, 0, 0.1), (1.0, 1.0, 0.2), col=True)
        T.box(G, m, (0, 0, 0.32), (0.7, 0.7, 0.24), col=True)
        T.box(G, m, (0, 0, 0.95), (0.42, 0.42, 1.0), col=True)
        T.box(G, m, (0, 0, 1.48), (0.46, 0.46, 0.06))
        T.cyl(G, P["iron"], (0.32, -0.32, 0.5), 0.05, 0.18, segs=6)
    elif style == "cairn":    # Iwa: üst üste yassı taş + adak levhası
        for k, (r, h) in enumerate(((0.55, 0.3), (0.45, 0.28), (0.36, 0.26), (0.26, 0.22))):
            z = sum(hh for _, hh in ((0.55, 0.3), (0.45, 0.28), (0.36, 0.26), (0.26, 0.22))[:k])
            x, y, _ = T.p(0.03 * k, -0.02 * k, 0)
            G.cyl(m, (x, y, z + h / 2), r, h, segs=9, r2=r * 0.85, col=True)
        T.box(G, P["wood"], (0, -0.6, 0.5), (0.18, 0.06, 1.0), col=True)
    else:                     # Ame: kırık beton / metal haç levhalı
        T.box(G, m, (0, 0, 0.55), (0.7, 0.25, 1.1), col=True)
        T.box(G, P["metal"], (0, -0.14, 0.75), (0.4, 0.03, 0.4))
    x, y, _ = T.p(0, -0.45, 0)
    G.cyl(P["iron"], (x, y, 0.1), 0.07, 0.2, segs=8)   # tütsü kabı


def stall(G, P, T, kind="spice", w=2.6, d=1.4, roof=None):
    """Tezgâh: dört dikme + tezgâh + kind'e göre mal (spice çuval, water küp, fruit kasa, cloth top, fish)."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            T.box(G, P["wood_dk"], (sx * (w / 2 - 0.05), sy * (d / 2 - 0.05), 1.15 if sy < 0 else 1.3),
                  (0.1, 0.1, 2.3 if sy < 0 else 2.6), col=True)
    T.box(G, P["wood"], (0, -0.1, 0.85), (w, d * 0.7, 0.08), col=True)
    T.box(G, P["wood_dk"], (0, -0.1, 0.42), (w - 0.1, d * 0.66, 0.84), col=True)
    top = 0.89
    if kind == "spice":
        for k in range(5):
            u = -w / 2 + 0.3 + (w - 0.6) * k / 4
            x, y, z = T.p(u, -0.15, top)
            G.lathe(P["c2"], x, y, [(0, z), (0.2, z), (0.22, z + 0.2), (0.17, z + 0.24), (0, z + 0.24)], 10)
            G.sphere([P["c1"], P["gold"], P["c3"], P["soil"], P["red"]][k], (x, y, z + 0.24), 0.16, segs=8, rings=4, scale=(1, 1, 0.45))
    elif kind == "water":
        for k in range(3):
            u = -w / 2 + 0.45 + (w - 0.9) * k / 2
            x, y, z = T.p(u, -0.1, top)
            G.lathe(P["band"], x, y, [(0, z), (0.15, z), (0.25, z + 0.3), (0.12, z + 0.55), (0.14, z + 0.62), (0, z + 0.62)], 12)
    elif kind == "fruit":
        for k in range(4):
            u = -w / 2 + 0.35 + (w - 0.7) * k / 3
            T.box(G, P["wood"], (u, -0.15, top + 0.1), (0.5, 0.4, 0.2))
            x, y, z = T.p(u, -0.15, top + 0.22)
            for j in range(5):
                G.sphere([P["red"], P["gold"], P["leaf"], P["food"]][k], (x - 0.15 + 0.075 * j, y + 0.05 * (j % 2), z), 0.06, segs=6, rings=4)
    elif kind == "cloth":
        for k in range(5):
            u = -w / 2 + 0.3 + (w - 0.6) * k / 4
            T.cyl(G, [P["c1"], P["c2"], P["c3"], P["gold"], P["c1"]][k], (u, -0.15, top + 0.12), 0.11, 0.6, segs=10, axis='Y')
    elif kind == "fish":
        T.box(G, P["c2"], (0, -0.12, top + 0.05), (w - 0.3, d * 0.6, 0.06))
        for k in range(6):
            u = -w / 2 + 0.35 + (w - 0.7) * k / 5
            x, y, z = T.p(u, -0.12, top + 0.13)
            G.sphere(P["metal"], (x, y, z), 0.09, segs=8, rings=4, scale=(1.0, 2.6, 0.5))
    elif kind == "tools":
        for k in range(4):
            u = -w / 2 + 0.4 + (w - 0.8) * k / 3
            T.box(G, P["iron"], (u, -0.15, top + 0.04), (0.35, 0.12, 0.06))
            T.seg(G, P["wood"], (u, -0.15, top + 0.06), (u + 0.25, -0.35, top + 0.08), 0.04, 0.04)
    # tavan (malzeme verilirse sabit tahta, yoksa köy betiği bez gerer)
    if roof is not None:
        T.box(G, roof, (0, 0, 2.45), (w + 0.5, d + 0.6, 0.08))

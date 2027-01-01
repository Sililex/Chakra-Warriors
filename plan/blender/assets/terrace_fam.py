"""Ortak set / teras duvarı ailesi (10_ASSET_LISTESI §K): 5 malzeme x 4 biçim x 2 yükseklik -> terrace_<mat>_<form>_<h> (40 glb).
Malzeme (00_GENEL §1 "teras / set: katın kenarını tutan duvar"):
- stone_masonry: gri taş örgü, hafif şev (h'nin %6'sı), üstte taş harpuşta, taş korkuluk, dipte su delikleri + yosun.
- rock: doğal kaya set (yassı yüzlü kaya blokları, üstü çimen), önünde döküntü taşlar, ahşap çit.
- wood_pile: yan yana çakılı kazık kütükler + iki sıra ön kuşak kirişi (demir cıvatalı), arkası toprak dolgu, ahşap çit.
- sandstone: Suna kerpiç sıvalı kumtaşı set, %10 şev, yuvarlak üst ağız, yarım silindir payandalar, ahşap çörten
  (altında akıntı lekesi), yuvarlak başlıklı kerpiç korkuluk duvarı.
- concrete: Ame / Kumo beton set, düşey, kalıp derzleri, üst başlık kirişi, iniş borusu (dirsekli), yağmur lekeleri, boru korkuluk.
Her modülde: duvar + arkasında yürünür üst dolgu (üst yüz kotu h; çimen / taş döşeme / kum döşeme / beton), üst kenarda
korkuluk, dipte yosun / ıslak bant / leke. Çarpışma: duvar gövdesi kendi şekli (-col; kazıkta gövde kutusu -colonly), dolgu
kutusu, korkuluk ince katısı.

SNAP (orijin = duvar yüzünün dip başlangıcı, alt kot z=0; alt sokak -Y tarafında, üst kat +Y tarafında, üst kot z=h):
- straight  : yüz (0,0)->(8,0). Üst dolgu derinliği 3,0 m (y 0..3). Uç uca +X'e 8 m adımla eklenir.
- curved    : dışbükey yay, yüz yarıçapı 10,19 m, merkez (0, 10,19); 45°, yay boyu 8,0 m. Başlangıç (0,0) +X yönünde,
              bitiş (7,21, 3,0) 45° yönünde -> sonraki modül 45° döndürülüp oraya konur. Dolgu 3,0 m (iç yarıçap 7,19).
- corner    : dışbükey köşe, yüz (0,0)->(4,0)->(4,4); üst kat x<4, y>0 çeyreğinde. Uçlar: x=0 (yüz +X), y=4 (yüz +Y).
- slot      : 8 m düz duvar, ortasında (x 3..5) 2,0 m merdiven yarığı; merdiven yüz çizgisinden +Y'ye çıkar
              (rıht 1/6, basış 0,34; h=2: 12 rıht, 4,08 m; h=4: 12 + 1,36 sahanlık + 12, 9,52 m). Dolgu derinliği
              = kol + 1,5 m (h2: 5,58 / h4: 11,02). Yarık kenarlarında korkuluk.
Kullanım: blender -b --python terrace_fam.py -- [stone_masonry rock_curved_4 ...]  (boş = 40'ın hepsi)
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import asset_kit as K
import big_kit as BK
import _pass_helpers as PH
import _fam_pass as F

MATS = ["stone_masonry", "rock", "wood_pile", "sandstone", "concrete"]
FORMS = ["straight", "curved", "corner", "slot"]
HS = [2, 4]
R, T, SW = F.R_STD, F.T_STD, 2.0
PAL_KIND = {"stone_masonry": "stone", "rock": "carved_rock", "wood_pile": "wood", "sandstone": "sandstone", "concrete": "concrete"}


def left(a, b):
    d = (V(b) - V(a)); d.z = 0; d.normalize()
    return V((-d.y, d.x, 0)), d


class Ter:
    def __init__(self, mat, form, h):
        self.mat, self.form, self.h = mat, form, float(h)
        self.name = "terrace_%s_%s_%d" % (mat, form, h)
        K.reset()
        self.root = K.root(self.name)
        self.G = BK.Geo(self.root)
        self.GC = BK.Geo(self.root)
        self.p = F.pal(PAL_KIND[mat])
        self.rnd = random.Random(sum(map(ord, self.name)))
        self.k = 0
        p = self.p
        # malzeme başına ayar
        cfg = {
            "stone_masonry": dict(t=0.9, bat=0.06, top=K.mat("M_grass_top", (0.42, 0.56, 0.27)), body=p["mass"], ins=0.3),
            "rock": dict(t=1.4, bat=0.0, top=K.mat("M_grass_top", (0.42, 0.56, 0.27)), body=p["mass"], ins=0.7),
            "wood_pile": dict(t=0.3, bat=0.0, top=K.mat("M_grass_top", (0.42, 0.56, 0.27)), body=None, ins=0.55),
            "sandstone": dict(t=0.9, bat=0.10, top=K.mat("M_pave_sand", (0.80, 0.66, 0.47)), body=p["mass"], ins=0.32),
            "concrete": dict(t=0.6, bat=0.0, top=K.mat("M_concrete_paving", (0.64, 0.64, 0.62)), body=p["mass"], ins=0.3),
        }[mat]
        self.cfg = cfg
        if mat == "rock":
            self.p["mass"] = K.mat("M_rock_cliff", (0.56, 0.53, 0.48), rough=0.9)
        if mat == "wood_pile":
            self.p["pile"] = K.mat("M_wood_pile", (0.50, 0.40, 0.30))

    # ------------------------------------------------------------ yol
    def path(self):
        f = self.form
        if f in ("straight", "slot"):
            return [V((0, 0, 0)), V((8, 0, 0))]
        if f == "corner":
            return [V((0, 0, 0)), V((4, 0, 0)), V((4, 4, 0))]
        Rc = 8.0 / (math.pi / 4)
        n = 10
        return [V((Rc * math.cos(-math.pi / 2 + math.pi / 4 * i / n), Rc + Rc * math.sin(-math.pi / 2 + math.pi / 4 * i / n), 0)) for i in range(n + 1)]

    # ------------------------------------------------------------ duvar gövdesi (bir yüz çizgisi boyunca)
    def wall(self, pts, h, depth=None):
        c = self.cfg
        t = c["t"]
        face = [V(q) for q in pts]
        inner = F.offset_poly(face, t)
        topf = F.offset_poly(face, c["bat"] * h)
        for i in range(len(face) - 1):
            bot = [face[i], face[i + 1], inner[i + 1], inner[i]]
            top = [topf[i], topf[i + 1], inner[i + 1], inner[i]]
            if self.mat == "wood_pile":
                F.loft4(self.GC, self.p["mass"], bot, 0.0, top, h + 0.2)
            elif self.mat == "rock":
                F.loft4(self.GC, self.p["mass"], bot, 0.0, top, h)
            else:
                F.loft4(self.G, c["body"], bot, 0.0, top, h, col=True)
        getattr(self, "dress_" + self.mat)(face, topf, inner, h)
        # dip yosunu / ıslak bant (kumtaşı ve beton daha seyrek)
        for i in range(len(face) - 1):
            n, d = left(face[i], face[i + 1])
            a, b = face[i], face[i + 1]
            if self.mat in ("stone_masonry", "rock", "wood_pile"):
                F.moss_base(self.G, self.p, a - n * 0.05, b - n * 0.05, self.rnd.randint(0, 999), -n, density=1.4)
            elif self.mat == "concrete":
                F.moss_base(self.G, self.p, a - n * 0.05, b - n * 0.05, self.rnd.randint(0, 999), -n, density=0.5)
            if self.mat in ("stone_masonry", "concrete"):
                F.wet_band(self.G, self.p, a, b, -n, h=0.4)
            elif self.mat == "sandstone":
                F.para(self.G, self.p["dark"], a - n * 0.02, b - n * 0.02, 0.04, 0.0, 0.5)

    # ------------------------------------------------------------ malzeme süsleri
    def dress_stone_masonry(self, face, topf, inner, h):
        G, p, rnd = self.G, self.p, self.rnd
        for i in range(len(face) - 1):
            n, d = left(face[i], face[i + 1])
            a, b = topf[i], topf[i + 1]
            L = (b - a).length
            # harpuşta taşları (üst kenar): 1,0-1,4 m bloklar, dışa 8 cm taşar
            u = 0.0
            while u < L - 0.05:
                w = min(rnd.uniform(1.0, 1.4), L - u)
                c = a + d * (u + w / 2) + n * (0.35 - 0.08)
                G.obox(p["step"], (c.x, c.y, h + 0.12), d, n, (w - 0.03, 0.72, 0.24))
                u += w
            # yüzde çıkık iri taşlar (düz doku görünmesin)
            mv = [K.mat("M_stone_block_alt_a", (0.55, 0.53, 0.49)), K.mat("M_stone_block_alt_b", (0.63, 0.61, 0.57))]
            for k in range(int(L * 0.9)):
                tt = rnd.uniform(0.05, 0.95); zz = rnd.uniform(0.4, h - 0.5)
                q = face[i].lerp(face[i + 1], tt) + n * (self.cfg["bat"] * zz) - n * 0.02
                G.obox(mv[k % 2], (q.x, q.y, zz), d, n, (rnd.uniform(0.7, 1.2), 0.05, rnd.uniform(0.4, 0.6)))
            # su delikleri + altındaki leke
            for k in range(max(1, int(L / 2.6))):
                tt = (k + 0.5) / max(1, int(L / 2.6))
                q = face[i].lerp(face[i + 1], tt) + n * (self.cfg["bat"] * 0.6)
                G.cyl(p["iron"], (q.x - n.x * 0.05, q.y - n.y * 0.05, 0.6), 0.07, 0.25, segs=8,
                      rot=(math.pi / 2, 0, math.atan2(n.y, n.x) + math.pi / 2), smooth=False)
                F.para(G, p["stain"], q - d * 0.12 - n * 0.008, q + d * 0.12 - n * 0.008, 0.02, 0.05, 0.52)
        # köşe taşları (köşe biçiminde)
        if self.form == "corner":
            q = face[1]
            for k in range(int(h / 0.5)):
                zz = 0.25 + k * 0.5
                big = k % 2
                G.box(p["step"], (q.x - (0.45 if big else 0.3) + 0.02 - self.cfg["bat"] * zz, q.y + (0.3 if big else 0.45) - 0.02 + self.cfg["bat"] * zz, zz),
                      (0.9 if big else 0.6, 0.6 if big else 0.9, 0.46))

    def dress_rock(self, face, topf, inner, h):
        p, rnd = self.p, self.rnd
        for i in range(len(face) - 1):
            n, d = left(face[i], face[i + 1])
            L = (face[i + 1] - face[i]).length
            nch = max(1, int(round(L / 2.8)))
            for k in range(nch):
                ln = L / nch + 0.9
                c = face[i] + d * (L * (k + 0.5) / nch) + n * 0.75
                hh = h + rnd.uniform(0.02, 0.12)
                self.k += 1
                F.rock(self.root, "rk%d" % self.k, p["mass"], (c.x, c.y, hh / 2), (ln, 1.7, hh), 70 + self.k, amp=0.28, cell=0.5,
                       top=self.cfg["top"], flat_top=True, rot_z=math.atan2(d.y, d.x), moss_low=(p["moss"], 0.45),
                       col=True, corner=0.12, big=0.3, strata=0.05)
            # dip döküntüsü
            for k in range(int(L / 2.5)):
                q = face[i].lerp(face[i + 1], rnd.uniform(0.05, 0.95)) - n * rnd.uniform(0.3, 0.9)
                s = rnd.uniform(0.35, 0.7)
                self.k += 1
                F.rock(self.root, "tal%d" % self.k, p["mass"], (q.x, q.y, s * 0.35), (s, s * 0.9, s * 0.7), 200 + self.k,
                       amp=0.08, cell=0.25, rot_z=rnd.uniform(0, 3), top=p["moss"], col=False, corner=0.3, big=0.0)

    def dress_wood_pile(self, face, topf, inner, h):
        G, p, rnd = self.G, self.p, self.rnd
        for i in range(len(face) - 1):
            n, d = left(face[i], face[i + 1])
            L = (face[i + 1] - face[i]).length
            nl = int(L / 0.27)
            for k in range(nl):
                q = face[i] + d * (L * (k + 0.5) / nl) + n * 0.14
                top = h + 0.22 + rnd.uniform(-0.08, 0.08)
                r = rnd.uniform(0.12, 0.145)
                G.cyl(p["pile"], (q.x, q.y, (top - 0.1) / 2), r, top + 0.1, segs=8)
                G.cyl(p["wood_lt"], (q.x, q.y, top + 0.015), r * 0.92, 0.03, segs=8, smooth=False)   # kesik uç
            for zz in (h * 0.3, h * 0.78):
                a = face[i] - n * 0.08; b = face[i + 1] - n * 0.08
                G.seg_box(p["wood_dk"], V((a.x, a.y, zz)), V((b.x, b.y, zz)), 0.14, 0.2)
                for k in range(max(1, int(L / 1.6))):
                    q = face[i].lerp(face[i + 1], (k + 0.5) / max(1, int(L / 1.6))) - n * 0.16
                    G.cyl(p["iron"], (q.x, q.y, zz), 0.045, 0.05, segs=6, rot=(math.pi / 2, 0, math.atan2(n.y, n.x) + math.pi / 2), smooth=False)
            # üst kenar: toprak şeridi (dolgu kenarı ezik)
            a = face[i] + n * 0.3; b = face[i + 1] + n * 0.3
            F.para(G, p["earth"], a, b, 0.3, h - 0.05, h + 0.06)

    def dress_sandstone(self, face, topf, inner, h):
        G, p, rnd = self.G, self.p, self.rnd
        G.tube(p["mass"], [V((q.x, q.y, h - 0.06)) for q in F.offset_poly(face, self.cfg["bat"] * h + 0.12)], 0.2, segs=10)
        for i in range(len(face) - 1):
            n, d = left(face[i], face[i + 1])
            L = (face[i + 1] - face[i]).length
            # yarım silindir payanda (her 4 m)
            for k in range(max(1, int(round(L / 4.0)))):
                if self.form == "curved" and i % 4 != 2:
                    break
                tt = (k + 0.5) / max(1, int(round(L / 4.0)))
                q = face[i].lerp(face[i + 1], tt)
                G.cyl(p["mass"], (q.x, q.y, h / 2 - 0.1), 0.5, h - 0.2, segs=14, r2=0.32)
                G.sphere(p["mass"], (q.x + n.x * 0.12, q.y + n.y * 0.12, h - 0.2), 0.36, segs=12, rings=6, scale=(1, 1, 0.6))
            # ahşap çörten + leke
            for k in range(max(1, int(L / 3.0))):
                if self.form == "curved" and i % 3 != 1:
                    break
                tt = (k + 0.25) / max(1, int(L / 3.0)) if L > 3 else 0.5
                q = face[i].lerp(face[i + 1], tt) + n * (self.cfg["bat"] * (h - 0.45))
                G.obox(p["wood"], (q.x - n.x * 0.3, q.y - n.y * 0.3, h - 0.45), n, d, (0.8, 0.16, 0.1))
                G.obox(p["wood"], (q.x - n.x * 0.3 + d.x * 0.07, q.y - n.y * 0.3 + d.y * 0.07, h - 0.39), n, d, (0.8, 0.03, 0.1))
                G.obox(p["wood"], (q.x - n.x * 0.3 - d.x * 0.07, q.y - n.y * 0.3 - d.y * 0.07, h - 0.39), n, d, (0.8, 0.03, 0.1))
                for zz0 in (0.3,):
                    a = q - d * 0.15 - n * 0.01; b = q + d * 0.15 - n * 0.01
                    F.para(G, p["dark"], a, b, 0.02, zz0 + self.cfg["bat"] * 0.0, h - 0.5)

    def dress_concrete(self, face, topf, inner, h):
        G, p, rnd = self.G, self.p, self.rnd
        for i in range(len(face) - 1):
            n, d = left(face[i], face[i + 1])
            L = (face[i + 1] - face[i]).length
            # başlık kirişi
            a = face[i] - n * 0.08; b = face[i + 1] - n * 0.08
            F.para(G, p["dark"], a, b, 0.75, h - 0.05, h + 0.2, off=0.37)
            # kalıp derzleri
            if self.form != "curved" or i % 3 == 0:
                for k in range(int(L / 2.0) + 1):
                    q = face[i] + d * min(L, k * 2.0) - n * 0.01
                    F.para(G, p["dark"], q - d * 0.02, q + d * 0.02, 0.02, 0.0, h - 0.05)
            for zz in [h * j / max(1, int(h / 1.0)) for j in range(1, max(1, int(h / 1.0)))]:
                F.para(G, p["dark"], face[i] - n * 0.01, face[i + 1] - n * 0.01, 0.02, zz - 0.015, zz + 0.015)
            # bağ çubuğu delikleri
            for k in range(int(L / 1.0)):
                for zz in [0.5 + j for j in range(int(h))]:
                    q = face[i] + d * (k + 0.5) - n * 0.01
                    G.cyl(p["dark"], (q.x, q.y, zz), 0.03, 0.03, segs=6, rot=(math.pi / 2, 0, math.atan2(n.y, n.x) + math.pi / 2), smooth=False)
            # yağmur lekeleri (başlıktan aşağı)
            F.stains(G, p, face[i], face[i + 1], -n, h - 0.05, rnd.randint(0, 99), n=max(1, int(L / 1.3)), z0=0.6,
                     m=K.mat("M_x_stain_conc", (0.50, 0.52, 0.52), rough=0.6))
        # iniş borusu (yolun ortası)
        mi = len(face) // 2 - (1 if len(face) % 2 == 0 else 0)
        a, b = face[mi], face[mi + 1]
        n, d = left(a, b)
        q = a.lerp(b, 0.5 if len(face) == 2 else 0.0) - n * 0.16
        G.cyl(p["rail"], (q.x, q.y, (h + 0.1) / 2 + 0.15), 0.1, h - 0.1, segs=10)
        G.tube(p["rail"], [V((q.x, q.y, 0.3)), V((q.x - n.x * 0.15, q.y - n.y * 0.15, 0.12)), V((q.x - n.x * 0.45, q.y - n.y * 0.45, 0.1))], 0.1, segs=10)
        G.tube(p["rail"], [V((q.x, q.y, h - 0.1)), V((q.x + n.x * 0.1, q.y + n.y * 0.1, h + 0.05)), V((q.x + n.x * 0.25, q.y + n.y * 0.25, h + 0.06))], 0.1, segs=10)
        for zz in (1.0, h - 0.6) if h > 2 else (1.0,):
            G.box(p["iron"], (q.x + n.x * 0.08, q.y + n.y * 0.08, zz), (0.24 * abs(d.x) + 0.18 * abs(n.x), 0.24 * abs(d.y) + 0.18 * abs(n.y), 0.06))
        F.para(G, p["rust"], V((q.x, q.y, 0)) - d * 0.18 + n * 0.15, V((q.x, q.y, 0)) + d * 0.18 + n * 0.15, 0.02, 0.0, 0.6)
        Gm = self.G
        for k in range(3):
            c = V((q.x, q.y, 0)) - n * (0.5 + 0.25 * k)
            Gm.sphere(K.mat("M_water_puddle", (0.30, 0.36, 0.40), rough=0.08), (c.x, c.y, 0.0), 1.0, segs=10, rings=3, scale=(0.45 - 0.1 * k, 0.35, 0.02))

    # ------------------------------------------------------------ dolgu + üst yüz
    def fill(self, poly, h):
        G, p = self.G, self.p
        G.prism(p["earth"], [(q.x, q.y) for q in poly], 0.0, h - 0.1, col=True)
        G.prism(self.cfg["top"], [(q.x, q.y) for q in poly], h - 0.1, h, col=True)

    def fill_band(self, pts, d0, d1, h):
        a = F.offset_poly(pts, d0); b = F.offset_poly(pts, d1)
        for i in range(len(pts) - 1):
            self.fill([a[i], a[i + 1], b[i + 1], b[i]], h)

    def rail(self, pts, tag, h):
        kind = {"stone_masonry": "stone", "rock": "wood", "wood_pile": "wood", "sandstone": "adobe", "concrete": "pipe"}[self.mat]
        z = h + (0.24 if self.mat == "stone_masonry" else 0.2 if self.mat == "concrete" else 0.0)
        pts = [V((q.x, q.y, z)) for q in pts]
        F.rail(self.G, self.root, self.p, pts, tag, h=0.95 if kind == "adobe" else 1.05, kind=kind)

    # ------------------------------------------------------------ biçimler
    def build(self):
        h = self.h
        pts = self.path()
        ins = self.cfg["ins"]
        if self.form != "slot":
            self.wall(pts, h)
            self.fill_band(pts, self.cfg["t"] - 0.02, 3.0, h)
            self.rail(F.offset_poly(pts, ins), "top", h)
        else:
            xa, xb = 3.0, 5.0
            n = 12 if h <= 2 else 24
            run = n * T + (4 * T if n > 12 else 0.0)
            D = run + 1.5
            self.wall([V((0, 0, 0)), V((xa, 0, 0))], h)
            self.wall([V((xb, 0, 0)), V((8, 0, 0))], h)
            t = self.cfg["t"]
            self.wall([V((xa, 0, 0)), V((xa, run, 0))], h)         # yarığın sol yanı (dolgu -X'te) [yüz +X]
            self.wall([V((xb, run, 0)), V((xb, 0, 0))], h)          # sağ yanı
            # dolgu: iki yan blok + yarığın üst ucu
            self.fill([V((0, t)), V((xa - t, t)), V((xa - t, D)), V((0, D))], h)
            self.fill([V((xb + t, t)), V((8, t)), V((8, D)), V((xb + t, D))], h)
            self.fill([V((xa - t - 0.01, run)), V((xb + t + 0.01, run)), V((xb + t + 0.01, D)), V((xa - t - 0.01, D))], h)
            self.slot_stair(xa, xb, n, h)
            self.rail([V((0, ins)), V((xa - ins, ins)), V((xa - ins, run - 0.1))], "tl", h)
            self.rail([V((xb + ins, run - 0.1)), V((xb + ins, ins)), V((8, ins))], "tr", h)
        views = ((35, 22), (-140, 20), (10, 60))
        if self.GC.parts:
            F.flush_colonly(self.GC)
        F.finish(self.root, None, self.name, views=views, gs=(self.G,))
        return

    def slot_stair(self, xa, xb, n, h):
        G, p = self.G, self.p
        cx = (xa + xb) / 2
        w = xb - xa
        y = 0.0; z = 0.0
        step_m = {"stone_masonry": p["step"], "rock": K.mat("M_rock_carved", (0.66, 0.57, 0.48), rough=0.9),
                  "wood_pile": p["wood_dk"], "sandstone": p["step"], "concrete": p["step"]}[self.mat]
        fill_m = {"stone_masonry": p["mass"], "rock": self.p["mass"], "wood_pile": p["earth"], "sandstone": p["mass"],
                  "concrete": p["mass"]}[self.mat]
        segs = [(0, n)] if n == 12 else [(0, 12), (12, 24)]
        for si, (i0, i1) in enumerate(segs):
            y0, z0 = y, z
            for i in range(i0, i1):
                zt = z + R
                if self.mat == "wood_pile":
                    # toprak basamak + kütük rıht (orman merdiveni)
                    G.box(p["earth"], (cx, y + T / 2, zt / 2 - 0.02), (w - 0.02, T, zt - 0.04))
                    G.cyl(p["pile"], (cx, y + 0.08, zt - 0.08), 0.09, w - 0.04, segs=8, axis='X')
                    for sx in (-1, 1):
                        G.cyl(p["pile"], (cx + sx * (w / 2 - 0.25), y + 0.2, zt - 0.1), 0.04, 0.3, segs=6)
                else:
                    G.box(fill_m, (cx, y + T / 2, (zt - 0.08) / 2), (w - 0.02, T, zt - 0.08))
                    G.box(step_m, (cx, y + T / 2 - 0.02, zt - 0.05), (w - 0.04, T + 0.04, 0.1))
                y += T; z = zt
            F.col_slab(self.root, "ramp%d" % si, [(xa, y0, z0), (xb, y0, z0), (xb, y, z), (xa, y, z)], base=0.0)
            if si == 0 and len(segs) > 1:
                G.box(fill_m, (cx, y + 2 * T, (z - 0.08) / 2), (w - 0.02, 4 * T, z - 0.08))
                G.box(step_m if self.mat != "wood_pile" else p["earth"], (cx, y + 2 * T, z - 0.05), (w - 0.04, 4 * T, 0.1))
                F.col_box(self.root, "land", (cx, y + 2 * T, z / 2), (w, 4 * T, z))
                y += 4 * T


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
todo = []
for m in MATS:
    for f in FORMS:
        for h in HS:
            nm = "%s_%s_%d" % (m, f, h)
            if not args or nm in args or m in args or f in args or ("%s_%s" % (m, f)) in args:
                todo.append((m, f, h))
for m, f, h in todo:
    Ter(m, f, h).build()

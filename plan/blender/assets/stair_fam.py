"""Ortak merdiven ailesi (10_ASSET_LISTESI §K): 5 malzeme x 5 biçim -> stair_<mat>_<form> (25 glb).
Malzeme: stone (Konoha/Kiri gri granit, taş korkuluk), wood (orman köyleri, ahşap korkuluk, taş ayak), carved_rock (Iwa
oyma kaya, demir kazıklı halat korkuluk), metal (Ame çelik ızgara, boru korkuluk, beton ayak), sandstone (Suna kumtaşı
basamak + kerpiç kütle, yuvarlak başlıklı kerpiç korkuluk duvarı).
Ölçü: rıht 1/6 m = 0,167 (≤ 0,17), basış 0,34 (≥ 0,32), yürüme genişliği 2,0 m; en çok 12 rıhtta sahanlık (plan §1).
Taş / kumtaşı / oyma: dolu kütle, korkuluk kütle kenarında (yapı genişliği 2,6 m, net 2,0). Ahşap / metal: açık kiriş, ayaklar.

SNAP (orijin = alt basamağın ön kenarı ortası, zemin z=0; çıkış +Y):
- straight   : 3,0 m yükselir; 9 rıht + 1,36 m sahanlık + 9 rıht. Alt kenar y=0 (z 0), üst kenar y=7,48 (z 3,0).
               Ayak izi x ±1,3 (taş/kumtaşı) / ±1,1, y 0..7,48. Üst kenar = landing modülünün -Y kenarı.
- landing    : 3 x 3 m düz sahanlık, üst yüz z=3,0. Orijin = -Y kenar ortası (zemin); x ±1,5, y 0..3. Girişler -Y ve +X,
               korkuluk -X ve +Y kenarında. straight'in üst ucuna (y 7,48) tam oturur.
- switchback : 6,0 m; iki şerit. Şerit 1 (x=0) +Y yönünde straight ile aynı (z 0->3, y 0..7,48); dönüş sahanlığı
               y 7,48..9,48 (z 3); şerit 2 (x=+S, S=2,6 taş/kumtaşı, 2,2 diğer) -Y yönünde z 3->6, y 7,48->0; üst çıkış sahanlığı
               y -2..0 (z 6), +X yönüne çıkılır (üst kat kenarı x = S+1,0 (+0,3)). Şerit 2 dış yanı yar duvarına dayanır.
- cleft      : 3,0 m; straight ile aynı kol, iki yanında kaya (yarık 2,0 m + 0,35 boşluk, kaya 4,2 m yüksek, y -0,4..9,5),
               üstte sıkışmış kaya bloğu; üst çıkış döşemesi y 7,48..9,5 (z 3). Ön kaya yüzü y≈0.
- spiral     : 8,0 m; direk ekseni orijin (z 0), direk r 0,9, basamak r 0,9..2,9 (yürüme çizgisi r 1,9, basış 0,34);
               4 x 12 rıht, aralarda 0,8 rad sahanlık; saat tersine. Giriş: θ=0 (x 0,9..2,9, y=0) +Y yönüne.
               Çıkış: θ=630° (y -2,9..-0,9) üst platform x 0..3,4, z 8,0, +X yönüne (üst kat kenarı x=3,4).
Çarpışma: her kol altında kesintisiz rampa (-colonly; dolu kütlede zemine kadar kama), sahanlıklar kutu, korkuluklar ince katı,
kaya / kütle kendi şekli (-col). Görüntüdeki üst kat kütlesi yalnız bağlam (glb'ye girmez).
Kullanım: blender -b --python stair_fam.py -- [stone_straight wood_spiral ...]  (boş = 25'in hepsi)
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

R, T, W = F.R_STD, F.T_STD, 2.0
NH = 9                      # yarım kol rıht sayısı (3 m = 18 rıht)
LAND = 4 * T                # 1,36 m ara sahanlık
RUN = 2 * NH * T + LAND     # 7,48
MATS = ["stone", "wood", "carved_rock", "metal", "sandstone"]
FORMS = ["straight", "landing", "switchback", "cleft", "spiral"]
UP = V((0, 0, 1))


class S:
    def __init__(self, kind, form):
        self.kind, self.form = kind, form
        self.name = "stair_%s_%s" % (kind, form)
        K.reset()
        self.root = K.root(self.name)
        self.G = BK.Geo(self.root)
        self.p = F.pal(kind)
        self.solid = kind in ("stone", "sandstone", "carved_rock")
        self.e = 0.3 if kind in ("stone", "sandstone") else 0.0
        self.rnd = random.Random(hash(self.name) % 1000)
        self.nc = 0
        self.ctx = None

    def cname(self, t):
        self.nc += 1
        return "%s_%d" % (t, self.nc)

    # ------------------------------------------------------------ kol
    def flight(self, p0, d, n, base=0.0):
        G, p = self.G, self.p
        p0 = V(p0); d = V(d).normalized(); s = V((-d.y, d.x, 0))
        Wm = W + 2 * self.e
        k = self.kind
        for i in range(n):
            zt = p0.z + R * (i + 1)
            c = p0 + d * (T * (i + 0.5))
            if self.solid:
                h = zt - 0.08 - base
                G.obox(p["mass"], (c.x, c.y, base + h / 2), d, s, (T, Wm, h))
                if k == "carved_rock":
                    j = self.rnd
                    G.box(p["step"] if i % 3 else p["dark"], (c.x - d.x * 0.015, c.y - d.y * 0.015, zt - 0.06),
                          (abs(d.x) * (T + 0.05) + abs(s.x) * (W + j.uniform(-0.15, 0.1)),
                           abs(d.y) * (T + 0.05) + abs(s.y) * (W + j.uniform(-0.15, 0.1)), 0.12 + j.uniform(0, 0.02)),
                          rot=(0, 0, j.uniform(-0.03, 0.03)))
                else:
                    G.obox(p["step"], (c.x - d.x * 0.02, c.y - d.y * 0.02, zt - 0.05), d, s, (T + 0.04, W - 0.02, 0.1))
            elif k == "wood":
                G.obox(p["wood_lt"], (c.x - d.x * 0.01, c.y - d.y * 0.01, zt - 0.03), d, s, (T + 0.03, W - 0.02, 0.06))
                f = c - d * (T / 2 - 0.03)
                G.obox(p["wood_dk"], (f.x, f.y, zt - 0.06 - (R - 0.06) / 2), d, s, (0.025, W - 0.22, R - 0.06))
            elif k == "metal":
                G.obox(p["step"], (c.x, c.y, zt - 0.025), d, s, (T - 0.01, W, 0.05))
                f = c - d * (T / 2 - 0.03)
                G.obox(p["dark"], (f.x, f.y, zt - 0.03), d, s, (0.06, W, 0.06))
                for u in (-0.5, 0.0, 0.5):     # ızgara alt lamaları
                    q = c + s * u
                    G.obox(p["dark"], (q.x, q.y, zt - 0.08), d, s, (T - 0.02, 0.03, 0.06))
        pe = p0 + d * (n * T) + UP * (n * R)
        if not self.solid:
            m = p["wood"] if k == "wood" else p["mass"]
            for sg in (-1, 1):
                o = s * sg * (W / 2 + (0.05 if k == "wood" else 0.07))
                a = p0 + o + UP * (R - 0.16)
                b = pe + o + UP * (-0.16)
                a2 = a - d * 0.05; b2 = b + d * 0.02
                G.seg_box(m, a2, b2, 0.09 if k == "wood" else 0.1, 0.34 if k == "wood" else 0.3, up=(0, 0, 1))
        # rampa çarpışması
        hw = W / 2 + self.e
        cs = [p0 - s * hw, p0 + s * hw, pe + s * hw, pe - s * hw]
        F.col_slab(self.root, self.cname("ramp"), [tuple(q) for q in cs], thick=0.35, base=(base if self.solid else None))
        return pe

    # ------------------------------------------------------------ düz sahanlık (merkez, d yönü uzunluk)
    def platform(self, c, d, ln, wd, z, base=0.0, posts=True, brace=True):
        G, p = self.G, self.p
        c = V((c[0], c[1], 0)); d = V(d).normalized(); s = V((-d.y, d.x, 0))
        k = self.kind
        if self.solid:
            h = z - 0.08 - base
            G.obox(p["mass"], (c.x, c.y, base + h / 2), d, s, (ln, wd + 2 * self.e, h))
            if k == "carved_rock":
                G.obox(p["step"], (c.x, c.y, z - 0.06), d, s, (ln - 0.04, wd - 0.04, 0.12))
            else:
                # sahanlık döşemesi: 2 x n taş plaka
                nn = max(1, int(round(ln / 0.9)))
                for i in range(nn):
                    for j in (-1, 1):
                        q = c + d * (-ln / 2 + ln * (i + 0.5) / nn) + s * (j * wd / 4)
                        G.obox(p["step"], (q.x, q.y, z - 0.05), d, s, (ln / nn - 0.03, wd / 2 - 0.03, 0.1))
        elif k == "wood":
            nb = int(wd / 0.22)
            for i in range(nb):
                q = c + s * (-wd / 2 + wd * (i + 0.5) / nb)
                G.obox(p["wood_lt"], (q.x, q.y, z - 0.03), d, s, (ln, wd / nb - 0.02, 0.06))
            for j in (-1, 1):
                q = c + s * (j * (wd / 2 - 0.1))
                G.obox(p["wood"], (q.x, q.y, z - 0.18), d, s, (ln, 0.14, 0.24))
            for j in (-1, 1):
                q = c + d * (j * (ln / 2 - 0.1))
                G.obox(p["wood"], (q.x, q.y, z - 0.18), d, s, (0.14, wd, 0.24))
        elif k == "metal":
            G.obox(p["step"], (c.x, c.y, z - 0.03), d, s, (ln, wd, 0.06))
            for j in (-1, 1):
                q = c + s * (j * (wd / 2 + 0.05))
                G.obox(p["dark"], (q.x, q.y, z - 0.15), d, s, (ln + 0.1, 0.1, 0.3))
                q = c + d * (j * (ln / 2 + 0.05))
                G.obox(p["dark"], (q.x, q.y, z - 0.15), d, s, (0.1, wd + 0.1, 0.3))
        if not self.solid and posts and z - base > 0.4:
            pts = [c + d * (i * (ln / 2 - 0.12)) + s * (j * (wd / 2 - 0.12)) for i in (-1, 1) for j in (-1, 1)]
            self.posts(pts, z - 0.3, base, brace=brace, d=d)
        F.col_box(self.root, self.cname("land"), (c.x, c.y, (z + base) / 2 if self.solid else z - 0.15),
                  (abs(d.x) * ln + abs(s.x) * (wd + 2 * self.e), abs(d.y) * ln + abs(s.y) * (wd + 2 * self.e),
                   (z - base) if self.solid else 0.3))

    def posts(self, pts, ztop, base, brace=True, d=None):
        G, p = self.G, self.p
        for q in pts:
            h = ztop - base
            if self.kind == "wood":
                G.box(p["wood"], (q.x, q.y, base + h / 2), (0.18, 0.18, h), col=True)
                G.box(p["stone"], (q.x, q.y, base + 0.12), (0.36, 0.36, 0.3), col=True)
            else:
                G.cyl(p["mass"], (q.x, q.y, base + h / 2), 0.08, h, segs=10, col=True)
                G.box(p["conc"], (q.x, q.y, base + 0.12), (0.4, 0.4, 0.3), col=True)
        if brace and len(pts) == 4 and ztop - base > 1.6:
            m = p["wood"] if self.kind == "wood" else p["dark"]
            for a, b in ((0, 2), (1, 3)):
                A, B = pts[a], pts[b]
                G.seg_box(m, V((A.x, A.y, base + 0.4)), V((B.x, B.y, ztop - 0.2)), 0.08, 0.08, up=(0, 0, 1))

    # ------------------------------------------------------------ korkuluk yan çizgileri
    def side(self, sg):
        return W / 2 + self.e / 2 if self.e else W / 2 - 0.07

    def rail(self, pts, tag, kind=None, h=None):
        if h is None:
            h = 0.95 if (kind or self.p["rail_kind"]) == "adobe" else 1.05
        F.rail(self.G, self.root, self.p, pts, tag, h=h, kind=kind)

    def ctx_block(self, c, s, top=True):
        if self.ctx is None:
            self.ctx = PH.ctx_root(self.name)
        m = K.mat("_ctx_earth", (0.55, 0.47, 0.36))
        g = K.mat("_ctx_grass", (0.44, 0.58, 0.30))
        K.box(self.ctx, "ctxb_%d" % self.nc, c, s, m)
        if top:
            K.box(self.ctx, "ctxg_%d" % self.nc, (c[0], c[1], c[2] + s[2] / 2 + 0.03), (s[0] + 0.02, s[1] + 0.02, 0.06), g)
        self.nc += 1

    # ------------------------------------------------------------ biçimler
    def straight_run(self, x0, y0, z0, dy=1, base=0.0, rails=(True, True), cheeks=True):
        """3 m'lik düz kol (9 + sahanlık + 9) +Y (dy=1) ya da -Y yönünde. Döndürür: üst uç y."""
        d = V((0, dy, 0))
        if self.kind == "carved_rock" and cheeks:     # kayadan oyulmuş: iki yanda eğimi izleyen kaya yanak
            for sg in (-1, 1):
                zs, ze = z0 + 0.55, z0 + 2 * NH * R + 0.45
                top = (zs + ze) / 2
                F.rock(self.root, self.cname("cheek"), self.p["mass"], (x0 + sg * (W / 2 + 0.5), y0 + dy * RUN / 2, (top + base) / 2),
                       (1.0, RUN + 0.3, top - base), 40 + self.nc, amp=0.16, cell=0.62, top=self.p["moss"],
                       sides={"x-", "x+", "y-", "y+"} - {"x+" if sg < 0 else "x-"}, shear_y=dy * (ze - zs) / RUN,
                       moss_low=(self.p["moss"], 0.35), big=0.15)
        p1 = self.flight((x0, y0, z0), d, NH, base)
        yl0 = p1.y
        self.platform((x0, yl0 + dy * LAND / 2), d, LAND, W, p1.z, base, posts=True, brace=False)
        p2 = self.flight((x0, yl0 + dy * LAND, p1.z), d, NH, base)
        return p2

    def rail_line(self, x, y0, z0, dy, tag, extra_end=0.0):
        """düz kol boyunca korkuluk taban noktaları (basamak burnu çizgisi)."""
        h0 = R
        pts = [V((x, y0 + dy * 0.15, z0 + h0)),
               V((x, y0 + dy * NH * T, z0 + NH * R + 0.02)),
               V((x, y0 + dy * (NH * T + LAND), z0 + NH * R + 0.02)),
               V((x, y0 + dy * (RUN - 0.1), z0 + 2 * NH * R + 0.02))]
        if extra_end:
            pts.append(V((x, y0 + dy * (RUN + extra_end), z0 + 2 * NH * R + 0.02)))
        return pts

    def build_straight(self):
        self.straight_run(0, 0, 0)
        o = self.side(1)
        for sg in (-1, 1):
            self.rail(self.rail_line(sg * o, 0, 0, 1, "r%d" % sg), "r%d" % sg)
        self.newels(0, 0, 1)
        self.ctx_block((0, RUN + 3.0, 1.5), (8.0, 6.0, 3.0))
        self.base_detail([(V((-1.0 - self.e, 0, 0)), V((-1.0 - self.e, RUN, 0)), (-1, 0, 0)),
                          (V((1.0 + self.e, 0, 0)), V((1.0 + self.e, RUN, 0)), (1, 0, 0))])

    def newels(self, x, y0, dy):
        """kol başı dikmeleri (taş: kapaklı kalın ayak; kumtaşı: yuvarlak başlıklı kerpiç dikme)."""
        G, p = self.G, self.p
        if self.kind == "stone":
            for sg in (-1, 1):
                q = V((x + sg * self.side(1), y0 + dy * 0.2, 0))
                G.box(p["mass"], (q.x, q.y, 0.65), (0.34, 0.34, 1.3), col=True)
                G.box(p["dark"], (q.x, q.y, 1.34), (0.42, 0.42, 0.1))
                G.cyl(p["dark"], (q.x, q.y, 1.45), 0.16, 0.14, segs=8, r2=0.05, smooth=False)
        elif self.kind == "sandstone":
            for sg in (-1, 1):
                q = V((x + sg * self.side(1), y0 + dy * 0.2, 0))
                G.cyl(p["mass"], (q.x, q.y, 0.6), 0.24, 1.2, segs=12, col=True)
                G.sphere(p["mass"], (q.x, q.y, 1.22), 0.25, segs=12, rings=6, scale=(1, 1, 0.6))

    def base_detail(self, runs):
        """dolu kütlede dip yosunu + ıslak bant (taş / oyma), kumtaşında kum birikintisi."""
        G, p = self.G, self.p
        if self.kind in ("stone", "carved_rock"):
            for a, b, n in runs:
                F.moss_base(G, p, a, b, self.rnd.randint(0, 999), n, density=1.2)
                F.wet_band(G, p, a, b, n, h=0.3)
        elif self.kind == "sandstone":
            for a, b, n in runs:     # dipte rüzgâr / kum aşınması: koyu okr bant
                F.para(G, p["dark"], a + V(n) * 0.02, b + V(n) * 0.02, 0.04, 0.0, 0.45)

    def build_landing(self):
        z = 3.0
        if self.kind == "carved_rock":     # kaya topuzunun düzlenmiş tepesi
            F.rock(self.root, "lrock", self.p["mass"], (0, 1.5, 1.45), (3.2, 3.2, 2.9), 11, amp=0.2, cell=0.5,
                   flat_top=True, moss_low=(self.p["moss"], 0.5), corner=0.1)
            self.G.box(self.p["step"], (0, 1.5, z - 0.2), (2.9, 2.9, 0.4))
            F.col_box(self.root, "land", (0, 1.5, z / 2), (3.0, 3.0, z))
            o = 1.43
            self.rail([V((-o, 0.1, z)), V((-o, 2.93, z)), V((1.4, 2.93, z))], "lr")
            return
        self.platform((0, 1.5), (0, 1, 0), 3.0, 3.0 if not self.e else 3.0 - 2 * self.e, z, 0.0, posts=True)
        o = 1.5 - (self.e / 2 if self.e else 0.07)
        pts = [V((-o, 0.1, z)), V((-o, 3.0 - (self.e / 2 if self.e else 0.07), z)), V((1.4, 3.0 - (self.e / 2 if self.e else 0.07), z))]
        self.rail(pts, "lr")
        if self.kind in ("stone", "carved_rock", "sandstone"):
            self.base_detail([(V((-1.5, 0, 0)), V((-1.5, 3, 0)), (-1, 0, 0)), (V((-1.5, 3, 0)), V((1.5, 3, 0)), (0, 1, 0)),
                              (V((-1.5, 0, 0)), V((1.5, 0, 0)), (0, -1, 0))])


    def build_switchback(self):
        Sx = W + max(2 * self.e, 0.2)
        self.lane_x = Sx
        # şerit 1
        self.straight_run(0, 0, 0)
        # dönüş sahanlığı
        TL = 2.0
        self.platform((Sx / 2, RUN + TL / 2), (1, 0, 0), Sx + W, TL, 3.0, 0.0, posts=True)
        # şerit 2: -Y, z 3 -> 6
        self.straight_run(Sx, RUN, 3.0, dy=-1)
        # üst çıkış sahanlığı
        self.platform((Sx, -1.0), (0, 1, 0), 2.0, W, 6.0, 0.0, posts=True)
        # şerit 2 altı: ahşap / metal ayaklar (her 3,7 m)
        if not self.solid:
            for yy in (0.2, 3.06, 4.42, 7.3):
                zz = 3.0 + (RUN - yy) / RUN * 3.0
                self.posts([V((Sx - W / 2 + 0.1, yy, 0)), V((Sx + W / 2 - 0.1, yy, 0))], min(6.0, zz) - 0.45, 0.0, brace=False)
            for yy in (3.06,):
                self.posts([V((-W / 2 + 0.1, yy, 0)), V((W / 2 - 0.1, yy, 0))], 1.2, 0.0, brace=False)
        o = self.side(1)
        # dış korkuluk (şerit 1 dış), dönüş sahanlığı uzak kenar, şerit 2 iç kenar (şerit 1'e düşme), çıkış sahanlığı
        r1 = self.rail_line(-o, 0, 0, 1, "a")
        r1.append(V((-o, RUN + 2.0 - (self.e / 2 if self.e else 0.07), 3.02)))
        r1.append(V((Sx + W / 2 + self.e - 0.1, RUN + 2.0 - (self.e / 2 if self.e else 0.07), 3.02)))
        self.rail(r1, "a")
        r2 = self.rail_line(Sx - o, RUN, 3.0, -1, "b", extra_end=1.9)
        r2.append(V((Sx + W / 2 + self.e - 0.1, -2.0 + (self.e / 2 if self.e else 0.07), 6.02)))
        self.rail(r2, "b")
        self.newels(0, 0, 1)
        if self.kind == "carved_rock":     # açıkta kalan kütle uçları kaya
            F.rock(self.root, "endA", self.p["mass"], (Sx, -2.4, 2.9), (W + 0.7, 0.9, 5.8), 51, amp=0.16, cell=0.6,
                   sides={"x-", "x+", "y-"}, top=self.p["moss"], moss_low=(self.p["moss"], 0.4))
            F.rock(self.root, "endB", self.p["mass"], (Sx / 2, RUN + 2.4, 1.4), (Sx + W + 0.7, 0.9, 2.8), 52, amp=0.16, cell=0.6,
                   sides={"x-", "x+", "y+"}, top=self.p["moss"], moss_low=(self.p["moss"], 0.4))
        # bağlam: şerit 2'nin dayandığı yar + üst kat
        xw = Sx + W / 2 + self.e
        self.ctx_block((xw + 4.0, 3.5, 3.0), (8.0, 15.0, 6.0))
        self.base_detail([(V((-1.0 - self.e, 0, 0)), V((-1.0 - self.e, RUN + 2.0, 0)), (-1, 0, 0)),
                          (V((-1.0 - self.e, RUN + 2.0, 0)), V((xw, RUN + 2.0, 0)), (0, 1, 0))])

    def build_cleft(self):
        self.straight_run(0, 0, 0, cheeks=False)
        p = self.p
        gap = W / 2 + self.e + 0.35
        rk = p["rock"] if self.kind != "carved_rock" else p["mass"]
        top = p["grass"] if self.kind not in ("sandstone",) else K.mat("M_sand_top", (0.88, 0.74, 0.52))
        strata = 0.10 if self.kind in ("sandstone", "carved_rock") else 0.0
        for sg in (-1, 1):
            F.rock(self.root, "wall%d" % sg, rk, (sg * (gap + 2.0), 4.55, 2.1), (4.0, 9.9, 4.2), 3 + sg, amp=0.32, cell=0.55,
                   top=top, strata=strata, sides={"x+" if sg < 0 else "x-", "y-", "y+", "x-" if sg < 0 else "x+"},
                   moss_low=(p["moss"], 0.5) if self.kind != "sandstone" else None)
        # üst çıkış döşemesi (yarığın tabanı) + kaya tabanı
        self.platform((0, RUN + 1.0), (0, 1, 0), 2.04, W, 3.0, 0.0, posts=False)
        if not self.solid:
            G = self.G
            G.box(rk, (0, RUN + 1.0, 1.4), (W + 0.6, 2.0, 2.8), col=True)
            G.box(rk, (0, LAND / 2 + NH * T, 0.7), (W - 0.2, LAND - 0.3, 1.4), col=True)
        # sıkışmış kaya (chockstone) yarığın tepesinde
        F.rock(self.root, "chock", rk, (0.0, 2.2, 4.9), (2 * gap + 0.8, 1.6, 1.3), 21, amp=0.25, cell=0.4,
               top=top, keep_bottom=False)
        # yarık içi: tek yan el tutamağı (oyma: duvara çakılı halat, metal: boru, ahşap: tırabzan)
        if self.kind in ("carved_rock", "metal", "wood"):
            o = W / 2 - 0.07
            self.rail(self.rail_line(o, 0, 0, 1, "h"), "h")
        self.ctx_block((0, RUN + 5.0, 1.5), (14.0, 6.0, 3.0))

    def build_spiral(self):
        G, p = self.G, self.p
        ri, ro = 0.9, 0.9 + W
        rw = (ri + ro) / 2
        dth = T / rw
        land = 0.8
        # açı -> kot (rampa) ve basamak listesi
        segs = []      # (θ0, θ1, z0, z1, kind)
        th, z = 0.0, 0.0
        for g in range(4):
            for i in range(12):
                segs.append((th, th + dth, z, z + R, "step"))
                th += dth; z += R
            if g < 3:
                segs.append((th, th + land, z, z, "land"))
                th += land
        th_end = th
        Z = 8.0
        def P(r, a, zz=0.0):
            return V((r * math.cos(a), r * math.sin(a), zz))
        thick = 0.32 if self.solid else 0.07
        ro_m = ro + self.e
        for (a0, a1, z0, z1, kd) in segs:
            subs = 1 if kd == "step" else 4
            for q in range(subs):
                b0 = a0 + (a1 - a0) * q / subs; b1 = a0 + (a1 - a0) * (q + 1) / subs
                zt = z1
                pts = [P(ri - 0.05, b0), P(ro_m, b0), P(ro_m, b1 + 0.01), P(ri - 0.05, b1 + 0.01)]
                if self.solid:
                    F.quad_prism(G, p["mass"], pts, [zt - 0.45] * 4, [zt - 0.08] * 4)
                    sp = [P(ri, b0 - 0.01), P(ro + 0.02, b0 - 0.01), P(ro + 0.02, b1), P(ri, b1)]
                    F.quad_prism(G, p["step"] if (self.kind != "carved_rock" or len(segs) % 3) else p["dark"], sp, [zt - 0.1] * 4, [zt] * 4)
                elif self.kind == "wood":
                    sp = [P(ri, b0), P(ro, b0), P(ro, b1 - 0.004), P(ri, b1 - 0.004)]
                    F.quad_prism(G, p["wood_lt"], sp, [zt - 0.07] * 4, [zt] * 4)
                    if kd == "step":
                        F.quad_prism(G, p["wood_dk"], [P(ri + 0.05, b0), P(ro - 0.1, b0), P(ro - 0.1, b0 + 0.06), P(ri + 0.05, b0 + 0.06)],
                                     [zt - R] * 4, [zt - 0.07] * 4)
                else:
                    sp = [P(ri, b0), P(ro, b0), P(ro, b1 - 0.004), P(ri, b1 - 0.004)]
                    F.quad_prism(G, p["step"], sp, [zt - 0.05] * 4, [zt] * 4)
                    F.quad_prism(G, p["dark"], [P(ri, b0), P(ro, b0), P(ro, b0 + 0.03), P(ri, b0 + 0.03)], [zt - 0.07] * 4, [zt] * 4)
                    # kama altı kol (direkten çıkan konsol)
                    am = (b0 + b1) / 2
                    G.seg_box(p["dark"], P(ri, am, zt - 0.08), P(ro, am, zt - 0.08), 0.06, 0.12)
        # rampa / helis çarpışması + dış kenar çizgisi
        def zr(a):
            for (a0, a1, z0, z1, kd) in segs:
                if a0 - 1e-6 <= a <= a1 + 1e-6:
                    return z0 + (z1 - z0) * (a - a0) / (a1 - a0) if kd == "step" else z0
            return Z
        n = int(th_end / 0.08)
        L, Rr, outer = [], [], []
        for i in range(n + 1):
            a = th_end * i / n
            zz = zr(a)
            L.append(tuple(P(ri, a, zz))); Rr.append(tuple(P(ro_m, a, zz)))
        F.col_strip(self.root, "helix", L, Rr, thick=0.35)
        # dış taşıyıcı (ahşap / metal): helis kiriş
        if not self.solid:
            hp = [P(ro + 0.05, th_end * i / n, zr(th_end * i / n) - 0.2) for i in range(0, n + 1, 2)]
            G.tube(p["wood"] if self.kind == "wood" else p["mass"], hp, 0.07, segs=6)
        # direk
        Ht = Z + 3.0
        if self.kind == "stone":
            G.cyl(p["mass"], (0, 0, Ht / 2), ri, Ht, segs=16, col=True)
            for zz in (0.3, Z + 2.6):
                G.cyl(p["dark"], (0, 0, zz), ri + 0.12, 0.4, segs=16)
            G.cyl(p["dark"], (0, 0, Ht + 0.35), ri + 0.4, 0.5, segs=16, r2=0.25, smooth=False)
        elif self.kind == "wood":
            G.cyl(p["wood_dk"], (0, 0, Ht / 2), ri, Ht, segs=12, col=True)
            for zz in (2.0, 5.0, 8.6):
                G.cyl(p["wood"], (0, 0, zz), ri + 0.05, 0.25, segs=12)
            G.cyl(p["stone"], (0, 0, 0.2), ri + 0.3, 0.4, segs=12, col=True)
            G.cyl(p["wood_dk"], (0, 0, Ht + 0.35), ri + 0.6, 0.6, segs=12, r2=0.15, smooth=False)
        elif self.kind == "metal":
            G.cyl(p["rail"], (0, 0, Ht / 2), ri, Ht, segs=16, col=True)
            for zz in (2.0, 4.0, 6.0, 8.0, 10.0):
                G.cyl(p["dark"], (0, 0, zz), ri + 0.04, 0.12, segs=16)
            G.cyl(p["conc"], (0, 0, 0.2), ri + 0.35, 0.4, segs=16, col=True)
            G.cyl(p["dark"], (0, 0, Ht + 0.1), ri + 0.1, 0.2, segs=16)
        elif self.kind == "sandstone":
            G.cyl(p["mass"], (0, 0, Ht / 2), ri, Ht, segs=16, col=True)
            G.sphere(p["mass"], (0, 0, Ht), ri, segs=16, rings=8, scale=(1, 1, 0.7))
            G.cyl(p["dark"], (0, 0, Ht - 0.8), ri + 0.06, 0.2, segs=16)
        else:
            F.rock(self.root, "spire", p["mass"], (0, 0, Ht / 2), (2 * ri + 0.2, 2 * ri + 0.2, Ht), 31, amp=0.18, cell=0.6,
                   taper=0.25, strata=0.06, top=p["moss"], moss_low=(p["moss"], 0.5))
        # üst çıkış platformu (θ = 630°: y -2,9..-0,9), +X'e
        yc = -(ri + ro) / 2
        px1 = 3.4
        wd = ro - ri
        self.platform((px1 / 2, yc), (1, 0, 0), px1, wd, Z, Z - 0.4, posts=False)
        if self.solid:
            for xx in (1.4, 2.8):
                G.seg_box(p["mass"], V((0.6, yc, Z - 2.0)), V((xx, yc, Z - 0.35)), 0.4, 0.4, up=(0, 1, 0))
        else:
            G.seg_box(p["wood"] if self.kind == "wood" else p["dark"], V((0.7, yc, Z - 2.2)), V((2.6, yc, Z - 0.3)), 0.14, 0.14, up=(0, 1, 0))
        # korkuluk: helis dış kenarı + platform iki yanı
        o = ro + (self.e / 2 if self.e else -0.07)
        rp = []
        m_ = int(th_end / 0.3)
        for i in range(m_ + 1):
            a = th_end * i / m_
            rp.append(P(o, a, zr(a) + (R if i else R)))
        rp[-1] = P(o, th_end, Z)
        rp.append(V((px1 - 0.1, -o, Z)))
        self.rail(rp, "sp")
        o2 = ri + (self.e / 2 if self.e else 0.07)
        self.rail([V((ri * 0.9, -o2, Z)), V((px1 - 0.1, -o2, Z))], "sp2")
        self.ctx_block((px1 + 4.0, -1.9, Z / 2), (8.0, 8.0, Z))
        if self.kind in ("stone", "carved_rock"):
            F.moss_base(G, p, V((-ri - 0.05, 0.2, 0)), V((-ri - 0.05, -0.2, 0)), 5, (-1, 0, 0), density=4)

    def build(self):
        getattr(self, "build_" + self.form)()
        views = ((35, 22), (-120, 18), (10, 62))
        if self.form == "spiral":
            views = ((25, 15), (-140, 22), (60, 60))
        elif self.form == "switchback":
            views = ((-35, 25), (-140, 20), (10, 62))
        F.finish(self.root, self.G, self.name, views=views)


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
todo = [(m, f) for m in MATS for f in FORMS if not args or ("%s_%s" % (m, f)) in args or m in args or f in args]
for m, f in todo:
    S(m, f).build()

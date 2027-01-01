"""Konoha oynanış yerleri: mezarlık, chūnin sınavı stadyumu, çiftlik + çeltik, yatırım arsası, Kage yatırım binaları
(dōjō, demirci, balık pazarı, taş ocağı), yetimhane, kervan durağı, kapı nöbetçi kulübesi.
Kaynak (refs/places, Narutopedia): cemetery.png (Konoha mezarlığı: alçak eğik üstlü taş blok mezar + yaprak arması + bakır
vazo + çiçek + tütsü tabağı, arkada kırmızı alev anıtı, alçak sıva duvar), stadium.png (sınav stadyumu: kırmızı-kahve
şişkin dış kabuk, dikey nervürler + beyaz yatay bantlar, içte yüksek gri-yeşil iç duvar, içeride ağaçlar, arkada üç
turuncu çatılı salon, ortadaki çok katlı = Kage locası), orphanage.png (yetimhane: ahşap tahta kaplama, mavi oluklu metal
çatı, üst pencere şeridi), refs/konoha_kat/Naruto_at_Konoha_Gate.png (kapı: yeşil ahşap kanat, nöbetçiler).
Ortak dil: _konoha_land_kit / _konoha_new_kit (onaylı palet, kiremit başlık, tōrō, salınım).
Kullanım: blender -b --python konoha_places.py -- <ad>
Orijin: ön giriş önü zemin z=0, ön yüz -Y. Asılı / esnek parçalar '<ad>_loop'.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import asset_kit as K
import big_kit as BK
import konoha_shop_parts as P
import _konoha_house_kit as H
import _konoha_wall_kit as W
import _konoha_new_kit as KN
import _konoha_land_kit as L
import _flora_cards as FC

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V = argv[0] if argv else "graveyard"
NAME = "konoha_" + V
UP = Vector((0, 0, 1))


def new(roof="orange"):
    ctx = KN.Ctx(NAME, roof)
    return ctx, ctx.G, ctx.p, L.mats()


# ---------------------------------------------------------------- ortak yardımcılar
def wall_run(G, p, q, ctx, a, b, H=1.8, T=0.3, ridge=None, plaster=None, pitch=None):
    """Sıvalı bahçe / avlu duvarı a->b (yatay 2B): taş taban + sıva gövde + kiremit başlık (eksen serbest)."""
    a = Vector((a[0], a[1], 0)); b = Vector((b[0], b[1], 0))
    xa = (b - a).normalized(); ya = UP.cross(xa); Ln = (b - a).length; c = (a + b) / 2
    G.obox(p["stone_dk"], c + UP * 0.2, xa, ya, (Ln, T + 0.08, 0.4), col=True)
    G.obox(plaster or p["plaster_w"], c + UP * (0.4 + (H - 0.55) / 2), xa, ya, (Ln, T, H - 0.55), col=True)
    tile_cap_vec(G, ctx.tile, ctx.rib, ridge or ctx.rib, a, b, T + 0.26, H - 0.12, 0.14, pitch=pitch)


def tile_cap_vec(G, tile, rib, ridge, a, b, width, z_eave, rise, pitch=0.17, col=True):
    a = Vector((a[0], a[1], 0)); b = Vector((b[0], b[1], 0))
    xa = (b - a).normalized(); ya = UP.cross(xa); Ln = (b - a).length
    D = width / 2
    pts = []
    for u in (0.0, Ln):
        o = a + xa * u
        pts += [o + ya * D + UP * (z_eave - 0.05), o - ya * D + UP * (z_eave - 0.05), o + ya * D + UP * z_eave, o - ya * D + UP * z_eave, o + UP * (z_eave + rise)]
    G.hull(tile, pts, col=col)
    if pitch is None:                    # uzun çevre duvarı: kiremit sırası yok (üçgen bütçesi), yalnız başlık + mahya
        G.seg_box(ridge, a + UP * (z_eave + rise + 0.03), b + UP * (z_eave + rise + 0.03), 0.12, 0.09)
        return
    n = max(2, int(Ln / pitch))
    for i in range(n):
        o = a + xa * (Ln * (i + 0.5) / n)
        for s in (-1, 1):
            G._rib(rib, o + ya * (s * 0.03) + UP * (z_eave + rise - 0.01), o + ya * (s * (D + 0.015)) + UP * (z_eave - 0.01), pitch * 0.72, 0.045)
    G.seg_box(ridge, a + UP * (z_eave + rise + 0.03), b + UP * (z_eave + rise + 0.03), 0.12, 0.09)


def roofed_gate(G, p, ctx, cx, cy, GW=1.5, H=2.3, ridge=None, open_deg=70, doors=True, axis_y=False):
    """Kiremit çatılı ahşap kapı (konoha_garden_wall_gate ile aynı dil), X boyunca açıklık; kanatlar +Y'ye açık."""
    ridge = ridge or ctx.rib
    GX = GW / 2
    for s in (-1, 1):
        G.box(p["wood_dk"], (cx + s * GX, cy, H / 2), (0.2, 0.2, H), col=True)
        G.box(p["stone"], (cx + s * GX, cy, 0.07), (0.3, 0.3, 0.14))
    G.box(p["stone"], (cx, cy, 0.04), (GW, 0.6, 0.08), col=True)
    G.box(p["wood_dk"], (cx, cy, H - 0.1), (GW + 0.4, 0.22, 0.24), col=True)
    G.box(p["wood_dk"], (cx, cy, H - 0.3), (GW - 0.1, 0.14, 0.12))
    L.tile_cap(G, ctx.tile, ctx.rib, ridge, cx - GX - 0.55, cx + GX + 0.55, cy, 1.7, H + 0.05, 0.5, pitch=0.17)
    if doors:
        wl = GX - 0.1
        for s in (-1, 1):
            hinge = Vector((cx + s * (GX - 0.1), cy + 0.08, 0))
            ang = math.radians(open_deg)
            xa = Vector((-s * math.cos(ang), math.sin(ang), 0))
            c = hinge + xa * (wl / 2)
            G.obox(p["wood"], c + UP * (H * 0.42), xa, UP, (wl, H * 0.75, 0.06), col=True)
            nrm = -UP.cross(xa).normalized()
            for zz in (0.3, H * 0.42, H * 0.75):
                G.obox(p["wood_dk"], c + UP * zz + nrm * 0.04, xa, UP, (wl - 0.04, 0.09, 0.025))


def plaque(ctx, G, p, ch, c, w=0.9, h=0.9, face='-Y', ink=None, board=None, vertical=False):
    """Kanji tabelası: koyu çerçeveli açık ahşap pano + kabarık gerçek karakter."""
    xa, n = KN.FACES[face]
    c = Vector(c)
    G.obox(p["wood_dk"], c, xa, UP, (w + 0.12, h + 0.12, 0.08))
    G.obox(board or p["wood_lt"], c + n * 0.045, xa, UP, (w, h, 0.03))
    cs = (h * 0.8 / len(ch)) if vertical else min(h * 0.75, w * 0.8 / len(ch))
    KN.text(ctx.root, "plaque_" + ch, ch, tuple(c + n * 0.06), cs, ink or ctx.m["ink"], face=face, depth=0.025, vertical=vertical)


def hall(G, p, ctx, x0, x1, y0, y1, Hh, roof_kind='hip', rise=None, ov=0.7, door_w=2.0, base=0.35, body_m=None, windows=True):
    """Sıvalı / ahşap salon kütlesi: taş kaide + dört duvar + iç koyu kütle + kırma / beşik kiremit çatı + ön kapı."""
    KN.plinth(G, p, x0, x1, y0, y1, h=base)
    KN.body(G, p, x0, x1, y0, y1, base, base + Hh, m=body_m)
    G.box(ctx.m["dark"], ((x0 + x1) / 2, (y0 + y1) / 2, base + Hh / 2), (x1 - x0 - 0.6, y1 - y0 - 0.6, Hh - 0.1), col=True)
    KN.band(G, p["wood_dk"], x0, x1, y0, y1, base + Hh - 0.1, h=0.2)
    G.roof(ctx.tile, ctx.rib, (x0 + x1) / 2, (y0 + y1) / 2, base + Hh + 0.05, x1 - x0, y1 - y0, rise or min(x1 - x0, y1 - y0) * 0.32,
           ov=ov, kind=roof_kind, thick=0.22, rib=0.36, rib_w=0.12, rib_h=0.07)
    if door_w:
        KN.door(G, p, ((x0 + x1) / 2, y0, base), '-Y', door_w, 2.3, kind="slide", step=False, double=True)
    if windows:
        for x in [x0 + (x1 - x0) * f for f in (0.2, 0.8)]:
            KN.win(G, p, (x, y0, base + 1.6), '-Y', 1.0, 0.9, grid=(2, 2))


def pulse(o, amp=0.12, phase=0.0, harm=2):
    """Ölçek nabzı (kor / ateş parıltısı) — swing ile aynı 2 sn kusursuz döngü, bake_loop'a girer."""
    N = P.LOOP_FRAMES
    base = o.scale.copy()
    for f in range(0, N + 1, 4):
        t = 2 * math.pi * f / N
        k = 1 + amp * (math.sin(harm * t + phase) * 0.7 + 0.3 * math.sin(3 * harm * t + phase * 1.7))
        o.scale = (base.x * (1 + (k - 1) * 0.5), base.y * (1 + (k - 1) * 0.5), base.z * k)
        o.keyframe_insert("scale", frame=1 + f)
    o.scale = base
    P._anim.append(o)


def bouquet_paths(c, n, h, rnd, spread=0.07):
    """vazodan çıkan çiçek / shikimi sapları (FC.strands yolları)."""
    c = Vector(c)
    out = []
    for k in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        d = Vector((math.cos(a), math.sin(a), 0))
        hh = h * rnd.uniform(0.8, 1.15)
        out.append([c + d * 0.01, c + d * spread * 0.4 + UP * hh * 0.5, c + d * spread + UP * hh])
    return out


def wheel(G, p, c, r, axis='X', w=0.08):
    G.cyl(p["wood"], c, r, w, segs=14, axis=axis, cap=False)
    G.cyl(p["wood_dk"], c, r * 0.22, w + 0.04, segs=8, axis=axis)
    cx, cy, cz = c
    for k in range(6):
        a = math.pi * k / 6
        if axis == 'X':
            d = Vector((0, math.cos(a), math.sin(a))) * r * 0.95
        else:
            d = Vector((math.cos(a), 0, math.sin(a))) * r * 0.95
        G.seg_box(p["wood_dk"], Vector(c) - d, Vector(c) + d, 0.035, 0.035, up=(1, 0, 0) if axis == 'X' else (0, 1, 0))


def crate(G, p, c, s=0.6, rot=0.0):
    x, y, z = c
    G.box(p["wood_lt"], (x, y, z + s / 2), (s, s, s), rot=(0, 0, rot), col=True)
    for dz in (0.08, s - 0.08):
        G.box(p["wood_dk"], (x, y, z + dz), (s + 0.02, s + 0.02, 0.06), rot=(0, 0, rot))


def barrel(G, p, c, r=0.3, h=0.8):
    x, y, z = c
    G.cyl(p["wood"], (x, y, z + h / 2), r, h, segs=12, col=True)
    for f in (0.15, 0.85):
        G.cyl(p["metal"], (x, y, z + h * f), r + 0.012, 0.04, segs=12, cap=False)


def cloth_hang(root, name, c, w, h, m, phase=0.0, amp=0.15):
    """Ipte asılı bez (çamaşır / örtü): üst kenarda pivot, salınır."""
    def build(g):
        g.box(m, (0, 0, -h / 2), (w, 0.015, h))
    return L.sway(root, name, c, build, ax=amp, ay=amp * 0.3, phase=phase)


def thatch_roof(G, m, m_ridge, cx, cy, z, wx, dy, rise, ov=0.9, thick=0.55, hip_frac=0.35, col=True):
    """Kalın saman çatı (irimoya benzeri): kalın kırma kütle + saçak kalınlık çizgisi + koyu mahya örtüsü."""
    W_ = wx / 2 + ov; D = dy / 2 + ov
    a = W_ * hip_frac
    pts = [(cx + sx * W_, cy + sy * D, z - thick) for sx in (-1, 1) for sy in (-1, 1)] + \
          [(cx + sx * W_, cy + sy * D, z) for sx in (-1, 1) for sy in (-1, 1)] + \
          [(cx - a, cy, z + rise), (cx + a, cy, z + rise)]
    G.hull(m, pts, col=col)
    # saçak altı kesik yüz (daha açık ton: kesilmiş saman uçları)
    cut = K.mat("M_thatch_cut_ends", (0.66, 0.56, 0.38))
    for sy in (-1, 1):
        G.box(cut, (cx, cy + sy * (D - 0.02), z - thick / 2), (2 * W_, 0.06, thick * 0.9))
    for sx in (-1, 1):
        G.box(cut, (cx + sx * (W_ - 0.02), cy, z - thick / 2), (0.06, 2 * D, thick * 0.9))
    # mahya: koyu örtü + enine bağ kütükleri
    G.box(m_ridge, (cx, cy, z + rise + 0.05), (2 * a + 0.6, 0.7, 0.35))
    for k in range(7):
        x = cx - a + 2 * a * k / 6
        G.box(m_ridge, (x, cy, z + rise + 0.2), (0.12, 0.95, 0.12))


# ====================================================================== 1. mezarlık
def graveyard():
    ctx, G, p, q = new("dark")
    rnd = random.Random(101)
    X, Y = 20.0, 30.0
    stone_g = K.mat("M_stone_grave", (0.74, 0.70, 0.62))
    stone_g2 = K.mat("M_stone_grave_grey", (0.62, 0.62, 0.60))
    copper = K.mat("M_metal_copper_vase", (0.52, 0.30, 0.20), rough=0.5, metal=0.5)
    flower_r = q["fl_red"]; flower_w = q["fl_white"]
    leaf = K.mat("M_leaf_offering", (0.24, 0.46, 0.22))
    wood_old = K.mat("M_wood_sotoba", (0.80, 0.72, 0.56))
    ink = ctx.m["ink"]
    red = K.mat("M_paint_memorial_red", (0.78, 0.16, 0.12))
    # zemin: çim levha (üst z=0) + çakıl yollar
    G.box(q["grass"], (0, Y / 2, -0.15), (2 * X, Y, 0.3), col=True)
    G.box(q["gravel"], (0, 13.0, 0.006), (3.0, 26.0, 0.012))
    for yy in (8.0, 16.0):
        G.box(q["gravel"], (0, yy, 0.006), (2 * X - 3.0, 2.0, 0.012))
    G.box(q["gravel"], (0, 25.0, 0.006), (14.0, 3.0, 0.012))
    # çevre duvarı (ön ortada kapı)
    H = 1.8
    e = 0.15
    wall_run(G, p, q, ctx, (-X + e, e), (-1.3, e), H)
    wall_run(G, p, q, ctx, (1.3, e), (X - e, e), H)
    wall_run(G, p, q, ctx, (-X + e, Y - e), (X - e, Y - e), H)
    wall_run(G, p, q, ctx, (-X + e, e), (-X + e, Y - e), H)
    wall_run(G, p, q, ctx, (X - e, e), (X - e, Y - e), H)
    for x in (-1.3, 1.3):
        G.box(p["plaster_w"], (x + (0.2 if x > 0 else -0.2), e, 1.1), (0.45, 0.45, 2.2), col=True)
        G.hull(ctx.tile, [(x + (0.2 if x > 0 else -0.2) + a * 0.3, e + b * 0.3, 2.2) for a in (-1, 1) for b in (-1, 1)] + [(x + (0.2 if x > 0 else -0.2), e, 2.45)], col=True)
    roofed_gate(G, p, ctx, 0, e, GW=2.2, H=2.7)
    plaque(ctx, G, p, "霊園", (-1.5, e - 0.4, 1.3), w=0.3, h=0.7, vertical=True)

    BQ = []                                  # tüm vazo çiçekleri tek kartlı nesnede (çizim çağrısı az)

    # Konoha mezarı (kaynak): taş taban levha + eğik üstlü blok + yaprak arması + iki bakır vazo (çiçek) + tütsü tabağı
    def grave(c, rot, seed):
        r2 = random.Random(seed)
        c = Vector(c)
        xa = Vector((math.cos(rot), math.sin(rot), 0)); fw = Vector((-math.sin(rot), math.cos(rot), 0))   # fw = arka yön
        G.obox(stone_g2, c + UP * 0.05, xa, fw, (1.7, 1.3, 0.1), col=True)
        bw, bd = 1.2, 0.72
        hf, hb = 0.34, 0.62
        pts = []
        for s in (-1, 1):
            o = c + xa * (s * bw / 2)
            pts += [o - fw * (bd / 2) + UP * 0.1, o + fw * (bd / 2) + UP * 0.1, o - fw * (bd / 2) + UP * (0.1 + hf), o + fw * (bd / 2) + UP * (0.1 + hb)]
        G.hull(stone_g if seed % 3 else stone_g2, pts, col=True)
        # eğik yüze arma: yaprak sarmalı (halka + iç kıvrım) koyu oyma
        slope_c = c + UP * (0.1 + (hf + hb) / 2 + 0.006)
        sn = (UP * bd - fw * (hb - hf)).normalized()
        sd = (fw * bd + UP * (hb - hf)).normalized()
        # kaynak: eğik yüzde oyulmuş isim satırı (karakter benzeri kısa çizgi kümeleri) + altında Konoha yaprak sarmalı
        def eng(u0, v0, u1, v1, w=0.016):
            G.seg_box(ink, slope_c + xa * u0 + sd * v0 + sn * 0.004, slope_c + xa * u1 + sd * v1 + sn * 0.004, w, 0.008, up=tuple(sn))
        for ci in range(3):
            u = -0.2 + ci * 0.18
            for k_ in range(2):
                a0 = r2.choice(((0, 1), (1, 0), (1, 1), (1, -1)))
                L_ = r2.uniform(0.04, 0.07)
                du, dv = r2.uniform(-0.03, 0.03), r2.uniform(-0.03, 0.03)
                eng(u + du, 0.14 + dv, u + du + a0[0] * L_ * 0.7, 0.14 + dv + a0[1] * L_ * 0.7)
        prev = None
        for k_ in range(8):                        # sarmal
            t = k_ / 7
            r_ = 0.015 + 0.065 * t
            a_ = 1.2 + t * 1.75 * 2 * math.pi
            pt = (math.cos(a_) * r_, -0.1 + math.sin(a_) * r_)
            if prev:
                eng(prev[0], prev[1], pt[0], pt[1])
            prev = pt
        eng(prev[0], prev[1], prev[0] + 0.07, prev[1] - 0.07)    # yaprak sapı (kuyruk)
        for sx in (-1, 1):
            vc = c + xa * (sx * 0.72) - fw * 0.42
            G.cyl(copper, tuple(vc + UP * 0.3), 0.075, 0.42, segs=10, col=True)
            G.cyl(p["metal"], tuple(vc + UP * 0.2), 0.08, 0.03, segs=10, cap=False)
            BQ.extend(bouquet_paths(vc + UP * 0.5, 3, 0.3, r2))
        G.cyl(stone_g2, tuple(c - fw * 0.5 + UP * 0.12), 0.09, 0.04, segs=10)
        G.cyl(q["gravel"], tuple(c - fw * 0.5 + UP * 0.145), 0.07, 0.01, segs=8)

    # eski aile mezarı (haka): üç kademe taş + arma + sotoba rafı (tahtalar rüzgârda tıkırdar)
    sot = [0]

    def haka(c, seed):
        x, y, z = c
        G.box(stone_g2, (x, y, 0.1), (1.8, 1.6, 0.2), col=True)
        G.box(stone_g, (x, y, 0.3), (1.0, 0.8, 0.2), col=True)
        G.box(stone_g, (x, y, 0.48), (0.7, 0.55, 0.16), col=True)
        G.box(stone_g2, (x, y, 1.0), (0.42, 0.38, 0.9), col=True)
        G.cyl(ink, (x, y - 0.195, 1.25), 0.07, 0.01, segs=12, axis='Y')
        G.cyl(stone_g, (x, y - 0.198, 1.25), 0.045, 0.012, segs=12, axis='Y')
        for sx in (-1, 1):
            G.cyl(copper, (x + sx * 0.42, y - 0.45, 0.4), 0.06, 0.3, segs=8)
            BQ.extend(bouquet_paths((x + sx * 0.42, y - 0.45, 0.54), 3, 0.28, rnd))
        G.box(stone_g2, (x, y - 0.62, 0.26), (0.36, 0.2, 0.12))
        # sotoba rafı (arka): iki dikme + kiriş, ince sivri tahtalar
        G.box(p["wood_dk"], (x - 0.6, y + 0.72, 0.8), (0.06, 0.06, 1.6))
        G.box(p["wood_dk"], (x + 0.6, y + 0.72, 0.8), (0.06, 0.06, 1.6))
        G.box(p["wood_dk"], (x, y + 0.72, 1.35), (1.3, 0.06, 0.06))
        for k in range(4):
            sx = x - 0.45 + k * 0.3

            def build(g, k=k):
                g.box(wood_old, (0, 0, -0.55), (0.09, 0.012, 1.3))
                g.hull(wood_old, [(-0.045, -0.006, 0.1), (0.045, -0.006, 0.1), (-0.045, 0.006, 0.1), (0.045, 0.006, 0.1), (0, -0.006, 0.18), (0, 0.006, 0.18)])
                for j in range(5):
                    g.box(ink, (0, -0.008, -0.05 - j * 0.16), (0.03, 0.004, 0.08))
            L.sway(ctx.root, "sotoba%d" % sot[0], (sx, y + 0.69, 1.3), build, ax=0.03, ay=0.02, phase=sot[0] * 0.9)
            sot[0] += 1

    rows = (4.0, 6.3, 10.5, 12.8)
    for ri, yy in enumerate(rows):
        for side in (-1, 1):
            for k in range(4):
                x = side * (3.2 + k * 2.4)
                grave((x, yy, 0), 0.0, 1000 + ri * 10 + k + (side > 0) * 5)
    for side in (-1, 1):
        for k in range(3):
            haka((side * (3.6 + k * 3.2), 19.6, 0), 2000 + k)
    # ağaçlar: servi (hinoki) + kuromatsu, kartlı yapısal (_flora_cards)
    for k, (x, y) in enumerate(((-18.0, 2.5), (18.0, 2.5), (-9.5, 22.5), (9.5, 22.5))):
        FC.tree(ctx.root, "cypress%d" % k, "cypress", 3000 + k, base=(x, y, 0), h=rnd.uniform(5.5, 7.0), phase=k * 0.9)
    for k, (x, y) in enumerate(((-15.0, 14.5), (15.0, 14.5))):
        FC.tree(ctx.root, "pine%d" % k, "pine_jp", 3100 + k, base=(x, y, 0), h=5.5, phase=k * 1.3)
    # arka anma salonu (küçük, açık ön) + kırmızı alev anıtı (kaynakta solda)
    hx0, hx1, hy0, hy1 = -4.0, 4.0, 25.6, 29.4
    KN.plinth(G, p, hx0, hx1, hy0, hy1, h=0.45)
    for s in (-1, 1):
        G.box(p["plaster_w"], (s * 3.8, (hy0 + hy1) / 2, 0.45 + 1.5), (0.3, hy1 - hy0, 3.0), col=True)
    G.box(p["plaster_w"], (0, hy1 - 0.15, 0.45 + 1.5), (8.0, 0.3, 3.0), col=True)
    for x in (-2.6, -0.9, 0.9, 2.6):
        G.box(p["wood_dk"], (x, hy0 + 0.2, 0.45 + 1.5), (0.22, 0.22, 3.0), col=True)
    G.box(p["wood_dk"], (0, hy0 + 0.2, 3.35), (8.2, 0.24, 0.3), col=True)
    G.roof(ctx.tile, ctx.rib, 0, (hy0 + hy1) / 2, 3.5, 8.0, hy1 - hy0, 1.5, ov=0.8, kind='hip', thick=0.2, rib=0.36, rib_w=0.12, rib_h=0.07)
    G.box(p["wood"], (0, hy1 - 0.8, 0.45 + 0.5), (3.0, 0.8, 1.0), col=True)            # sunak
    G.box(p["wood_lt"], (0, hy1 - 0.8, 1.97), (1.2, 0.08, 0.8))
    KN.text(ctx.root, "memorial_txt", "慰霊", (0, hy1 - 0.85, 1.97), 0.25, ink, face='-Y', depth=0.02, vertical=True)
    for s in (-1, 1):
        G.cyl(copper, (s * 0.9, hy1 - 0.8, 1.6), 0.08, 0.3, segs=8)
        BQ.extend(bouquet_paths((s * 0.9, hy1 - 0.8, 1.72), 5, 0.4, rnd, spread=0.12))
    FC.strands(ctx.root, "bouquets", (0, 15, 0), BQ, 3300, tex="fc_leaf_kiku", card=0.16, per_m=14.0, outward=(0, -1, 0.4),
               stem_r=0.0, anim=False, tints=[(1.0, 0.42, 0.30), (1.0, 0.62, 0.36), (1.0, 1.0, 1.0), (0.95, 0.35, 0.32)],
               bloom=None)
    for k in range(3):
        G.box(stone_g, (0, hy0 - 0.4 - k * 0.4, 0.075 + 0.15 * (2 - k) / 2), (2.4, 0.4, 0.15 + 0.15 * (2 - k)), col=True)
    # alev anıtı: kaide + kırmızı alev dilleri (kaynaktaki kırmızı anıt)
    fx, fy = -8.5, 26.0
    G.box(stone_g2, (fx, fy, 0.3), (1.6, 1.6, 0.6), col=True)
    for k, (dx, hh, lean) in enumerate(((0, 3.0, 0.0), (-0.3, 2.2, -0.25), (0.3, 2.4, 0.25), (0.12, 1.7, 0.4))):
        G.hull(red, [(fx + dx - 0.22, fy - 0.15, 0.6), (fx + dx + 0.22, fy - 0.15, 0.6), (fx + dx - 0.22, fy + 0.15, 0.6), (fx + dx + 0.22, fy + 0.15, 0.6),
                     (fx + dx + lean * hh * 0.5 - 0.1, fy, 0.6 + hh * 0.55), (fx + dx + lean * hh, fy, 0.6 + hh)], col=k == 0)
    G.cyl(ink, (fx, fy - 0.17, 1.4), 0.14, 0.01, segs=12, axis='Y')
    L.finish(ctx, anim=True, views=((25, 35), (-150, 30), (0, 75)), closeups=[((3.0, 4.5, 0.6), 4.5, 15, 20), ((7.0, 19.8, 1.0), 4.0, 20, 15)])


# ====================================================================== 2. chūnin sınavı stadyumu
def exam_arena_old():
    ctx, G, p, q = new("orange")
    rnd = random.Random(202)
    shell = K.mat("M_plaster_arena_red", (0.62, 0.32, 0.26))
    shell_d = K.mat("M_plaster_arena_red_dark", (0.48, 0.24, 0.20))
    band_w = K.mat("M_plaster_arena_band", (0.90, 0.88, 0.82))
    inner = K.mat("M_plaster_arena_inner", (0.62, 0.68, 0.60))
    inner_d = K.mat("M_plaster_arena_inner_joint", (0.46, 0.52, 0.46))
    earth = K.mat("M_soil_arena_floor", (0.62, 0.52, 0.38))
    seat = K.mat("M_concrete_seat", (0.74, 0.72, 0.66))
    water = K.mat("M_water_pond", (0.30, 0.52, 0.55), rough=0.08)
    R_IN, R_OUT, Z_IN, Z_TOP = 30.0, 45.0, 10.0, 16.0
    CY = R_OUT        # merkez (orijin = ön kapı önü)
    SEG = 56
    gates = (-math.pi / 2, math.pi)        # ön (-Y) ve sol (-X)
    gap = 0.16                              # radyan (kapı açıklığı)

    def arcs():
        """Kapı aralıklarını dışarıda bırakan yaylar."""
        out = []
        gs = sorted((g % (2 * math.pi)) for g in gates)
        for i, g in enumerate(gs):
            nxt = gs[(i + 1) % len(gs)] + (2 * math.pi if i == len(gs) - 1 else 0)
            out.append((g + gap / 2, nxt - gap / 2))
        return out
    for (a0, a1) in arcs():
        n = max(4, int(SEG * (a1 - a0) / (2 * math.pi)))
        # dış kabuk: şişkin profil (kaynak) — kalın dolu duvar
        G.lathe(shell, 0, CY, [(R_OUT - 3.0, 0.0), (R_OUT, 0.0), (R_OUT + 1.2, 5.0), (R_OUT + 0.9, 11.0), (R_OUT - 0.4, Z_TOP), (R_OUT - 3.0, Z_TOP)], segs=n, a0=a0, a1=a1, col=True, smooth=False)
        # tribün: iç duvar üstünden dışa doğru yükselen basamaklar (dolu)
        prof = [(R_IN, 0.0)]
        tiers = 7
        for t in range(tiers):
            r0 = R_IN + 1.6 * t; z = Z_IN + 0.75 * t
            prof += [(r0, z), (r0 + 1.6, z)]
        prof += [(R_IN + 1.6 * tiers, Z_IN + 0.75 * tiers), (R_OUT - 3.0, Z_IN + 0.75 * tiers), (R_OUT - 3.0, 0.0)]
        prof = [(r, z) for r, z in prof]
        G.lathe(seat, 0, CY, list(reversed(prof)), segs=n, a0=a0, a1=a1, col=True, smooth=False)
        # iç duvar yüzü (gri-yeşil panel) + dikey derzler
        G.lathe(inner, 0, CY, [(R_IN - 0.25, 0.0), (R_IN + 0.01, 0.0), (R_IN + 0.01, Z_IN + 0.3), (R_IN - 0.25, Z_IN + 0.3)], segs=n, a0=a0, a1=a1, smooth=False)
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            d = Vector((math.cos(a), math.sin(a), 0))
            G.obox(inner_d, Vector((0, CY, 0)) + d * (R_IN - 0.27) + UP * (Z_IN / 2), UP.cross(d), UP, (0.12, Z_IN, 0.05))
        # dış nervürler + beyaz bantlar
        for i in range(0, n + 1, 2):
            a = a0 + (a1 - a0) * i / n
            d = Vector((math.cos(a), math.sin(a), 0))
            c0 = Vector((0, CY, 0))
            G.seg_box(shell_d, c0 + d * (R_OUT + 0.25) + UP * 0.0, c0 + d * (R_OUT + 1.45) + UP * 5.0, 0.9, 0.5, up=d)
            G.seg_box(shell_d, c0 + d * (R_OUT + 1.45) + UP * 5.0, c0 + d * (R_OUT + 1.15) + UP * 11.0, 0.9, 0.5, up=d)
            G.seg_box(shell_d, c0 + d * (R_OUT + 1.15) + UP * 11.0, c0 + d * (R_OUT - 0.15) + UP * (Z_TOP + 0.2), 0.9, 0.5, up=d)
        for (zb, rb) in ((6.0, R_OUT + 1.3), (12.3, R_OUT + 0.85)):
            G.ring_band(band_w, 0, CY, rb - 0.1, zb, zb + 0.35, depth=0.25, segs=n, a0=a0, a1=a1)
    # kapılar: dış kabuktan arenaya uzanan tünel + üstte kule biçimli kapı yapısı + büyük ahşap kanatlar (açık)
    for gi, g in enumerate(gates):
        d = Vector((math.cos(g), math.sin(g), 0)); tg = UP.cross(d)
        c0 = Vector((0, CY, 0))
        mid = c0 + d * ((R_IN + R_OUT + 1.5) / 2)
        Ln = R_OUT + 1.5 - R_IN
        for s in (-1, 1):
            G.obox(shell_d, mid + tg * (s * 3.6) + UP * 7.0, d, UP, (Ln, 14.0, 2.4), col=True)
        G.obox(shell, mid + UP * 12.5, d, UP, (Ln, 3.0, 9.6), col=True)
        G.obox(p["stone"], mid + UP * 0.02, d, tg, (Ln, 4.8, 0.04))
        # dış alın: koyu ahşap çerçeve + kırmızı kanat + kiremit saçak
        fr = c0 + d * (R_OUT + 1.6)
        G.obox(p["wood_dk"], fr + UP * 7.6, tg, UP, (5.6, 0.6, 0.5))
        for s in (-1, 1):
            G.obox(p["wood_dk"], fr + tg * (s * 2.5) + UP * 3.8, tg, UP, (0.5, 7.6, 0.5), col=True)
            hinge = fr + tg * (s * 2.3) - d * 0.3
            leafd = (-tg * s * 0.35 - d * 0.94).normalized()
            G.obox(K.mat("M_paint_gate_green", (0.30, 0.50, 0.36)), hinge + leafd * 1.15 + UP * 3.6, leafd, UP, (2.3, 7.0, 0.16), col=True)
        G.roof(ctx.tile, ctx.rib, fr.x, fr.y, 8.6, 6.4 if gi == 0 else 1.6, 1.6 if gi == 0 else 6.4, 1.4, ov=0.6, kind='gable', axis='X' if gi == 0 else 'Y', thick=0.2, rib=0.34, rib_w=0.12, rib_h=0.07)
        plaque(ctx, G, p, "会場", fr + d * 0.35 + UP * 6.2, w=1.8, h=0.8, face='-Y' if gi == 0 else '-X')
    # arena zemini: toprak disk + ağaç kümeleri + küçük gölet
    G.cyl(earth, (0, CY, -0.1), R_IN, 0.2, segs=SEG, col=True)
    PX, PY = -9.0, CY + 12.0
    vs = G.cyl(water, (PX, PY, 0.04), 1.0, 0.04, segs=18)
    for v in vs:
        v.co.x = PX + (v.co.x - PX) * 5.0; v.co.y = PY + (v.co.y - PY) * 3.2
    for k in range(14):
        a = 2 * math.pi * k / 14
        W.boulder(G, p["stone"], (PX + math.cos(a) * 5.2, PY + math.sin(a) * 3.4, 0.05), rnd.uniform(0.3, 0.5), 4000 + k, col=True, flat=0.6)
    for k, (ang, rr, h) in enumerate(((2.0, 26.5, 8.0), (2.4, 25.0, 7.0), (2.8, 26.8, 9.0), (0.6, 26.0, 7.5), (0.95, 27.0, 8.5), (1.3, 25.5, 7.0),
                                      (3.6, 26.5, 7.5), (5.6, 26.5, 8.0), (6.0, 25.0, 7.0), (2.2, 21.0, 6.0))):
        tx, ty = math.cos(ang) * rr, CY + math.sin(ang) * rr
        if (tx - PX) ** 2 / 36 + (ty - PY) ** 2 / 16 < 1.2:
            continue
        FC.tree(ctx.root, "arena_tree%d" % k, "broadleaf", 4100 + k, base=(tx, ty, 0.0), h=h, phase=k * 0.7)
    # Kage locası: arkada (+Y) tribün üstünde üç salon — ortada iki katlı pagoda çatılı loca (火 arması), yanlarda kanatlar
    ZB = Z_IN + 0.75 * 7
    yb = CY + R_IN + 4.0
    for (cx, w, hgt, tiers2) in ((-13.0, 12.0, 4.0, 1), (13.0, 12.0, 4.0, 1), (0.0, 12.0, 5.0, 2)):
        x0, x1 = cx - w / 2, cx + w / 2
        y0, y1 = yb - 3.5, yb + 4.0
        G.box(p["plaster_w"], (cx, (y0 + y1) / 2, ZB + hgt / 2), (w, y1 - y0, hgt), col=True)
        G.box(ctx.m["dark"], (cx, y0 - 0.02, ZB + hgt * 0.45), (w - 1.2, 0.06, hgt * 0.5))     # açık loca cephesi
        for k in range(int(w / 1.5)):
            G.box(p["wood_dk"], (x0 + 0.75 + k * 1.5, y0 - 0.06, ZB + hgt * 0.45), (0.12, 0.1, hgt * 0.5))
        G.box(p["wood_dk"], (cx, y0 - 0.1, ZB + 1.0), (w - 1.0, 0.2, 0.1))
        G.roof(ctx.tile, ctx.rib, cx, (y0 + y1) / 2, ZB + hgt + 0.1, w, y1 - y0, 2.0, ov=1.0, kind='hip', thick=0.25, rib=0.4, rib_w=0.14, rib_h=0.08)
        if tiers2 == 2:
            G.box(p["plaster_w"], (cx, (y0 + y1) / 2, ZB + hgt + 2.2), (w * 0.6, (y1 - y0) * 0.6, 2.4), col=True)
            G.roof(ctx.tile, ctx.rib, cx, (y0 + y1) / 2, ZB + hgt + 3.5, w * 0.6, (y1 - y0) * 0.6, 2.2, ov=0.9, kind='hip', thick=0.25, rib=0.4, rib_w=0.14, rib_h=0.08)
            # 火 arması: beyaz daire + kırmızı karakter (çatı altı alınlık)
            G.cyl(p["wood_dk"], (cx, y0 + (y1 - y0) * 0.2 - 0.12, ZB + hgt + 2.2), 0.95, 0.06, segs=24, axis='Y')
            G.cyl(ctx.m["crest_white"], (cx, y0 + (y1 - y0) * 0.2 - 0.17, ZB + hgt + 2.2), 0.88, 0.06, segs=24, axis='Y')
            KN.text(ctx.root, "kage_crest", "火", (cx, y0 + (y1 - y0) * 0.2 - 0.205, ZB + hgt + 2.2), 1.1, ctx.m["crest_red"], face='-Y', depth=0.04)
            # kırmızı ip süsü (kaynakta salonlar arası)
            G.tube(ctx.m["crest_red"], [(cx - w / 2, y0 - 0.3, ZB + hgt - 0.3), (cx, y0 - 0.4, ZB + hgt - 1.0), (cx + w / 2, y0 - 0.3, ZB + hgt - 0.3)], 0.08, segs=6)
            # loca önünde iki koltuk
            for s in (-1, 1):
                G.box(K.mat("M_cloth_seat_red", (0.70, 0.16, 0.12)), (cx + s * 1.2, y0 - 1.0, ZB + 0.3), (0.8, 0.8, 0.6), col=True)
                G.box(K.mat("M_cloth_seat_red", (0.70, 0.16, 0.12)), (cx + s * 1.2, y0 - 0.65, ZB + 0.9), (0.8, 0.15, 0.9))
    L.finish(ctx, anim=True, views=((25, 35), (-150, 30), (0, 75)), closeups=[((0, CY + 32.0, 16.0), 30.0, 0, 15), ((0, 0, 6.0), 26.0, 20, 10), ((0, CY, 2.0), 30.0, 180, 25)])


def field_ground(ctx, C0, R_IN, rnd):
    """Arena sahası zemini (Blender, kaymak gibi düz değil): 0.7 m ızgara, yumuşak tümsek / çukur, ortası çiğnenmiş toprak,
    kenara doğru düzensiz çimen dilleri; sınırda + duvar dibinde gerçek ot tutamı (gc_grass_*), çakıl, yer yer yonca / çiçek."""
    import bmesh
    from mathutils import noise as MN
    import gc_scatter as GS
    dirt = K.mat("M_ground_dirt_arena", (0.92, 0.80, 0.62))
    turf = K.mat("M_grass_turf_arena", (0.70, 0.86, 0.50))
    STEP = 0.7

    def ht(x, y):
        r = math.hypot(x, y)
        return (0.16 + 0.12 * MN.noise(Vector((x * 0.05, y * 0.05, 1.3))) + 0.04 * MN.noise(Vector((x * 0.35, y * 0.35, 2.1)))
                - 0.08 * (1.0 - min(1.0, r / R_IN)) + 0.12 * max(0.0, (r - R_IN + 4.0) / 4.0))

    def gm(x, y):
        r = math.hypot(x, y) / R_IN
        return r * r * 1.15 + 0.5 * MN.noise(Vector((x * 0.06, y * 0.06, 5.0))) + 0.15 * MN.noise(Vector((x * 0.25, y * 0.25, 7.0)))

    N = int(R_IN / STEP) + 2
    pos = {}
    for i in range(-N, N + 1):
        for j in range(-N, N + 1):
            x, y = i * STEP, j * STEP
            r = math.hypot(x, y)
            if r > R_IN + STEP * 1.5:
                continue
            if r > R_IN - 0.2:
                x, y = x * (R_IN - 0.2) / r, y * (R_IN - 0.2) / r
            pos[(i, j)] = (x, y, ht(x, y))
    bms = {"d": bmesh.new(), "g": bmesh.new()}
    vmap = {"d": {}, "g": {}}
    def V_(k, key):
        if key not in vmap[k]:
            x, y, z = pos[key]
            vmap[k][key] = bms[k].verts.new((C0.x + x, C0.y + y, z))
        return vmap[k][key]
    for (i, j) in list(pos):
        q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        if not all(k in pos for k in q):
            continue
        cx = sum(pos[k][0] for k in q) / 4; cy = sum(pos[k][1] for k in q) / 4
        k = "g" if gm(cx, cy) > 0.42 else "d"
        try:
            bms[k].faces.new([V_(k, kk) for kk in q])
        except ValueError:
            pass
    K.mesh_obj(ctx.root, "arena_field_dirt", bms["d"], dirt, col=True, smooth=True)
    K.mesh_obj(ctx.root, "arena_field_grass", bms["g"], turf, col=True, smooth=True)
    # ot tutamları / yonca / çiçek / çakıl: paylaşılan mesh kopyaları (glTF'de tek mesh, çok düğüm)
    kinds = {}
    for nm in ("gc_grass_short_a", "gc_grass_short_b", "gc_grass_short_c", "gc_grass_dry_a", "gc_clover_patch", "gc_flowers_wild_a", "gc_grass_tall_a"):
        try:
            kinds[nm] = GS.baked_mesh(nm)
        except Exception as e:
            print("FIELD_MISS", nm, e)
    def put(nm, x, y, sc):
        if nm not in kinds:
            return
        o = bpy.data.objects.new("fld_" + nm, kinds[nm]); K._link(o, ctx.root)
        o.location = (C0.x + x, C0.y + y, ht(x, y) - 0.03)
        o.rotation_euler = (0, 0, rnd.uniform(0, 2 * math.pi)); o.scale = (sc, sc, sc)
    nt = 0
    for _ in range(9000):
        a = rnd.uniform(0, 2 * math.pi); r = R_IN * math.sqrt(rnd.uniform(0.0, 1.0)) * 0.985
        x, y = math.cos(a) * r, math.sin(a) * r
        g = gm(x, y)
        edge = 1.0 - min(1.0, abs(g - 0.42) / 0.12)          # çimen / toprak sınırı
        wall = max(0.0, (r - (R_IN - 3.0)) / 3.0)              # duvar dibi
        pgrass = 0.55 * edge + 0.5 * wall + (0.10 if g > 0.42 else 0.012)
        if rnd.random() > pgrass:
            continue
        rr = rnd.random()
        if wall > 0.3 and rr < 0.25:
            nm = "gc_grass_tall_a"
        elif g < 0.42 and rr < 0.35:
            nm = "gc_grass_dry_a"
        elif rr < 0.06:
            nm = "gc_clover_patch"
        elif rr < 0.09 and g > 0.42:
            nm = "gc_flowers_wild_a"
        else:
            nm = ("gc_grass_short_a", "gc_grass_short_b", "gc_grass_short_c")[rnd.randrange(3)]
        put(nm, x, y, rnd.uniform(0.8, 1.25))
        nt += 1
    G = ctx.G; p = ctx.p
    for k in range(160):      # çakıl / küçük taş (ortada seyrek, kenarda sık)
        a = rnd.uniform(0, 2 * math.pi); r = R_IN * math.sqrt(rnd.uniform(0.05, 0.97))
        x, y = math.cos(a) * r, math.sin(a) * r
        W.boulder(G, p["stone"], (C0.x + x, C0.y + y, ht(x, y) - 0.04), rnd.uniform(0.08, 0.28), 5000 + k, col=False, flat=0.55)
    print("FIELD_STATS tufts", nt, "dirt_faces", len(vmap["d"]), "grass_v", len(vmap["g"]))


def exam_arena():
    """Chūnin sınavı final stadyumu (v2, 2026-12-15). Kaynak: refs/arena (Narutopedia Chūnin_Exams_Stadium, Konoha_Stadium)
    + refs/arena/anime_kare (Naruto–Neji / Sasuke–Gaara finali kareleri: big_87 / big_109 tribün çatısı + beyaz sütun,
    big_171 yarışmacı balkonu korkuluğu + panel duvar, big_47 Kage locası).
    Ortak tasarım: şişkin kırmızı-kahve dış kabuk (dikey nervür, beyaz bant, pencere sırası), yüksek gri-yeşil panel iç duvar,
    iç duvar üstünde basamaklı tribün; arka yarıda beyaz sütunlu, kıvrık saçaklı sarı kiremit çatılı kapalı tribünler;
    arkada (+Y) iki katlı Kage locası (iki koltuk, muhafız yerleri, 火 arması) + iki kanat salon; yanda yarışmacı balkonu;
    sahada toprak + çimen yaması, kenarlarda ağaç kümeleri, küçük gölet.
    Oyun işaretleri (boş düğüm): kage_seat_0/1 (Kage oturma), kage_guard_0..3, kage_view (izleme bakışı),
    contestant_0..7 (balkon), field_center, gate_main."""
    ctx, G, p, q = new("orange")
    rnd = random.Random(2026)
    shell = K.mat("M_plaster_arena_red", (0.60, 0.30, 0.24))
    shell_d = K.mat("M_plaster_arena_red_dark", (0.44, 0.21, 0.17))
    band_w = K.mat("M_plaster_arena_band", (0.90, 0.88, 0.82))
    inner = K.mat("M_concrete_arena_inner", (0.64, 0.70, 0.62))
    inner_d = K.mat("M_concrete_arena_joint", (0.44, 0.50, 0.44))
    inner_b = K.mat("M_concrete_arena_base", (0.40, 0.44, 0.38))
    earth = K.mat("M_soil_arena_floor", (0.80, 0.68, 0.50))
    grass = K.mat("M_grass_turf", (0.36, 0.52, 0.22))
    seat = K.mat("M_concrete_seat", (0.72, 0.71, 0.66))
    seat_d = K.mat("M_concrete_seat_step", (0.56, 0.55, 0.51))
    bench = K.mat("M_wood_bench", (0.52, 0.36, 0.22))
    col_w = K.mat("M_paint_column_white", (0.92, 0.92, 0.90))
    rail = K.mat("M_metal_rail_dark", (0.30, 0.24, 0.20), rough=0.5, metal=0.4)
    lacq = K.mat("M_lacquer_red", (0.62, 0.12, 0.08), rough=0.35)
    gold = K.mat("M_metal_gold", (0.85, 0.66, 0.25), rough=0.35, metal=0.8)
    dark = K.mat("M_window_dark", (0.10, 0.10, 0.12))
    water = K.mat("M_water_pond", (0.30, 0.52, 0.55), rough=0.08)
    ytile = K.mat("M_roof_tile_gold", (0.90, 0.62, 0.16)); yrib = K.mat("M_roof_rib_gold", (0.74, 0.47, 0.12))
    R_IN, Z_IN = 38.0, 11.0                  # saha yarıçapı, iç duvar yüksekliği
    TIERS, TR, TZ = 9, 1.4, 0.8              # tribün basamak sayısı / derinlik / yükseklik
    R_ST = R_IN + TIERS * TR                 # tribün arka kenarı
    Z_ST = Z_IN + TIERS * TZ
    R_OUT, Z_TOP = R_ST + 3.4, Z_ST + 2.4
    CY = R_OUT + 3.0
    C0 = Vector((0, CY, 0))
    SEG = 120
    gates = (-math.pi / 2, math.pi)          # ön (-Y) ana kapı, sol (-X) yarışmacı tüneli
    gap = 0.13

    def rd(a):
        return Vector((math.cos(a), math.sin(a), 0))

    def at(a, r, z=0.0):
        return C0 + rd(a) * r + UP * z

    def arcs(gs, g):
        out = []
        gs = sorted(x % (2 * math.pi) for x in gs)
        for i, a in enumerate(gs):
            nxt = gs[(i + 1) % len(gs)] + (2 * math.pi if i == len(gs) - 1 else 0)
            out.append((a + g / 2, nxt - g / 2))
        return out

    def hip(m, mrib, c, xa, ya, W, D, rise, name_seed, eave_m=None, thick=0.35, hooks=True):
        """Yönlü kırma çatı (kıvrık saçaklı): c saçak merkez yüksekliği; xa genişlik, ya derinlik yönü."""
        xa = Vector(xa).normalized(); ya = Vector(ya).normalized()
        bm = G._bm(m, True)
        rw = max(W - D, W * 0.25)
        def P(x, y, z):
            return c + xa * x + ya * y + UP * z
        # alt saçak hafif kalkık (sori): köşeler +0.35
        e = [P(-W, -D, 0.35), P(W, -D, 0.35), P(W, D, 0.35), P(-W, D, 0.35)]
        m_ = [P(-W * 0.55, -D * 0.55, rise * 0.38), P(W * 0.55, -D * 0.55, rise * 0.38), P(W * 0.55, D * 0.55, rise * 0.38), P(-W * 0.55, D * 0.55, rise * 0.38)]
        r = [P(-rw, 0, rise), P(rw, 0, rise)]
        b = [x - UP * thick for x in e]
        vs = [bm.verts.new(v) for v in e + m_ + r + b]
        E = vs[0:4]; M = vs[4:8]; R0, R1 = vs[8], vs[9]; B = vs[10:14]
        for f in ((E[0], E[1], M[1], M[0]), (M[0], M[1], R1, R0), (E[2], E[3], M[3], M[2]), (M[2], M[3], R0, R1),
                  (E[1], E[2], M[2], M[1]), (M[1], M[2], R1), (E[3], E[0], M[0], M[3]), (M[3], M[0], R0),
                  (B[0], B[3], B[2], B[1]), (E[0], B[0], B[1], E[1]), (E[1], B[1], B[2], E[2]), (E[2], B[2], B[3], E[3]), (E[3], B[3], B[0], E[0])):
            try:
                bm.faces.new(f)
            except ValueError:
                pass
        # kiremit sıraları: ön ve arka yüzde saçaktan mahyaya
        n = max(6, int(2 * W / 0.36))
        for side in (-1, 1):
            for i in range(n):
                x = -W + (i + 0.5) * 2 * W / n
                p0 = P(x, side * D, 0.35 + 0.06)
                pm = P(x * 0.55 / 1.0 if abs(x) > W * 0.55 else x, side * D * 0.55, rise * 0.38 + 0.06)
                p1 = P(max(-rw, min(rw, x)), 0, rise + 0.04)
                G.seg_box(mrib, p0, pm, 0.22, 0.07)
                G.seg_box(mrib, pm, p1, 0.22, 0.07)
        # mahya + uç süsleri
        G.seg_box(mrib, r[0] + UP * 0.12, r[1] + UP * 0.12, 0.45, 0.35)
        for rr, sx in ((r[0], -1), (r[1], 1)):
            G.tube(mrib, [rr + UP * 0.2, rr + xa * (sx * 0.5) + UP * 0.55, rr + xa * (sx * 0.65) + UP * 1.1], [0.2, 0.16, 0.08], segs=6)
        # saçak alın tahtası
        fm = eave_m or p["wood_dk"]
        for (a_, b_) in ((e[0], e[1]), (e[1], e[2]), (e[2], e[3]), (e[3], e[0])):
            G.seg_box(fm, a_ - UP * 0.2, b_ - UP * 0.2, 0.3, 0.12)
        if hooks:   # kıvrık köşe boynuzları
            for k in range(4):
                cc = e[k]
                out = (cc - c); out.z = 0; out = out.normalized()
                G.tube(mrib, [cc, cc + out * 0.9 + UP * 0.25, cc + out * 1.4 + UP * 0.85], [0.22, 0.16, 0.07], segs=6)

    def railing(a0, a1, r, z, n_per=1.0):
        """Yay boyunca korkuluk: direk + iki yatay lata."""
        L_ = (a1 - a0) * r
        n = max(2, int(L_ / 2.0 * n_per))
        G.ring_band(rail, C0.x, C0.y, r - 0.06, z + 1.02, z + 1.12, depth=0.1, segs=max(6, n), a0=a0, a1=a1)
        G.ring_band(rail, C0.x, C0.y, r - 0.04, z + 0.55, z + 0.6, depth=0.06, segs=max(6, n), a0=a0, a1=a1)
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            G.box(rail, at(a, r, z + 0.56), (0.08, 0.08, 1.12), rot=(0, 0, a))

    # ---------------------------------------------------------------- kabuk + tribün + iç duvar
    for (a0, a1) in arcs(gates, gap):
        n = max(6, int(SEG * (a1 - a0) / (2 * math.pi)))
        G.lathe(shell, C0.x, C0.y, [(R_OUT - 3.4, 0.0), (R_OUT, 0.0), (R_OUT + 1.8, 6.0), (R_OUT + 1.4, 14.0), (R_OUT + 0.2, Z_TOP - 1.0),
                                    (R_OUT - 0.3, Z_TOP), (R_OUT - 0.3, Z_TOP + 1.1), (R_OUT - 0.7, Z_TOP + 1.1), (R_OUT - 0.7, Z_TOP), (R_OUT - 3.4, Z_TOP)],
                segs=n, a0=a0, a1=a1, col=True, smooth=False)
        G.ring_band(p["stone"], C0.x, C0.y, R_OUT - 0.1, 0.0, 1.2, depth=0.3, segs=n, a0=a0, a1=a1, col=True)     # taş taban
        # tribün basamakları + ahşap oturak şeridi
        prof = [(R_IN, 0.0)]
        for t in range(TIERS):
            r0 = R_IN + TR * t; z = Z_IN + TZ * t
            prof += [(r0, z), (r0 + TR, z)]
        prof += [(R_ST, Z_ST), (R_OUT - 3.4, Z_ST), (R_OUT - 3.4, 0.0)]
        G.lathe(seat, C0.x, C0.y, list(reversed(prof)), segs=n, a0=a0, a1=a1, col=True, smooth=False)
        for t in range(TIERS):
            r0 = R_IN + TR * t; z = Z_IN + TZ * t
            G.lathe(bench, C0.x, C0.y, [(r0 + 0.35, z), (r0 + 0.95, z), (r0 + 0.95, z + 0.42), (r0 + 0.35, z + 0.42)], segs=n, a0=a0, a1=a1)
            G.ring_band(seat_d, C0.x, C0.y, r0 + TR - 0.02, z, z + TZ, depth=0.04, segs=n, a0=a0, a1=a1)
        # merdiven koridorları: her 15°'de radyal basamak (koyu)
        k0 = int(math.ceil(a0 / math.radians(15))); k1 = int(math.floor(a1 / math.radians(15)))
        for k in range(k0, k1 + 1):
            a = k * math.radians(15)
            for t in range(TIERS * 2):
                r0 = R_IN + TR * t / 2; z = Z_IN + TZ * t / 2
                G.obox(seat_d, at(a, r0 + TR / 4, z + TZ / 4), rd(a), UP, (TR / 2, 1.4, TZ / 2 + 0.02), col=True)
        # iç duvar: panel derzleri (dikey + iki yatay), koyu taban bandı
        G.lathe(inner, C0.x, C0.y, [(R_IN - 0.3, 0.0), (R_IN + 0.01, 0.0), (R_IN + 0.01, Z_IN + 0.25), (R_IN - 0.3, Z_IN + 0.25)], segs=n, a0=a0, a1=a1, smooth=False)
        G.ring_band(inner_b, C0.x, C0.y, R_IN - 0.36, 0.0, 0.9, depth=0.06, segs=n, a0=a0, a1=a1)
        for zj in (3.8, 7.6):
            G.ring_band(inner_d, C0.x, C0.y, R_IN - 0.33, zj, zj + 0.08, depth=0.03, segs=n, a0=a0, a1=a1)
        G.ring_band(inner_d, C0.x, C0.y, R_IN - 0.45, Z_IN + 0.05, Z_IN + 0.3, depth=0.2, segs=n, a0=a0, a1=a1)
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            G.obox(inner_d, at(a, R_IN - 0.31, Z_IN / 2), UP.cross(rd(a)), UP, (0.08, Z_IN, 0.04))
        railing(a0, a1, R_IN + 0.25, Z_IN + 0.25)
        # dış nervürler + bantlar + pencere sıraları
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            d = rd(a)
            if i % 2 == 0:
                G.seg_box(shell_d, at(a, R_OUT + 0.2, 0.0), at(a, R_OUT + 2.1, 6.0), 1.0, 0.6, up=d)
                G.seg_box(shell_d, at(a, R_OUT + 2.1, 6.0), at(a, R_OUT + 1.7, 14.0), 1.0, 0.6, up=d)
                G.seg_box(shell_d, at(a, R_OUT + 1.7, 14.0), at(a, R_OUT + 0.1, Z_TOP + 1.2), 1.0, 0.6, up=d)
            elif 0 < i < n:
                for (z, r_) in ((8.6, R_OUT + 1.78), (15.4, R_OUT + 1.2)):
                    G.obox(dark, at(a, r_, z), UP.cross(d), UP, (0.9, 1.3, 0.12))
                    G.obox(band_w, at(a, r_ + 0.02, z - 0.75), UP.cross(d), UP, (1.2, 0.14, 0.2))
        for (zb, rb) in ((5.4, R_OUT + 1.75), (12.0, R_OUT + 1.5), (Z_TOP - 0.9, R_OUT + 0.25)):
            G.ring_band(band_w, C0.x, C0.y, rb - 0.1, zb, zb + 0.4, depth=0.25, segs=n, a0=a0, a1=a1)

    # ---------------------------------------------------------------- kapılar: kabuğa gömülü taş çerçeveli kapı + sütunlu giriş sundurması
    lantern_m = K.mat("M_paper_lantern", (0.95, 0.86, 0.62), emit=(1.0, 0.75, 0.4))
    for gi, g in enumerate(gates):
        d = rd(g); tg = UP.cross(d)
        Ln = R_OUT + 2.2 - R_IN
        mid = at(g, (R_IN + R_OUT + 2.2) / 2)
        GW, GH = 6.0, 7.5
        # tünel: iki yan duvar (taş taban + sıva) + tavan + döşeme taşları
        for s_ in (-1, 1):
            G.obox(shell_d, mid + tg * (s_ * (GW / 2 + 1.2)) + UP * (Z_TOP / 2), d, UP, (Ln, Z_TOP, 2.4), col=True)
            G.obox(p["stone"], mid + tg * (s_ * (GW / 2 + 0.02)) + UP * 0.6, d, UP, (Ln, 1.2, 0.08))
            for k in range(3):   # tünel fenerleri
                lp = at(g, R_IN + 2.5 + k * (Ln - 5) / 2) + tg * (s_ * (GW / 2 - 0.25)) + UP * 4.2
                G.obox(p["wood_dk"], lp + UP * 0.55, tg, UP, (0.32, 0.08, 0.32))
                G.cyl(lantern_m, lp, 0.22, 0.6, segs=10)
        G.obox(shell, mid + UP * (GH + (Z_TOP - GH) / 2), d, UP, (Ln, Z_TOP - GH, GW + 0.2), col=True)
        for k in range(int(Ln / 1.6)):
            G.obox(p["stone"], at(g, R_IN + 0.8 + k * 1.6, 0.03), d, UP, (1.5, 0.06, GW - 0.1), col=True)
        # dış cephe: kabuktan taşan taş çerçeve (iki payanda + lento + kilit taşı bandı)
        fr = at(g, R_OUT + 2.3)
        for s_ in (-1, 1):
            G.obox(p["stone"], fr + tg * (s_ * (GW / 2 + 1.0)) + UP * ((GH + 3.2) / 2), tg, UP, (2.0, GH + 3.2, 1.6), col=True)
            G.obox(band_w, fr + tg * (s_ * (GW / 2 + 1.0)) + UP * (GH + 3.3), tg, UP, (2.3, 0.3, 1.8))
            G.obox(p["stone"], fr + tg * (s_ * (GW / 2 + 1.0)) + UP * 0.4, tg, UP, (2.4, 0.8, 2.0), col=True)
        G.obox(p["stone"], fr + UP * (GH + 1.3), tg, UP, (GW + 0.2, 2.6, 1.4), col=True)
        G.obox(band_w, fr + d * 0.72 + UP * (GH + 0.2), tg, UP, (GW + 0.2, 0.3, 0.1))
        plaque(ctx, G, p, "会場" if gi == 0 else "選手", fr + d * 0.75 + UP * (GH + 1.5), w=2.6, h=1.1, face='-Y' if gi == 0 else '-X')
        # açık ahşap kanatlar: tünel duvarına yaslı (90°), demir kuşaklı
        for s_ in (-1, 1):
            leaf = at(g, R_OUT + 0.6) + tg * (s_ * (GW / 2 - 0.12)) + UP * (GH / 2)
            G.obox(K.mat("M_wood_gate_old", (0.42, 0.28, 0.18)), leaf, d, UP, (2.9, GH - 0.2, 0.18), col=True)
            for zz in (1.2, GH / 2, GH - 1.4):
                G.obox(rail, leaf + UP * (zz - GH / 2) - tg * (s_ * 0.1), d, UP, (2.9, 0.16, 0.04))
        # giriş sundurması: dört kırmızı lake sütun (taş kaide, altın başlık) + kıvrık kiremit çatı
        po = at(g, R_OUT + 6.0)
        for s_ in (-1, 1):
            for dd in (-1.9, 1.9):
                c_ = po + tg * (s_ * (GW / 2 + 0.4)) + d * dd
                G.cyl(p["stone"], c_ + UP * 0.25, 0.5, 0.5, segs=12, col=True)
                G.cyl(lacq, c_ + UP * 2.95, 0.3, 5.0, segs=12, col=True)
                G.cyl(gold, c_ + UP * 5.5, 0.38, 0.2, segs=12)
        for s_ in (-1, 1):
            G.obox(p["wood_dk"], po + tg * (s_ * (GW / 2 + 0.4)) + UP * 5.75, d, UP, (4.4, 0.35, 0.35))
        G.obox(p["wood_dk"], po + d * 1.9 + UP * 5.75, tg, UP, (GW + 1.6, 0.35, 0.35))
        G.obox(lacq, po + d * 1.95 + UP * 5.2, tg, UP, (GW + 0.6, 0.5, 0.12))
        hip(ctx.tile, ctx.rib, po + UP * 6.0, tg, d, GW / 2 + 2.0, 3.4, 2.4, 200 + gi)
        for s_ in (-1, 1):   # sundurma önünde iki asma fener
            G.cyl(lantern_m, po + d * 2.0 + tg * (s_ * 2.0) + UP * 4.4, 0.35, 0.9, segs=12)
        # basamaklar
        for k in range(3):
            G.obox(p["stone"], at(g, R_OUT + 8.6 + k * 0.6, 0.1 - k * 0.1 + 0.1), d, UP, (0.6 + 0.0, 0.25 - k * 0.0, GW + 3.0 + k * 0.6), col=True)
        if gi == 0:
            e_ = bpy.data.objects.new("gate_main", None); K._link(e_, ctx.root); e_.location = po

    # ---------------------------------------------------------------- arka yarı kapalı tribünler (beyaz sütun + sarı kıvrık çatı)
    KAGE_A = math.pi / 2
    BAL_A = 0.0
    for k in range(-5, 6):
        a = KAGE_A + k * math.radians(13.0)
        if abs(k) <= 1 or abs(a - BAL_A) < 0.2 or abs((a % (2 * math.pi)) - math.pi) < 0.2:
            continue
        d = rd(a); tg = UP.cross(d)
        zc = Z_ST + 3.4
        for rr in (R_IN + 1.0, R_ST - 0.6):
            for s in (-1, 1):
                base = at(a, rr) + tg * (s * 4.0)
                zb = Z_IN + 0.25 if rr < R_IN + 2 else Z_ST
                G.cyl(col_w, Vector((base.x, base.y, (zb + zc) / 2)), 0.3, zc - zb, segs=12, col=True)
                G.cyl(col_w, Vector((base.x, base.y, zb + 0.2)), 0.45, 0.4, segs=12)
        mid = at(a, (R_IN + R_ST) / 2 + 0.2, zc)
        G.obox(p["wood_dk"], at(a, R_IN + 1.0, zc - 0.35), tg, UP, (9.2, 0.5, 0.7))
        G.obox(p["wood_dk"], at(a, R_ST - 0.6, zc - 0.35), tg, UP, (9.2, 0.5, 0.7))
        hip(ytile, yrib, mid, tg, d, 5.6, (R_ST - R_IN) / 2 + 1.8, 3.4, k)
        # saçak altında kırmızı-beyaz perde (salınır) — anime tribün süsü
        for s in range(-3, 4):
            G.obox(lacq if s % 2 else band_w, at(a, R_IN + 0.6, zc - 1.0) + tg * (s * 1.25), tg, UP, (1.2, 0.9, 0.04))

    # ---------------------------------------------------------------- Kage locası (+Y): iki katlı köşk + iki kanat salon
    d = rd(KAGE_A)          # (0, 1)
    yb = CY + R_IN - 1.5    # loca ön kenarı (iç duvarın üstüne taşar)
    ZB = Z_IN + 2.6
    # kaide: tribünden yükselen taş kütle + ön merdivensiz balkon
    # kaide: iç duvarın arkasında taş kütle; loca döşemesi sahaya doğru konsol taşar (altında kırmızı lake dirsekler)
    yw = CY + R_IN + 0.3
    G.box(p["stone"], (0, (yw + yb + 16.5) / 2, ZB / 2), (22.0, yb + 16.5 - yw, ZB), col=True)
    G.box(K.mat("M_wood_floor_dark", (0.36, 0.24, 0.16)), (0, (yb - 0.3 + yw) / 2, ZB - 0.2), (22.6, yw - yb + 0.3, 0.4), col=True)
    for x in [(-10.5 + i * 3.0) for i in range(8)]:
        G.seg_box(lacq, (x, yw - 0.1, ZB - 2.6), (x, yb + 0.2, ZB - 0.4), 0.3, 0.3)
    G.box(lacq, (0, yw - 0.12, Z_IN + (ZB - Z_IN) / 2 + 0.1), (22.0, 0.1, ZB - Z_IN - 0.2))
    G.box(gold, (0, yw - 0.18, ZB - 0.5), (22.0, 0.06, 0.12))
    G.box(gold, (0, yw - 0.18, Z_IN + 0.35), (22.0, 0.06, 0.12))
    G.box(lacq, (0, yb - 0.05, ZB - 0.4), (22.2, 0.3, 0.8))
    for x in [(-10.5 + i * 1.5) for i in range(15)]:
        G.box(lacq, (x, yb + 0.1, ZB + 0.55), (0.12, 0.12, 1.1))
    G.box(lacq, (0, yb + 0.1, ZB + 1.12), (21.2, 0.18, 0.14))
    G.box(gold, (0, yb + 0.1, ZB + 1.24), (21.2, 0.12, 0.05))
    # zemin: kırmızı halı + tatami
    G.box(K.mat("M_cloth_carpet_red", (0.58, 0.12, 0.10)), (0, yb + 5.0, ZB + 0.02), (8.0, 7.0, 0.04))
    G.box(K.mat("M_tatami", (0.72, 0.68, 0.46)), (0, yb + 8.0, ZB + 0.01), (20.0, 15.0, 0.02))
    # sütunlar (kırmızı lake, altın başlık)
    for x in (-10.4, -5.2, 5.2, 10.4):
        for y in (yb + 0.8, yb + 15.6):
            G.cyl(lacq, (x, y, ZB + 3.0), 0.38, 6.0, segs=14, col=True)
            G.cyl(gold, (x, y, ZB + 5.9), 0.5, 0.25, segs=14)
            G.cyl(p["stone"], (x, y, ZB + 0.15), 0.6, 0.3, segs=14)
    # arka ve yan duvarlar: beyaz sıva + ahşap çerçeve, yuvarlak pencereler
    G.box(p["plaster_w"], (0, yb + 15.9, ZB + 3.0), (21.6, 0.5, 6.0), col=True)
    for x in (-11.0, 11.0):
        G.box(p["plaster_w"], (x, yb + 9.0, ZB + 3.0), (0.5, 13.0, 6.0), col=True)
        G.cyl(p["wood_dk"], (x * 1.025, yb + 9.0, ZB + 3.4), 1.3, 0.1, segs=24, axis='X')
        G.cyl(dark, (x * 1.03, yb + 9.0, ZB + 3.4), 1.15, 0.1, segs=24, axis='X')
    G.box(p["wood_dk"], (0, yb + 15.6, ZB + 5.8), (21.8, 0.6, 0.4))
    G.box(p["wood_dk"], (0, yb + 0.8, ZB + 5.8), (21.8, 0.6, 0.5))
    # arka duvarda dev 火 arması (beyaz daire üstünde kırmızı)
    G.cyl(p["wood_dk"], (0, yb + 15.6, ZB + 3.2), 2.1, 0.1, segs=32, axis='Y')
    G.cyl(ctx.m["crest_white"], (0, yb + 15.5, ZB + 3.2), 1.95, 0.1, segs=32, axis='Y')
    KN.text(ctx.root, "kage_crest_in", "火", (0, yb + 15.42, ZB + 3.2), 2.6, ctx.m["crest_red"], face='-Y', depth=0.05)
    # iki Kage koltuğu: yüksek sırtlı, kırmızı minder, altın kenar + aralarında alçak masa (çay)
    for i, sx in enumerate((-1.6, 1.6)):
        cx, cy_ = sx, yb + 4.2
        G.box(p["wood_dk"], (cx, cy_, ZB + 0.25), (1.3, 1.2, 0.5), col=True)
        G.box(K.mat("M_cloth_seat_red", (0.70, 0.16, 0.12)), (cx, cy_ - 0.05, ZB + 0.58), (1.15, 1.05, 0.16))
        G.box(p["wood_dk"], (cx, cy_ + 0.58, ZB + 1.45), (1.3, 0.14, 1.9), col=True)
        G.box(K.mat("M_cloth_seat_red", (0.70, 0.16, 0.12)), (cx, cy_ + 0.5, ZB + 1.35), (1.05, 0.06, 1.4))
        G.box(gold, (cx, cy_ + 0.58, ZB + 2.42), (1.4, 0.18, 0.08))
        for ax in (-0.62, 0.62):
            G.box(p["wood_dk"], (cx + ax, cy_, ZB + 0.82), (0.12, 1.1, 0.12))
        e_ = bpy.data.objects.new("kage_seat_%d" % i, None); K._link(e_, ctx.root)
        e_.location = (cx, cy_ - 0.1, ZB + 0.66); e_.rotation_euler = (0, 0, math.pi)
    G.box(p["wood_dk"], (0, yb + 4.0, ZB + 0.3), (1.0, 0.7, 0.06))
    for ax, ay in ((-0.4, -0.25), (0.4, -0.25), (-0.4, 0.25), (0.4, 0.25)):
        G.box(p["wood_dk"], (ax, yb + 4.0 + ay, ZB + 0.14), (0.06, 0.06, 0.28))
    G.cyl(K.mat("M_ceramic_tea", (0.82, 0.86, 0.80), rough=0.3), (0.15, yb + 4.0, ZB + 0.4), 0.07, 0.14, segs=10)
    for i, (gx, gy) in enumerate(((-4.0, 6.0), (4.0, 6.0), (-8.5, 12.0), (8.5, 12.0))):
        e_ = bpy.data.objects.new("kage_guard_%d" % i, None); K._link(e_, ctx.root); e_.location = (gx, yb + gy, ZB + 0.02)
    e_ = bpy.data.objects.new("kage_view", None); K._link(e_, ctx.root); e_.location = (0, yb + 3.0, ZB + 1.6)
    e_ = bpy.data.objects.new("field_center", None); K._link(e_, ctx.root); e_.location = (0, CY, 0.05)
    # iki katlı çatı: alt geniş kıvrık sarı çatı, üstte küçük köşk + ikinci çatı, mahyada altın süs
    hip(ytile, yrib, Vector((0, yb + 8.2, ZB + 6.2)), Vector((1, 0, 0)), Vector((0, 1, 0)), 13.4, 10.0, 4.6, 101)
    G.box(p["plaster_w"], (0, yb + 8.2, ZB + 9.3), (10.0, 8.0, 3.0), col=True)
    for x in (-4.0, -1.3, 1.3, 4.0):
        G.box(dark, (x, yb + 4.15, ZB + 9.3), (1.4, 0.06, 1.6))
        G.box(p["wood_dk"], (x, yb + 4.1, ZB + 9.3), (1.6, 0.08, 0.12))
    G.cyl(p["wood_dk"], (0, yb + 4.08, ZB + 10.1), 0.95, 0.06, segs=24, axis='Y')
    G.cyl(ctx.m["crest_white"], (0, yb + 4.03, ZB + 10.1), 0.88, 0.06, segs=24, axis='Y')
    KN.text(ctx.root, "kage_crest", "火", (0, yb + 3.99, ZB + 10.1), 1.1, ctx.m["crest_red"], face='-Y', depth=0.04)
    hip(ytile, yrib, Vector((0, yb + 8.2, ZB + 10.9)), Vector((1, 0, 0)), Vector((0, 1, 0)), 7.4, 6.0, 3.4, 102)
    G.cyl(gold, (0, yb + 8.2, ZB + 14.6), 0.35, 0.7, segs=12)
    G.cyl(gold, (0, yb + 8.2, ZB + 15.1), 0.18, 0.4, segs=12, r2=0.02)
    # kırmızı ip süsü (salınır) + iki uzun Konoha sancağı
    G.tube(ctx.m["crest_red"], [(-13.0, yb - 0.8, ZB + 5.9), (0, yb - 1.0, ZB + 4.9), (13.0, yb - 0.8, ZB + 5.9)], 0.1, segs=6)
    for sx in (-12.0, 12.0):
        G.cyl(p["wood_dk"], (sx, yb + 0.2, ZB + 5.0), 0.08, 10.0, segs=8)
        G.box(lacq, (sx + 0.0, yb + 0.15, ZB + 6.6), (1.1, 0.03, 5.0))
        G.cyl(ctx.m["crest_white"], (sx, yb + 0.12, ZB + 7.6), 0.42, 0.02, segs=18, axis='Y')
    # kanat salonları (kaynak: arkada üç salon) — beyaz sıva, pencere şeridi, sarı çatı
    for sx in (-1, 1):
        cx = sx * 22.0
        G.box(p["plaster_w"], (cx, yb + 9.0, Z_ST + 2.8), (18.0, 12.0, 5.6), col=True)
        for k in range(6):
            G.box(dark, (cx - 7.5 + k * 3.0, yb + 2.95, Z_ST + 3.2), (1.8, 0.06, 1.6))
            G.box(p["wood_dk"], (cx - 7.5 + k * 3.0, yb + 2.9, Z_ST + 2.3), (2.0, 0.1, 0.12))
        G.box(p["wood_dk"], (cx, yb + 2.9, Z_ST + 5.4), (18.2, 0.2, 0.3))
        hip(ytile, yrib, Vector((cx, yb + 9.0, Z_ST + 5.8)), Vector((1, 0, 0)), Vector((0, 1, 0)), 10.4, 7.4, 3.4, 110 + sx)

    # ---------------------------------------------------------------- yarışmacı balkonu (+X iç duvarda)
    d = rd(BAL_A); tg = UP.cross(d)
    zb = Z_IN - 3.2
    G.obox(seat_d, at(BAL_A, R_IN - 2.0, zb - 0.2), tg, d, (14.0, 4.6, 0.4), col=True)
    for s in range(-3, 4):
        G.seg_box(inner_d, at(BAL_A, R_IN - 0.3, zb - 3.2) + tg * (s * 2.2), at(BAL_A, R_IN - 3.9, zb - 0.4) + tg * (s * 2.2), 0.3, 0.3)
    G.obox(rail, at(BAL_A, R_IN - 4.2, zb + 1.1), tg, UP, (14.0, 0.1, 0.1))
    G.obox(rail, at(BAL_A, R_IN - 4.2, zb + 0.6), tg, UP, (14.0, 0.06, 0.06))
    for s in range(-7, 8):
        G.obox(rail, at(BAL_A, R_IN - 4.2, zb + 0.55) + tg * s, tg, UP, (0.07, 1.1, 0.07))
    for s in (-1, 1):
        G.obox(rail, at(BAL_A, R_IN - 2.1, zb + 1.1) + tg * (s * 7.0), d, UP, (4.2, 0.1, 0.1))
    G.obox(dark, at(BAL_A, R_IN - 0.25, zb + 1.3), tg, UP, (3.0, 2.6, 0.1))              # duvardaki kapı
    G.obox(p["wood_dk"], at(BAL_A, R_IN - 0.3, zb + 2.7), tg, UP, (3.4, 0.25, 0.2))
    for i in range(8):
        e_ = bpy.data.objects.new("contestant_%d" % i, None); K._link(e_, ctx.root)
        e_.location = at(BAL_A, R_IN - 3.2, zb) + tg * (-5.6 + i * 1.6)
    # balkonun üstünde tribün köşkü (yarışmacı salonu)
    hip(ytile, yrib, at(BAL_A, (R_IN + R_ST) / 2, Z_ST + 3.4), tg, d, 6.4, (R_ST - R_IN) / 2 + 1.6, 3.2, 120)
    for rr in (R_IN + 1.0, R_ST - 0.6):
        for s in (-1, 1):
            base = at(BAL_A, rr) + tg * (s * 4.6)
            zb2 = Z_IN + 0.25 if rr < R_IN + 2 else Z_ST
            G.cyl(col_w, Vector((base.x, base.y, (zb2 + Z_ST + 3.4) / 2)), 0.3, Z_ST + 3.4 - zb2, segs=12, col=True)

    # ---------------------------------------------------------------- saha: toprak + çimen yamaları + ağaçlar + gölet + kaya
    PX, PY = 1e6, 1e6
    field_ground(ctx, C0, R_IN, rnd)
    for k in range(7):        # sahada dağınık iri kayalar (dövüşte siper)
        a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(14, 30)
        W.boulder(G, p["stone"], (math.cos(a) * rr, CY + math.sin(a) * rr, 0.0), rnd.uniform(0.8, 1.6), 4100 + k, col=True, flat=0.75)
    trees = []
    for k in range(22):       # ağaç kümeleri: iç duvar dibinde (kaynak), kapı ve balkon önü açık
        a = rnd.uniform(0, 2 * math.pi)
        if min(abs(((a - g + math.pi) % (2 * math.pi)) - math.pi) for g in (gates[0], gates[1], BAL_A, KAGE_A)) < 0.3:
            continue
        rr = rnd.uniform(R_IN - 6.0, R_IN - 2.5)
        tx, ty = math.cos(a) * rr, CY + math.sin(a) * rr
        if (tx - PX) ** 2 / 64 + (ty - PY) ** 2 / 25 < 1.3 or any((tx - x2) ** 2 + (ty - y2) ** 2 < 16 for x2, y2 in trees):
            continue
        trees.append((tx, ty))
        FC.tree(ctx.root, "arena_tree%d" % k, "broadleaf", 4200 + k, base=(tx, ty, 0.0), h=rnd.uniform(7.0, 10.5), phase=k * 0.7)
    L.finish(ctx, anim=True, views=((25, 35), (-150, 30), (0, 75)),
             closeups=[((0, CY + R_IN + 6.0, Z_IN + 6.0), 40.0, 0, 14), ((0, CY + R_IN + 2.0, Z_IN + 3.6), 7.0, 0, 30), ((0, CY, 3.0), 40.0, 200, 18), ((R_IN - 3.0, CY, Z_IN - 2.0), 18.0, 180, 10),
                       ((0, 0, 6.0), 30.0, 20, 10)])


# ====================================================================== 3a. çiftlik evi
def farmhouse():
    ctx, G, p, q = new("dark")
    rnd = random.Random(303)
    thatch = K.mat("M_roof_thatch", (0.70, 0.60, 0.40))
    thatch_d = K.mat("M_roof_thatch_ridge_dark", (0.30, 0.25, 0.20))
    rice = K.mat("M_straw_rice_bundle", (0.86, 0.74, 0.42))
    soil = q["soil"]
    # ana ev (minka): taş temel, koyu ahşap iskelet + krem sıva dolgu, engawa verandası, kalın saman çatı
    X0, X1, Y0, Y1 = -5.5, 5.5, 1.5, 8.5
    Z0 = 0.5
    KN.plinth(G, p, X0, X1, Y0, Y1, h=Z0)
    KN.body(G, p, X0, X1, Y0, Y1, Z0, Z0 + 2.6, m=p["plaster"])
    G.box(ctx.m["dark"], (0, (Y0 + Y1) / 2, Z0 + 1.3), (X1 - X0 - 0.6, Y1 - Y0 - 0.6, 2.5), col=True)
    for x in [X0 + (X1 - X0) * k / 6 for k in range(7)]:
        G.box(p["wood_dk"], (x, Y0 - 0.02, Z0 + 1.3), (0.18, 0.1, 2.6))
        G.box(p["wood_dk"], (x, Y1 + 0.02, Z0 + 1.3), (0.18, 0.1, 2.6))
    KN.band(G, p["wood_dk"], X0, X1, Y0, Y1, Z0 + 0.15, h=0.3)
    KN.band(G, p["wood_dk"], X0, X1, Y0, Y1, Z0 + 2.5, h=0.2)
    KN.door(G, p, (-1.5, Y0, Z0), '-Y', 1.8, 2.0, kind="slide", step=False, double=True)
    KN.door(G, p, (2.0, Y0, Z0), '-Y', 1.8, 2.0, kind="slide", step=False)
    # engawa
    G.box(p["wood"], (0, Y0 - 0.6, Z0 - 0.05), (X1 - X0, 1.2, 0.1), col=True)
    for x in (X0 + 0.3, -2.0, 0.5, 3.0, X1 - 0.3):
        G.box(p["wood_dk"], (x, Y0 - 1.1, Z0 / 2), (0.12, 0.12, Z0))
    G.box(p["stone"], (-1.5, Y0 - 1.5, 0.15), (1.2, 0.6, 0.3), col=True)
    thatch_roof(G, thatch, thatch_d, 0, (Y0 + Y1) / 2, Z0 + 2.75, X1 - X0, Y1 - Y0, 3.4, ov=1.2, thick=0.7, hip_frac=0.45)
    # alet barakası (sağda): tek eğimli tahta çatı, açık ön, aletler
    SX0, SX1, SY0, SY1 = 7.0, 10.0, 2.5, 5.5
    for (x0, x1, y0, y1) in ((SX0, SX1, SY1 - 0.12, SY1), (SX0, SX0 + 0.12, SY0, SY1), (SX1 - 0.12, SX1, SY0, SY1)):
        G.box(p["wood"], ((x0 + x1) / 2, (y0 + y1) / 2, 1.2), (x1 - x0, y1 - y0, 2.4), col=True)
    for k in range(9):
        G.box(p["wood_dk"], (SX0 + 0.2 + k * 0.33, SY1 + 0.01, 1.2), (0.03, 0.03, 2.4))
    G.box(p["wood_dk"], ((SX0 + SX1) / 2, SY0, 2.1), (SX1 - SX0, 0.12, 0.12))
    for x in (SX0 + 0.06, SX1 - 0.06):
        G.box(p["wood_dk"], (x, SY0, 1.05), (0.12, 0.12, 2.1), col=True)
    G.xprism(p["wood_lt"], [(SY0 - 0.6, 2.1), (SY1 + 0.3, 2.7), (SY1 + 0.3, 2.82), (SY0 - 0.6, 2.22)], SX0 - 0.3, SX1 + 0.3, col=True)
    for k in range(12):
        G.box(p["wood_dk"], (SX0 - 0.2 + k * 0.33, (SY0 + SY1) / 2 - 0.15, 2.5), (0.04, SY1 - SY0 + 0.9, 0.04), rot=(math.atan2(0.6, SY1 - SY0 + 0.9), 0, 0))
    for k, x in enumerate((SX0 + 0.5, SX0 + 0.8, SX0 + 1.1)):          # yaslı çapa / tırmık / kürek
        G.seg_box(p["wood_lt"], (x, SY1 - 0.25, 0.05), (x + 0.1, SY1 - 0.2, 1.6), 0.04, 0.04)
        G.box(p["metal"], (x, SY1 - 0.32, 0.12 if k != 1 else 0.1), (0.18 if k != 2 else 0.22, 0.04, 0.2))
    barrel(G, p, (SX1 - 0.6, SY0 + 1.6, 0))
    G.cyl(K.mat("M_basket_wicker", (0.72, 0.58, 0.36)), (SX1 - 0.5, SY0 + 0.6, 0.2), 0.28, 0.4, segs=10, r2=0.34, col=True)
    for k in range(3):
        G.box(rice, (SX0 + 1.8, SY1 - 0.5, 0.25 + k * 0.45), (0.9, 0.6, 0.42), col=True)
    # hasa (pirinç kurutma rafı): sol önde, direkler + yatay sırıklar, sarkan demetler (salınır)
    RX0, RX1, RY = -10.5, -5.0, -1.5
    for x in (RX0, (RX0 + RX1) / 2, RX1):
        G.seg_box(p["wood_lt"], (x, RY - 0.25, 0), (x, RY, 2.2), 0.08, 0.08, col=True)
        G.seg_box(p["wood_lt"], (x, RY + 0.25, 0), (x, RY, 2.2), 0.08, 0.08)
    for z in (1.3, 1.95):
        G.cyl(p["wood_lt"], ((RX0 + RX1) / 2, RY, z), 0.04, RX1 - RX0 + 0.4, segs=6, axis='X', col=True)
        nb = 13
        for k in range(nb):
            x = RX0 + 0.25 + k * (RX1 - RX0 - 0.5) / (nb - 1)

            def build(g, k=k):
                for s in (-1, 1):
                    g.hull(rice, [(-0.08, s * 0.02, 0.0), (0.08, s * 0.02, 0.0), (-0.11, s * 0.17, -0.55), (0.11, s * 0.17, -0.55), (-0.08, s * 0.1, -0.62), (0.08, s * 0.1, -0.62)])
                g.box(thatch_d, (0, 0, 0.0), (0.18, 0.1, 0.05))
            L.sway(ctx.root, "ine%d_%d" % (int(z * 10), k), (x, RY, z + 0.02), build, ax=0.05, ay=0.03, phase=k * 0.5 + z)
    # avlu toprak + kuyu kovası
    G.box(soil, (-1.0, 0.0, 0.005), (16.0, 4.0, 0.01))
    G.cyl(p["stone"], (-8.0, 4.5, 0.4), 0.6, 0.8, segs=12, col=True)
    G.cyl(ctx.m["dark"], (-8.0, 4.5, 0.79), 0.45, 0.02, segs=12)
    for s in (-1, 1):
        G.box(p["wood_dk"], (-8.0 + s * 0.6, 4.5, 1.2), (0.08, 0.08, 1.6))
    G.box(p["wood_dk"], (-8.0, 4.5, 2.0), (1.4, 0.1, 0.1))
    L.shrub_sway(ctx.root, p, q, (5.8, 0.2, 0.0), 0.6, 330, phase=0.4)
    L.finish(ctx, anim=True, views=((30, 22), (-140, 22), (0, 60)), closeups=[((-7.5, -1.5, 1.3), 5.0, 20, 10), ((0, 1.0, 2.0), 9.0, 15, 12)])


# ====================================================================== 3b. çeltik tarlası
def paddy_plot():
    ctx, G, p, q = new()
    rnd = random.Random(404)
    water = K.mat("M_water_paddy", (0.42, 0.56, 0.52), rough=0.06)
    mud = K.mat("M_soil_paddy_mud", (0.40, 0.33, 0.24))
    bund = K.mat("M_grass_bund", (0.46, 0.60, 0.30))
    rice_m = K.mat("M_leaf_rice", (0.46, 0.68, 0.24))
    rice_l = K.mat("M_leaf_rice_light", (0.60, 0.78, 0.30))
    X, Y = 15.0, 20.0
    # iki teras: ön (z 0) ve arka (z 0,5); her teras iki tava, toprak setlerle çevrili
    terraces = [(0.0, 0.0, 9.6), (0.5, 10.4, 20.0)]
    for ti, (zb, y0, y1) in enumerate(terraces):
        if zb > 0:
            G.box(mud, (0, (y0 + y1) / 2, zb / 2), (2 * X, y1 - y0 + 0.8, zb), col=True)
            G.xprism(bund, [(y0 - 0.4, 0.0), (y0 + 0.2, zb + 0.25), (y0 + 0.6, zb + 0.25), (y0 + 0.6, 0.0)], -X, X, col=True)
        for (x0, x1) in ((-X, -0.3), (0.3, X)):
            # su yüzü + çamur dip
            G.box(mud, ((x0 + x1) / 2, (y0 + y1) / 2, zb + 0.01), (x1 - x0, y1 - y0, 0.02), col=True)
            G.box(water, ((x0 + x1) / 2, (y0 + y1) / 2, zb + 0.08), (x1 - x0 - 0.5, y1 - y0 - 0.5, 0.02))
        # setler (azemichi): dış kenar + orta set (yürünür)
        for (cx, cy, sx, sy) in ((0, y0 + 0.2, 2 * X, 0.5), (0, y1 - 0.2, 2 * X, 0.5), (-X + 0.25, (y0 + y1) / 2, 0.5, y1 - y0), (X - 0.25, (y0 + y1) / 2, 0.5, y1 - y0), (0, (y0 + y1) / 2, 0.8, y1 - y0)):
            G.box(bund, (cx, cy, zb + 0.12), (sx, sy, 0.24), col=True)
        # su girişi (setteki küçük oluk) — tahta
        G.box(p["wood"], (0, (y0 + y1) / 2, zb + 0.2), (0.9, 0.25, 0.08))
        # pirinç: sıra sıra öbekler, her sıra bir pivot (rüzgârda dalga)
        for (x0, x1) in ((-X + 0.7, -0.8), (0.8, X - 0.7)):
            SP = 0.55
            nrow = int((y1 - y0 - 1.2) / SP)
            for r_ in range(nrow):
                yy = y0 + 0.75 + r_ * SP

                def build(g, x0=x0, x1=x1, sd=r_ + ti * 100 + int(x0)):
                    # her öbek 4 yaprak; yaprak = iki yüzlü ince üçgen (ön + 1 mm arkada ters yüz)
                    r2 = random.Random(sd)
                    ncl = int((x1 - x0) / SP)
                    for c_ in range(ncl):
                        x = x0 - (x0 + x1) / 2 + c_ * SP + r2.uniform(-0.05, 0.05)
                        for b in range(4):
                            a = b * 1.57 + r2.uniform(-0.4, 0.4)
                            hh = r2.uniform(0.5, 0.75)
                            dv = Vector((math.cos(a), math.sin(a), 0))
                            tip = Vector((x, 0, 0)) + dv * r2.uniform(0.12, 0.2) + Vector((0, 0, hh))
                            sv = UP.cross(dv) * 0.025
                            base = Vector((x, 0, 0))
                            nrm = sv.cross(tip - base).normalized() * 0.001
                            m = rice_m if (b + c_) % 3 else rice_l
                            bm = g._bm(m, False)
                            v = [bm.verts.new(tuple(q)) for q in (base - sv, base + sv, tip)]
                            bm.faces.new(v)
                            w = [bm.verts.new(tuple(q + nrm)) for q in (base - sv, base + sv, tip)]
                            bm.faces.new((w[2], w[1], w[0]))
                L.sway(ctx.root, "rice_%d_%d_%d" % (ti, int(x0), r_), ((x0 + x1) / 2, yy, zb + 0.06), build, ax=0.06, ay=0.03, phase=yy * 0.35)
    # kenarda korkuluk kazığı + korkuluk (kakashi) yerine kuş kovucu ip: iki kazık arası salınan kâğıt şeritler
    for x in (-X + 0.3, X - 0.3):
        G.box(p["wood_lt"], (x, 5.0, 0.7), (0.08, 0.08, 1.4), col=True)
    for k in range(10):
        x = -X + 0.3 + (2 * X - 0.6) * (k + 0.5) / 10

        def build(g):
            g.box(K.mat("M_paper_scare_strip", (0.95, 0.92, 0.85)), (0, 0, -0.15), (0.05, 0.005, 0.3))
        L.sway(ctx.root, "scare%d" % k, (x, 5.0, 1.32), build, ax=0.25, ay=0.1, phase=k * 0.7)
    G.tube(q["rope"], [(-X + 0.3, 5.0, 1.35), (0, 5.0, 1.2), (X - 0.3, 5.0, 1.35)], 0.008, segs=4)
    L.finish(ctx, anim=True, views=((25, 30), (-150, 25), (0, 70)), closeups=[((-6.0, 4.0, 0.5), 6.0, 20, 18)])


# ====================================================================== 4. yatırım arsası
def invest_plot():
    ctx, G, p, q = new()
    rnd = random.Random(505)
    S = 18.0
    string = K.mat("M_rope_survey_string", (0.95, 0.90, 0.80))
    G.box(q["soil"], (0, S / 2, 0.005), (S, S, 0.01))
    # alçak ahşap çit (ön ortada giriş açıklığı)
    post = []
    for si, side in enumerate(((-S / 2, 0, -1.5, 0), (1.5, 0, S / 2, 0), (-S / 2, S, S / 2, S), (-S / 2, 0, -S / 2, S), (S / 2, 0, S / 2, S))):
        a = Vector((side[0], side[1], 0)); b = Vector((side[2], side[3], 0))
        W.wood_rail(G, ctx.root, "fence%d" % si, a, b, 1.0, p["wood"], p["wood_lt"], step=2.0, post=0.1)
    # tabela: iki ayaklı pano (建設予定地 = inşaat yeri) + yaprak arması
    G.box(p["wood_dk"], (-3.0, -0.6, 0.9), (0.1, 0.1, 1.8), col=True)
    G.box(p["wood_dk"], (-1.6, -0.6, 0.9), (0.1, 0.1, 1.8), col=True)
    G.box(p["wood_lt"], (-2.3, -0.66, 1.35), (1.6, 0.05, 0.9), col=True)
    KN.text(ctx.root, "sign1", "建設予定地", (-2.3, -0.69, 1.5), 0.22, ctx.m["ink"], face='-Y', depth=0.012)
    KN.text(ctx.root, "sign2", "木ノ葉", (-2.3, -0.69, 1.12), 0.16, ctx.m["crest_red"], face='-Y', depth=0.012)
    # kazıklar + ip: arsaya çizilmiş bina izi (10 x 8)
    corners = [(-5.0, 5.0), (5.0, 5.0), (5.0, 13.0), (-5.0, 13.0)]
    for (x, y) in corners + [(0, 5.0), (0, 13.0), (-5.0, 9.0), (5.0, 9.0)]:
        G.box(p["wood_lt"], (x, y, 0.3), (0.05, 0.05, 0.6))
        G.box(ctx.m["crest_red"], (x, y, 0.56), (0.055, 0.055, 0.06))
    for i in range(4):
        a = corners[i]; b = corners[(i + 1) % 4]
        G.seg_box(string, (a[0], a[1], 0.45), (b[0], b[1], 0.45), 0.008, 0.008)
    # kereste yığını + taş yığını + küçük el arabası
    for r_ in range(4):
        for k in range(5 - r_):
            G.cyl(p["wood_lt"], (5.5, 15.0 - 0.9 + k * 0.32 + r_ * 0.16, 0.16 + r_ * 0.28), 0.15, 3.6, segs=8, axis='X', col=True)
    for k in range(3):
        G.box(p["wood_dk"], (5.5 + (k - 1) * 1.6, 15.0, 0.05), (0.15, 2.0, 0.1))
    for k in range(4):
        G.box(p["wood"], (-6.0, 15.5, 0.06 + k * 0.1), (3.0, 0.25, 0.08), rot=(0, 0, 0.02 * k))
        G.box(p["wood"], (-6.0, 15.85, 0.06 + k * 0.1), (3.0, 0.25, 0.08))
    for k in range(6):
        W.boulder(G, p["stone"], (-6.0 + rnd.uniform(-0.8, 0.8), 12.0 + rnd.uniform(-0.6, 0.6), 0.15), rnd.uniform(0.25, 0.4), 5100 + k)
    # el arabası (iki tekerli daisha)
    cx, cy = 3.0, 2.5
    G.box(p["wood"], (cx, cy, 0.6), (1.0, 1.6, 0.06), col=True)
    for s in (-1, 1):
        G.box(p["wood_dk"], (cx + s * 0.5, cy, 0.72), (0.05, 1.6, 0.2))
        G.seg_box(p["wood_dk"], (cx + s * 0.4, cy - 0.8, 0.6), (cx + s * 0.4, cy - 1.8, 0.9), 0.06, 0.06)
        wheel(G, p, (cx + s * 0.62, cy + 0.2, 0.45), 0.45, axis='X')
    G.cyl(p["wood_dk"], (cx, cy + 0.2, 0.45), 0.04, 1.3, segs=6, axis='X')
    G.box(p["wood_dk"], (cx, cy - 1.8, 0.9), (0.9, 0.05, 0.05))
    G.box(p["wood_lt"], (cx, cy - 1.0, 0.3), (0.05, 0.05, 0.6))
    for k in range(2):
        G.box(p["wood_lt"], (cx, cy + 0.2, 0.72 + k * 0.1), (0.9, 0.2, 0.08))
    crate(G, p, (cx + 1.3, cy + 0.6, 0), 0.5)
    L.finish(ctx, anim=False, views=((30, 30), (-140, 25), (0, 70)), closeups=[((-2.3, -0.6, 1.2), 3.5, 10, 8), ((3.0, 3.0, 0.6), 4.0, 30, 20)])


# ====================================================================== 5. Kage yatırım binaları
def dojo():
    ctx, G, p, q = new("dark")
    X0, X1, Y0, Y1 = -8.0, 8.0, 1.5, 18.5
    Z0, Hh = 0.6, 5.0
    KN.plinth(G, p, X0, X1, Y0, Y1, h=Z0)
    # ahşap tahta kaplama + koyu iskelet
    KN.body(G, p, X0, X1, Y0, Y1, Z0, Z0 + Hh, m=p["wood"])
    G.box(ctx.m["dark"], (0, (Y0 + Y1) / 2, Z0 + Hh / 2), (X1 - X0 - 0.6, Y1 - Y0 - 0.6, Hh - 0.1), col=True)
    for x in [X0 + (X1 - X0) * k / 8 for k in range(9)]:
        G.box(p["wood_dk"], (x, Y0 - 0.03, Z0 + Hh / 2), (0.22, 0.12, Hh))
    for y in [Y0 + (Y1 - Y0) * k / 8 for k in range(9)]:
        for x in (X0 - 0.03, X1 + 0.03):
            G.box(p["wood_dk"], (x, y, Z0 + Hh / 2), (0.12, 0.22, Hh))
    KN.band(G, p["plaster_w"], X0, X1, Y0, Y1, Z0 + Hh - 0.7, h=1.0, out=0.04)
    KN.band(G, p["wood_dk"], X0, X1, Y0, Y1, Z0 + 0.3, h=0.6, out=0.06)
    # yan yüzlerde yüksek kafesli pencereler (renji-mado)
    for y in (5.0, 9.0, 13.0, 16.0):
        for face, x in (('-X', X0), ('+X', X1)):
            KN.win(G, p, (x, y, Z0 + 3.0), face, 1.6, 0.8, grid=(6, 1), sill=False)
    # irimoya çatı (kırma + beşik), koyu kiremit
    G.roof(ctx.tile, ctx.rib, 0, (Y0 + Y1) / 2, Z0 + Hh + 0.1, X1 - X0, Y1 - Y0, 4.2, ov=1.4, kind='hip', axis='Y', thick=0.3, rib=0.4, rib_w=0.14, rib_h=0.08, hip_frac=0.55)
    # giriş: ahşap basamaklar + üstünde karahafu saçak + büyük 道 levhası
    for k in range(3):
        G.box(p["stone"], (0, Y0 - 0.4 - k * 0.4, (3 - k) * Z0 / 3 / 2), (4.0, 0.4, (3 - k) * Z0 / 3), col=True)
    KN.door(G, p, (0, Y0, Z0), '-Y', 3.2, 2.8, kind="slide", step=False, double=True)
    for s in (-1, 1):
        G.box(p["wood_dk"], (s * 2.2, Y0 - 1.6, Z0 / 2 + 1.8), (0.28, 0.28, 3.6 + Z0), col=True)
    G.roof(ctx.tile, ctx.rib, 0, Y0 - 0.9, Z0 + 3.7, 4.4, 1.8, 1.2, ov=0.5, kind='gable', axis='Y', thick=0.2, rib=0.3, rib_w=0.12, rib_h=0.07)
    plaque(ctx, G, p, "道", (0, Y0 - 0.08, Z0 + 4.1), w=1.3, h=1.3, face='-Y')
    # önde iki makiwara + taş fener
    straw = K.mat("M_rope_straw", (0.86, 0.76, 0.48))
    for x in (-5.5, 5.5):
        G.box(p["wood_lt"], (x, -0.5, 0.75), (0.15, 0.15, 1.5), col=True)
        G.box(straw, (x, -0.58, 1.1), (0.18, 0.06, 0.45))
    L.toro(G, p, q, (-3.5, -0.4, 0), s=0.8)
    L.toro(G, p, q, (3.5, -0.4, 0), s=0.8)
    L.finish(ctx, anim=False, views=((30, 22), (-140, 22), (0, 60)), closeups=[((0, 0.5, 3.5), 8.0, 10, 8)])


def forge():
    ctx, G, p, q = new("dark")
    brick = K.mat("M_brick_forge", (0.60, 0.34, 0.24))
    coal = K.mat("M_forge_coal_dark", (0.12, 0.10, 0.09))
    glow = K.mat("M_forge_glow", (1.0, 0.45, 0.10), emit=(1.0, 0.40, 0.08))
    glow.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4.0
    iron = K.mat("M_metal_anvil", (0.22, 0.22, 0.24), rough=0.4, metal=0.8)
    # arka kapalı atölye (sıva + ahşap) + önde açık ocak sundurması
    X0, X1 = -5.0, 5.0
    KN.plinth(G, p, X0, X1, 5.0, 10.0, h=0.3)
    KN.body(G, p, X0, X1, 5.0, 10.0, 0.3, 3.6, m=p["plaster"])
    G.box(ctx.m["dark"], (0, 7.5, 1.95), (9.4, 4.4, 3.2), col=True)
    G.roof(ctx.tile, ctx.rib, 0, 7.5, 3.65, 10.0, 5.0, 2.0, ov=0.7, kind='gable', thick=0.22, rib=0.36, rib_w=0.12, rib_h=0.07)
    KN.door(G, p, (2.5, 5.0, 0.3), '-Y', 1.6, 2.2, kind="wood", step=False)
    plaque(ctx, G, p, "鍛", (-2.5, 4.92, 2.6), w=1.0, h=1.0, face='-Y')
    # sundurma: dört direk + tek eğimli çatı, toprak zemin
    G.box(q["soil"], (0, 2.4, 0.01), (10.0, 5.2, 0.02))
    for x in (X0 + 0.15, -1.6, 1.6, X1 - 0.15):
        G.box(p["wood_dk"], (x, 0.2, 1.6), (0.22, 0.22, 3.2), col=True)
    G.box(p["wood_dk"], (0, 0.2, 3.1), (10.2, 0.22, 0.24), col=True)
    G.roof(ctx.tile, ctx.rib, 0, 2.5, 3.05, 10.0, 4.8, 0.55, ov=0.4, kind='shed', shed_dir='-Y', thick=0.15, rib=0.34, rib_w=0.11, rib_h=0.06)
    # ocak (hodo): tuğla gövde, kor yatağı (ışıklı, nabız), davlumbaz + baca
    hx, hy = -2.3, 3.8
    G.box(brick, (hx, hy, 0.45), (1.8, 1.4, 0.9), col=True)
    G.box(coal, (hx, hy - 0.05, 0.92), (1.1, 0.8, 0.06))
    pv = BK.pivot(ctx.root, "forge_glow", (hx, hy - 0.05, 0.93))
    g = BK.Geo(pv)
    rnd = random.Random(7)
    for k in range(14):
        g.sphere(glow, (rnd.uniform(-0.45, 0.45), rnd.uniform(-0.3, 0.3), 0.02), rnd.uniform(0.06, 0.12), segs=6, rings=3, scale=(1, 1, 0.6))
    g.flush()
    pulse(pv, amp=0.35, phase=0.0, harm=2)
    pv2 = BK.pivot(ctx.root, "forge_glow2", (hx, hy - 0.1, 0.96))
    g = BK.Geo(pv2)
    for k in range(6):
        g.sphere(glow, (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.2, 0.2), 0.03), rnd.uniform(0.05, 0.08), segs=6, rings=3)
    g.flush()
    pulse(pv2, amp=0.5, phase=1.7, harm=3)
    G.hull(brick, [(hx - 0.9, hy - 0.7, 1.9), (hx + 0.9, hy - 0.7, 1.9), (hx - 0.9, hy + 0.7, 1.9), (hx + 0.9, hy + 0.7, 1.9),
                   (hx - 0.35, hy + 0.2, 2.9), (hx + 0.35, hy + 0.2, 2.9), (hx - 0.35, hy + 0.6, 2.9), (hx + 0.35, hy + 0.6, 2.9)], col=True)
    for s in (-1, 1):
        G.box(brick, (hx + s * 0.8, hy + 0.5, 1.4), (0.2, 0.4, 1.0), col=True)
    G.box(brick, (hx, hy + 0.4, 4.2), (0.7, 0.5, 2.6), col=True)
    # körük (fuigo): yatay ahşap kutu + iten kol (ileri-geri)
    G.box(p["wood"], (hx + 1.6, hy + 0.1, 0.45), (0.8, 1.1, 0.7), col=True)
    G.box(p["wood_dk"], (hx + 1.0, hy + 0.1, 0.55), (0.4, 0.12, 0.12))
    pvb = BK.pivot(ctx.root, "bellows_handle", (hx + 1.6, hy - 0.45, 0.55))
    g = BK.Geo(pvb)
    g.box(p["wood_dk"], (0, -0.25, 0), (0.06, 0.5, 0.06))
    g.box(p["wood_dk"], (0, -0.5, 0), (0.4, 0.05, 0.05))
    g.flush()
    P.swing(pvb, az=0.25, phase=0.0, harm=2)
    # örs + kütük, su teknesi, alet askısı
    G.cyl(p["wood_dk"], (0.6, 2.4, 0.3), 0.35, 0.6, segs=10, col=True)
    G.hull(iron, [(0.25, 2.25, 0.6), (0.95, 2.25, 0.6), (0.25, 2.55, 0.6), (0.95, 2.55, 0.6), (0.15, 2.22, 0.82), (1.1, 2.22, 0.82),
                  (0.15, 2.58, 0.82), (1.1, 2.58, 0.82), (1.45, 2.4, 0.8)], col=True)
    G.box(p["wood"], (2.4, 3.0, 0.3), (1.2, 0.6, 0.6), col=True)
    G.box(K.mat("M_water_quench", (0.25, 0.32, 0.34), rough=0.1), (2.4, 3.0, 0.58), (1.05, 0.45, 0.02))
    G.box(p["wood_dk"], (3.6, 4.9, 1.8), (1.6, 0.08, 0.1))
    for k in range(4):
        G.box(iron, (3.0 + k * 0.4, 4.85, 1.45), (0.04, 0.03, 0.65))
    for k in range(3):
        G.seg_box(iron, (-4.4 + k * 0.25, 4.7, 0.05), (-4.5 + k * 0.25, 4.85, 1.2), 0.05, 0.05)
    barrel(G, p, (4.2, 1.2, 0))
    crate(G, p, (-4.2, 1.0, 0), 0.6)
    L.finish(ctx, anim=True, views=((30, 22), (-140, 22), (10, 55)), closeups=[((-1.0, 3.0, 1.0), 5.0, 15, 15)])


def fish_market():
    ctx, G, p, q = new("blue")
    rnd = random.Random(606)
    ice = K.mat("M_ice_box_white", (0.86, 0.92, 0.95), rough=0.3)
    ice_c = K.mat("M_ice_crushed", (0.80, 0.90, 0.96), rough=0.15)
    fish = K.mat("M_food_fish_silver", (0.66, 0.70, 0.74), rough=0.3, metal=0.3)
    fish_r = K.mat("M_food_fish_red", (0.86, 0.36, 0.28), rough=0.35)
    X, Y0, Y1 = 7.0, 1.0, 11.0
    G.box(p["concrete"], (0, (Y0 + Y1) / 2, 0.075), (2 * X + 1.0, Y1 - Y0 + 1.0, 0.15), col=True)
    for x in (-X, -X / 3, X / 3, X):
        for y in (Y0, Y1):
            G.box(p["wood_dk"], (x, y, 0.15 + 2.0), (0.26, 0.26, 4.0), col=True)
    for y in (Y0, Y1):
        G.box(p["wood_dk"], (0, y, 4.15), (2 * X + 0.4, 0.26, 0.3), col=True)
    for x in (-X, -X / 3, X / 3, X):
        G.box(p["wood_dk"], (x, (Y0 + Y1) / 2, 4.15), (0.26, Y1 - Y0, 0.3))
    G.roof(ctx.tile, ctx.rib, 0, (Y0 + Y1) / 2, 4.35, 2 * X, Y1 - Y0, 2.2, ov=1.0, kind='gable', thick=0.18, rib=0.36, rib_w=0.12, rib_h=0.07)
    # 魚 levhası (çatı altından asılı, iki zincir)
    plaque(ctx, G, p, "魚", (0, Y0 - 0.3, 3.4), w=1.4, h=1.0, face='-Y')
    for s in (-1, 1):
        G.box(p["metal"], (s * 0.6, Y0 - 0.3, 3.95), (0.03, 0.03, 0.15))
    # tezgâhlar: eğik tahta tezgâh + buz yatağı + balıklar; buz sandıkları; sepetler
    for k, x in enumerate((-4.6, 0.0, 4.6)):
        for (y, face) in ((3.0, -1), (9.0, 1)):
            G.box(p["wood"], (x, y, 0.5), (3.2, 1.3, 0.7), col=True)
            G.box(p["wood_lt"], (x, y, 0.9), (3.3, 1.4, 0.06), rot=(face * 0.12, 0, 0), col=True)
            G.box(ice_c, (x, y, 0.95), (3.0, 1.2, 0.06), rot=(face * 0.12, 0, 0))
            for j in range(7):
                fx = x - 1.3 + j * 0.43
                fy = y + rnd.uniform(-0.35, 0.35)
                fz = 1.0 - face * (fy - y) * 0.12
                m = fish_r if (j + k) % 3 == 0 else fish
                G.sphere(m, (fx, fy, fz), 0.08, segs=8, rings=4, scale=(2.4, 0.55, 0.6))
                G.box(m, (fx + 0.22, fy, fz), (0.08, 0.02, 0.1))
            # buz sandıkları
            for j in range(2):
                bx = x - 0.8 + j * 1.6
                by = y - face * 1.2
                G.box(ice, (bx, by, 0.4), (0.9, 0.6, 0.5), col=True)
                G.box(ice_c, (bx, by, 0.66), (0.82, 0.52, 0.04))
            # fiyat kâğıdı
            G.box(ctx.m["sign"], (x, y - face * 0.7, 1.1), (0.4, 0.02, 0.25))
    for k in range(5):
        G.cyl(K.mat("M_basket_wicker", (0.72, 0.58, 0.36)), (-6.0 + k * 0.6, 6.0, 0.35), 0.25, 0.4, segs=10, r2=0.3, col=True)
    for k, x in enumerate((-X, X)):
        KN.hang_lantern(ctx.root, "lantern%d" % k, (x * 0.8, Y0, 3.4), p, r=0.2, h=0.45, red=True, seed=k, phase=k * 1.2)
    # cephe ucunda noren (salınır)
    KN.noren(ctx.root, "noren", -2.4, 2.4, 3.95, 0.6, Y0 - 0.15, 4, p["cloth_blue"], ctx.m["crest_white"], p["wood_dk"], mark='disc')
    L.finish(ctx, anim=True, views=((30, 22), (-140, 22), (0, 60)), closeups=[((0, 2.5, 1.2), 5.0, 15, 20)])


def quarry_yard():
    ctx, G, p, q = new("dark")
    rnd = random.Random(707)
    granite = K.mat("M_stone_cut_block", (0.72, 0.70, 0.66))
    granite2 = K.mat("M_stone_cut_block_warm", (0.78, 0.72, 0.62))
    S = 16.0
    G.box(K.mat("M_gravel_quarry", (0.66, 0.64, 0.60)), (0, S / 2, 0.005), (S, S, 0.01))
    for si, side in enumerate(((-S / 2, 0, -2.0, 0), (2.0, 0, S / 2, 0), (-S / 2, S, S / 2, S), (-S / 2, 0, -S / 2, S), (S / 2, 0, S / 2, S))):
        W.wood_rail(G, ctx.root, "fence%d" % si, Vector((side[0], side[1], 0)), Vector((side[2], side[3], 0)), 1.1, p["wood"], p["wood_lt"], step=2.0, post=0.12)
    # 石 tabelası: kapı dikmesi üstünde
    for s in (-1, 1):
        G.box(p["wood_dk"], (s * 2.0, 0, 1.6), (0.22, 0.22, 3.2), col=True)
    G.box(p["wood_dk"], (0, 0, 3.1), (4.6, 0.24, 0.24), col=True)
    plaque(ctx, G, p, "石", (0, -0.15, 2.5), w=0.9, h=0.9, face='-Y')
    # kesilmiş bloklar: istifler + tek tek
    for r_ in range(3):
        for k in range(4 - r_):
            G.box(granite if (k + r_) % 2 else granite2, (-5.0 + k * 1.25 + r_ * 0.6, 12.0, 0.4 + r_ * 0.8), (1.2, 1.0, 0.78), col=True)
    for k in range(5):
        G.box(granite2, (4.5 + rnd.uniform(-0.6, 0.6), 4.0 + k * 1.3, 0.3), (1.0, 0.9, 0.6), rot=(0, 0, rnd.uniform(-0.2, 0.2)), col=True)
    for k in range(5):
        W.boulder(G, p["stone"], (-5.5 + rnd.uniform(-1, 1), 4.5 + rnd.uniform(-1, 1), 0.5), rnd.uniform(0.7, 1.1), 7100 + k)
    # kesim tezgâhı: blok üstünde yarım kesilmiş taş + keski / tokmak + kama dizisi
    G.box(p["wood"], (0.5, 5.5, 0.4), (2.4, 1.2, 0.8), col=True)
    G.box(granite, (0.5, 5.5, 1.1), (1.6, 0.9, 0.6), col=True)
    for k in range(5):
        G.box(p["metal"], (-0.1 + k * 0.3, 5.5, 1.43), (0.05, 0.12, 0.1))
    G.seg_box(p["wood_lt"], (1.6, 5.2, 0.82), (2.2, 5.0, 0.82), 0.04, 0.04)
    G.box(p["wood_dk"], (1.6, 5.2, 0.85), (0.14, 0.2, 0.14))
    # ahşap vinç: A çatkı + döner bum + ip + asılı kanca (sallanır) + kaldırılan blok
    cx, cy = 2.0, 11.0
    for s in (-1, 1):
        G.seg_box(p["wood"], (cx + s * 1.4, cy - 0.6, 0), (cx, cy, 6.0), 0.25, 0.25, col=True)
        G.seg_box(p["wood"], (cx + s * 1.4, cy + 0.6, 0), (cx, cy, 6.0), 0.25, 0.25, col=True)
    G.seg_box(p["wood_dk"], (cx - 1.2, cy, 1.0), (cx + 1.2, cy, 1.0), 0.18, 0.18)
    G.seg_box(p["wood_dk"], (cx, cy, 5.6), (cx + 4.0, cy - 1.5, 6.6), 0.22, 0.22)
    G.cyl(p["wood_dk"], (cx, cy, 1.4), 0.25, 0.9, segs=8, axis='X')                     # vinç tamburu
    G.cyl(q["rope"], (cx, cy, 1.4), 0.28, 0.6, segs=8, axis='X')
    G.tube(q["rope"], [(cx, cy, 1.4), (cx, cy, 6.0), (cx + 4.0, cy - 1.5, 6.55)], 0.025, segs=4)
    hook_top = (cx + 4.0, cy - 1.5, 6.5)

    def build(g):
        g.tube(q["rope"], [(0, 0, 0), (0, 0, -3.2)], 0.025, segs=4)
        g.box(p["metal"], (0, 0, -3.3), (0.12, 0.06, 0.2))
        for s in (-1, 1):
            g.seg_box(q["rope"], (0, 0, -3.35), (s * 0.45, 0, -3.9), 0.03, 0.03)
        g.box(granite2, (0, 0, -4.25), (1.0, 0.8, 0.7))
    L.sway(ctx.root, "crane_load", hook_top, build, ax=0.03, ay=0.03, phase=0.2)
    # küçük alet barakası
    G.box(p["wood"], (-6.5, 2.0, 1.0), (1.8, 1.6, 2.0), col=True)
    G.xprism(p["wood_dk"], [(1.0, 2.0), (3.0, 2.4), (3.0, 2.5), (1.0, 2.1)], -7.5, -5.5, col=True)
    for k in range(3):
        G.seg_box(p["wood_lt"], (-5.5 + k * 0.2, 1.1, 0.05), (-5.45 + k * 0.2, 1.2, 1.3), 0.04, 0.04)
    L.finish(ctx, anim=True, views=((30, 25), (-140, 22), (0, 65)), closeups=[((2.0, 8.5, 3.0), 9.0, 20, 15)])


# ====================================================================== 6. yetimhane
def orphan_shelter():
    ctx, G, p, q = new("blue")
    rnd = random.Random(808)
    board = K.mat("M_wood_board_worn", (0.70, 0.54, 0.36))
    board_d = K.mat("M_wood_board_worn_dark", (0.52, 0.38, 0.25))
    patch = K.mat("M_roof_metal_patch_rust", (0.58, 0.40, 0.30), rough=0.6, metal=0.3)
    patch2 = K.mat("M_roof_metal_patch_grey", (0.55, 0.56, 0.58), rough=0.6, metal=0.3)
    tin = K.mat("M_roof_metal_blue", (0.34, 0.46, 0.62), rough=0.5, metal=0.3)
    tin_r = K.mat("M_roof_metal_blue_rib", (0.26, 0.36, 0.50), rough=0.5, metal=0.3)
    X0, X1, Y0, Y1 = -6.0, 6.0, 2.0, 7.0
    G.box(p["concrete"], (0, (Y0 + Y1) / 2 - 0.4, 0.2), (X1 - X0 + 1.0, Y1 - Y0 + 1.8, 0.4), col=True)       # kaide (kaynak)
    KN.body(G, p, X0, X1, Y0, Y1, 0.4, 3.4, m=board)
    G.box(ctx.m["dark"], (0, (Y0 + Y1) / 2, 1.9), (X1 - X0 - 0.6, Y1 - Y0 - 0.6, 2.9), col=True)
    # yatay tahta kaplama çizgileri + eski lekeler
    for k in range(14):
        z = 0.5 + k * 0.21
        G.box(board_d, (0, Y0 - 0.02, z), (X1 - X0, 0.02, 0.025))
        G.box(board_d, (X0 - 0.02, (Y0 + Y1) / 2, z), (0.02, Y1 - Y0, 0.025))
        G.box(board_d, (X1 + 0.02, (Y0 + Y1) / 2, z), (0.02, Y1 - Y0, 0.025))
    for k in range(5):
        G.box(board_d, (rnd.uniform(X0 + 0.5, X1 - 0.5), Y0 - 0.025, rnd.uniform(0.6, 1.2)), (rnd.uniform(0.3, 0.8), 0.01, rnd.uniform(0.2, 0.5)))
    for x in (-4.5, -2.5, 0.5, 2.5, 4.5):
        KN.win(G, p, (x, Y0, 2.3), '-Y', 1.0, 0.7, grid=(2, 2), sill=False)
    KN.door(G, p, (-0.9, Y0, 0.4), '-Y', 1.0, 2.1, kind="wood", step=False)
    # kaynak gibi: alçak önde tek eğim + üstte beşik (pencere şeridi araya), mavi oluklu metal
    G.roof(tin, tin_r, 0, (Y0 + Y1) / 2, 3.45, X1 - X0, Y1 - Y0, 1.6, ov=0.5, kind='gable', thick=0.12, rib=0.26, rib_w=0.07, rib_h=0.04)
    # yamalar (paslı / gri levha parçaları, çatı eğimine oturur) + taşla bastırılmış köşe
    sl = math.atan2(1.6, (Y1 - Y0) / 2 + 0.5)
    for k, (x, f, m) in enumerate(((-3.6, 0.4, patch), (1.2, 0.65, patch2), (3.9, 0.3, patch))):
        y = Y0 - 0.5 + ((Y1 - Y0) / 2 + 0.5) * f
        z = 3.45 + 1.6 * f + 0.07
        G.box(m, (x, y, z), (1.3, 1.0, 0.04), rot=(-sl, 0, rnd.uniform(-0.1, 0.1)))
        G.sphere(p["stone"], (x + 0.5, y - 0.3, z + 0.12), 0.12, segs=6, rings=4)
    # basamaklar + saçak
    for k in range(2):
        G.box(p["concrete"], (-0.9, Y0 - 1.3 - k * 0.35, 0.1 + 0.1 * (1 - k)), (1.6, 0.35, 0.2 + 0.2 * (1 - k)), col=True)
    KN.shed_hood(G, (-0.9, Y0, 2.75), Vector((1, 0, 0)), Vector((0, -1, 0)), 2.0, 0.9, 0.3, (tin, tin_r))
    # çamaşır ipi: iki direk + ip + salınan çamaşırlar
    G.box(p["wood_lt"], (-8.5, 0.0, 1.1), (0.1, 0.1, 2.2), col=True)
    G.box(p["wood_lt"], (-8.5, 5.0, 1.1), (0.1, 0.1, 2.2), col=True)
    G.tube(q["rope"], [(-8.5, 0.0, 2.1), (-8.5, 2.5, 1.95), (-8.5, 5.0, 2.1)], 0.01, segs=4)
    cols = [p["cloth_w"], p["cloth_red"], p["cloth_blue"], K.mat("M_cloth_yellow", (0.92, 0.80, 0.36)), p["cloth_w"], K.mat("M_cloth_green", (0.45, 0.62, 0.40))]
    for k in range(6):
        y = 0.5 + k * 0.72
        zz = 2.1 - 0.15 * math.sin(math.pi * y / 5.0)
        w = 0.5 if k % 2 else 0.4
        h = 0.55 if k % 3 else 0.35

        def build(g, w=w, h=h, m=cols[k]):
            g.box(m, (0, 0, -h / 2), (0.015, w, h))
            g.box(p["wood_lt"], (0, 0, 0.0), (0.03, 0.03, 0.05))
        L.sway(ctx.root, "laundry%d" % k, (-8.5, y, zz), build, ax=0.03, ay=0.18, phase=k * 0.8)
    # sebze bahçesi: toprak sıralar + yapraklı bitkiler (salınır)
    for r_ in range(4):
        y = 9.0 + r_ * 0.9
        G.box(q["soil"], (5.0, y, 0.08), (5.0, 0.55, 0.16), col=True)

        r2 = random.Random(800 + r_)
        paths = []
        for k in range(10):
            x = 2.8 + k * 0.48 + r2.uniform(-0.05, 0.05)
            for j in range(3):
                a = j * 2.1 + r2.uniform(-0.4, 0.4)
                paths.append([Vector((x, y, 0.16)), Vector((x + math.cos(a) * 0.08, y + math.sin(a) * 0.08, 0.3 + 0.05 * (r_ % 2)))])
        FC.strands(ctx.root, "veg%d" % r_, (5.0, y, 0.16), paths, 810 + r_, card=0.22, per_m=8.0, outward=(0, -1, 0.8), stem_r=0.0,
                   amp=(0.03, 0.03), phase=r_, tints=[(0.62, 0.84, 0.46), (0.52, 0.74, 0.40)] if r_ % 2 else [(0.72, 0.86, 0.50), (0.60, 0.78, 0.44)],
                   bloom=("fc_leaf_kiku", [(1.0, 0.55, 0.45)], 0.25) if r_ == 1 else None)
    G.box(p["wood_dk"], (2.3, 10.4, 0.2), (0.06, 3.8, 0.4))
    G.box(p["wood_dk"], (7.7, 10.4, 0.2), (0.06, 3.8, 0.4))
    G.cyl(K.mat("M_metal_watering_can", (0.40, 0.55, 0.60), rough=0.4, metal=0.5), (2.0, 8.6, 0.15), 0.12, 0.3, segs=10)
    L.shrub_sway(ctx.root, p, q, (-6.8, 1.0, 0), 0.6, 880, phase=0.5)
    L.finish(ctx, anim=True, views=((30, 22), (-140, 22), (0, 60)), closeups=[((-6.0, 2.0, 1.5), 7.0, 30, 12)])


# ====================================================================== 7. kervan durağı
def caravan_stop():
    ctx, G, p, q = new("dark")
    rnd = random.Random(909)
    canvas = K.mat("M_cloth_canvas_wagon", (0.88, 0.84, 0.72))
    water = K.mat("M_water_trough", (0.30, 0.45, 0.48), rough=0.08)
    hay = K.mat("M_straw_hay", (0.84, 0.74, 0.44))
    # ahır sundurması: 10 x 5, arka duvar tahta, açık ön, bölmeler
    X0, X1, Y0, Y1 = -5.0, 5.0, 3.0, 8.0
    G.box(q["soil"], (0, (Y0 + Y1) / 2, 0.005), (X1 - X0 + 1, Y1 - Y0 + 1, 0.01))
    G.box(p["wood"], (0, Y1 - 0.1, 1.5), (X1 - X0, 0.2, 3.0), col=True)
    for x in (X0, X1):
        G.box(p["wood"], (x, (Y0 + Y1) / 2 + 1.0, 1.5), (0.2, Y1 - Y0 - 2.0, 3.0), col=True)
    for k in range(5):
        x = X0 + 0.1 + k * (X1 - X0 - 0.2) / 4
        G.box(p["wood_dk"], (x, Y0 + 0.1, 1.6), (0.22, 0.22, 3.2), col=True)
    for k in range(1, 4):
        x = X0 + k * (X1 - X0) / 4
        G.box(p["wood_lt"], (x, (Y0 + Y1) / 2 + 0.5, 0.6), (0.08, Y1 - Y0 - 1.5, 1.2), col=True)
    G.box(p["wood_dk"], (0, Y0 + 0.1, 3.1), (X1 - X0 + 0.4, 0.24, 0.24))
    # tek eğimli kiremit çatı: arkada (Y1) yüksek, önde (Y0) alçak; kütle + eğim boyunca kiremit sıraları
    ry0, ry1, rz0, rz1 = Y0 - 0.7, Y1 + 0.3, 3.05, 3.85
    G.xprism(ctx.tile, [(ry0, rz0), (ry1, rz1), (ry1, rz1 + 0.15), (ry0, rz0 + 0.15)], X0 - 0.5, X1 + 0.5, col=True)
    for k in range(int((X1 - X0 + 1.0) / 0.34)):
        x = X0 - 0.4 + k * 0.34
        G._rib(ctx.rib, Vector((x, ry0, rz0 + 0.15)), Vector((x, ry1, rz1 + 0.15)), 0.12, 0.06)
    for k in range(4):
        x = X0 + (k + 0.5) * (X1 - X0) / 4
        G.box(hay, (x, Y1 - 0.6, 0.3), (1.2, 0.8, 0.6), col=True)
        G.box(p["wood"], (x, Y1 - 0.4, 1.0), (1.4, 0.4, 0.3), col=True)       # yemlik
    plaque(ctx, G, p, "駅", (0, Y0 - 0.05, 2.6), w=0.7, h=0.7, face='-Y')
    # su teknesi + bağlama direkleri (kazık + yatay sırık + halkalar)
    G.box(p["wood"], (-3.0, 0.5, 0.35), (2.4, 0.7, 0.7), col=True)
    G.box(water, (-3.0, 0.5, 0.64), (2.2, 0.5, 0.02))
    G.box(p["wood_dk"], (-3.0, 0.5, 0.72), (2.5, 0.8, 0.05))
    G.box(ctx.m["dark"], (-3.0, 0.5, 0.715), (2.2, 0.5, 0.01))
    G.cyl(p["metal"], (-1.7, 0.5, 0.75), 0.05, 1.5, segs=6)
    for x in (0.5, 3.5):
        G.box(p["wood_dk"], (x, 0.0, 0.6), (0.18, 0.18, 1.2), col=True)
    G.cyl(p["wood_lt"], (2.0, 0.0, 1.05), 0.06, 3.3, segs=6, axis='X', col=True)
    for x in (1.2, 2.0, 2.8):
        G.cyl(p["metal"], (x, -0.07, 0.95), 0.06, 0.015, segs=10, axis='Y', cap=False)
    # üstü örtülü kervan arabası (ön sağda): kasa + 4 teker + çember iskelet + bez örtü (arka kapak salınır)
    wx, wy = 4.5, -3.5
    G.box(p["wood"], (wx, wy, 1.0), (1.8, 3.6, 0.12), col=True)
    for s in (-1, 1):
        G.box(p["wood"], (wx + s * 0.88, wy, 1.3), (0.06, 3.6, 0.5), col=True)
    G.box(p["wood"], (wx, wy + 1.78, 1.3), (1.8, 0.06, 0.5), col=True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            wheel(G, p, (wx + sx * 1.0, wy + sy * 1.2, 0.55), 0.55, axis='X')
        G.cyl(p["wood_dk"], (wx, wy + sx * 1.2, 0.55), 0.05, 2.1, segs=6, axis='X')
    hoops = 5
    for k in range(hoops):
        y = wy - 1.6 + k * 3.2 / (hoops - 1)
        pts = [(wx + 0.9 * math.cos(math.pi * i / 8), y, 1.5 + 1.1 * math.sin(math.pi * i / 8)) for i in range(9)]
        G.tube(p["wood_dk"], pts, 0.03, segs=4)
    # bez örtü: çemberlerin üstünde yarım silindir kabuk (dış + iç yüz, kalınlık 3 cm)
    arc_o = [(wx + 0.97 * math.cos(math.pi * i / 12), 1.5 + 1.14 * math.sin(math.pi * i / 12)) for i in range(13)]
    arc_i = [(wx + 0.94 * math.cos(math.pi * i / 12), 1.5 + 1.11 * math.sin(math.pi * i / 12)) for i in range(13)]
    for i in range(12):
        G.yprism(canvas, [arc_o[i], arc_o[i + 1], arc_i[i + 1], arc_i[i]], wy - 1.65, wy + 1.65, col=True)
    # ön ve arka bez kapak (salınır)
    for k, (y, ph) in enumerate(((wy - 1.66, 0.0), (wy + 1.66, 1.5))):
        def build(g):
            pts = [(0.96 * math.cos(math.pi * i / 10), 0, 1.13 * math.sin(math.pi * i / 10) - 0.1) for i in range(11)]
            g.hull(canvas, [Vector(v) for v in pts] + [Vector((v[0], 0.02, v[2])) for v in pts] + [Vector((0.85, 0, -0.1)), Vector((-0.85, 0, -0.1))])
        L.sway(ctx.root, "wagon_flap%d" % k, (wx, y, 1.6), build, ax=0.025, ay=0.0, phase=ph)
    G.seg_box(p["wood_dk"], (wx, wy - 1.8, 0.9), (wx, wy - 3.6, 0.5), 0.1, 0.1)
    for s in (-1, 1):
        G.seg_box(p["wood_dk"], (wx + s * 0.4, wy - 1.8, 0.9), (wx + s * 0.4, wy - 3.4, 0.5), 0.07, 0.07)
    # sandıklar + fıçılar + bank
    for k, (x, y, s) in enumerate(((-4.0, -1.8, 0.7), (-3.2, -1.9, 0.6), (-3.7, -1.85, 0.5))):
        crate(G, p, (x, y, 0 if k < 2 else 0.7), s, rot=rnd.uniform(-0.2, 0.2))
    barrel(G, p, (-1.8, -2.4, 0))
    barrel(G, p, (-1.2, -2.0, 0), r=0.26, h=0.7)
    L.bench(G, p, (1.5, 2.2, 0), 0.0, L=1.8, back=False, legs="wood")
    L.finish(ctx, anim=True, views=((30, 22), (-140, 22), (0, 60)), closeups=[((4.5, -3.5, 1.5), 6.0, 30, 15)])


# ====================================================================== 8. kapı nöbetçi kulübesi
def gate_guard_booth():
    ctx, G, p, q = new("green")
    green = K.mat("M_paint_gate_green", (0.30, 0.50, 0.36))
    book = K.mat("M_paper_ledger", (0.95, 0.92, 0.82))
    cover = K.mat("M_cloth_ledger_cover", (0.25, 0.30, 0.48))
    # kulübe: tahta zemin, arka + yan alçak paneller, ön uzun masa (tezgâh), dört direk, tek eğimli yeşil oluklu çatı
    W_, D_ = 3.6, 2.4
    G.box(p["wood"], (0, D_ / 2, 0.1), (W_, D_, 0.2), col=True)
    for x in (-W_ / 2 + 0.08, W_ / 2 - 0.08):
        for y in (0.1, D_ - 0.1):
            G.box(p["wood_dk"], (x, y, 1.4), (0.14, 0.14, 2.8 if y > 1 else 2.4), col=True)
    G.box(green, (0, D_ - 0.05, 0.7), (W_, 0.08, 1.0), col=True)
    for x in (-W_ / 2 + 0.04, W_ / 2 - 0.04):
        G.box(green, (x, D_ / 2 + 0.3, 0.7), (0.08, D_ - 0.6, 1.0), col=True)
    G.xprism(green, [(-0.4, 2.35), (D_ + 0.4, 2.85), (D_ + 0.4, 2.95), (-0.4, 2.45)], -W_ / 2 - 0.3, W_ / 2 + 0.3, col=True)
    for k in range(14):
        G.box(K.mat("M_paint_gate_green_dark", (0.22, 0.40, 0.28)), (-W_ / 2 - 0.2 + k * 0.29, D_ / 2, 2.67), (0.05, D_ + 0.8, 0.05), rot=(math.atan2(0.5, D_ + 0.8), 0, 0))
    # ön masa (kulübenin önünde, oturanlar içeriden bakar)
    G.box(p["wood_lt"], (0, 0.5, 0.78), (2.8, 0.75, 0.06), col=True)
    G.box(p["wood"], (0, 0.15, 0.45), (2.8, 0.06, 0.65), col=True)
    for s in (-1, 1):
        G.box(p["wood"], (s * 1.35, 0.5, 0.45), (0.06, 0.7, 0.65), col=True)
    # giriş defteri (açık), fırça + mürekkep taşı, çay seti, kâğıt tomarı
    G.box(cover, (-0.3, 0.45, 0.82), (0.62, 0.42, 0.02))
    G.box(book, (-0.45, 0.45, 0.835), (0.28, 0.38, 0.015), rot=(0, -0.06, 0))
    G.box(book, (-0.15, 0.45, 0.835), (0.28, 0.38, 0.015), rot=(0, 0.06, 0))
    for k in range(5):
        G.box(ctx.m["ink"], (-0.45, 0.33 + k * 0.06, 0.845), (0.2, 0.008, 0.003))
    G.box(K.mat("M_stone_inkstone", (0.15, 0.15, 0.17)), (0.25, 0.4, 0.82), (0.16, 0.22, 0.03))
    G.cyl(p["wood_dk"], (0.3, 0.6, 0.83), 0.008, 0.22, segs=5, axis='X')
    G.cyl(K.mat("M_ceramic_tea", (0.70, 0.76, 0.62), rough=0.3), (0.9, 0.5, 0.86), 0.08, 0.13, segs=10)
    for k in range(2):
        G.cyl(K.mat("M_ceramic_tea", (0.70, 0.76, 0.62), rough=0.3), (0.65 + k * 0.15, 0.6, 0.84), 0.035, 0.07, segs=8)
    for k in range(3):
        G.box(book, (-1.1, 0.5, 0.82 + k * 0.012), (0.3, 0.4, 0.01), rot=(0, 0, 0.1 * k))
    # iki tabure (masanın arkasında)
    for s in (-1, 1):
        G.cyl(p["wood"], (s * 0.7, 1.15, 0.48), 0.2, 0.06, segs=12, col=True)
        for k in range(3):
            a = 2 * math.pi * k / 3
            G.seg_box(p["wood_dk"], (s * 0.7 + math.cos(a) * 0.15, 1.15 + math.sin(a) * 0.15, 0.2), (s * 0.7 + math.cos(a) * 0.1, 1.15 + math.sin(a) * 0.1, 0.46), 0.035, 0.035)
    # 受付 tabelası (çatı alnında) + yaprak arması
    plaque(ctx, G, p, "受付", (0, -0.25, 2.2), w=1.1, h=0.4, face='-Y')
    G.cyl(ctx.m["crest_red"], (1.25, -0.24, 2.2), 0.16, 0.03, segs=14, axis='Y')
    # masa önü küçük kâğıt şerit (rüzgârda) + yanında kova
    def build(g):
        g.box(book, (0, 0, -0.12), (0.12, 0.005, 0.24))
    L.sway(ctx.root, "notice", (1.1, 0.11, 0.75), build, ax=0.12, ay=0.05, phase=0.4)
    G.cyl(p["wood"], (1.6, 2.0, 0.35), 0.18, 0.3, segs=10)
    L.finish(ctx, anim=True, views=((30, 18), (-140, 22), (0, 55)), closeups=[((0, 0.5, 1.0), 3.0, 0, 25)])


FN = {"graveyard": graveyard, "exam_arena": exam_arena, "farmhouse": farmhouse, "paddy_plot": paddy_plot,
      "invest_plot": invest_plot, "dojo": dojo, "forge": forge, "fish_market": fish_market, "quarry_yard": quarry_yard,
      "orphan_shelter": orphan_shelter, "caravan_stop": caravan_stop, "gate_guard_booth": gate_guard_booth}
# kartlı flora yoğunluğu (bütçe: büyük yer <= 15k, stadyum <= 40k, prop <= 5k)
FC.DENS = {"graveyard": 0.25, "exam_arena": 0.2, "farmhouse": 0.5, "orphan_shelter": 0.4}.get(V, 0.5)
FN[V]()

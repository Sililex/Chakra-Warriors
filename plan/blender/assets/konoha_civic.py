"""Konoha yönetim avlusu yapıları (02_KONOHA §4.7 / §5): kütüphane, rulo arşivi, görev odası.
Kaynak: refs/konoha/_sheet.jpg sol üst (Hokage binası önündeki uzun yönetim yapısı: bej sıva, turuncu kiremit sundurma
saçaklar, duvara asılı ahşap levha yazılar), refs/konoha/Academy.png (iki katlı kamu binası: düzenli pencere sırası,
ortada giriş + levha), refs/konoha/Naka_Shrine.png + Japon kura (yangına dayanıklı depo: kalın beyaz sıva, alt kısımda
namako kafes deseni, yüksek küçük demir kepenkli pencereler, çivili ağır kapı, kapı üstü küçük beşik saçak).
library : 2 kat, yeşil kırma çatı, 4 sütunlu revak + beşik alınlık, alınlıkta 図書館 levhası, uzun kafes pencereler.
archive : kura tipi rulo deposu, koyu kiremit beşik çatı, namako etek, demir kepenkli pencereler, 書庫 levhası.
mission_office : 2 kat, turuncu kırma çatı + köşede silindir kule (konik çatı), giriş saçağı üstünde 任務受付 levhası,
  kapıda kırmızı noren (salınır), iki yanda kancalı kırmızı fener (salınır), duvarda ilan panoları.
Orijin = giriş önü zemin, giriş -Y. Kullanım: blender -b --python konoha_civic.py -- library|archive|mission_office
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _konoha_new_kit as KN
import asset_kit as K
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V = argv[0] if argv else "library"
NAME = "konoha_" + V
up = Vector((0, 0, 1))


def steps(G, p, m, x0, x1, y_face, z_top, n=3, depth=0.36):
    """Cephe önünde n basamak (taş) + yürüme rampası."""
    for i in range(n):
        h = z_top * (n - i) / n
        G.box(m["step"], ((x0 + x1) / 2, y_face - depth * (i + 0.5), h / 2), (x1 - x0 + 0.4 * i, depth, h), col=True)
    KN.colonly_box(G.root, "stepsRamp", ((x0 + x1) / 2, y_face - depth * n / 2, z_top / 2 - 0.1), (1, 0, 0), (x1 - x0, depth * n, z_top - 0.2))


# ======================================================================== kütüphane
if V == "library":
    ctx = KN.Ctx(NAME, "green")
    G, p, m = ctx.G, ctx.p, ctx.m
    X0, X1, Y0, Y1 = -9.0, 9.0, 3.0, 15.0
    Z0, FH = 0.6, 3.6
    ZT = Z0 + 2 * FH
    KN.plinth(G, p, X0, X1, Y0, Y1, Z0)
    KN.body(G, p, X0, X1, Y0, Y1, Z0, Z0 + FH, m=p["plaster"])
    KN.body(G, p, X0, X1, Y0, Y1, Z0 + FH, ZT, m=p["plaster_w"])
    KN.band(G, p["plaster_dk"], X0, X1, Y0, Y1, Z0 + FH, h=0.22, out=0.1)
    G.box(m["dark"], (0, (Y0 + Y1) / 2, (Z0 + ZT) / 2), (X1 - X0 - 0.6, Y1 - Y0 - 0.6, ZT - Z0 - 0.05))
    # pencereler: zemin uzun (okuma salonu), üst kat kare
    for x in (-7.2, -5.0, -2.8, 2.8, 5.0, 7.2):
        KN.win(G, p, (x, Y0, Z0 + 1.9), '-Y', 1.3, 2.2, grid=(2, 4))
    for x in (-7.2, -5.0, -2.8, 0.0, 2.8, 5.0, 7.2):
        KN.win(G, p, (x, Y0, Z0 + FH + 1.7), '-Y', 1.3, 1.4, grid=(2, 2))
    for y in (5.5, 8.5, 11.5):
        for xs, f in ((X0, '-X'), (X1, '+X')):
            KN.win(G, p, (xs, y, Z0 + 1.9), f, 1.3, 2.2, grid=(2, 4))
            KN.win(G, p, (xs, y, Z0 + FH + 1.7), f, 1.3, 1.4, grid=(2, 2))
    for x in (-6.0, -2.0, 2.0, 6.0):
        KN.win(G, p, (x, Y1, Z0 + FH + 1.7), '+Y', 1.3, 1.4, grid=(2, 2))
    KN.door(G, p, (4.5, Y1, Z0), '+Y', 1.0, 2.2, kind="wood")
    # giriş: çift cam kapı
    KN.door(G, p, (0.0, Y0, Z0), '-Y', 2.0, 2.6, kind="glass", double=True, step=False)
    # revak: platform + 4 sütun + beşik alınlık (mahya Y yönünde)
    PY0 = 0.0
    G.box(m["step"], (0, (PY0 + Y0) / 2, Z0 / 2), (7.4, Y0 - PY0, Z0), col=True)
    steps(G, p, m, -3.7, 3.7, PY0, Z0, n=3)
    PZ = Z0 + 4.2
    for x in (-3.0, -1.0, 1.0, 3.0):
        G.cyl(p["plaster_w"], (x, PY0 + 0.45, (Z0 + PZ) / 2), 0.26, PZ - Z0, segs=14, col=True)
        G.box(p["plaster_dk"], (x, PY0 + 0.45, Z0 + 0.1), (0.66, 0.66, 0.2))
        G.box(p["plaster_dk"], (x, PY0 + 0.45, PZ - 0.1), (0.66, 0.66, 0.2))
    G.box(p["plaster_dk"], (0, (PY0 + Y0) / 2 + 0.2, PZ + 0.2), (7.2, Y0 - PY0 + 0.4, 0.4), col=True)
    G.roof(ctx.tile, ctx.rib, 0, (PY0 + Y0) / 2 + 0.2, PZ + 0.4, 7.2, Y0 - PY0 + 0.4, 1.7, ov=0.4, kind='gable', axis='Y', rib=0.3, rib_w=0.1, rib_h=0.07)
    # alınlık üçgeni + levha
    PG = PY0 - 0.42          # beşik ucu yüzü (saçak)
    G.yprism(p["plaster_w"], [(-3.6, PZ + 0.2), (3.6, PZ + 0.2), (0, PZ + 2.0)], PG - 0.08, PG)
    G.box(p["wood_dk"], (0, PG - 0.1, PZ + 0.85), (2.6, 0.06, 0.75))
    G.box(m["sign"], (0, PG - 0.14, PZ + 0.85), (2.4, 0.04, 0.6))
    KN.text(ctx.root, "sign", "図書館", (0, PG - 0.16, PZ + 0.85), 0.45, m["ink"], face='-Y', spacing=1.1)
    # ana çatı
    G.roof(ctx.tile, ctx.rib, 0, (Y0 + Y1) / 2, ZT, X1 - X0, Y1 - Y0, 2.8, ov=0.8, kind='hip', rib=0.34, rib_w=0.1, rib_h=0.07)
    # yan duvarda kitap iade kutusu + bank
    G.box(p["metal_lt"], (-4.6, Y0 - 0.3, Z0 + 0.5), (0.6, 0.5, 1.0), col=True)
    G.box(p["metal"], (-4.6, Y0 - 0.56, Z0 + 0.8), (0.4, 0.02, 0.08))
    for bx in (-6.5, 6.5):
        G.box(p["wood"], (bx, Y0 - 0.6, Z0 + 0.45), (1.8, 0.45, 0.07), col=True)
        for sx in (-0.75, 0.75):
            G.box(p["stone"], (bx + sx, Y0 - 0.6, Z0 + 0.2), (0.12, 0.4, 0.42))
    G.box(p["stone"], (0, (Y0 - 1.2 + Y0) / 2, Z0 / 2), (18.4, 1.2, Z0), col=True)   # ön set (bank yeri)
    KN.finish(ctx, anim=False, closeups=[((0, 0.5, 3.0), 14.0, 20, 8)])

# ======================================================================== rulo arşivi (kura)
elif V == "archive":
    ctx = KN.Ctx(NAME, "dark")
    G, p, m = ctx.G, ctx.p, ctx.m
    namako = K.mat("M_tile_namako_dark", (0.24, 0.25, 0.28))
    X0, X1, Y0, Y1 = -6.0, 6.0, 1.6, 10.0
    Z0 = 0.7
    ZT = 7.4
    KN.plinth(G, p, X0, X1, Y0, Y1, Z0)
    KN.body(G, p, X0, X1, Y0, Y1, Z0, ZT, m=p["plaster_w"], t=0.45)
    G.box(m["dark"], (0, (Y0 + Y1) / 2, (Z0 + ZT) / 2), (X1 - X0 - 1.0, Y1 - Y0 - 1.0, ZT - Z0 - 0.1))
    # namako etek: koyu karo + beyaz çapraz derz (dört yüz)
    NZ = Z0 + 1.6
    for (a_, b_, fixed, ax, s) in ((X0, -1.65, Y0, 'X', -1), (1.65, X1, Y0, 'X', -1), (X0, X1, Y1, 'X', 1), (Y0, Y1, X0, 'Y', -1), (Y0, Y1, X1, 'Y', 1)):
        L = b_ - a_
        if ax == 'X':
            G.box(namako, ((a_ + b_) / 2, fixed + s * 0.03, (Z0 + NZ) / 2), (L + 0.08, 0.06, NZ - Z0))
            G.box(p["plaster_w"], ((a_ + b_) / 2, fixed + s * 0.07, NZ + 0.05), (L + 0.12, 0.1, 0.14))
        else:
            G.box(namako, (fixed + s * 0.03, (a_ + b_) / 2, (Z0 + NZ) / 2), (0.06, L + 0.08, NZ - Z0))
            G.box(p["plaster_w"], (fixed + s * 0.07, (a_ + b_) / 2, NZ + 0.05), (0.1, L + 0.12, 0.14))
        step = 0.55
        k = int(L / step)
        xa = Vector((1, 0, 0)) if ax == 'X' else Vector((0, 1, 0))
        nrm = Vector((0, s, 0)) if ax == 'X' else Vector((s, 0, 0))
        base = Vector((0, fixed, 0)) if ax == 'X' else Vector((fixed, 0, 0))
        hh = NZ - Z0
        for i in range(-3, k + 3):
            for d in (1, -1):
                u0 = a_ + i * step
                pa_u, pa_z = u0, Z0
                pb_u, pb_z = u0 + d * hh, NZ
                # kırp
                if d > 0:
                    if pa_u < a_:
                        pa_z += (a_ - pa_u); pa_u = a_
                    if pb_u > b_:
                        pb_z -= (pb_u - b_); pb_u = b_
                else:
                    if pa_u > b_:
                        pa_z += (pa_u - b_); pa_u = b_
                    if pb_u < a_:
                        pb_z -= (a_ - pb_u); pb_u = a_
                if pb_z - pa_z < 0.08:
                    continue
                A = base + xa * pa_u + up * pa_z + nrm * 0.07
                B = base + xa * pb_u + up * pb_z + nrm * 0.07
                G.seg_box(p["plaster_w"], A, B, 0.06, 0.03, up=nrm)
    # yüksek küçük pencereler: demir parmaklık + açık demir kepenk kanatları
    def kura_win(c, face, w=0.8, h=0.8):
        xa, n = KN.FACES[face]
        c = Vector(c)
        G.obox(m["dark"], c + n * 0.0, xa, up, (w, h, 0.1), col=True)
        for i in range(1, 5):
            G.obox(p["metal"], c + xa * (-w / 2 + w * i / 5) + n * 0.06, xa, up, (0.03, h, 0.03))
        for dz in (-h / 2 - 0.08, h / 2 + 0.08):
            G.obox(p["plaster_w"], c + up * dz + n * 0.12, xa, up, (w + 0.34, 0.16, 0.24))
        for sx in (-1, 1):
            G.obox(p["plaster_w"], c + xa * (sx * (w / 2 + 0.09)) + n * 0.12, xa, up, (0.18, h, 0.24))
            G.obox(p["metal"], c + xa * (sx * (w / 2 + 0.35 + w / 4)) + n * 0.2, xa, up, (w / 2, h, 0.05))
            for z in (-0.25, 0.25):
                G.obox(p["metal_lt"], c + xa * (sx * (w / 2 + 0.25)) + up * z + n * 0.22, xa, up, (0.25, 0.04, 0.02))
        G.obox(ctx.tile, c + up * (h / 2 + 0.28) + n * 0.25, xa, up, (w + 0.8, 0.1, 0.5))
    for x in (-3.5, 3.5):
        kura_win((x, Y0, 5.0), '-Y')
        kura_win((x, Y1, 5.0), '+Y')
    for y in (4.0, 7.6):
        kura_win((X0, y, 5.0), '-X')
        kura_win((X1, y, 5.0), '+X')
    # ağır çift kapı (çivili) + kapı çerçevesi + kapı üstü saçak + basamak
    KN.door(G, p, (0.0, Y0, Z0), '-Y', 2.0, 2.6, kind="wood", double=True, step=False, leaf=K.mat("M_wood_door_heavy", (0.30, 0.22, 0.16)))
    for i in range(6):
        for j in range(8):
            G.box(p["metal"], (-0.85 + i * 0.34, Y0 - 0.12, Z0 + 0.3 + j * 0.3), (0.05, 0.04, 0.05))
    for sx in (-1.4, 1.4):
        G.box(p["plaster_w"], (sx, Y0 - 0.3, Z0 + 1.5), (0.5, 0.6, 3.0), col=True)
    G.box(p["plaster_w"], (0, Y0 - 0.3, Z0 + 3.2), (3.3, 0.6, 0.4), col=True)
    G.roof(ctx.tile, ctx.rib, 0, Y0 - 0.6, Z0 + 3.45, 3.0, 1.2, 0.9, ov=0.35, kind='gable', axis='Y', rib=0.26, rib_w=0.09, rib_h=0.06)
    G.box(p["wood_dk"], (0, Y0 - 0.62, Z0 + 3.0), (1.5, 0.06, 0.42))
    G.box(m["sign"], (0, Y0 - 0.66, Z0 + 3.0), (1.35, 0.04, 0.32))
    KN.text(ctx.root, "sign", "書庫", (0, Y0 - 0.69, Z0 + 3.0), 0.24, m["ink"], face='-Y', spacing=1.2)
    steps(G, p, m, -1.2, 1.2, Y0 - 0.6, Z0, n=3, depth=0.32)
    G.box(p["stone"], (0, Y0 - 0.3, Z0 - 0.02), (2.4, 0.6, 0.04))
    # beşik çatı (mahya X), kalın sıva alınlık + kalın saçak altı
    G.roof(ctx.tile, ctx.rib, 0, (Y0 + Y1) / 2, ZT, X1 - X0, Y1 - Y0, 2.6, ov=0.7, kind='gable', rib=0.32, rib_w=0.1, rib_h=0.07)
    hy = (Y1 - Y0) / 2; yc = (Y0 + Y1) / 2
    for xe in (X0 + 0.22, X1 - 0.22):
        G.xprism(p["plaster_w"], [(Y0, ZT), (Y1, ZT), (yc, ZT + 2.6 * hy / (hy + 0.7) - 0.05)], xe - 0.22, xe + 0.22, col=True)
    G.box(p["plaster_w"], (0, Y0 - 0.15, ZT - 0.2), (X1 - X0 + 0.3, 0.4, 0.4))
    G.box(p["plaster_w"], (0, Y1 + 0.15, ZT - 0.2), (X1 - X0 + 0.3, 0.4, 0.4))
    # alınlıkta yuvarlak sıva arma kabartması (su sembolü yerine nötr daire, yangından koruma geleneği)
    for xe, s in ((X0, -1), (X1, 1)):
        G.cyl(p["plaster_dk"], (xe + s * 0.02, yc, ZT + 0.9), 0.45, 0.06, segs=20, axis='X')
        G.cyl(m["ink"], (xe + s * 0.05, yc, ZT + 0.9), 0.3, 0.04, segs=20, axis='X')
    # yanında yangın suyu fıçısı + kovalar
    G.cyl(p["wood"], (X1 + 0.8, Y0 + 0.8, 0.45), 0.45, 0.9, segs=12, col=True)
    for z in (0.2, 0.7):
        G.cyl(p["metal"], (X1 + 0.8, Y0 + 0.8, z), 0.47, 0.05, segs=12, cap=False)
    G.cyl(K.mat("M_water_still", (0.25, 0.38, 0.45), rough=0.1), (X1 + 0.8, Y0 + 0.8, 0.86), 0.41, 0.02, segs=12)
    for k in range(3):
        G.cyl(K.mat("M_bucket_red_paint", (0.70, 0.18, 0.12)), (X1 + 0.55 + k * 0.25, Y0 + 0.8, 0.98 + k * 0.0), 0.11, 0.18, segs=8, r2=0.13)
    KN.finish(ctx, anim=False, closeups=[((0, Y0 - 0.5, 2.6), 9.0, 18, 8)])

# ======================================================================== görev odası
else:
    ctx = KN.Ctx(NAME, "orange")
    G, p, m = ctx.G, ctx.p, ctx.m
    beige = K.mat("M_plaster_beige", (0.88, 0.76, 0.58))
    X0, X1, Y0, Y1 = -7.0, 7.0, 1.4, 11.4
    Z0, FH = 0.45, 3.4
    ZT = Z0 + 2 * FH
    KN.plinth(G, p, X0, X1, Y0, Y1, Z0)
    KN.body(G, p, X0, X1, Y0, Y1, Z0, ZT, m=beige)
    KN.band(G, p["plaster_dk"], X0, X1, Y0, Y1, Z0 + FH, h=0.2, out=0.08)
    G.box(m["dark"], (0, (Y0 + Y1) / 2, (Z0 + ZT) / 2), (X1 - X0 - 0.6, Y1 - Y0 - 0.6, ZT - Z0 - 0.05))
    # giriş: geniş sürme kapı (shōji) + kırmızı noren
    KN.door(G, p, (0.0, Y0, Z0), '-Y', 2.6, 2.4, kind="slide", step=False)
    steps(G, p, m, -2.0, 2.0, Y0 + 0.0, Z0, n=2, depth=0.4)
    # giriş saçağı (turuncu kiremit, iki dikmeli) + levha
    G.roof(ctx.tile, ctx.rib, 0, Y0 - 0.9, Z0 + 3.0, 4.2, 1.8, 0.55, ov=0.3, kind='shed', shed_dir='-Y', rib=0.3, rib_w=0.1, rib_h=0.06)
    for x in (-2.0, 2.0):
        G.box(p["wood_dk"], (x, Y0 - 1.6, (Z0 + 2.95) / 2), (0.18, 0.18, 2.95 - Z0 + 0.1), col=True)
        G.box(p["stone"], (x, Y0 - 1.6, 0.15), (0.34, 0.34, 0.3), col=True)
    G.box(p["wood_dk"], (0, Y0 - 1.6, Z0 + 2.88), (4.4, 0.18, 0.2))
    G.box(p["wood_dk"], (0, Y0 - 0.06, Z0 + 4.15), (4.2, 0.1, 0.95))
    G.box(m["sign"], (0, Y0 - 0.12, Z0 + 4.15), (4.0, 0.05, 0.8))
    KN.text(ctx.root, "sign", "任務受付", (0, Y0 - 0.15, Z0 + 4.15), 0.55, m["ink"], face='-Y', spacing=1.1)
    KN.noren(ctx.root, "noren", -1.25, 1.25, Z0 + 2.3, 0.9, Y0 - 0.25, 4, p["cloth_red"], m["crest_white"], p["wood_dk"])
    # fenerler: saçak kirişindeki kancalardan
    for s, ph in ((-1, 0.0), (1, 2.1)):
        hk = Vector((s * 1.75, Y0 - 1.6, Z0 + 2.76))
        G.box(p["metal"], tuple(hk), (0.03, 0.03, 0.08))
        KN.hang_lantern(ctx.root, "lantern%d" % (s + 1), (hk.x, hk.y, hk.z - 0.05), p, r=0.2, h=0.5, red=True, seed=11 + s, phase=ph)
    # ilan panoları (ön duvar, girişin iki yanı) — kâğıt görev ilanları
    for bx in (-4.6, 4.6):
        G.box(p["wood_dk"], (bx, Y0 - 0.06, Z0 + 1.6), (2.4, 0.08, 1.5))
        G.box(p["wood_lt"], (bx, Y0 - 0.1, Z0 + 1.6), (2.2, 0.04, 1.3))
        for i in range(4):
            for j in range(2):
                G.box(p["paper"], (bx - 0.8 + i * 0.53 + 0.05 * (j % 2), Y0 - 0.125, Z0 + 1.3 + j * 0.62), (0.4, 0.015, 0.52))
                G.box(m["ink"], (bx - 0.8 + i * 0.53 + 0.05 * (j % 2), Y0 - 0.135, Z0 + 1.45 + j * 0.62), (0.26, 0.008, 0.05))
        G.roof(ctx.tile, ctx.rib, bx, Y0 - 0.35, Z0 + 2.55, 2.6, 0.7, 0.25, ov=0.1, kind='shed', shed_dir='-Y', rib=0.25, rib_w=0.08, rib_h=0.05, col=False)
    # pencereler
    for x in (-5.4, -3.2, 3.2, 5.4):
        KN.win(G, p, (x, Y0, Z0 + FH + 1.6), '-Y', 1.4, 1.2, grid=(3, 2))
    KN.win(G, p, (0.0, Y0, Z0 + FH + 1.9), '-Y', 1.4, 0.7, grid=(3, 1))
    for y in (4.0, 7.0, 9.8):
        for xs, f in ((X0, '-X'), (X1, '+X')):
            KN.win(G, p, (xs, y, Z0 + 1.6), f, 1.2, 1.2, grid=(2, 2), hood=(ctx.tile, ctx.rib) if y == 7.0 else None)
            KN.win(G, p, (xs, y, Z0 + FH + 1.6), f, 1.2, 1.2, grid=(2, 2))
    for x in (-4.0, 0.0, 4.0):
        KN.win(G, p, (x, Y1, Z0 + FH + 1.6), '+Y', 1.2, 1.2, grid=(2, 2))
    KN.door(G, p, (-4.0, Y1, Z0), '+Y', 0.9, 2.1, kind="wood")
    # ana çatı (turuncu kırma)
    G.roof(ctx.tile, ctx.rib, 0, (Y0 + Y1) / 2, ZT, X1 - X0, Y1 - Y0, 2.4, ov=0.8, kind='hip', rib=0.34, rib_w=0.1, rib_h=0.07)
    # köşe silindir kule (sağ ön), konik çatı — Hokage binası dili
    TX, TY, TR = X1, Y0 + 0.2, 1.7
    TZ = ZT + 2.2
    G.lathe(beige, TX, TY, [(TR - 0.25, Z0), (TR, Z0), (TR, TZ), (TR - 0.25, TZ)], segs=28, col=True)
    G.lathe(p["stone_dk"], TX, TY, [(0, 0), (TR + 0.1, 0), (TR + 0.1, Z0), (0, Z0)], segs=28, col=True)
    G.ring_band(p["plaster_dk"], TX, TY, TR, Z0 + FH - 0.1, Z0 + FH + 0.1, depth=0.08, segs=28)
    for zc in (Z0 + FH + 1.6, ZT + 1.1):
        for a in (-math.pi / 2, -0.4, 0.5):
            G.curved_window(p["glass"], p["wood_dk"], TX, TY, TR, a, zc, 0.7, 1.0)
    G.lathe(ctx.tile, TX, TY, [(TR + 0.5, TZ - 0.12), (TR + 0.5, TZ), (0.1, TZ + 2.0), (0.0, TZ + 2.0), (0.0, TZ - 0.12)], segs=28, col=True)
    G.skirt_ribs(ctx.rib, TX, TY, 0.2, TZ + 1.92, TR + 0.5, TZ + 0.02, 40, w=0.08, h=0.06)
    G.lathe(p["wood_dk"], TX, TY, [(TR + 0.45, TZ - 0.22), (TR + 0.55, TZ - 0.22), (TR + 0.55, TZ - 0.08), (TR + 0.45, TZ - 0.08)], segs=28)
    G.cyl(ctx.rib, (TX, TY, TZ + 2.2), 0.08, 0.5, segs=8)
    KN.finish(ctx, anim=True, closeups=[((0, Y0 - 1.0, 2.8), 11.0, 18, 8)])

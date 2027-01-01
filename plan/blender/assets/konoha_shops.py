"""Konoha çarşı yapıları (02_KONOHA §4.1 / §5): çiçekçi (花), kitapçı (書店), otel (宿).
Kaynak: refs/konoha_kat/Yamanaka_s_flower_shop.PNG + shop_Yamanakas_flower_shop.PNG (çiçekçi birebir: sarı sıva cephe,
cephe boyunca turuncu kiremit sundurma, saçak üstünde pembe levha: kırmızı 花 + yıldız çiçek desenleri, kırmızı çerçeveli
iki pencere + üstte camgöbeği kafesli vasistas, ortada sivri tepeli kemerli kapı, solda kırmızı çapraz kafes çit, önde
fıçı saksılarda çiçekler, sağda büyük küpte bonsai, mavi çiçek tablası), refs/konoha_kat/shop_Dango_Shop.png
(yeşil saçak + mavi noren + üst katta yazı levhası, cephe tahta kaplama), refs/konoha/Ramen_Ichiraku.png (noren, fener).
florist : 2 kat; yukarıdaki düzen; üst kat krem sıva + turuncu kırma çatı.
bookshop: 2 kat; yeşil saçaklı cam dükkân önü, kapıda lacivert noren (salınır), önde iki katlı kitap arabası
  (renkli kitap sırtları), dik ayaklı 書店 levhası + saçak üstü 書店 levhası; mavi kırma çatı.
hotel   : 3 kat; revaklı giriş saçağı, duvarda dikey 宿 levhası, kırmızı noren + iki fener (salınır), üst kat
  pencerelerinde demir balkon korkulukları; kırmızı kırma çatı + çatı tankı.
Orijin = giriş önü zemin, giriş -Y. Kullanım: blender -b --python konoha_shops.py -- florist|bookshop|hotel
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _konoha_new_kit as KN
import duz_cati
import asset_kit as K
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V = argv[0] if argv else "florist"
NAME = "konoha_" + V
up = Vector((0, 0, 1))


def star(G, mat, c, r, n=5, depth=0.02, face='-Y'):
    xa, nn = KN.FACES[face]
    c = Vector(c)
    pts = []
    for i in range(2 * n):
        a = math.pi / 2 + i * math.pi / n
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(c + xa * (rr * math.cos(a)) + up * (rr * math.sin(a)))
    bm = G._bm(mat, False)
    f = [bm.verts.new(q) for q in pts]
    b = [bm.verts.new(q + nn * depth) for q in pts]
    bm.faces.new(f); bm.faces.new(list(reversed(b)))
    for i in range(2 * n):
        j = (i + 1) % (2 * n)
        bm.faces.new((f[i], f[j], b[j], b[i]))


# ======================================================================== çiçekçi
if V == "florist":
    ctx = KN.Ctx(NAME, "orange")
    G, p, m = ctx.G, ctx.p, ctx.m
    yel = K.mat("M_plaster_yellow", (0.96, 0.84, 0.48))
    red = K.mat("M_frame_red_paint", (0.78, 0.20, 0.18))
    teal = K.mat("M_glass_teal_transom", (0.35, 0.72, 0.74), rough=0.2)
    pink = K.mat("M_sign_pink_paint", (0.95, 0.78, 0.86))
    sred = K.mat("M_ink_red_paint", (0.86, 0.12, 0.22))
    syel = K.mat("M_sign_star_yellow_paint", (0.98, 0.88, 0.25))
    sblu = K.mat("M_sign_star_blue_paint", (0.35, 0.40, 0.80))
    tray = K.mat("M_tray_blue_paint", (0.62, 0.74, 0.90))
    flowers = [K.mat("M_flower_pink", (0.95, 0.55, 0.70)), K.mat("M_flower_white", (0.97, 0.96, 0.92)),
               K.mat("M_flower_yellow", (0.98, 0.85, 0.30)), K.mat("M_flower_purple", (0.66, 0.50, 0.85)),
               K.mat("M_flower_red", (0.88, 0.22, 0.20))]
    X0, X1, Y0, Y1 = -5.5, 5.5, 0.8, 8.8
    Z0, FH = 0.15, 3.3
    ZT = Z0 + 2 * FH
    G.box(p["stone_dk"], (0, (Y0 + Y1) / 2, Z0 / 2), (X1 - X0 + 0.2, Y1 - Y0 + 0.2, Z0), col=True)
    KN.body(G, p, X0, X1, Y0, Y1, Z0, Z0 + FH, m=yel)
    KN.body(G, p, X0, X1, Y0, Y1, Z0 + FH, ZT, m=p["plaster"])
    G.box(m["dark"], (0, (Y0 + Y1) / 2, (Z0 + ZT) / 2), (X1 - X0 - 0.6, Y1 - Y0 - 0.6, ZT - Z0 - 0.05))
    # iki dükkân penceresi: kırmızı çerçeve + koyu cam + camgöbeği kafesli vasistas
    for wx in (-3.4, 3.4):
        x0, x1, z0, z1 = wx - 1.05, wx + 1.05, Z0 + 0.95, Z0 + 2.7
        G.box(p["glass"], (wx, Y0 - 0.02, (z0 + z1) / 2), (x1 - x0, 0.06, z1 - z0), col=True)
        G.box(teal, (wx, Y0 - 0.04, z1 - 0.3), (x1 - x0, 0.04, 0.5))
        for i in range(5):
            G.box(red, (x0 + (x1 - x0) * i / 4, Y0 - 0.08, z1 - 0.3), (0.05, 0.05, 0.5))
        G.box(red, (wx, Y0 - 0.08, z1 - 0.3), (x1 - x0, 0.05, 0.05))
        G.box(red, (wx, Y0 - 0.1, z1 - 0.55), (x1 - x0, 0.08, 0.08))
        for xx in (x0 - 0.07, x1 + 0.07):
            G.box(red, (xx, Y0 - 0.08, (z0 + z1) / 2 - 0.1), (0.14, 0.12, z1 - z0 + 0.4))
        G.box(red, (wx, Y0 - 0.08, z0 - 0.06), (x1 - x0 + 0.3, 0.16, 0.12))
        G.box(red, (wx, Y0 - 0.08, z1 + 0.06), (x1 - x0 + 0.3, 0.12, 0.12))
    # sivri tepeli kemer kapı (koyu iç + kırmızı çerçeve)
    prof = [(-0.8, Z0), (0.8, Z0), (0.8, Z0 + 2.0)]
    for i in range(1, 9):
        a = i / 9 * (math.pi / 2)
        prof.append((0.8 * math.cos(a) * 0.9 + 0.08 * math.cos(a), Z0 + 2.0 + 0.55 * math.sin(a)))
    prof += [(0.14, Z0 + 2.62), (0.0, Z0 + 2.82), (-0.14, Z0 + 2.62)]
    for i in range(8, 0, -1):
        a = i / 9 * (math.pi / 2)
        prof.append((-(0.8 * math.cos(a) * 0.9 + 0.08 * math.cos(a)), Z0 + 2.0 + 0.55 * math.sin(a)))
    prof.append((-0.8, Z0 + 2.0))
    G.yprism(m["dark"], prof, Y0 - 0.03, Y0 + 0.02, col=True)
    for i in range(len(prof) - 1):
        a = Vector((prof[i][0], Y0 - 0.08, prof[i][1])); b = Vector((prof[i + 1][0], Y0 - 0.08, prof[i + 1][1]))
        if i == 0:
            continue
        G.seg_box(red, a + (a - b).normalized() * 0.02 + Vector((math.copysign(0.07, a.x), 0, 0)) * (1 if abs(a.x) > 0.3 else 0), b + Vector((math.copysign(0.07, b.x), 0, 0)) * (1 if abs(b.x) > 0.3 else 0), 0.13, 0.1, up=(0, -1, 0))
    G.seg_box(red, Vector((-0.87, Y0 - 0.08, Z0)), Vector((-0.87, Y0 - 0.08, Z0 + 2.05)), 0.13, 0.1, up=(0, -1, 0))
    # kapı içinde yarı açık cam sürme kanat (koyu iç önünde okunur)
    G.box(p["glass"], (0.35, Y0 + 0.0, Z0 + 1.05), (0.75, 0.03, 2.0))
    G.box(p["wood_dk"], (0.35, Y0 - 0.02, Z0 + 1.05), (0.06, 0.04, 2.0))
    # sundurma (cephe boyunca turuncu kiremit) + levha
    G.roof(ctx.tile, ctx.rib, 0, Y0 - 0.55, Z0 + 3.05, X1 - X0 + 0.4, 1.1, 0.45, ov=0.2, kind='shed', shed_dir='-Y', rib=0.26, rib_w=0.1, rib_h=0.06)
    SB = Vector((2.4, Y0 - 0.65, Z0 + 3.85))
    G.box(p["wood_dk"], (SB.x, SB.y + 0.04, SB.z), (3.6, 0.06, 1.5))
    G.box(pink, (SB.x, SB.y, SB.z), (3.45, 0.06, 1.35))
    for sx in (-1.4, 1.4):
        G.box(p["wood_dk"], (SB.x + sx, SB.y + 0.35, SB.z - 0.75), (0.08, 0.7, 0.08))
    KN.text(ctx.root, "sign_hana", "花", (SB.x - 0.75, SB.y - 0.03, SB.z), 1.0, sred, face='-Y', depth=0.03)
    KN.text(ctx.root, "sign_sub", "フラワー", (SB.x + 0.95, SB.y - 0.03, SB.z - 0.05), 0.24, sred, face='-Y', depth=0.025, vertical=True)
    star(G, syel, (SB.x + 0.05, SB.y - 0.03, SB.z - 0.15), 0.16)
    star(G, sblu, (SB.x + 1.45, SB.y - 0.03, SB.z + 0.4), 0.14)
    star(G, sblu, (SB.x + 1.4, SB.y - 0.03, SB.z - 0.35), 0.12)
    # kırmızı çapraz kafes çit (sol, pencere önü)
    FX0, FX1, FY, FZ = -5.4, -1.05, Y0 - 0.95, 0.85
    G.box(red, ((FX0 + FX1) / 2, FY, FZ), (FX1 - FX0, 0.08, 0.08), col=True)
    G.box(red, ((FX0 + FX1) / 2, FY, 0.12), (FX1 - FX0, 0.08, 0.08))
    for x in (FX0, (FX0 + FX1) / 2, FX1):
        G.box(red, (x, FY, FZ / 2), (0.1, 0.1, FZ), col=True)
    k = int((FX1 - FX0) / 0.36)
    for i in range(k):
        xa = FX0 + i * (FX1 - FX0) / k; xb = xa + (FX1 - FX0) / k
        G.seg_box(red, (xa, FY, 0.14), (xb, FY, FZ - 0.02), 0.04, 0.04, up=(0, -1, 0))
        G.seg_box(red, (xb, FY, 0.14), (xa, FY, FZ - 0.02), 0.04, 0.04, up=(0, -1, 0))
    # fıçı saksılar (çit önü + sağ), büyük küpte bonsai, mavi çiçek tablası
    rnd = random.Random(4)
    for i, x in enumerate([-5.1, -4.45, -3.8, -3.15, -2.5, -1.85, -1.3, 1.5, 2.15, 4.4, 5.05]):
        KN.potted_plant(G, m, p, (x, Y0 - 0.55 - (0.0 if x < 0 else 0.1), 0.0), r=0.27, h=0.42, flower=flowers[i % len(flowers)], seed=i)
    G.cyl(p["wood"], (3.3, Y0 - 0.7, 0.4), 0.55, 0.8, segs=12, r2=0.42, col=True)
    G.cyl(p["wood_dk"], (3.3, Y0 - 0.7, 0.62), 0.6, 0.12, segs=12)
    KN.potted_plant(G, m, p, (3.3, Y0 - 0.7, 0.4), r=0.4, h=0.4, kind="bonsai", seed=31)
    for (tx, tw) in ((-0.95 - 0.55, 0.9), (3.9, 1.0)):
        G.box(tray, (tx, Y0 - 1.45, 0.12), (tw, 0.45, 0.24), col=True)
        for j in range(6):
            G.sphere(m["leaf"], (tx - tw / 2 + 0.1 + j * (tw - 0.2) / 5, Y0 - 1.45, 0.32), 0.13, segs=6, rings=4)
            G.sphere(flowers[j % 5], (tx - tw / 2 + 0.1 + j * (tw - 0.2) / 5, Y0 - 1.5, 0.42), 0.06, segs=6, rings=3)
    # duvarda fiyat / duyuru kâğıdı (kaynakta sağda)
    G.box(p["paper"], (X1 - 0.5, Y0 - 0.03, Z0 + 1.9), (0.55, 0.02, 0.65))
    # üst kat
    for x in (-3.6, -0.7):
        KN.win(G, p, (x, Y0, Z0 + FH + 1.6), '-Y', 1.3, 1.2, grid=(2, 2), shutter=(x == -0.7))
    KN.win(G, p, (4.8, Y0, Z0 + FH + 1.6), '-Y', 0.8, 1.2, grid=(1, 2))
    for y in (3.0, 6.5):
        for xs, f in ((X0, '-X'), (X1, '+X')):
            KN.win(G, p, (xs, y, Z0 + FH + 1.6), f, 1.1, 1.1, grid=(2, 2))
            KN.win(G, p, (xs, y, Z0 + 1.7), f, 1.0, 1.0, grid=(2, 1))
    KN.door(G, p, (2.5, Y1, Z0), '+Y', 0.9, 2.1, kind="wood")
    KN.band(G, p["plaster_dk"], X0, X1, Y0, Y1, Z0 + FH, h=0.18, out=0.07)
    duz_cati.kur(ctx.root, "roof", X0 - 0.8, X1 + 0.8, Y0 - 0.8, Y1 + 0.8, ZT, ctx.tile, ctx.rib, p["plaster"], s=0.95, tohum=21, esya=("depo", "ip"))
    # yan duvarda sulama: musluk + hortum makarası
    G.tube(p["metal"], [(X1 + 0.05, 2.0, Z0 + 0.9), (X1 + 0.2, 2.0, Z0 + 0.9), (X1 + 0.2, 2.0, Z0 + 0.75)], 0.03, segs=6)
    G.cyl(K.mat("M_hose_green_paint", (0.25, 0.55, 0.30)), (X1 + 0.25, 2.8, Z0 + 0.5), 0.25, 0.12, segs=12, axis='X')
    KN.finish(ctx, anim=False, closeups=[((0, 0.0, 2.2), 10.0, 0, 6)])

# ======================================================================== kitapçı
elif V == "bookshop":
    ctx = KN.Ctx(NAME, "green")
    G, p, m = ctx.G, ctx.p, ctx.m
    navy = K.mat("M_cloth_noren_navy", (0.18, 0.22, 0.36))
    books = [K.mat("M_book_red_paint", (0.70, 0.22, 0.18)), K.mat("M_book_blue_paint", (0.22, 0.35, 0.62)),
             K.mat("M_book_green_paint", (0.25, 0.50, 0.32)), K.mat("M_book_cream_paint", (0.92, 0.86, 0.70)),
             K.mat("M_book_brown_paint", (0.50, 0.32, 0.20)), K.mat("M_book_yellow_paint", (0.90, 0.75, 0.30))]
    X0, X1, Y0, Y1 = -4.5, 4.5, 0.6, 8.6
    Z0, FH = 0.15, 3.2
    ZT = Z0 + 2 * FH
    G.box(p["stone_dk"], (0, (Y0 + Y1) / 2, Z0 / 2), (X1 - X0 + 0.2, Y1 - Y0 + 0.2, Z0), col=True)
    KN.body(G, p, X0, X1, Y0, Y1, Z0, ZT, m=p["plaster"])
    G.box(m["dark"], (0, (Y0 + Y1) / 2, (Z0 + ZT) / 2), (X1 - X0 - 0.6, Y1 - Y0 - 0.6, ZT - Z0 - 0.05))
    # dükkân önü: ahşap kaplama + geniş cam vitrin (arkada raf ve kitap sırtları) + giriş
    x = X0 + 0.1
    while x < X1 - 0.05:
        G.box(p["wood"] if int((x + 9) / 0.18) % 2 else p["wood_lt"], (x, Y0 - 0.03, Z0 + 0.45), (0.17, 0.05, 0.9))
        x += 0.18
    for (wx0, wx1) in ((X0 + 0.4, -1.0), (1.0, X1 - 0.4)):
        cx = (wx0 + wx1) / 2; w = wx1 - wx0
        # vitrin içi raf (cam arkasında görünür)
        G.box(m["dark"], (cx, Y0 - 0.01, Z0 + 1.9), (w, 0.04, 1.9))
        for j in range(3):
            z = Z0 + 1.15 + j * 0.55
            G.box(p["wood_dk"], (cx, Y0 - 0.14, z), (w, 0.24, 0.04), col=True)
            xx = wx0 + 0.05
            rnd = random.Random(int(z * 100 + cx * 10))
            while xx < wx1 - 0.08:
                bw = rnd.uniform(0.05, 0.09); bh = rnd.uniform(0.32, 0.45)
                G.box(books[rnd.randrange(6)], (xx + bw / 2, Y0 - 0.14, z + 0.02 + bh / 2), (bw - 0.01, 0.18, bh))
                xx += bw
        G.box(p["wood_dk"], (cx, Y0 - 0.16, Z0 + 0.95), (w + 0.12, 0.3, 0.1))
        G.box(p["wood_dk"], (cx, Y0 - 0.06, Z0 + 2.88), (w + 0.12, 0.1, 0.1))
        for u in (wx0, cx, wx1):
            G.box(p["wood_dk"], (u, Y0 - 0.06, Z0 + 1.9), (0.08, 0.1, 2.0))
    # cam vitrinin arkası katı (kitaplar duvar içinde: vitrin görüntüsü), çarpışma duvarın kendisi
    KN.door(G, p, (0.0, Y0, Z0), '-Y', 1.7, 2.35, kind="glass", double=True, step=False)
    KN.noren(ctx.root, "noren", -0.85, 0.85, Z0 + 2.45, 0.75, Y0 - 0.24, 3, navy, m["crest_white"], p["wood_dk"])
    # yeşil saçak + saçak üstü levha
    G.roof(ctx.tile, ctx.rib, 0, Y0 - 0.6, Z0 + 3.0, X1 - X0 + 0.2, 1.2, 0.42, ov=0.2, kind='shed', shed_dir='-Y', rib=0.26, rib_w=0.1, rib_h=0.06)
    G.box(p["wood_dk"], (0, Y0 - 0.06, Z0 + 3.85), (3.4, 0.1, 0.95))
    G.box(m["sign"], (0, Y0 - 0.12, Z0 + 3.85), (3.2, 0.05, 0.78))
    KN.text(ctx.root, "sign", "書店", (0, Y0 - 0.15, Z0 + 3.85), 0.55, m["ink"], face='-Y', spacing=1.3)
    # dik ayaklı levha (kaldırımda, A ayaklı)
    sx, sy = 3.7, Y0 - 1.5
    G.box(p["wood_dk"], (sx, sy, 0.85), (0.55, 0.05, 1.6), rot=(0.18, 0, 0), col=True)
    G.box(m["sign"], (sx, sy - 0.07, 0.95), (0.45, 0.02, 1.3), rot=(0.18, 0, 0))
    KN.text(ctx.root, "standSign", "書店", (sx, sy - 0.16, 1.0), 0.3, m["ink"], face='-Y', depth=0.02, vertical=True)
    G.box(p["wood_dk"], (sx, sy + 0.32, 0.8), (0.5, 0.05, 1.55), rot=(-0.2, 0, 0))
    # kitap arabaları (iki katlı eğik raf, tekerlekli)
    for (cx, seed) in ((-2.7, 5), (2.4, 9)):
        cy = Y0 - 0.9
        G.box(p["wood"], (cx, cy, 0.62), (1.3, 0.75, 0.06), col=True)
        G.box(p["wood"], (cx, cy + 0.12, 1.0), (1.3, 0.5, 0.05), rot=(-0.35, 0, 0))
        for ex in (-0.62, 0.62):
            G.box(p["wood_dk"], (cx + ex, cy - 0.32, 0.55), (0.06, 0.06, 1.0))
            G.box(p["wood_dk"], (cx + ex, cy + 0.32, 0.7), (0.06, 0.06, 1.3))
            for ey in (-0.3, 0.3):
                G.cyl(p["metal"], (cx + ex, cy + ey, 0.09), 0.09, 0.05, segs=10, axis='X')
        rnd = random.Random(seed)
        for row, (zz, tilt, yy) in enumerate(((0.66, 0.0, cy), (1.04, -0.35, cy + 0.1))):
            xx = cx - 0.6
            while xx < cx + 0.58:
                bw = rnd.uniform(0.05, 0.1); bh = rnd.uniform(0.2, 0.32)
                G.box(books[rnd.randrange(6)], (xx + bw / 2, yy, zz + bh / 2), (bw - 0.01, 0.22 if row == 0 else 0.2, bh), rot=(tilt, 0, 0))
                xx += bw
    # üst kat + yanlar
    for x in (-2.6, 0.0, 2.6):
        KN.win(G, p, (x, Y0, Z0 + FH + 1.6), '-Y', 1.2, 1.2, grid=(2, 2), shutter=(x != 0.0))
    for y in (3.0, 6.3):
        for xs, f in ((X0, '-X'), (X1, '+X')):
            KN.win(G, p, (xs, y, Z0 + FH + 1.6), f, 1.1, 1.1, grid=(2, 2))
            KN.win(G, p, (xs, y, Z0 + 1.7), f, 1.0, 1.0, grid=(2, 1))
    KN.door(G, p, (-2.0, Y1, Z0), '+Y', 0.9, 2.1, kind="wood")
    KN.band(G, p["plaster_dk"], X0, X1, Y0, Y1, Z0 + FH, h=0.18, out=0.07)
    ctx.set_roof("blue")
    duz_cati.kur(ctx.root, "roof", X0 - 0.8, X1 + 0.8, Y0 - 0.8, Y1 + 0.8, ZT, ctx.tile, ctx.rib, p["plaster"], s=0.95, tohum=22, esya=("kulube", "klima"), korkuluk=False)
    KN.finish(ctx, anim=True, closeups=[((0, 0.0, 2.0), 9.0, 15, 6)])

# ======================================================================== otel
else:
    ctx = KN.Ctx(NAME, "red")
    G, p, m = ctx.G, ctx.p, ctx.m
    X0, X1, Y0, Y1 = -8.0, 8.0, 1.6, 12.0
    Z0, FH = 0.45, 3.1
    NF = 3
    ZT = Z0 + NF * FH
    KN.plinth(G, p, X0, X1, Y0, Y1, Z0)
    for k in range(NF):
        KN.body(G, p, X0, X1, Y0, Y1, Z0 + k * FH, Z0 + (k + 1) * FH, m=p["plaster"] if k == 0 else p["plaster_w"])
        if k:
            KN.band(G, p["plaster_dk"], X0, X1, Y0, Y1, Z0 + k * FH, h=0.2, out=0.08)
    G.box(m["dark"], (0, (Y0 + Y1) / 2, (Z0 + ZT) / 2), (X1 - X0 - 0.6, Y1 - Y0 - 0.6, ZT - Z0 - 0.05))
    # giriş + revak saçağı (4 dikme)
    KN.door(G, p, (0.0, Y0, Z0), '-Y', 2.2, 2.5, kind="glass", double=True, step=False)
    G.box(m["step"], (0, Y0 - 1.1, Z0 / 2), (6.0, 2.2, Z0), col=True)
    for i in (1, 2):
        G.box(m["step"], (0, Y0 - 2.2 - (i - 0.5) * 0.35, Z0 * (2 - i + 1) / 3 / 2 * 1.0), (6.0, 0.35, Z0 * (3 - i) / 3), col=True)
    KN.colonly_box(G.root, "stepsRamp", (0, Y0 - 2.55, Z0 / 2 - 0.12), (1, 0, 0), (6.0, 0.7, Z0 - 0.24))
    for x in (-2.7, -0.9, 0.9, 2.7):
        G.box(p["wood_dk"], (x, Y0 - 2.0, (Z0 + 3.4) / 2), (0.22, 0.22, 3.4 - Z0), col=True)
    G.box(p["wood_dk"], (0, Y0 - 2.0, 3.45), (6.0, 0.22, 0.22))
    G.roof(ctx.tile, ctx.rib, 0, Y0 - 1.05, 3.55, 6.0, 2.1, 0.6, ov=0.35, kind='shed', shed_dir='-Y', rib=0.28, rib_w=0.1, rib_h=0.06)
    KN.noren(ctx.root, "noren", -1.1, 1.1, Z0 + 2.6, 0.95, Y0 - 0.25, 3, p["cloth_red"], m["crest_white"], p["wood_dk"])
    for s, ph in ((-1, 0.0), (1, 1.9)):
        hk = (s * 1.8, Y0 - 2.0, 3.34)
        G.box(p["metal"], hk, (0.03, 0.03, 0.08))
        KN.hang_lantern(ctx.root, "lantern%d" % (s + 1), (hk[0], hk[1], hk[2] - 0.05), p, r=0.22, h=0.55, red=True, seed=21 + s, phase=ph)
    # dikey 宿 levhası (duvardan dik çıkan, sokaktan iki yönden okunur)
    vx, vz = X0 + 1.0, Z0 + FH + 2.0
    G.box(p["wood_dk"], (vx, Y0 - 0.55, vz), (0.12, 0.9, 2.5))
    for s in (-1, 1):
        G.box(m["sign"], (vx + s * 0.065, Y0 - 0.55, vz), (0.02, 0.78, 2.3))
        KN.text(ctx.root, "sign%d" % s, "宿", (vx + s * 0.08, Y0 - 0.55, vz + 0.45), 0.6, m["ink"], face='+X' if s > 0 else '-X', depth=0.02)
        KN.text(ctx.root, "signb%d" % s, "旅館", (vx + s * 0.08, Y0 - 0.55, vz - 0.55), 0.38, m["ink"], face='+X' if s > 0 else '-X', depth=0.02, vertical=True)
    for z in (vz + 1.0, vz - 1.0):
        G.box(p["metal"], (vx, Y0 - 0.06, z), (0.1, 0.12, 0.1))
    # pencereler: zemin geniş, üst katlarda demir balkon korkuluklu
    for x in (-5.8, -3.6, 3.6, 5.8):
        KN.win(G, p, (x, Y0, Z0 + 1.6), '-Y', 1.5, 1.3, grid=(3, 2), hood=(ctx.tile, ctx.rib))
    for k in (1, 2):
        for x in (-6.0, -3.6, -1.2, 1.2, 3.6, 6.0):
            zc = Z0 + k * FH + 1.45
            KN.win(G, p, (x, Y0, zc), '-Y', 1.1, 1.5, grid=(2, 3))
            zb = zc - 0.75
            G.box(p["metal"], (x, Y0 - 0.3, zb - 0.05), (1.5, 0.6, 0.06), col=True)
            KN.rail(G, p["metal"], (x - 0.72, Y0 - 0.58, zb), (x + 0.72, Y0 - 0.58, zb), h=0.85, step=0.24, post=0.03)
            for sx in (-0.72, 0.72):
                KN.rail(G, p["metal"], (x + sx, Y0 - 0.02, zb), (x + sx, Y0 - 0.58, zb), h=0.85, step=0.3, post=0.03, col=False)
        for y in (4.0, 7.0, 10.0):
            for xs, f in ((X0, '-X'), (X1, '+X')):
                KN.win(G, p, (xs, y, Z0 + k * FH + 1.5), f, 1.0, 1.3, grid=(2, 2))
    for y in (4.0, 7.0, 10.0):
        for xs, f in ((X0, '-X'), (X1, '+X')):
            KN.win(G, p, (xs, y, Z0 + 1.6), f, 1.0, 1.2, grid=(2, 2))
    for k in range(NF):
        for x in (-5.0, 0.0, 5.0):
            KN.win(G, p, (x, Y1, Z0 + k * FH + 1.5), '+Y', 1.0, 1.1, grid=(2, 2))
    KN.door(G, p, (-2.5, Y1, Z0), '+Y', 0.9, 2.1, kind="wood")
    # çatı + mutfak bacası + tank (çatı arasında düz platform)
    duz_cati.kur(ctx.root, "roof", X0 - 0.9, X1 + 0.9, Y0 - 0.9, Y1 + 0.9, ZT, ctx.tile, ctx.rib, p["plaster"], s=1.05, tohum=23, esya=("depo", "kulube", "ip"))
    G.box(p["plaster"], (2.2, 10.6, ZT + 1.2), (0.7, 0.7, 2.4), col=True)
    G.box(p["stone_dk"], (2.2, 10.6, ZT + 2.45), (0.9, 0.9, 0.12))
    KN.finish(ctx, anim=True, closeups=[((0, 0.0, 3.0), 13.0, 20, 8)])

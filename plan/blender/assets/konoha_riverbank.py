"""Konoha nehir sekisi (K0) seti, 02_KONOHA §2-3 "su, değirmen, çamaşır, balık": çamaşırhane, balık tezgâhı, kayık
iskelesi, yıkama basamakları.
Kaynak: refs/konoha/_sheet.jpg (Naka nehri kıyısı: alçak ahşap yapılar, kazık ayaklı verandalar), 02_KONOHA §3 "nehir
mahallesi: alçak ahşap evler, suya bakan verandalar, kayık iskeleleri, çamaşır ipleri", onaylı konoha_* paleti
(koyu ahşap çerçeve, açık ahşap tahta, turuncu / mavi kiremit), konoha_river_quay (taş rıhtım dili).
Ortak kot: kıyı zemini z=0, su yüzü z=-1,0 (WL), dere tabanı z=-2,6. Nehir -Y'de (ön yüz -Y = suya bakan yüz).
laundry_house : 9 x 6 m ahşap yıkama evi kıyıda, önünde 3,5 m suya taşan kazıklı veranda (korkuluk + suya inen basamak
  merdiveni), içeride taş yıkama yalakları + akan su oluğu, tahta leğenler ve yıkama tahtaları; verandada iki direk
  arası iki çamaşır ipi, üstünde mandallı bezler (çarşaf, yukata, havlu, peştamal) rüzgârda salınır; giriş noreni ve
  köşe feneri de salınır (konoha_laundry_house_loop).
fish_stall    : 3,4 x 2,2 m balık tezgâhı: eğik buzlu tepsilerde balıklar, ahşap kasalar, su fıçısı, tente saçak,
  saçak altında kurutulmuş balık ipi + fener + 魚 noreni salınır (konoha_fish_stall_loop).
boat_jetty    : 2,2 m genişlik, 12 m uzunluk kazıklı ahşap iskele (çapraz kuşaklar, baba babaları, uçta fenerli direk),
  iki yanında halata bağlı iki düz tabanlı ahşap kayık (oturak, kürek, sırık) suda yükselip alçalır, fener salınır
  (konoha_boat_jetty_loop).
wash_steps    : 4 m genişlik taş yıkama basamakları: kıyıdan suya 9 rıht, su kotunun hemen üstünde yıkama sekisi, yan
  yanaklar, su çizgisinde ıslak koyu bant + yosun, tahta leğen, yıkama tahtası.
Kullanım: blender -b --python konoha_riverbank.py -- laundry_house|fish_stall|boat_jetty|wash_steps
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import asset_kit as K
import big_kit as BK
import konoha_shop_parts as P
import _konoha_new_kit as KN
import _konoha_wall_kit as W

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V = argv[0] if argv else "laundry_house"
NAME = "konoha_" + V
WL = -1.0
BED = -2.6
UP = Vector((0, 0, 1))
ctx = KN.Ctx(NAME, "orange")
G, p, m = ctx.G, ctx.p, ctx.m
wp = W.pal()
rope = wp["rope"]
plank = wp["plank"]
wet = wp["wet"]
moss = wp["moss"]


def pile(x, y, top, r=0.13):
    G.cyl(p["wood_dk"], (x, y, (top + BED) / 2), r, top - BED, segs=8, col=True)
    G.cyl(wet, (x, y, WL + 0.12), r + 0.012, 0.3, segs=8, cap=False)


def deck(x0, x1, y0, y1, z, along='X', board=0.24):
    """Tahta döşeme: kirişler + ayrı tahtalar (aralıklı)."""
    G.box(p["wood_dk"], ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.12), (x1 - x0, y1 - y0, 0.16), col=True)
    if along == 'X':
        n = int((y1 - y0) / board)
        for i in range(n):
            y = y0 + (i + 0.5) * (y1 - y0) / n
            G.box(plank if i % 3 else p["wood_lt"], ((x0 + x1) / 2, y, z - 0.02), (x1 - x0, (y1 - y0) / n - 0.025, 0.05))
    else:
        n = int((x1 - x0) / board)
        for i in range(n):
            x = x0 + (i + 0.5) * (x1 - x0) / n
            G.box(plank if i % 3 else p["wood_lt"], (x, (y0 + y1) / 2, z - 0.02), ((x1 - x0) / n - 0.025, y1 - y0, 0.05))


def tub(c, r=0.32, h=0.3):
    x, y, z = c
    G.cyl(p["wood_lt"], (x, y, z + h / 2), r, h, segs=12, r2=r * 1.12, col=True)
    for f in (0.25, 0.75):
        G.cyl(p["metal"], (x, y, z + h * f), r * (1.0 + 0.12 * f) + 0.01, 0.03, segs=12, cap=False)
    G.cyl(K.mat("M_water_tub", (0.40, 0.55, 0.60), rough=0.1), (x, y, z + h * 0.8), r * 1.05, 0.02, segs=12)


def washboard(c, rot=0.0):
    x, y, z = c
    G.box(p["wood_lt"], (x, y, z + 0.3), (0.38, 0.03, 0.6), rot=(0.35, 0, rot))
    for k in range(7):
        G.box(p["wood"], (x, y - 0.02 - 0.0 * k, z + 0.12 + k * 0.055), (0.32, 0.02, 0.02), rot=(0.35, 0, rot))


def bob(o, amp_z=0.04, ax=0.02, ay=0.03, phase=0.0):
    """Suda yükselip alçalma: konum z + iki eksen yalpa; 120 karede tam sayı dalga (kusursuz döngü)."""
    N = P.LOOP_FRAMES
    base_l = o.location.copy(); base_r = o.rotation_euler.copy()
    for f in range(0, N + 1, 4):
        t = 2 * math.pi * f / N
        o.location = (base_l.x, base_l.y, base_l.z + amp_z * math.sin(t + phase))
        o.rotation_euler = (base_r.x + ax * math.sin(t + phase + 1.2), base_r.y + ay * math.sin(2 * t + phase), base_r.z)
        o.keyframe_insert("location", frame=1 + f)
        o.keyframe_insert("rotation_euler", frame=1 + f)
    o.location = base_l; o.rotation_euler = base_r
    P._anim.append(o)


def swing_part(name, piv, build, ax=0.0, ay=0.0, phase=0.0):
    """Asılı parça: pivot boş nesnesi + kendi Geo'su (pivota göre yerel), salınım."""
    pv = BK.pivot(ctx.root, name, piv)
    g = BK.Geo(pv)
    build(g)
    g.flush()
    P.swing(pv, ax=ax, ay=ay, phase=phase)
    return pv


def cloth_piece(name, pt, w, h, mat, phase, kind="sheet"):
    """İpte mandallı bez: üst kenarı ipte, aşağı sarkar; ip ekseninde (X) salınır."""
    def b(g):
        if kind == "yukata":
            g.box(mat, (0, 0, -0.55), (w, 0.02, 1.1))
            g.box(mat, (0, 0, -0.2), (w + 0.9, 0.02, 0.35))           # kollar ipe asılı
            g.box(K.mat("M_cloth_obi", (0.30, 0.30, 0.45)), (0, -0.012, -0.65), (w + 0.01, 0.02, 0.12))
        else:
            g.box(mat, (0, 0, -h / 2), (w, 0.02, h))
            g.box(mat, (0, 0.0, -h + 0.03), (w, 0.03, 0.06))
        for s in (-1, 1):
            g.box(p["wood_lt"], (s * (w / 2 - 0.06), 0, 0.0), (0.025, 0.04, 0.09))
    return swing_part(name, pt, b, ax=0.11, ay=0.03, phase=phase)


def lantern_at(name, hook, red=True, phase=0.0):
    G.box(p["metal"], hook, (0.03, 0.03, 0.08))
    KN.hang_lantern(ctx.root, name, (hook[0], hook[1], hook[2] - 0.05), p, r=0.2, h=0.48, red=red, seed=3, phase=phase)


def water_preview(x0, x1, y0, y1):
    if not getattr(K, "_rb_wrapped", False):
        orig = K._scene_for_render

        def _sfr(r):
            out = orig(r)
            for o in bpy.data.objects:
                if o.name.startswith("_scale_ground"):
                    o.hide_render = True
            return out
        K._scene_for_render = _sfr
        K._rb_wrapped = True
    W.preview_box(((x0 + x1) / 2, (y0 + y1) / 2, (WL + BED) / 2), (x1 - x0, y1 - y0, WL - BED), (0.30, 0.50, 0.55), "water")
    W.preview_box(((x0 + x1) / 2, 6.0, -1.3), (x1 - x0, 12.0, 2.6), (0.45, 0.55, 0.32), "bank")
    # kıyı taş seti (önizleme): kıyı yüzü y=0
    W.preview_box(((x0 + x1) / 2, 0.15, (BED + 0) / 2), (x1 - x0, 0.3, -BED), (0.55, 0.52, 0.47), "quay")


# ======================================================================== çamaşırhane
if V == "laundry_house":
    X0, X1, Y0, Y1 = -4.5, 4.5, 0.4, 6.4
    ZF = 0.45
    ZT = ZF + 2.9
    # taş ayaklar + kıyı tarafı döşeme
    for x in (X0 + 0.2, 0, X1 - 0.2):
        for y in (Y0 + 0.2, (Y0 + Y1) / 2, Y1 - 0.2):
            G.box(p["stone"], (x, y, ZF / 2 - 0.1), (0.4, 0.4, ZF + 0.2), col=True)
    deck(X0, X1, Y0, Y1, ZF + 0.05)
    # duvarlar: arka + iki yan, alt yarı tahta, üst yarı sıva; ön (veranda) tarafı açık, sürme shōji kanatları kenarda
    for (a, b, c_, d) in ((X0, X1, Y1 - 0.18, Y1), (X0, X0 + 0.18, Y0, Y1 - 0.18), (X1 - 0.18, X1, Y0, Y1 - 0.18)):
        KN.wall_box(G, p["wood_lt"], a, b, c_, d, ZF + 0.05, ZF + 1.2)
        KN.wall_box(G, p["plaster"], a, b, c_, d, ZF + 1.2, ZT)
    for x in (X0, X0 + 3.0, X1 - 3.0, X1):
        G.box(p["wood_dk"], (x, Y0, (ZF + ZT) / 2), (0.22, 0.22, ZT - ZF), col=True)
        G.box(p["wood_dk"], (x, Y1, (ZF + ZT) / 2), (0.22, 0.22, ZT - ZF), col=True)
    G.box(p["wood_dk"], (0, Y0, ZT - 0.1), (X1 - X0 + 0.2, 0.22, 0.24))
    G.box(p["wood_dk"], (0, Y1, ZT - 0.1), (X1 - X0 + 0.2, 0.22, 0.24))
    for (xs, f) in ((X0, '-X'), (X1, '+X')):
        KN.win(G, p, (xs, 3.4, ZF + 1.85), f, 1.2, 0.8, grid=(3, 1))
    for x in (-3.3, 3.3):
        G.box(p["paper"], (x, Y0 + 0.1, ZF + 1.3), (1.4, 0.04, 2.3))
        for k in range(4):
            G.box(p["wood_dk"], (x - 0.7 + k * 0.466, Y0 + 0.07, ZF + 1.3), (0.04, 0.04, 2.3))
        for k in range(5):
            G.box(p["wood_dk"], (x, Y0 + 0.07, ZF + 0.2 + k * 0.55), (1.4, 0.04, 0.04))
    KN.door(G, p, (1.5, Y1, ZF), '+Y', 0.9, 2.0, kind="wood", step=False)
    G.box(p["stone"], (1.5, Y1 + 0.5, ZF / 2), (1.2, 0.6, ZF), col=True)
    # içeride yıkama yalakları + akan su oluğu (arka duvardan su borusu girer, oluk verandadan nehre döker)
    wat = K.mat("M_water_trough", (0.38, 0.55, 0.60), rough=0.1)
    for x in (-2.4, 0.0, 2.4):
        G.box(p["stone"], (x, 4.4, ZF + 0.38), (1.8, 1.0, 0.7), col=True)
        G.box(wat, (x, 4.4, ZF + 0.7), (1.6, 0.8, 0.04))
    G.box(p["stone_dk"], (0, 3.6, ZF + 0.12), (X1 - X0 - 0.5, 0.3, 0.1))
    G.box(wat, (0, 3.6, ZF + 0.15), (X1 - X0 - 0.6, 0.22, 0.02))
    G.tube(p["metal"], [(3.6, Y1 + 0.3, ZF + 1.0), (3.6, Y1 - 0.4, ZF + 1.0), (3.3, 4.4, ZF + 0.9)], 0.05, segs=6)
    G.box(p["wood"], (-4.0, 3.6, ZF + 0.07), (0.3, 7.0, 0.05))
    # beşik çatı (turuncu kiremit), mahya X
    G.roof(ctx.tile, ctx.rib, 0, (Y0 + Y1) / 2, ZT, X1 - X0, Y1 - Y0, 1.9, ov=0.75, kind='gable', rib=0.34, rib_w=0.1, rib_h=0.07)
    for xs in (X0, X1):
        G.xprism(p["plaster"], [(Y0, ZT), (Y1, ZT), ((Y0 + Y1) / 2, ZT + 1.85)], xs - 0.09 if xs > 0 else xs, xs + 0.09 if xs < 0 else xs, col=True)
    # veranda (suya taşar): kazıklar, döşeme, korkuluk, suya inen basamak
    VY0 = -3.1
    deck(X0, X1, VY0, Y0, ZF + 0.05, along='Y')
    for x in (X0 + 0.15, -1.5, 1.5, X1 - 0.15):
        for y in (VY0 + 0.15, -1.4):
            pile(x, y, ZF - 0.12)
    for (x0_, x1_) in ((X0, -0.7), (0.7, X1)):
        KN.rail(G, p["wood_dk"], (x0_, VY0 + 0.05, ZF + 0.05), (x1_, VY0 + 0.05, ZF + 0.05), h=0.85, step=1.1)
    for xs in (X0 + 0.05, X1 - 0.05):
        KN.rail(G, p["wood_dk"], (xs, VY0 + 0.05, ZF + 0.05), (xs, Y0 - 0.2, ZF + 0.05), h=0.85, step=1.1)
    # basamak merdiveni suya (yıkama için)
    for i in range(5):
        z = ZF - 0.25 - i * 0.3
        G.box(plank, (0, VY0 - 0.25 - i * 0.28, z), (1.3, 0.3, 0.06), col=True)
    for s in (-1, 1):
        G.seg_box(p["wood_dk"], (s * 0.7, VY0, ZF), (s * 0.7, VY0 - 1.6, WL - 0.5), 0.08, 0.14, up=(1, 0, 0))
    W.ramp(ctx.root, "ladRamp", (0, VY0, ZF), (0, VY0 - 1.4, ZF - 1.45), 1.3)
    # verandada leğenler, yıkama tahtaları, sepet
    tub((-2.8, -0.8, ZF + 0.05)); tub((-2.0, -1.9, ZF + 0.05), r=0.28)
    washboard((-2.3, -0.7, ZF + 0.05)); washboard((2.9, -2.2, ZF + 0.05), rot=0.4)
    G.cyl(K.mat("M_wicker_basket", (0.72, 0.58, 0.36)), (3.1, -1.0, ZF + 0.25), 0.35, 0.4, segs=10, r2=0.42, col=True)
    # çamaşır ipi direkleri (veranda köşeleri) + ipler + bezler
    LZ = ZF + 2.35
    for xs in (X0 + 0.15, X1 - 0.15):
        G.box(p["wood_dk"], (xs, VY0 + 0.15, (ZF + LZ + 0.3) / 2), (0.12, 0.12, LZ + 0.3 - ZF), col=True)
        G.box(p["wood_dk"], (xs, VY0 + 0.15, LZ + 0.05), (0.08, 0.5, 0.08))
    lines = []
    for ly in (VY0 + 0.35, VY0 - 0.05):
        a = Vector((X0 + 0.15, ly, LZ)); b = Vector((X1 - 0.15, ly, LZ))
        pts = [a.lerp(b, i / 12) - UP * (0.18 * 4 * (i / 12) * (1 - i / 12)) for i in range(13)]
        G.tube(rope, pts, 0.012, segs=4)
        lines.append((a, b))
    cw = K.mat("M_cloth_white", (0.93, 0.92, 0.88), rough=0.95)
    cb = K.mat("M_cloth_lightblue", (0.55, 0.68, 0.82), rough=0.95)
    cn = K.mat("M_cloth_navy", (0.20, 0.25, 0.50), rough=0.95)
    cy = K.mat("M_cloth_yukata_pattern", (0.85, 0.62, 0.55), rough=0.95)
    items = [(0, -3.0, 1.4, 1.5, cw, "sheet"), (0, -1.0, 0.7, 0.0, cy, "yukata"), (0, 0.6, 0.6, 0.55, cb, "towel"),
             (0, 1.6, 0.6, 0.55, cw, "towel"), (0, 3.0, 1.2, 1.3, cb, "sheet"),
             (1, -2.6, 0.9, 0.8, cn, "cloth"), (1, -0.4, 1.3, 1.4, cw, "sheet"), (1, 2.2, 0.8, 0.9, cn, "cloth")]
    for k, (li, x, w, h, mt, kind) in enumerate(items):
        a, b = lines[li]
        t = (x - a.x) / (b.x - a.x)
        z = LZ - 0.18 * 4 * t * (1 - t)
        cloth_piece("cloth%d" % k, (x, a.y, z), w, h, mt, phase=k * 0.8, kind=kind)
    # giriş noreni (veranda ortası) + levha + köşe feneri
    KN.noren(ctx.root, "noren", -0.7, 0.7, ZT - 0.25, 0.7, Y0 - 0.15, 3, p["cloth_blue"], m["crest_white"], p["wood_dk"])
    G.box(p["wood_dk"], (-3.0, Y0 - 0.15, ZT - 0.3), (1.9, 0.08, 0.36))
    G.box(m["sign"], (-3.0, Y0 - 0.2, ZT - 0.3), (1.75, 0.03, 0.28))
    KN.text(ctx.root, "sign", "洗濯場", (-3.0, Y0 - 0.22, ZT - 0.3), 0.2, m["ink"], face='-Y', spacing=1.2)
    hk = KN.lantern_hook(G, p, (X0 - 0.1, Y0 + 0.2, ZT - 0.4), (-1, -0.3, 0))
    KN.hang_lantern(ctx.root, "lantern", hk, p, r=0.18, h=0.42, red=True, seed=5)
    water_preview(-9, 9, -8, 0)
    KN.finish(ctx, anim=True, closeups=[((0, -1.5, 1.4), 9.0, 25, 10)])

# ======================================================================== balık tezgâhı
elif V == "fish_stall":
    X0, X1, Y0, Y1 = -1.7, 1.7, 0.0, 2.2
    G.box(p["stone"], (0, 1.1, 0.04), (3.8, 2.6, 0.08), col=True)
    # tezgâh gövdesi (önü tahta kaplama) + eğik tepsi
    G.box(p["wood"], (0, 0.45, 0.45), (3.2, 0.7, 0.82), col=True)
    for k in range(8):
        G.box(p["wood_lt"] if k % 2 else p["wood"], (-1.4 + k * 0.4, 0.09, 0.45), (0.38, 0.03, 0.8))
    ice = K.mat("M_ice_crushed", (0.86, 0.92, 0.95), rough=0.35)
    fishm = [K.mat("M_fish_silver", (0.66, 0.70, 0.74), rough=0.3, metal=0.3), K.mat("M_fish_red", (0.80, 0.35, 0.28), rough=0.4),
             K.mat("M_fish_blue", (0.35, 0.45, 0.58), rough=0.35)]
    for tx, mi in ((-1.05, 0), (0.0, 1), (1.05, 2)):
        G.box(p["wood_dk"], (tx, 0.45, 0.93), (1.0, 0.75, 0.08), rot=(-0.2, 0, 0))
        G.box(ice, (tx, 0.45, 0.98), (0.92, 0.68, 0.05), rot=(-0.2, 0, 0))
        for j in range(3):
            fx = tx - 0.3 + j * 0.3
            fy = 0.45 + (j % 2) * 0.12 - 0.06
            fz = 1.03 - (fy - 0.45) * 0.2
            G.sphere(fishm[mi], (fx, fy, fz), 0.07, segs=8, rings=4, scale=(0.6, 3.2, 0.7))
            G.hull(fishm[mi], [Vector((fx, fy + 0.22, fz)), Vector((fx - 0.05, fy + 0.31, fz + 0.02)), Vector((fx + 0.05, fy + 0.31, fz + 0.02)),
                               Vector((fx, fy + 0.22, fz + 0.02))])
            G.sphere(m["ink"], (fx, fy - 0.17, fz + 0.025), 0.012, segs=4, rings=3)
    # direkler + tente saçak (tek eğim, mavi kiremit), arka raf
    for x in (X0, X1):
        G.box(p["wood_dk"], (x, 0.1, 1.25), (0.12, 0.12, 2.5), col=True)
        G.box(p["wood_dk"], (x, Y1, 1.4), (0.12, 0.12, 2.8), col=True)
    G.box(p["wood_dk"], (0, 0.1, 2.48), (3.6, 0.12, 0.14))
    ctx.set_roof("blue")
    G.roof(ctx.tile, ctx.rib, 0, 1.1, 2.55, 3.4, 2.2, 0.45, ov=0.35, kind='shed', shed_dir='-Y', rib=0.3, rib_w=0.08, rib_h=0.05)
    G.box(p["wood"], (0, Y1 - 0.15, 1.0), (3.2, 0.3, 2.0), col=True)
    for zz in (0.9, 1.5):
        G.box(p["wood_dk"], (0, Y1 - 0.4, zz), (3.0, 0.4, 0.05))
    for k in range(4):
        G.cyl(K.mat("M_wicker_basket", (0.72, 0.58, 0.36)), (-1.1 + k * 0.7, Y1 - 0.4, 1.05), 0.16, 0.22, segs=8)
    # kasalar + su fıçısı (yanda)
    for (cx, cy_, cz) in ((2.15, 0.6, 0.2), (2.15, 0.6, 0.6), (2.2, 1.4, 0.2)):
        G.box(p["wood_lt"], (cx, cy_, cz), (0.6, 0.45, 0.38), col=True)
        G.box(p["wood_dk"], (cx, cy_ - 0.23, cz + 0.1), (0.62, 0.02, 0.04))
    G.cyl(p["wood"], (-2.2, 0.8, 0.4), 0.33, 0.8, segs=12, col=True)
    for f in (0.2, 0.7):
        G.cyl(p["metal"], (-2.2, 0.8, 0.8 * f), 0.345, 0.04, segs=12, cap=False)
    G.cyl(K.mat("M_water_tub", (0.40, 0.55, 0.60), rough=0.1), (-2.2, 0.8, 0.76), 0.31, 0.02, segs=12)
    # levha 魚
    # dikey levha sağ direğe çakılı (saçağın altında, iki yönden okunur değil: ön yüz)
    G.box(p["wood_dk"], (X1 + 0.3, 0.1, 1.65), (0.5, 0.08, 1.25), col=True)
    G.box(m["sign"], (X1 + 0.3, 0.05, 1.65), (0.42, 0.03, 1.15))
    for zz in (1.2, 2.1):
        G.box(p["metal"], (X1 + 0.1, 0.1, zz), (0.2, 0.1, 0.05))
    KN.text(ctx.root, "sign", "鮮魚", (X1 + 0.3, 0.03, 1.65), 0.36, m["ink"], face='-Y', vertical=True)
    # saçak altında kurutulmuş balık ipi (her balık ayrı salınır) + fener + noren
    G.tube(rope, [(X0 + 0.1, 0.12, 2.3), (0, 0.12, 2.22), (X1 - 0.1, 0.12, 2.3)], 0.01, segs=4)
    dry = K.mat("M_fish_dried", (0.62, 0.48, 0.32), rough=0.7)
    for k in range(6):
        x = -1.1 + k * 0.44
        zt = 2.3 - 0.08 * (1 - (x / 1.6) ** 2)

        def b(g, k=k):
            g.box(rope, (0, 0, -0.06), (0.01, 0.01, 0.12))
            g.sphere(dry, (0, 0, -0.3), 0.05, segs=6, rings=4, scale=(0.5, 0.9, 3.4))
            g.hull(dry, [Vector((0, 0, -0.12)), Vector((-0.06, 0, -0.04)), Vector((0.06, 0, -0.04)), Vector((0, 0.02, -0.1))])
        swing_part("dryfish%d" % k, (x, 0.12, zt), b, ax=0.12, ay=0.08, phase=k * 0.9)
    lantern_at("lantern", (X0 - 0.05, -0.05, 2.35), phase=0.6)
    KN.noren(ctx.root, "noren", -0.9, 0.9, 2.4, 0.42, -0.02, 3, p["cloth_blue"], m["crest_white"], p["wood_dk"])
    KN.finish(ctx, anim=True, closeups=[((0, 0.3, 1.4), 5.0, 15, 10)])

# ======================================================================== kayık iskelesi
elif V == "boat_jetty":
    JW = 2.2; L = 12.0; ZD = 0.3
    deck(-JW / 2, JW / 2, -L, 0.5, ZD, along='X')
    for y in [-L + 0.15 + i * 2.0 for i in range(7)]:
        for s in (-1, 1):
            pile(s * (JW / 2 - 0.1), y, ZD - 0.12)
        G.seg_box(p["wood_dk"], (-JW / 2 + 0.1, y, ZD - 0.3), (JW / 2 - 0.1, y, WL + 0.2), 0.06, 0.12, up=(0, 1, 0))
    # baba babaları (bağlama direkleri) + kenar kirişi
    bol = []
    for (x, y) in ((-JW / 2 + 0.15, -4.0), (JW / 2 - 0.15, -7.5), (-JW / 2 + 0.15, -9.5), (JW / 2 - 0.15, -2.5)):
        G.cyl(p["wood_dk"], (x, y, ZD + 0.25), 0.11, 0.5, segs=8, col=True)
        G.cyl(p["wood_dk"], (x, y, ZD + 0.52), 0.14, 0.06, segs=8)
        bol.append(Vector((x, y, ZD + 0.35)))
    for s in (-1, 1):
        G.box(p["wood_dk"], (s * (JW / 2 + 0.04), -L / 2 + 0.25, ZD - 0.15), (0.08, L + 0.5, 0.22))
    # uç: fenerli direk + basamak (sudan çıkış)
    G.box(p["wood_dk"], (JW / 2 - 0.2, -L + 0.3, ZD + 1.4), (0.14, 0.14, 2.8), col=True)
    G.box(p["wood_dk"], (JW / 2 - 0.2 - 0.35, -L + 0.3, ZD + 2.7), (0.7, 0.1, 0.1))
    lantern_at("lantern", (JW / 2 - 0.85, -L + 0.3, ZD + 2.63), phase=0.3)
    for i in range(4):
        G.box(plank, (-0.4, -L - 0.25 - i * 0.26, ZD - 0.3 - i * 0.3), (0.9, 0.28, 0.05), col=True)
    for s in (-1, 1):
        G.seg_box(p["wood_dk"], (-0.4 + s * 0.48, -L, ZD), (-0.4 + s * 0.48, -L - 1.2, WL - 0.4), 0.06, 0.12, up=(1, 0, 0))
    # kayıklar
    hull_m = K.mat("M_wood_boat_hull", (0.50, 0.36, 0.24))
    hull_d = K.mat("M_wood_boat_dark", (0.32, 0.22, 0.15))
    for bi, (bx, by, yaw, bpt, ph) in enumerate(((-2.1, -4.6, 0.05, bol[0], 0.0), (2.1, -7.2, -0.08, bol[1], 2.1))):
        pv = BK.pivot(ctx.root, "boat%d" % bi, (bx, by, WL))
        pv.rotation_euler = (0, 0, yaw)
        g = BK.Geo(pv)
        BL, BWd, BH = 5.0, 1.3, 0.55
        # gövde: kesitlerden çokyüzlü (düz taban, açık güverte, sivri baş +Y yönünde değil: baş -Y)
        secs = []
        n = 9
        for i in range(n + 1):
            t = i / n
            yy = -BL / 2 + BL * t
            wf = math.sin(math.pi * min(1.0, 0.12 + 0.88 * t)) ** 0.5 if t > 0.0 else 0.35
            wf = max(0.12, (1 - (2 * t - 1) ** 4) ** 0.5) if t < 0.5 else max(0.45, (1 - (2 * t - 1) ** 6) ** 0.4)
            hw = BWd / 2 * wf
            sheer = BH + 0.25 * max(0.0, (0.25 - t) / 0.25) ** 2
            bot = -0.15 + 0.2 * max(0.0, (0.2 - t) / 0.2)
            secs.append((yy, hw, sheer, bot))
        bm = g._bm(hull_m, True)
        outer = []; inner = []
        for (yy, hw, sh, bt) in secs:
            outer.append([bm.verts.new((-hw, yy, sh)), bm.verts.new((-hw * 0.8, yy, bt)), bm.verts.new((hw * 0.8, yy, bt)), bm.verts.new((hw, yy, sh))])
            ih = max(0.02, hw - 0.06)
            inner.append([bm.verts.new((-ih, yy, sh)), bm.verts.new((-ih * 0.8, yy, bt + 0.06)), bm.verts.new((ih * 0.8, yy, bt + 0.06)), bm.verts.new((ih, yy, sh))])
        for i in range(n):
            for k in range(3):
                bm.faces.new((outer[i][k], outer[i + 1][k], outer[i + 1][k + 1], outer[i][k + 1]))
                bm.faces.new((inner[i][k + 1], inner[i + 1][k + 1], inner[i + 1][k], inner[i][k]))
            bm.faces.new((outer[i][0], inner[i][0], inner[i + 1][0], outer[i + 1][0]))
            bm.faces.new((outer[i + 1][3], inner[i + 1][3], inner[i][3], outer[i][3]))
        for ring_o, ring_i, rev in ((outer[0], inner[0], False), (outer[-1], inner[-1], True)):
            for k in range(3):
                q = (ring_o[k], ring_o[k + 1], ring_i[k + 1], ring_i[k])
                bm.faces.new(tuple(reversed(q)) if rev else q)
        # oturaklar, küpeşte, kürek, sırık, bağlama halkası
        for t in (0.3, 0.62):
            yy = -BL / 2 + BL * t
            g.box(hull_d, (0, yy, BH - 0.12), (BWd * 0.9, 0.22, 0.05))
        for s in (-1, 1):
            g.tube(hull_d, [(s * BWd / 2 * 0.9, -BL / 2 + 0.6, BH + 0.08), (s * BWd / 2, 0, BH + 0.02), (s * BWd / 2 * 0.9, BL / 2 - 0.3, BH + 0.02)], 0.035, segs=5)
        g.box(p["wood_lt"], (0.25, 0.4, BH - 0.06), (0.08, 2.6, 0.04), rot=(0, 0.25, 0.08))
        g.box(p["wood_lt"], (0.2, 1.55, BH - 0.1), (0.22, 0.5, 0.03), rot=(0, 0.25, 0.08))
        g.cyl(p["wood_lt"], (-0.25, 0.2, BH - 0.05), 0.03, 3.6, segs=5, axis='Y')
        g.box(hull_d, (0, 0.0, -0.12), (BWd * 0.55, BL * 0.8, 0.02))
        g.flush()
        bob(pv, amp_z=0.045, ax=0.018, ay=0.03, phase=ph)
        # bağlama halatı: kayığın burnundan baba babasına (kayıkla birlikte hafif oynar, gevşek)
        bow = Vector((bx, by, WL)) + Vector((-math.sin(yaw), math.cos(yaw), 0)) * (BL / 2 - 0.1) * (1 if bpt.y > by else -1) + UP * (BH + 0.1)
        rg = BK.Geo(pv)
        loc_b = bow - Vector((bx, by, WL))
        R = pv.rotation_euler.to_matrix().inverted()
        pts = []
        for i in range(9):
            t = i / 8
            q = bow.lerp(bpt, t) - UP * (0.35 * 4 * t * (1 - t))
            pts.append(R @ (q - Vector((bx, by, WL))))
        rg.tube(rope, pts, 0.018, segs=4)
        rg.flush()
    water_preview(-7, 7, -16, 0)
    KN.finish(ctx, anim=True, closeups=[((0, -5.5, -0.4), 8.0, 30, 15)])

# ======================================================================== yıkama basamakları
else:
    WID = 4.0
    n = 9
    R = (0 - (WL - 0.8)) / n          # kıyıdan WL-0,8'e
    T = 0.36
    z = 0.0
    for i in range(n):
        zt = -(i + 1) * R
        y = -(i + 0.5) * T
        G.box(p["stone"], (0, y, (zt + BED) / 2), (WID, T + 0.01, zt - BED), col=True)
        G.box(p["stone_dk"], (0, y + T / 2 - 0.035, zt - 0.02), (WID, 0.07, 0.05))
    # yıkama sekisi (su kotunun 12 cm üstünde, yan tarafta geniş taş)
    yl = -n * T
    G.box(p["stone"], (WID / 2 + 0.9, -1.6, (WL + 0.12 + BED) / 2), (1.8, 2.6, WL + 0.12 - BED), col=True)
    for k in range(3):
        G.box(p["stone_dk"], (WID / 2 + 0.9, -0.75 - k * 0.85, WL + 0.13), (1.7, 0.03, 0.01))
    # yan yanaklar (kıyı kotu, başlıklı)
    for s in (-1, 1):
        G.xprism(p["stone_dk"], [(0.0, BED), (yl, BED), (yl, WL + 0.3), (0.0, 0.5)], s * WID / 2 - (0.4 if s < 0 else 0), s * WID / 2 + (0.4 if s > 0 else 0), col=True)
        G.seg_box(p["stone"], Vector((s * (WID / 2 + 0.2), 0.0, 0.55)), Vector((s * (WID / 2 + 0.2), yl, WL + 0.35)), 0.5, 0.1)
    # su çizgisinde ıslak koyu bant + yosun tutamları
    G.box(wet, (0, yl / 2, WL + 0.05), (WID + 0.85, -yl + 0.02, 0.22))
    rnd = random.Random(3)
    for k in range(10):
        x = rnd.uniform(-WID / 2 - 0.3, WID / 2 + 0.3); y = rnd.uniform(yl, -1.8)
        G.sphere(moss, (x, y, WL + 0.08), rnd.uniform(0.08, 0.16), segs=6, rings=3, scale=(1.6, 1.0, 0.4))
    W.ramp(ctx.root, "stepRamp", (0, 0.0, 0.0), (0, yl, -n * R), WID)
    tub((WID / 2 + 0.6, -1.0, WL + 0.12))
    washboard((WID / 2 + 1.2, -2.2, WL + 0.12), rot=-0.3)
    G.box(p["wood"], (WID / 2 + 1.0, -1.9, WL + 0.18), (0.5, 0.3, 0.12))
    water_preview(-6, 8, -6, 0)
    KN.finish(ctx, anim=False, closeups=[((0.8, -1.8, -0.6), 6.0, 25, 25)])

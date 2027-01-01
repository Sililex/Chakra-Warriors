"""Ölüm Ormanı tel çiti (02_KONOHA §3 "Ölüm Ormanı (sur dışı batı)"): 10 m çit modülü + numaralı kapı modülü.
Kaynak: anime Ölüm Ormanı (44. Antrenman Alanı) çevresi: yüksek tel örgü çit, çelik boru direkler, üstte dikenli tel, kilitli
ve mühür kâğıtlı numaralı kapılar (sınav adayları farklı numaralı kapılardan girer), "立入禁止" levhaları; orman tarafında
çitin dibine yaslanan yabani ot ve sarmaşık.
fence: 10 m, 4,2 m yükseklik: 5 çelik boru direk (2,5 m ara, dibi beton kaide), üst / orta boru kuşak, alt gergi teli,
  gerçek baklava tel örgü (iki yönde ince teller), direk başlarında ormana (+Y) eğik kollar + 3 dikenli tel, bir direkte
  立入禁止 levhası, pas lekeleri, orman tarafında sarmaşık + ot.
gate : aynı modül, ortada 4 m çift kanatlı kapı: kalın kapı direkleri, boru çerçeveli tel örgü kanatlar (menteşeli),
  kanatlardan geçen zincir + asma kilit, kapı üstünde numara levhası (第十二 / 12) ve iki yanda 立入禁止; zincirde sallanan
  üç mühür kâğıdı + kanatlara yapışık iki mühür kâğıdı (konoha_death_forest_gate_loop).
Orijin = modül ortası zemin; çit X boyunca (x = -5..5), köy tarafı -Y (ön), orman tarafı +Y. Çarpışma: direkler, kaideler +
  çitin kendisi (tel düzlemiyle aynı yerde ince levha -colonly: görünen tel örgünün kendisi, aradan geçilmez).
Kullanım: blender -b --python konoha_death_forest_fence.py -- fence|gate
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
V = argv[0] if argv else "fence"
NAME = "konoha_death_forest_" + V
ctx = KN.Ctx(NAME, "orange")
G, p, m = ctx.G, ctx.p, ctx.m
wp = W.pal()
steel = K.mat("M_metal_fence_galv", (0.52, 0.54, 0.55), rough=0.45, metal=0.6)
wire = K.mat("M_wire_fence", (0.46, 0.48, 0.49), rough=0.5, metal=0.6)
rust = K.mat("M_metal_rust", (0.50, 0.30, 0.18), rough=0.8)
paper = K.mat("M_paper_ofuda", (0.93, 0.88, 0.72))
sealred = K.mat("M_seal_red_ink", (0.75, 0.12, 0.10))
warn = K.mat("M_sign_warning_paint", (0.92, 0.82, 0.30))
ivy = K.mat("M_leaf_ivy", (0.20, 0.38, 0.20))
UP = Vector((0, 0, 1))
H = 4.2
rnd = random.Random(44)


def post(x, r=0.065, h=H, base=True):
    G.cyl(steel, (x, 0, h / 2), r, h, segs=8, col=True)
    G.cyl(steel, (x, 0, h + 0.02), r + 0.015, 0.05, segs=8)
    if base:
        G.cyl(p["concrete"], (x, 0, 0.12), 0.22, 0.24, segs=8, col=True)
    for k in range(2):
        G.cyl(rust, (x, 0, rnd.uniform(0.4, h - 0.4)), r + 0.004, rnd.uniform(0.15, 0.4), segs=8, cap=False)


def mesh_panel(g, x0, x1, z0, z1, y=0.0, sp=0.3, w=0.016):
    """Baklava tel örgü: iki yönde çapraz teller (x - z = c ve x + z = c), panel kenarında kesilir."""
    for sgn in (1, -1):
        c0 = (x0 - z1) if sgn > 0 else (x0 + z0)
        c1 = (x1 - z0) if sgn > 0 else (x1 + z1)
        c = c0 + sp / 2
        while c < c1:
            pts = []
            # doğru: x = c + sgn*z  (sgn>0) / x = c - z (sgn<0)
            for z in (z0, z1):
                x = c + z if sgn > 0 else c - z
                pts.append((x, z))
            (xa, za), (xb, zb) = pts
            # dikdörtgene kırp
            def clip(xa, za, xb, zb):
                t0, t1 = 0.0, 1.0
                dx, dz = xb - xa, zb - za
                for pp, q in ((-dx, xa - x0), (dx, x1 - xa), (-dz, za - z0), (dz, z1 - za)):
                    if abs(pp) < 1e-9:
                        if q < 0:
                            return None
                        continue
                    t = q / pp
                    if pp < 0:
                        t0 = max(t0, t)
                    else:
                        t1 = min(t1, t)
                if t0 >= t1:
                    return None
                return (xa + dx * t0, za + dz * t0), (xa + dx * t1, za + dz * t1)
            r = clip(xa, za, xb, zb)
            if r:
                (ax, az), (bx, bz) = r
                if math.hypot(bx - ax, bz - az) > 0.05:
                    g.seg_box(wire, (ax, y + sgn * 0.004, az), (bx, y + sgn * 0.004, bz), w, w, up=(0, 1, 0))
            c += sp


def rails(x0, x1):
    for z in (H - 0.05, H * 0.5):
        G.cyl(steel, ((x0 + x1) / 2, 0, z), 0.035, x1 - x0, segs=6, axis='X')
    G.cyl(wire, ((x0 + x1) / 2, 0, 0.12), 0.012, x1 - x0, segs=4, axis='X')


def barbed(x0, x1, posts):
    """Direk başlarında +Y (orman) yönüne 45° kollar + 3 dikenli tel."""
    for x in posts:
        a = Vector((x, 0.0, H)); b = Vector((x, 0.42, H + 0.42))
        G.seg_box(steel, a, b, 0.05, 0.05, up=(1, 0, 0))
    for k in range(3):
        t = (k + 1) / 3
        y = 0.42 * t; z = H + 0.42 * t
        G.cyl(wire, ((x0 + x1) / 2, y, z), 0.008, x1 - x0, segs=4, axis='X')
        x = x0 + 0.1
        while x < x1:
            G.seg_box(wire, (x, y - 0.035, z - 0.035), (x + 0.02, y + 0.035, z + 0.035), 0.008, 0.008, up=(1, 0, 0))
            x += 0.45


def warn_sign(x, z):
    G.box(steel, (x, -0.08, z), (0.9, 0.03, 0.55))
    G.box(warn, (x, -0.1, z), (0.84, 0.02, 0.49))
    G.box(m["crest_line"], (x, -0.112, z + 0.2), (0.84, 0.01, 0.05))
    KN.text(ctx.root, "warn%d" % int(x * 10), "立入禁止", (x, -0.115, z - 0.04), 0.17, m["crest_line"], face='-Y', depth=0.01, spacing=1.1)
    for dx in (-0.36, 0.36):
        G.box(wire, (x + dx, -0.06, z + 0.2), (0.03, 0.08, 0.03))


def overgrowth(x0, x1):
    """Orman tarafında (+Y) çit dibine yaslanan sarmaşık + yabani ot; birkaç sarmaşık tele tırmanır."""
    x = x0 + 0.3
    k = 0
    while x < x1 - 0.2:
        r = rnd.uniform(0.25, 0.55)
        G.sphere(wp["shrub"] if k % 2 else wp["shrub_l"], (x, 0.3, r * 0.4), r, segs=7, rings=4, scale=(1.3, 0.9, 0.8))
        if rnd.random() < 0.4:
            hh = rnd.uniform(1.0, 2.6)
            pts = [Vector((x + rnd.uniform(-0.1, 0.1), 0.04, 0.2 + hh * i / 4)) for i in range(5)]
            G.tube(ivy, pts, 0.015, segs=4)
            for q in pts[1::2]:
                G.sphere(ivy, (q.x + rnd.uniform(-0.12, 0.12), 0.07, q.z), 0.09, segs=5, rings=3, scale=(1.2, 0.4, 0.9))
        x += rnd.uniform(0.6, 1.3); k += 1
    for k in range(10):
        W.grass_tufts(G, wp, (rnd.uniform(x0, x1), rnd.uniform(-0.3, 0.5), 0), 0.25, 4, 300 + k, h=0.45)


def fence_col(x0, x1):
    KN.colonly_box(ctx.root, "fenceCol", ((x0 + x1) / 2, 0, (H + 0.5) / 2), (1, 0, 0), (x1 - x0, 0.1, H + 0.5))


def tag(name, pt, phase, long=0.5):
    pv = BK.pivot(ctx.root, name, pt)
    g = BK.Geo(pv)
    g.box(wire, (0, 0, -0.03), (0.01, 0.01, 0.06))
    g.box(paper, (0, 0, -0.06 - long / 2), (0.12, 0.005, long))
    g.cyl(sealred, (0, -0.005, -0.06 - long * 0.25), 0.04, 0.003, segs=10, axis='Y', cap=False)
    g.box(sealred, (0, -0.005, -0.06 - long * 0.62), (0.018, 0.003, long * 0.4))
    g.flush()
    P.swing(pv, ax=0.15, ay=0.06, phase=phase)


if V == "fence":
    posts = [-5.0, -2.5, 0.0, 2.5, 5.0]
    for x in posts:
        post(x)
    rails(-5.0, 5.0)
    gm = BK.Geo(ctx.root)
    for a, b in zip(posts[:-1], posts[1:]):
        mesh_panel(G, a + 0.07, b - 0.07, 0.12, H - 0.06)
    for k in range(2):           # payanda (uç direkleri)
        x = (-5.0, 5.0)[k]; sg = 1 if k == 0 else -1
        G.seg_box(steel, (x, 0, H * 0.55), (x + sg * 1.4, 0, 0.1), 0.045, 0.045, up=(0, 1, 0))
    barbed(-5.0, 5.0, posts)
    warn_sign(-1.25, 1.9)
    overgrowth(-5.0, 5.0)
    fence_col(-5.0, 5.0)
    KN.finish(ctx, anim=False, closeups=[((-1.2, 0.0, 2.0), 4.5, 15, 8)])
else:
    GW = 4.0
    posts = [-5.0, -2.5]
    for x in posts + [2.5, 5.0]:
        post(x)
    rails(-5.0, -2.1); rails(2.1, 5.0)
    for a, b in ((-5.0, -2.5), (2.5, 5.0)):
        mesh_panel(G, a + 0.07, b - 0.07, 0.12, H - 0.06)
    for x0, x1 in ((-2.5, -2.1), (2.1, 2.5)):
        mesh_panel(G, x0 + 0.04, x1 - 0.04, 0.12, H - 0.06)
    for x in (-5.0, -2.5, 2.5, 5.0):
        pass
    # kalın kapı direkleri
    for x in (-GW / 2 - 0.1, GW / 2 + 0.1):
        G.box(steel, (x, 0, (H + 0.6) / 2), (0.2, 0.2, H + 0.6), col=True)
        G.box(p["concrete"], (x, 0, 0.15), (0.5, 0.5, 0.3), col=True)
    G.box(steel, (0, 0, H + 0.55), (GW + 0.4, 0.14, 0.14))
    barbed(-5.0, -2.1, posts + [-2.1]); barbed(2.1, 5.0, [2.1, 2.5, 5.0])
    barbed(-GW / 2, GW / 2, [])
    # kapı kanatları: boru çerçeve + tel örgü + çapraz destek; menteşeler
    for s in (-1, 1):
        xa, xb = (-GW / 2 + 0.05, -0.03) if s < 0 else (0.03, GW / 2 - 0.05)
        cx = (xa + xb) / 2
        for z in (0.12, H - 0.15):
            G.cyl(steel, (cx, 0, z), 0.04, xb - xa, segs=6, axis='X')
        for x in (xa, xb):
            G.cyl(steel, (x, 0, (H - 0.03) / 2 + 0.06), 0.04, H - 0.18, segs=6)
        G.seg_box(steel, (xa, 0, 0.15), (xb, 0, H - 0.18), 0.035, 0.035, up=(0, 1, 0))
        mesh_panel(G, xa + 0.04, xb - 0.04, 0.16, H - 0.19)
        hx = -GW / 2 + 0.02 if s < 0 else GW / 2 - 0.02
        for z in (0.6, H - 0.6):
            G.cyl(p["metal"], (hx, 0, z), 0.06, 0.18, segs=8)
        # yapışık mühür kâğıdı (kanat ortasında tele bağlı)
        G.box(paper, (s * 0.55, -0.03, 2.3), (0.13, 0.005, 0.55), rot=(0, 0.15 * s, 0))
        G.cyl(sealred, (s * 0.55, -0.034, 2.45), 0.04, 0.003, segs=10, axis='Y', cap=False)
    # zincir + asma kilit (iki kanadı birbirine)
    zc = 1.5
    for k in range(9):
        a = 2 * math.pi * k / 9
        cx = 0.0 + 0.16 * math.cos(a); cz = zc + 0.1 * math.sin(a)
        G.cyl(p["metal"], (cx, -0.05 + 0.04 * math.sin(a), cz), 0.022, 0.012, segs=6, axis='Y' if k % 2 else 'X', cap=False)
    G.box(K.mat("M_metal_brass_lock", (0.70, 0.58, 0.30), rough=0.35, metal=0.8), (0.0, -0.09, zc - 0.17), (0.12, 0.05, 0.14))
    G.cyl(p["metal"], (0.0, -0.09, zc - 0.07), 0.04, 0.012, segs=8, axis='Y', cap=False)
    for k, dx in enumerate((-0.12, 0.02, 0.15)):
        tag("chaintag%d" % k, (dx, -0.08, zc - 0.05), phase=k * 1.1, long=0.42 + 0.06 * k)
    # numara levhası
    G.box(steel, (0, -0.08, H + 0.95), (1.2, 0.05, 0.62))
    G.box(m["crest_white"], (0, -0.11, H + 0.95), (1.1, 0.02, 0.52))
    KN.text(ctx.root, "num", "12", (0, -0.125, H + 0.98), 0.36, m["crest_line"], face='-Y', depth=0.012)
    KN.text(ctx.root, "numk", "第十二", (0, -0.125, H + 0.75), 0.1, m["crest_line"], face='-Y', depth=0.008, spacing=1.2)
    for x in (-0.45, 0.45):
        G.box(steel, (x, -0.05, H + 0.62), (0.05, 0.05, 0.2))
    warn_sign(-3.75, 1.9)
    warn_sign(3.75, 1.9)
    overgrowth(-5.0, -2.3); overgrowth(2.3, 5.0)
    fence_col(-5.0, 5.0)
    KN.finish(ctx, anim=True, closeups=[((0.0, 0.0, 2.2), 6.0, 12, 6)])

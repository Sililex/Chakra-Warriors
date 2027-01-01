"""Gizli sığınak girişi (K4 yar tepesi, 02_KONOHA §3 "yar tepesi: ... orman, gizli sığınak girişi").
Kaynak: anime Konoha sığınağı (Hokage kayalığının içine oyulmuş halk sığınağı; Pain saldırısında köylüler kayanın içindeki
kapıdan girer), Japon kaya tapınağı kapıları (shimenawa ip + shide kâğıtları), mühür kâğıdı (fūin ofuda) dili; kaya rengi
konoha_cliff_module_a ile aynı okra (M_cliff_*).
Yapı: okra granit kaya çıkıntısı (12 x 7 x 6,5 m, üstü yosun + çimen tutamı), önü kesme taşla düzlenmiş; içeri 1,6 m gömük
kapı nişi: iri kesme taş söveler + yekpare lento (避難 oyma levha), eşik + 3 taş basamak. İçeride iki kanatlı ağır kapı:
kalın tahta kanat, demir kuşaklar, perçin sıraları, iki büyük halka kulp, ortada sürgü kilidi; kanat birleşiminde çapraz
yapıştırılmış iki mühür kâğıdı (封 + kırmızı mühür halkası). Lentonun altında sarkık shimenawa ip, ipten sarkan 4 shide +
3 mühür kâğıdı rüzgârda salınır (konoha_shelter_entrance_loop).
Orijin = basamak önü zemin ortası, giriş -Y. Çarpışma: kaya kütleleri, söveler, lento, kapı, basamaklar (rampa altında).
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

NAME = "konoha_shelter_entrance"
ctx = KN.Ctx(NAME, "orange")
G, p, m = ctx.G, ctx.p, ctx.m
wp = W.pal()
rnd = random.Random(17)
paper = K.mat("M_paper_ofuda", (0.93, 0.88, 0.72))
sealred = K.mat("M_seal_red_ink", (0.75, 0.12, 0.10))
iron = K.mat("M_metal_iron_band", (0.22, 0.21, 0.22), rough=0.55, metal=0.6)
doorw = K.mat("M_wood_door_heavy", (0.30, 0.20, 0.13))
UP = Vector((0, 0, 1))
DY = 1.6          # kapı nişi derinliği (kaya yüzü y=0.6 -> kapı y=2.2)
FY = 0.6          # kaya ön yüzü
ZF = 0.48         # eşik kotu


def rock(x0, x1, y0, y1, z0, z1, seed, jit=0.35, flat_front=True):
    """Yuvarlatılmış düzensiz kaya kütlesi: süper elipsoid yüzeyinden gürültülü noktalar -> dışbükey zarf.
    flat_front: ön yüz (y0) kesme taş gibi düz kalır (kapı nişinin çevresi)."""
    r = random.Random(seed)
    c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    hx, hy, hz = (x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2
    pts = []
    for i in range(70):
        u = r.uniform(-1, 1); a = r.uniform(0, 2 * math.pi)
        d = Vector((math.sqrt(1 - u * u) * math.cos(a), math.sqrt(1 - u * u) * math.sin(a), u))
        e = 0.55
        q = Vector(tuple(math.copysign(abs(v) ** e, v) for v in d))
        k = 1.0 - r.uniform(0.0, 0.22)
        pt = c + Vector((q.x * hx * k, q.y * hy * k, q.z * hz * k))
        pt.z = max(z0, pt.z)
        if flat_front:
            pt.y = max(y0, pt.y)
        pts.append(pt)
    if flat_front:
        for x in (x0 + 0.3, x1 - 0.3):
            for z in (z0, z1 - 0.5):
                pts.append(Vector((x, y0, z)))
    for x in (x0 + 0.4, x1 - 0.4):
        for y in (y0 + 0.4, y1 - 0.4):
            pts.append(Vector((x, y, z0)))
    G.hull(wp["rock"] if seed % 2 else wp["rock_b"], pts, col=True)


# kaya kütleleri (niş çevresi) + arka kütle
rock(-6.2, -1.75, FY, 7.0, 0.0, 6.2, 3)
rock(1.75, 6.0, FY, 7.0, 0.0, 5.8, 5)
rock(-2.6, 2.6, FY, 7.0, 4.0, 6.8, 7)
rock(-2.0, 2.0, FY + DY + 0.2, 7.0, 0.0, 4.4, 9, flat_front=False)
rock(-5.0, 4.6, 3.5, 7.5, 5.2, 7.4, 11, flat_front=False)
# yosun / çimen tepe
for k in range(7):
    x = rnd.uniform(-5, 4.5); y = rnd.uniform(2.0, 6.5)
    G.sphere(wp["moss"], (x, y, 6.2 + rnd.uniform(0.2, 0.9)), rnd.uniform(0.6, 1.2), segs=8, rings=4, scale=(1.5, 1.2, 0.35))
for k in range(6):
    W.grass_tufts(G, wp, (rnd.uniform(-5, 4.5), rnd.uniform(2.0, 6.0), 6.9 + rnd.uniform(0, 0.3)), 0.6, 5, 40 + k, h=0.4)
for k in range(4):
    W.shrub(G, wp, (rnd.choice((-5.6, 5.3)) + rnd.uniform(-0.4, 0.4), rnd.uniform(0.0, 1.0), 0.0), rnd.uniform(0.6, 1.0), 80 + k, n=3)
# niş: koyu tavan + yan duvarlar düz (kesme yüz)
G.box(wp["stone_w2"], (-1.85, FY + DY / 2, 2.2), (0.3, DY, 4.4), col=True)
G.box(wp["stone_w2"], (1.85, FY + DY / 2, 2.2), (0.3, DY, 4.4), col=True)
G.box(wp["stone_w2"], (0, FY + DY / 2, 4.25), (4.0, DY, 0.3), col=True)
G.box(wp["stone_w2"], (0, FY + DY / 2, ZF / 2), (3.4, DY, ZF), col=True)
# söveler + lento (iri kesme taş)
for sx in (-1, 1):
    for k in range(3):
        G.box(wp["stone_w"], (sx * 1.95, FY - 0.05, 0.6 + k * 1.2), (0.75, 0.55, 1.16), col=True)
G.box(wp["stone_w"], (0, FY - 0.08, 4.05), (5.0, 0.7, 0.85), col=True)
G.box(wp["stone_d"], (0, FY - 0.45, 4.05), (1.9, 0.06, 0.6))
KN.text(ctx.root, "plaque", "避難", (0, FY - 0.49, 4.05), 0.42, wp["crack"], face='-Y', depth=0.02, spacing=1.3)
# basamaklar
for i in range(3):
    zt = ZF * (3 - i) / 3
    G.box(wp["stone_w2"], (0, FY - 0.35 - i * 0.38, zt / 2), (3.6 + i * 0.4, 0.38 if i else 0.7, zt), col=True)
W.ramp(ctx.root, "stepRamp", (0, FY - 1.3, 0.0), (0, FY - 0.1, ZF), 3.4)
# kapı (iki ağır kanat)
DYD = FY + DY
for sx in (-1, 1):
    cx = sx * 0.8
    G.box(doorw, (cx, DYD, ZF + 1.75), (1.56, 0.22, 3.5), col=True)
    for zz in (0.35, 1.75, 3.15):
        G.box(iron, (cx, DYD - 0.12, ZF + zz), (1.56, 0.03, 0.16))
        for k in range(6):
            G.sphere(iron, (cx - 0.65 + k * 0.26, DYD - 0.14, ZF + zz), 0.03, segs=6, rings=3)
    for k in range(5):
        G.box(wp["beam"], (cx - 0.62 + k * 0.31, DYD - 0.112, ZF + 1.75), (0.025, 0.01, 3.4))
    G.cyl(iron, (sx * 0.32, DYD - 0.16, ZF + 1.55), 0.16, 0.035, segs=14, axis='Y', cap=False)
    G.cyl(iron, (sx * 0.32, DYD - 0.13, ZF + 1.72), 0.06, 0.05, segs=8, axis='Y')
G.box(iron, (0, DYD - 0.16, ZF + 2.2), (0.9, 0.06, 0.12))
G.box(iron, (0, DYD - 0.19, ZF + 2.2), (0.18, 0.06, 0.22))
# kanat birleşiminde çapraz mühür kâğıtları (yapışık)
for ang in (0.55, -0.55):
    G.box(paper, (0, DYD - 0.205, ZF + 1.75), (0.22, 0.008, 1.5), rot=(0, ang, 0))
for (zz, ch) in ((ZF + 2.25, "封"), (ZF + 1.25, "印")):
    G.cyl(sealred, (0, DYD - 0.215, zz), 0.1, 0.006, segs=14, axis='Y', cap=False)
    KN.text(ctx.root, "seal" + ch, ch, (0, DYD - 0.212, zz), 0.13, sealred, face='-Y', depth=0.004)
# shimenawa ip + sarkan shide / mühür kâğıtları (salınır)
rope = wp["rope"]
A = Vector((-1.6, FY - 0.42, 3.55)); B = Vector((1.6, FY - 0.42, 3.55))
pts = [A.lerp(B, i / 12) - UP * (0.28 * 4 * (i / 12) * (1 - i / 12)) for i in range(13)]
G.tube(rope, pts, 0.07, segs=6)
for s in (-1, 1):
    G.sphere(rope, (s * 1.62, FY - 0.42, 3.55), 0.11, segs=8, rings=5)
for k, t in enumerate((0.12, 0.27, 0.42, 0.58, 0.73, 0.88, 0.5)):
    if k == 6:
        continue
    q = A.lerp(B, t) - UP * (0.28 * 4 * t * (1 - t) + 0.05)
    pv = BK.pivot(ctx.root, "tag%d" % k, tuple(q))
    g = BK.Geo(pv)
    if k % 2 == 0:            # shide: zikzak kâğıt
        for j in range(4):
            g.box(K.mat("M_paper_shide", (0.97, 0.96, 0.92)), ((0.05 if j % 2 else -0.05), 0, -0.08 - j * 0.12), (0.12, 0.008, 0.11))
    else:                     # mühür kâğıdı
        g.box(paper, (0, 0, -0.32), (0.13, 0.006, 0.6))
        g.cyl(sealred, (0, -0.006, -0.22), 0.045, 0.004, segs=10, axis='Y', cap=False)
        g.box(sealred, (0, -0.006, -0.42), (0.02, 0.004, 0.22))
    g.flush()
    P.swing(pv, ax=0.16, ay=0.06, phase=k * 0.9)
KN.finish(ctx, anim=True, closeups=[((0, FY + 0.6, 2.4), 7.0, 15, 6)])

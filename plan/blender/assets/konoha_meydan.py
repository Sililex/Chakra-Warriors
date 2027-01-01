"""Hokage kulesi meydanı (2026-12-24, kullanıcı: "çevresi çok boş, gece çok karanlık, güzel şeyler koy, canlandır").
Kaynak: refs/konoha/Hokage_Residence.png (kulenin çevresi ağaç ve duvar), köyün kendi dili (taş fener, kırmızı lake, kiremit saçak).
Kullanım: blender -b --python konoha_meydan.py -- meydan_fener | meydan_andon | meydan_bahce_a | meydan_bahce_b | meydan_havuz | meydan_sakura
Orijin: zeminde orta nokta, ön yüz -Y. Işık veren yüzler M_lantern_glow_paper (isik_nokta.py ışık noktasını bundan çıkarır)."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import asset_kit as K
import _konoha_wall_kit as W
import _konoha_new_kit as KN
import _konoha_land_kit as L
import _flora_cards as FC
V = sys.argv[sys.argv.index("--") + 1]; UP = Vector((0, 0, 1)); PI = math.pi


def new(cati="red"):
    ctx = KN.Ctx("konoha_" + V, cati); q = L.mats()
    q.update(red=K.mat("M_lacquer_red", (0.80, 0.21, 0.13)), red_d=K.mat("M_lacquer_red_dark", (0.52, 0.12, 0.09)), gold=K.mat("M_metal_brass", (0.86, 0.66, 0.30)), ink=K.mat("M_ink", (0.16, 0.10, 0.08)))
    return ctx, ctx.G, ctx.p, q


def hal(n, r, f0=0.0): return [(math.cos(f0 + 2 * PI * k / n) * r, math.sin(f0 + 2 * PI * k / n) * r) for k in range(n)]


def kagit(G, p, q, c, r, h, gl):
    """asılı uzun kâğıt fener: altı-üstü ahşap kapak, boğumlu gövde, önünde ateş işareti"""
    x, y, z = c; n = 5
    prof = [(r * (.72 + .28 * math.sin(PI * (i + .35) / (n + .7))) + (.012 if i % 2 else 0), z - h / 2 + h * i / n) for i in range(n + 1)]
    G.lathe(q["glow"], x, y, prof, segs=14)
    for s in (-1, 1): G.cyl(p["wood_dk"], (x, y, z + s * (h / 2 + .03)), r * .62, .07, segs=12)
    G.cyl(p["wood_dk"], (x, y, z + h / 2 + .16), .012, .22, segs=6); G.cyl(q["red_d"], (x, y, z - h / 2 - .15), .03, .17, segs=6, r2=.05)
    for s in (-1, 1):        # iki yüzde 火 yerine sade alev damgası: üç fırça vuruşu
        o = Vector((x, y + s * (r + .012), z)); G.hull(q["ink"], [o + Vector((a, s * d, b)) for a, b in ((-.018, .13), (.018, .13), (.03, -.02), (-.03, -.02)) for d in (0, .008)])
        for t in (-1, 1): G.hull(q["ink"], [o + Vector((t * a, s * d, b)) for a, b in ((.02, 0), (.045, .01), (.11, -.12), (.075, -.13)) for d in (-.012, .006)]); G.hull(q["ink"], [o + Vector((t * a, s * d, b)) for a, b in ((.075, .075), (.1, .06), (.075, .005)) for d in (-.012, .006)])


def meydan_fener():
    ctx, G, p, q = new()
    G.prism(p["stone_dk"], hal(8, .52, PI / 8), -.3, .14, col=True); G.prism(q["stone_w"], hal(8, .40, PI / 8), .14, .34); G.prism(p["stone"], hal(8, .27, PI / 8), .34, .62, col=True)
    G.cyl(q["red"], (0, 0, 2.55), .115, 3.95, segs=12, r2=.095, col=True)
    for z in (.70, 1.55, 3.72): G.cyl(p["metal"], (0, 0, z), .135, .09, segs=12)
    egri = [Vector((x, 0, 4.12 + .20 * (abs(x) / 1.25) ** 2.4)) for x in [-1.25 + 2.5 * i / 12 for i in range(13)]]
    for a, b in zip(egri, egri[1:]): G.seg_box(q["red_d"], a, b, .13, .15)
    for a, b in zip(egri[1:-1], egri[2:-1]): G.seg_box(p["wood_dk"], a - UP * .32, b - UP * .32, .08, .09)
    for s in (-1, 1):
        G.box(q["gold"], (s * 1.27, 0, 4.33), (.07, .17, .19)); G.seg_box(p["wood_dk"], (s * .1, 0, 3.45), (s * .62, 0, 3.88), .07, .09); kagit(G, p, q, (s * .86, 0, 3.30), .235, .62, 0)
    for z, w, d, h in ((4.42, .46, .36, .05), (4.47, .43, .33, .03)): G.box(ctx.tile if z > 4.45 else p["wood_dk"], (0, 0, z), (2 * w, 2 * d, h))
    G.hull(ctx.tile, [Vector((x * .43, y * .33, 4.485)) for x in (-1, 1) for y in (-1, 1)] + [Vector((x * .22, y * .15, 4.60)) for x in (-1, 1) for y in (-1, 1)] + [Vector((x * .12, 0, 4.72)) for x in (-1, 1)])
    for t in range(-3, 4):
        for sd in (-1, 1): G.seg_box(ctx.rib, (t * .115, sd * .33, 4.505), (t * .045, sd * .06, 4.69), .035, .03)
    G.seg_box(ctx.rib, (-.17, 0, 4.725), (.17, 0, 4.725), .06, .06)
    G.box(p["wood_dk"], (0, 0, 4.36), (.36, .3, .16)); G.sphere(q["gold"], (0, 0, 4.80), .07, segs=10, rings=6)
    # direkte sarkan dar kumaş: kırmızı, kenarı krem
    kr = K.mat("M_cloth_red", (0.74, 0.17, 0.13)); kk = K.mat("M_cloth_cream", (0.93, 0.88, 0.75))
    for s in (-1, 1): G.box(kr, (0, s * .150, 2.92), (.34, .014, 1.25)); G.box(kk, (0, s * .149, 2.265), (.35, .016, .07)); G.box(p["wood_dk"], (0, s * .15, 3.56), (.44, .03, .035))
    for s in (-1, 1):
        o = Vector((0, s * .160, 3.02)); G.hull(kk, [o + Vector((math.cos(2 * PI * k / 14) * .115, s * d, math.sin(2 * PI * k / 14) * .115)) for k in range(14) for d in (0, .006)])
        G.hull(kr, [o + Vector((a, s * d, b)) for a, b in ((-.012, .08), (.012, .08), (.02, -.01), (-.02, -.01)) for d in (.004, .012)])
        for t in (-1, 1): G.hull(kr, [o + Vector((t * a, s * d, b)) for a, b in ((.01, 0), (.03, .008), (.075, -.07), (.05, -.08)) for d in (.004, .012)])
    L.finish(ctx, views=((35, 12), (0, 4), (-120, 18)))


def andon(G, p, q, c, s=1.0, yaw=0.0, col=False):
    x, y, z = c; xa = Vector((math.cos(yaw), math.sin(yaw), 0)); ya = UP.cross(xa); o = Vector(c); b = .17 * s
    G.obox(p["stone_dk"], o + UP * .05 * s, xa, ya, (.50 * s, .50 * s, .16 * s), col=col); G.obox(q["glow"], o + UP * .45 * s, xa, ya, (.30 * s, .30 * s, .56 * s))
    for i in (-1, 1):
        for j in (-1, 1): G.obox(p["wood_dk"], o + xa * i * b + ya * j * b + UP * .45 * s, xa, ya, (.045 * s, .045 * s, .66 * s))
        for h in (.29, .60): G.obox(p["wood_dk"], o + ya * i * b + UP * h * s, xa, ya, (.34 * s, .03 * s, .03 * s)); G.obox(p["wood_dk"], o + xa * i * b + UP * h * s, xa, ya, (.03 * s, .34 * s, .03 * s))
        G.obox(p["wood_dk"], o + ya * i * b + UP * .45 * s, xa, ya, (.025 * s, .03 * s, .6 * s)); G.obox(p["wood_dk"], o + xa * i * b + UP * .45 * s, xa, ya, (.03 * s, .025 * s, .6 * s))
    G.hull(p["wood_dk"], [o + xa * i * .27 * s + ya * j * .27 * s + UP * h * s for i in (-1, 1) for j in (-1, 1) for h in (.78, .83)] + [o + xa * i * .10 * s + ya * j * .10 * s + UP * .95 * s for i in (-1, 1) for j in (-1, 1)])


def meydan_andon():
    ctx, G, p, q = new(); andon(G, p, q, (0, 0, 0), 1.15, col=True); L.finish(ctx)


def ada(G, p, q, dis, rnd, z=.42):
    """bordür taşlı, ortası kabarık toprak + yosun ada. dis(a) -> (x, y) sınır"""
    n = 64; A = [2 * PI * k / n for k in range(n)]
    G.prism(p["stone_dk"], [dis(a) for a in A], -.3, .10, col=True); G.prism(q["soil"], [tuple(Vector(dis(a)) * .97) for a in A], .10, z - .10, col=True)
    c = sum((Vector(dis(a)) for a in A), Vector((0, 0))) / n
    for k, (o, h) in enumerate(((.955, z - .02), (.80, z + .10), (.55, z + .19))): G.prism(q["grass"] if k % 2 == 0 else q["grass_d"], [tuple(c + (Vector(dis(a)) - c) * (o + .02 * math.sin(5 * a + k))) for a in A], z - .16, h)
    a = 0.0
    while a < 2 * PI - .02:       # bordür: tek tek yontma taş
        u = Vector(dis(a)); v = Vector(dis(a + .02)) - u; b = rnd.uniform(.62, .95); da = b / (v.length / .02); da = min(da, 2 * PI - a); w = Vector(dis(a + da)); t = Vector((*(w - u), 0)); m = (u + w) / 2; h = z + rnd.uniform(-.02, .03)
        if t.length > .1: G.obox((q["stone_w"], q["stone_w2"], p["stone"])[rnd.randint(0, 2)], Vector((m.x, m.y, h / 2 - .1)), t.normalized(), UP.cross(t.normalized()), (t.length - .025, .34 + rnd.uniform(-.03, .04), h + .2), col=True)
        a += da
    return c


def bahce(tur):
    ctx, G, p, q = new(); rnd = random.Random(5 if tur == "a" else 9); m = 1 if tur == "a" else -1
    # fasulye biçimli ada 15 x 6 m: önü içe çukur (bankların yeri), arkası bombeli
    dis = lambda a: (m * 7.4 * math.cos(a) * (1 + .04 * math.cos(2 * a)), 2.75 * math.sin(a) + 1.15 * math.cos(a) ** 2 - .35)
    ada(G, p, q, dis, rnd); z = .50
    FC.tree(ctx.root, "agac_1", "pine_jp" if tur == "a" else "maple_red", 31 if tur == "a" else 44, base=(m * -3.4, .75, z - .1), h=6.2 if tur == "a" else 5.4, phase=.4)
    FC.tree(ctx.root, "agac_2", "sakura" if tur == "a" else "pine_jp", 52, base=(m * 4.3, .9, z - .1), h=5.6 if tur == "a" else 5.0, phase=1.9)
    for x, y, s, sd in ((-.4, .55, .78, 1), (.55, .15, .48, 2), (-1.15, .0, .40, 3), (5.9, .25, .42, 4), (-5.7, .55, .5, 5)): W.boulder(G, p["stone"] if sd % 2 else q["stone_w2"], (m * x, y, z + s * .22), s, 60 + sd, col=True, flat=.78)
    for k, (x, y, r, f) in enumerate(((-6.1, 1.35, .42, 1), (-4.7, -.35, .36, 0), (-1.9, 1.35, .46, 1), (1.6, 1.2, .44, 1), (2.7, -.25, .34, 0), (6.1, 1.3, .40, 1))): L.shrub_sway(ctx.root, p, q, (m * x, y, z), r, 300 + k, phase=k * .8, flowers=[q["fl_pink"]] if f else None)
    for k, (x, y, c) in enumerate(((-2.5, -.95, ("fl_white", "fl_yellow")), (1.3, -1.05, ("fl_purple", "fl_white")), (5.2, -.55, ("fl_red", "fl_yellow")))): L.flower_patch(ctx.root, q, (m * x, y, z - .02), 1.0, .42, 40, [q[i] for i in c], 400 + k, phase=k)
    L.toro(G, p, q, (m * .35, 1.2, z - .02), s=1.05); L.toro(G, p, q, (m * -5.9, -.15, z - .02), s=.72); L.toro(G, p, q, (m * 6.55, .75, z - .02), s=.72)
    for x, y, w in ((-2.7, -3.55, .10), (2.7, -3.55, -.10)): L.bench(G, p, (x, y, 0), w, L=2.1)
    andon(G, p, q, (0, -3.55, 0), 1.0, col=True)
    L.finish(ctx, views=((25, 18), (-150, 22), (5, 55)), closeups=[((0, 0, 1.2), 9.0, 15, 14)])


def meydan_havuz():
    ctx, G, p, q = new(); rnd = random.Random(3); R = 4.4
    su = K.mat("M_water_pond", (0.13, 0.42, 0.46), rough=0.06); su.blend_method = 'BLEND'; su.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.70
    dip = K.mat("M_pond_bed", (0.13, 0.24, 0.21)); pad = K.mat("M_leaf_lily", (0.30, 0.56, 0.24)); lot = K.mat("M_flower_lotus", (0.97, 0.66, 0.78)); lot_c = K.mat("M_flower_yellow", (0.98, 0.82, 0.25)); koi_o = K.mat("M_koi_orange", (0.98, 0.42, 0.10)); koi_w = K.mat("M_koi_white", (0.97, 0.95, 0.92))
    for r, z0, z1, m in ((R + 1.0, -.3, .06, p["stone_dk"]), (R + .75, .06, .17, q["pave"])): G.prism(m, hal(48, r), z0, z1, col=True)
    G.prism(dip, hal(48, R), .17, .20); G.prism(su, hal(48, R + .02), .43, .45)
    n = 26
    for k in range(n):          # kenar: iki sıra yontma taş + oturulacak kapak
        a = 2 * PI * (k + .5) / n; o = Vector((math.cos(a), math.sin(a), 0)); t = UP.cross(o); L_ = 2 * PI * (R + .2) / n
        G.obox((q["stone_w2"], p["stone"])[k % 2], o * (R + .20) + UP * .33, t, o, (L_ - .02, .40, .36), col=True); G.obox(q["stone_w"], o * (R + .19) + UP * .545, t, o, (L_ + .03, .56, .09), col=True)
    # ortada kaya ada + üç ayaklı kar feneri (yukimi)
    for x, y, s, sd in ((0, 0, 1.15, 1), (.95, .35, .62, 2), (-.8, .55, .7, 3), (-.35, -.85, .55, 4), (.7, -.65, .45, 5)): W.boulder(G, p["stone"] if sd % 2 else q["stone_w2"], (x, y, .42), s, 80 + sd, col=True, flat=.55)
    zf = .95
    for k in range(4): a = PI / 4 + PI / 2 * k; o = Vector((math.cos(a), math.sin(a), 0)); G.hull(p["stone"], [o * .55 + UP * (zf - .1) + UP.cross(o) * s * .09 for s in (-1, 1)] + [o * .70 + UP * (zf - .1) + UP.cross(o) * s * .09 for s in (-1, 1)] + [o * .30 + UP * (zf + .42) + UP.cross(o) * s * .10 for s in (-1, 1)] + [o * .46 + UP * (zf + .46) + UP.cross(o) * s * .10 for s in (-1, 1)])
    G.prism(p["stone_dk"], hal(6, .56), zf + .40, zf + .52); G.prism(p["stone"], hal(6, .40), zf + .52, zf + .92)
    for k in range(6): a = PI / 6 + PI / 3 * k; o = Vector((math.cos(a), math.sin(a), 0)); G.obox(q["glow"], o * .352 + UP * (zf + .72), UP.cross(o), o, (.27, .02, .30))
    G.lathe(p["stone_dk"], 0, 0, [(1.02, zf + .92), (.98, zf + 1.0), (.55, zf + 1.17), (.16, zf + 1.30), (0.0, zf + 1.31)], segs=6, smooth=False); G.prism(p["stone_dk"], hal(6, 1.0), zf + .90, zf + .94); G.sphere(p["stone"], (0, 0, zf + 1.40), .13, segs=10, rings=7, scale=(1, 1, 1.25))
    for k in range(17):         # nilüfer
        a, r = rnd.uniform(0, 6.28), rnd.uniform(2.1, R - .5); x, y, s = math.cos(a) * r, math.sin(a) * r, rnd.uniform(.24, .42); f0 = rnd.uniform(0, 6.28); G.prism(pad, [(x, y)] + [(x + math.cos(f0 + .25 + 5.8 * i / 11) * s, y + math.sin(f0 + .25 + 5.8 * i / 11) * s) for i in range(12)], .452, .468)
        if k % 3 == 0:
            for kat, (m_, eg, bo) in enumerate(((8, .45, .20), (6, .95, .16))):
                for i in range(m_): f = 6.28 * (i + kat * .5) / m_; o = Vector((math.cos(f), math.sin(f), 0)); t = UP.cross(o); c = Vector((x, y, .475)); u = c + o * bo * math.cos(eg) + UP * bo * math.sin(eg); mm = c.lerp(u, .55); G.hull(lot, [c, u, mm + t * .06, mm - t * .06, mm - UP * .015])
            G.sphere(lot_c, (x, y, .51), .045, segs=8, rings=5)
    for k in range(7):          # koi
        a = 6.28 * k / 7 + rnd.uniform(-.2, .2); r = rnd.uniform(1.9, 3.5); c = Vector((math.cos(a) * r, math.sin(a) * r, .33)); tg = Vector((-math.sin(a), math.cos(a), 0)); m1, m2 = (koi_o, koi_w) if k % 2 else (koi_w, koi_o)
        for u, rr, m in ((.17, .07, m1), (.06, .105, m1), (-.07, .10, m2), (-.20, .06, m1)): G.sphere(m, tuple(c + tg * u), rr, segs=8, rings=5, scale=(1, 1, .7))
        G.hull(m1, [c - tg * .22, c - tg * .42 + tg.cross(UP) * .08, c - tg * .42 - tg.cross(UP) * .08, c - tg * .3 + UP * .02])
    for k in range(4): a = PI / 4 + PI / 2 * k; andon(G, p, q, (math.cos(a) * (R + 1.35), math.sin(a) * (R + 1.35), 0), 1.05, yaw=a, col=True)
    L.finish(ctx, views=((30, 24), (0, 10), (10, 60)), closeups=[((0, 0, 1.0), 6.0, 25, 18)])


def meydan_sakura():
    ctx, G, p, q = new(); rnd = random.Random(21); dis = lambda a: (1.75 * math.cos(a), 1.75 * math.sin(a)); ada(G, p, q, dis, rnd, z=.34)
    FC.tree(ctx.root, "sakura", "sakura", 73, base=(0, 0, .3), h=8.4, phase=1.2)
    for k in range(12):
        a = 2 * PI * k / 12
        if k in (0, 4, 8): andon(G, p, q, (math.cos(a) * 2.25, math.sin(a) * 2.25, 0), .95, yaw=a, col=True); continue
        o = Vector((math.cos(a), math.sin(a), 0)); t = UP.cross(o)
        for r in (2.08, 2.30, 2.52): G.obox(p["wood"], o * r + UP * .45, t, o, (r * .515, .19, .055), col=True)
        for s in (-1, 1): e = Vector((math.cos(a + s * .2), math.sin(a + s * .2), 0)); G.obox(p["stone"], e * 2.30 + UP * .2, e, UP.cross(e), (.5, .12, .44), col=True)
    for k in range(4): a = .6 + PI / 2 * k; L.flower_patch(ctx.root, q, (math.cos(a) * 1.15, math.sin(a) * 1.15, .40), .42, .3, 16, [q["fl_white"], q["fl_pink"]], 500 + k, phase=k)
    L.finish(ctx, views=((30, 14), (0, 6), (20, 50)))


# ====================================================================== 2026-12-24 kullanıcı hedefi: refs/konoha/hedef_hokage_meydan.png
def damga(G, m, o, xa, ya, r, w=.17, kal=.012):
    """köy yaprağı: içten dışa sarmal + sola uçlu yaprak kuyruğu; xa sağ, ya dışa bakan yön"""
    P = []
    for i in range(30):
        t = i / 29; a = -.5 + t * 2 * PI * 1.55; k = r * (.10 + .60 * t); P.append((math.cos(a) * k, math.sin(a) * k * .92))
    P += [(P[-1][0] + r * .16, P[-1][1] + r * .20), (r * .98, r * .74)]
    f = lambda q, d: o + xa * q[0] + UP * q[1] + ya * d
    for a, b in zip(P, P[1:]):
        d = Vector((b[0] - a[0], b[1] - a[1])); n = Vector((-d.y, d.x)).normalized() * r * w / 2; e = d.normalized() * r * .02
        G.hull(m, [f(Vector(q) + n * s + e * u, dd) for q, u in ((a, -1), (b, 1)) for s in (-1, 1) for dd in (0, kal)])
    for tri in (((-.60, -.28), (-1.05, -.72), (-.18, -.66)),): G.hull(m, [f(Vector(q) * r, dd) for q in tri for dd in (0, kal)])


def sancak(G, p, bk, kr, x, y, z, en, boy):
    """duvara asılı kırmızı bez: ahşap askı, krem kenar, yaprak damgası (bez dilimli: oyunda rüzgârla dalgalanır)"""
    G.cyl(p["wood_dk"], (x, y - .10, z), .045, en + .34, segs=8, axis='X')
    for s in (-1, 1): G.box(p["metal"], (x + s * (en / 2 + .05), y - .04, z), (.06, .16, .12)); G.sphere(p["metal"], (x + s * (en / 2 + .20), y - .10, z), .07, segs=8, rings=5)
    n = 9
    for i in range(n):
        z0, z1 = z - boy * i / n, z - boy * (i + 1) / n; m = kr if i in (0, n - 1) else bk
        for (a, b, mm) in ((-en / 2, -en / 2 + .09, kr), (-en / 2 + .09, en / 2 - .09, m), (en / 2 - .09, en / 2, kr)): G.box(mm, (x + (a + b) / 2, y - .12, (z0 + z1) / 2), (b - a, .014, z0 - z1 + .002))
    damga(G, kr, Vector((x, y - .128, z - boy * .47)), Vector((1, 0, 0)), Vector((0, -1, 0)), en * .33)


def bezler(): return K.mat("M_bez_kirmizi", (.70, .13, .10)), K.mat("M_bez_krem", (.95, .90, .78))
TINT = [(0.56, 0.76, 0.44), (0.46, 0.64, 0.38), (0.66, 0.84, 0.5), (0.5, 0.7, 0.4)]


def sarkit(ctx, perdeler, tohum):
    """set üstünden sarkan sarmaşık perdeleri: (x, en, boy)"""
    for k, (cx, wd, ln) in enumerate(perdeler):
        r2 = random.Random(tohum + k); yol = []; ns = max(3, int(wd / .24))
        for i in range(ns + 1):
            x = cx - wd / 2 + wd * i / ns + r2.uniform(-.06, .06); L_ = ln * (.45 + .55 * abs(math.sin(PI * (i + .3) / (ns + .6))) ** .6) * r2.uniform(.7, 1.12)
            yol.append([Vector((x, .10, .10)), Vector((x, -.06, .05))] + [Vector((x + .07 * math.sin(j * 1.3 + i), -.10 - .03 * math.sin(j + i), .05 - L_ * j / 5)) for j in range(1, 6)])
        FC.strands(ctx.root, "sark%d" % k, (cx, -.1, .1), yol, tohum + k, card=.40, per_m=4.6, outward=(0, -1, 0), stem_r=0.0, amp=(.01, .025), phase=k * .9, tints=TINT)


def set_giydir(tur):
    """8 m'lik taş set yüzü (orijin set üst kenarı, duvar dibi z=-4, ön -Y): sarmaşık / bayrak / dipte çalı ve fener"""
    ctx, G, p, q = new(); bk, kr = bezler(); T = -4.0
    if tur == "a": per = [(-2.7, 2.4, 3.1), (-.6, 1.5, 1.7), (1.3, 1.9, 2.6), (3.2, 1.4, 1.5)]; cali = [(-3.2, -.75, .62, 1), (-2.1, -.95, .5, 0), (-.9, -.7, .56, 0), (.6, -.8, .64, 1), (1.8, -.9, .5, 0), (3.1, -.75, .58, 0)]; kaya = [(-1.5, -1.25, .45), (2.5, -1.35, .36)]
    elif tur == "b": per = [(-3.5, .9, 1.4), (3.4, 1.0, 1.7)]; cali = [(-3.3, -.75, .55, 0), (-2.4, -.8, .46, 1), (2.6, -.8, .5, 1), (3.5, -.75, .56, 0)]; kaya = [(-1.75, -.9, .33)]
    else: per = [(-3.0, 1.6, 2.2), (2.6, 2.2, 3.2)]; cali = [(-3.4, -.8, .5, 1), (1.4, -.8, .6, 0), (2.5, -.95, .52, 1), (3.5, -.75, .6, 0)]; kaya = [(-2.4, -1.1, .4)]
    sarkit(ctx, per, 40 + 100 * ord(tur))
    for k, (x, y, r, f) in enumerate(cali): L.shrub_sway(ctx.root, p, q, (x, y, T), r, 500 + 20 * ord(tur) + k, phase=k * .8, flowers=[q["fl_pink"], q["fl_white"]] if f else None)
    for k, (x, y, s) in enumerate(kaya): W.boulder(G, p["stone"], (x, y, T + s * .2), s, 90 + k + ord(tur), col=True, flat=.75)
    if tur == "b":
        sancak(G, p, bk, kr, 0, -.02, -.55, 1.45, 2.55)
        for s in (-1, 1): L.toro(G, p, q, (s * 1.35, -.85, T), s=.82)
    if tur == "c":        # duvara asılı kâğıt fener
        G.seg_box(p["wood_dk"], (-.6, .05, -1.0), (-.6, -.55, -1.0), .08, .08); G.seg_box(p["wood_dk"], (-.6, -.02, -1.45), (-.6, -.42, -1.04), .06, .06); kagit(G, p, q, (-.6, -.50, -1.62), .22, .55, 0)
        andon(G, p, q, (.35, -.85, T), 1.0, col=True)
    W.preview_box((0, 2.0, -2.0), (12, 4.0, 4.0), (0.66, 0.60, 0.50), "duvar")
    L.finish(ctx, anim=True, ground_z=T, views=((25, 10), (0, 2), (-30, 16)))


def kapi():
    """üst merdivenin önündeki kiremit çatılı ahşap kapı: iç açıklık 9.6 m, bez perdesi, direk fenerleri"""
    ctx, G, p, q = new("dark"); bk, kr = bezler(); X = 5.3
    for s in (-1, 1):
        for y, r in ((0, .30), (1.7, .22)):
            G.cyl(p["stone_dk"], (s * X, y, .12), r + .20, .44, segs=12, r2=r + .10, col=True); G.cyl(p["wood_dk"], (s * X, y, 2.65), r, 4.7, segs=12, r2=r * .92, col=True); G.cyl(p["metal"], (s * X, y, .62), r + .03, .42, segs=12)
        for z in (1.5, 3.9): G.box(p["wood_dk"], (s * X, .85, z), (.16, 1.9, .26))
        for i in range(5): G.box(p["wood"], (s * X, .42 + i * .22, 2.7), (.06, .16, 2.3))
        # yan kanat: tahta perde + küçük kiremit saçak
        G.box(p["wood_dk"], (s * (X + 1.95), .2, .22), (3.3, .34, .5), col=True); G.box(p["wood"], (s * (X + 1.95), .2, 1.45), (3.2, .12, 2.0), col=True)
        for i in range(9): G.box(p["wood_dk"], (s * (X + .5 + i * .365), .12, 1.45), (.07, .07, 2.0))
        G.cyl(p["wood_dk"], (s * (X + 3.6), .2, 1.45), .15, 2.9, segs=10, col=True); a, b = sorted((s * (X + .28), s * (X + 3.85))); L.tile_cap(G, ctx.tile, ctx.rib, ctx.rib, a, b, .2, .95, 2.62, .34, pitch=.24)
        kagit(G, p, q, (s * (X - .02), -.62, 3.15), .27, .74, 0); G.seg_box(p["wood_dk"], (s * X, 0, 3.75), (s * X, -.72, 3.75), .10, .12)
    G.box(p["wood_dk"], (0, 0, 4.62), (2 * X + 2.1, .40, .46)); G.box(p["wood_dk"], (0, 0, 5.20), (2 * X + 1.3, .30, .30)); G.box(p["wood_dk"], (0, 1.7, 4.62), (2 * X + 1.1, .26, .34))
    for s in (-1, 1): G.box(p["wood_dk"], (s * X, .85, 5.0), (.26, 3.6, .30)); G.box(q["gold"], (s * (X + 1.07), 0, 4.62), (.06, .44, .50))
    for i in range(9): G.box(p["wood"], (-X + .7 + i * (2 * X - 1.4) / 8, 0, 4.92), (.16, .5, .26))
    G.roof(ctx.tile, ctx.rib, 0, .75, 5.42, X + .75, 1.55, 1.35, ov=.75, kind='gable', thick=.16, rib=.30, rib_w=.12, rib_h=.07)
    G.box(p["wood"], (0, -.26, 5.04), (2.5, .10, .92)); G.box(q["gold"], (0, -.30, 5.04), (2.3, .05, .74)); G.box(p["wood_dk"], (0, -.335, 5.04), (2.16, .04, .62)); damga(G, q["gold"], Vector((0, -.355, 5.04)), Vector((1, 0, 0)), Vector((0, -1, 0)), .27, kal=.03)
    # perde: beş kanat krem bez, ortada damga
    for i in range(6):
        w = 1.42; x = -X + 1.05 + (i + .5) * (2 * X - 2.1) / 6
        for j in range(4): G.box(bk if j == 3 else kr, (x, -.05, 4.32 - .27 * j - .13), (w, .014, .272))
        damga(G, bk, Vector((x, -.058, 3.98)), Vector((1, 0, 0)), Vector((0, -1, 0)), .30)
    L.finish(ctx, views=((28, 10), (0, 4), (-150, 14)))


def yamac(tur):
    """merdiven yanındaki yamaç bahçesi 11 x 6 m: sık çalı, kaya, alçak ahşap çit, taş fener, ağaç"""
    ctx, G, p, q = new(); rnd = random.Random(12 if tur == "a" else 17); m = 1 if tur == "a" else -1
    G.lathe(q["grass_d"], 0, 0, [(5.4, -.35), (5.2, .02), (4.0, .18), (2.2, .30), (0, .34)], segs=28)
    for x, y, s, sd in ((-3.6, -1.2, .95, 1), (-2.9, -1.9, .55, 2), (1.0, -1.8, .75, 3), (4.0, -.6, .85, 4), (.2, 1.4, .8, 5), (3.2, -1.5, .5, 6)): W.boulder(G, p["stone"] if sd % 2 else q["stone_w2"], (m * x, y, .1 + s * .25), s, 130 + sd + ord(tur), col=True, flat=.8)
    yer = [(-3.9, -.4, .7), (-1.2, -1.7, .55), (1.7, -1.0, .7), (-4.2, 1.4, .8), (1.0, 3.2, .75), (-1.6, 2.6, .8), (4.3, 1.9, .7), (-2.7, -.2, .75), (-4.4, .4, .75), (-3.2, .6, .9), (-2.0, -.7, .7), (-1.9, 1.3, .95), (-.6, -.9, .65), (-.7, .4, .85), (.8, .1, .8), (1.5, 1.6, .95), (2.2, -.4, .75), (2.9, .9, .9), (4.4, .9, .75), (-3.4, 2.0, .8), (.2, 2.6, .85), (3.3, 2.3, .8)]
    for k, (x, y, r) in enumerate(yer): L.shrub_sway(ctx.root, p, q, (m * x, y, .12 + .1 * rnd.random()), r, 700 + 40 * ord(tur) + k, phase=k * .7, flowers=[q["fl_pink"]] if k % 5 == 1 else ([q["fl_white"], q["fl_yellow"]] if k % 5 == 3 else None))
    if tur == "b": FC.tree(ctx.root, "agac", "sakura", 91, base=(m * .4, 1.0, .2), h=7.6, phase=.8)
    else: FC.tree(ctx.root, "agac", "maple_green", 95, base=(m * 1.8, 1.2, .2), h=7.4, phase=.3)
    for k in range(6):        # alçak ahşap çit (ön kenar)
        x = -4.6 + k * 1.15; G.box(p["wood_dk"], (m * x, -2.75, .45), (.13, .13, 1.1), col=True); G.box(p["wood"], (m * x, -2.75, 1.02), (.18, .18, .05))
        if k < 5: [G.box(p["wood"], (m * (x + .575), -2.75, z), (1.1, .06, .10), col=z > .7) for z in (.38, .78)]
    L.toro(G, p, q, (m * 2.4, -2.5, 0), s=1.25); L.toro(G, p, q, (m * -5.2, -1.9, 0), s=.95); andon(G, p, q, (m * 4.7, -2.0, 0), 1.0, col=True)
    L.finish(ctx, anim=True, views=((25, 14), (-140, 18), (0, 6)))


def direk_fener():
    """elektrik direğine takılan kollu fener: orijin direk ekseni, asılma yüksekliği z=0"""
    ctx, G, p, q = new(); G.cyl(p["metal"], (0, 0, 0), .19, .12, segs=12); G.seg_box(p["metal"], (0, -.15, 0), (0, -.80, .10), .06, .06); G.seg_box(p["metal"], (0, -.16, -.35), (0, -.58, .06), .045, .045); G.cyl(p["metal"], (0, 0, -.35), .19, .08, segs=12); kagit(G, p, q, (0, -.72, -.48), .27, .72, 0)
    L.finish(ctx)


FC.DENS = {"meydan_bahce_a": .3, "meydan_bahce_b": .3, "meydan_sakura": .45, "yamac_a": .32, "yamac_b": .32, "set_a": .5, "set_b": .5, "set_c": .5}.get(V, 1.0)
{"meydan_fener": meydan_fener, "meydan_andon": meydan_andon, "meydan_bahce_a": lambda: bahce("a"), "meydan_bahce_b": lambda: bahce("b"), "meydan_havuz": meydan_havuz, "meydan_sakura": meydan_sakura, "set_a": lambda: set_giydir("a"), "set_b": lambda: set_giydir("b"), "set_c": lambda: set_giydir("c"), "kapi": kapi, "yamac_a": lambda: yamac("a"), "yamac_b": lambda: yamac("b"), "direk_fener": direk_fener}[V]()
